#!/usr/bin/env python3
"""Находит биты в музыке (только numpy + ffmpeg).

python3 beats.py <музыка или видео> [--out beats.json] [--start 0] [--end 0] [--bpm 0]

beats.json:
  bpm        — темп
  beats      — время каждой доли, сек
  downbeats  — сильные доли (раз в такт, «РАЗ»-два-три-четыре)
  hits       — самые сильные удары (для вспышек/зумов), по убыванию силы
  drop       — где резко входит громкая часть (если есть)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

import numpy as np

SR = 22050
HOP = 256
LAT = 0.012  # поправка: окно ловит атаку раньше её пика


def load(path: str, start: float, end: float) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", path]
    if end:
        cmd += ["-t", str(end - start)]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def onset_envelope(y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n_fft = 1024
    win = np.hanning(n_fft).astype(np.float32)
    pad = np.pad(y, n_fft // 2)
    frames = 1 + (len(pad) - n_fft) // HOP
    idx = np.arange(n_fft)[None, :] + HOP * np.arange(frames)[:, None]
    spec = np.abs(np.fft.rfft(pad[idx] * win, axis=1))
    # мел-подобное сжатие частот: 40 логарифмических полос
    freqs = np.fft.rfftfreq(n_fft, 1 / SR)
    bins = np.searchsorted(freqs, np.geomspace(30, 11000, 41))
    for i in range(1, len(bins)):              # в каждой полосе хотя бы 1 частота
        bins[i] = max(bins[i], bins[i - 1] + 1)
    bands = np.stack([spec[:, lo:hi].mean(1) for lo, hi in zip(bins[:-1], bins[1:])], 1)
    logb = np.log1p(100 * bands)
    flux = np.maximum(0, np.diff(logb, axis=0, prepend=logb[:1])).mean(1)
    low = np.maximum(0, np.diff(logb[:, :8], axis=0, prepend=logb[:1, :8])).mean(1)  # бочка/бас
    # убрать медленный тренд
    k = 16
    trend = np.convolve(flux, np.ones(2 * k + 1) / (2 * k + 1), mode="same")
    env = np.maximum(0, flux - trend)
    env /= env.max() + 1e-9
    rms = np.sqrt((pad[idx] ** 2).mean(1))
    return env, low / (low.max() + 1e-9), rms


def tempo(env: np.ndarray, fps: float, hint: float) -> float:
    if hint:
        return hint
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    lags = np.arange(len(ac))
    bpm = 60 * fps / np.maximum(lags, 1)
    mask = (bpm >= 60) & (bpm <= 200)
    # предпочтение 90–140 BPM (лог-гаусс вокруг 120)
    w = np.exp(-0.5 * (np.log2(bpm / 120) / 0.9) ** 2)
    score = np.where(mask, ac * w, 0)
    lag = int(np.argmax(score))
    # уточнение по параболе
    if 1 <= lag < len(score) - 1:
        a, b, c = score[lag - 1], score[lag], score[lag + 1]
        lag = lag + 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
    return 60 * fps / lag


def track(env: np.ndarray, period: float, tightness: float = 100) -> np.ndarray:
    """Динамическое программирование (Ellis 2007)."""
    n = len(env)
    score = env.copy()
    back = -np.ones(n, int)
    lo, hi = int(round(period * 0.5)), int(round(period * 2))
    offs = np.arange(-hi, -lo + 1)
    pen = -tightness * np.log(-offs / period) ** 2
    for i in range(n):
        j = i + offs
        ok = j >= 0
        if not ok.any():
            continue
        cand = score[j[ok]] + pen[ok]
        b = int(np.argmax(cand))
        score[i] = env[i] + cand[b]
        back[i] = j[ok][b]
    # конец: лучший в последнем периоде
    tail = max(0, n - int(period))
    i = tail + int(np.argmax(score[tail:]))
    out = []
    while i >= 0:
        out.append(i)
        i = back[i]
    return np.array(out[::-1])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", default=None)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=0)
    ap.add_argument("--bpm", type=float, default=0, help="если темп известен")
    ap.add_argument("--hits", type=int, default=24, help="сколько сильных ударов отдать")
    a = ap.parse_args()

    y = load(a.src, a.start, a.end)
    if len(y) < SR:
        raise SystemExit("Слишком короткий звук.")
    fps = SR / HOP
    env, low, rms = onset_envelope(y)
    bpm = tempo(env, fps, a.bpm)
    period = 60 * fps / bpm
    bt = track(env, period)
    # уточнить каждую долю до локального пика огибающей (±40 мс)
    r = max(1, int(0.04 * fps))
    bt = np.array([max(0, b - r) + int(np.argmax(env[max(0, b - r):b + r + 1])) for b in bt])
    times = bt / fps + LAT

    # Сильная доля: фаза 0..3 с максимальной энергией баса.
    phase = int(np.argmax([np.mean([low[max(0,b-1):b+3].max() for b in bt[p::4]]) for p in range(4)])) if len(bt) >= 8 else 0
    downs = times[phase::4]

    # Сильные удары: пики огибающей, не ближе 0.25 с друг к другу.
    strength = env * 0.6 + low * 0.4
    peaks = [i for i in range(1, len(strength) - 1)
             if strength[i] >= strength[i - 1] and strength[i] > strength[i + 1] and strength[i] > 0.3]
    peaks.sort(key=lambda i: -strength[i])
    hits: list[int] = []
    for i in peaks:
        if all(abs(i - h) > 0.25 * fps for h in hits):
            hits.append(i)
        if len(hits) >= a.hits:
            break

    # Дроп: максимальный рост громкости (окно 2 с до/после).
    w = int(2 * fps)
    drop = None
    if len(rms) > 3 * w:
        c = np.cumsum(np.r_[0, rms])
        mean_before = (c[w:-w] - c[:-2 * w]) / w
        mean_after = (c[2 * w:] - c[w:-w]) / w
        jump = mean_after / (mean_before + 1e-6)
        k = int(np.argmax(jump))
        if jump[k] > 1.8:
            # привязать к ближайшей доле
            t = (k + w) / fps
            drop = float(times[np.argmin(np.abs(times - t))])

    off = a.start
    res = {
        "bpm": round(float(bpm), 1),
        "beats": [round(float(t) + off, 3) for t in times],
        "downbeats": [round(float(t) + off, 3) for t in downs],
        "hits": [round(i / fps + LAT + off, 3) for i in hits],
        "drop": None if drop is None else round(drop + off, 3),
        "duration": round(len(y) / SR, 2),
    }
    text = json.dumps(res, ensure_ascii=False)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"Темп: {res['bpm']} BPM, долей: {len(res['beats'])}, тактов: {len(res['downbeats'])}, "
          f"первая доля {res['beats'][0] if res['beats'] else '-'} с, дроп: {res['drop']}")
    if not a.out:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
