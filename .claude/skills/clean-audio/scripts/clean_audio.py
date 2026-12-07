#!/usr/bin/env python3
"""Чистка звука для рилсов: шум, гул, эхо-хвосты, «с-с-с», громкость под соцсети.

python3 clean_audio.py <вход: видео или аудио> <выход> [--level light|normal|strong]
                       [--lufs -14] [--no-denoise] [--music]

Выход .mp4/.mov — видео копируется без пережатия, меняется только звук.
Выход .wav/.m4a/.mp3 — только звук.
Печатает громкость ДО и ПОСЛЕ (LUFS) и уровень шума в паузах.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent / "models" / "speech.rnnn"

# Силы обработки: (смесь нейро-шумодава, afftdn nr дБ, порог гейта, сила компрессора)
LEVELS = {
    "light":  dict(mix=0.6, nr=8,  gate=0.004, ratio=2.0),
    "normal": dict(mix=0.85, nr=12, gate=0.008, ratio=3.0),
    "strong": dict(mix=1.0, nr=20, gate=0.015, ratio=4.0),
}


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def has_audio(src: str) -> bool:
    r = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
             "stream=index", "-of", "csv=p=0", src])
    return bool(r.stdout.strip())


def measure(src: str, chain: str = "") -> dict:
    """loudnorm в режиме измерения → JSON со статистикой."""
    af = (chain + "," if chain else "") + "loudnorm=I=-14:TP=-1:LRA=11:print_format=json"
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", af, "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise SystemExit("Не удалось измерить громкость:\n" + r.stderr[-800:])
    return json.loads(m.group(0))


def noise_floor(src: str) -> float | None:
    """Громкость самых тихих 10% (≈ шум в паузах), дБ."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af",
             "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
             "-f", "null", "-"])
    vals = [float(x) for x in re.findall(r"RMS_level=(-?[\d.]+)", r.stdout)]
    vals = sorted(v for v in vals if v > -150)
    if not vals:
        return None
    return vals[max(0, len(vals) // 10 - 1)]


def build_chain(level: str, denoise: bool, music: bool) -> str:
    p = LEVELS[level]
    f = ["highpass=f=70", "lowpass=f=16000"]        # гул, сабсоник, верхний писк
    if denoise:
        if MODEL.exists() and not music:
            f.append(f"arnndn=m='{MODEL.as_posix()}':mix={p['mix']}")
        f.append(f"afftdn=nr={p['nr']}:nf=-45:tn=1")  # остаток ровного шума
    if not music:
        f.append(f"agate=threshold={p['gate']}:ratio=2:attack=5:release=250")  # хвосты эха в паузах
        f.append("deesser=i=0.35")
        f.append("equalizer=f=250:t=q:w=1.2:g=-2")        # «бубнёж» комнаты
        f.append("equalizer=f=3500:t=q:w=1.0:g=2")        # разборчивость
        f.append(f"acompressor=threshold=0.08:ratio={p['ratio']}:attack=8:release=200:makeup=2")
    return ",".join(f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--level", choices=LEVELS, default="normal")
    ap.add_argument("--lufs", type=float, default=-14.0, help="целевая громкость (Reels/TikTok/YouTube ≈ -14)")
    ap.add_argument("--no-denoise", action="store_true")
    ap.add_argument("--music", action="store_true", help="в звуке музыка, не только голос: мягкая обработка")
    a = ap.parse_args()

    if not has_audio(a.src):
        raise SystemExit("В файле нет звука.")

    chain = build_chain(a.level, not a.no_denoise, a.music)
    before = measure(a.src)
    nf_before = noise_floor(a.src)

    # Измеряем звук после обработки, поднимаем до цели, пики срезает лимитер.
    # Второй замер поправляет потерю громкости на лимитере.
    gain = a.lufs - float(measure(a.src, chain)["input_i"])
    for _ in range(2):
        full = f"{chain},volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false"
        got = float(measure(a.src, full)["input_i"])
        if abs(got - a.lufs) < 0.5:
            break
        gain += a.lufs - got

    dst = Path(a.dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    video_out = dst.suffix.lower() in {".mp4", ".mov", ".mkv", ".m4v"}
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.src, "-af", full, "-ar", "48000"]
    if video_out:
        cmd += ["-map", "0:v:0?", "-map", "0:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart"]
    elif dst.suffix.lower() == ".mp3":
        cmd += ["-vn", "-c:a", "libmp3lame", "-b:a", "192k"]
    elif dst.suffix.lower() == ".m4a":
        cmd += ["-vn", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-vn"]
    r = run(cmd + [str(dst)])
    if r.returncode:
        raise SystemExit("Ошибка ffmpeg:\n" + r.stderr[-800:])

    after = measure(str(dst))
    nf_after = noise_floor(str(dst))

    def nf(x):
        return "—" if x is None else f"{x:.0f} дБ"

    print(f"Готово: {dst}")
    print(f"Громкость: {float(before['input_i']):.1f} → {float(after['input_i']):.1f} LUFS (цель {a.lufs})")
    print(f"Пики:      {float(before['input_tp']):.1f} → {float(after['input_tp']):.1f} dBTP")
    print(f"Шум в паузах: {nf(nf_before)} → {nf(nf_after)}  (ниже = чище)")
    print(f"Обработка: {a.level}{', музыка' if a.music else ''}{', без шумодава' if a.no_denoise else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
