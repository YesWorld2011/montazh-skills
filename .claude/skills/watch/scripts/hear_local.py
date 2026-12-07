#!/usr/bin/env python3
"""Локальная расшифровка речи через faster-whisper (уже стоит в облаке).

python3 hear_local.py <видео-или-аудио> [--model small] [--lang ru] [--out transcript.txt]

Печатает строки вида  [00:12.4–00:15.0] текст  — для чтения агентом.
Также пишет громкость по секундам (тишина/громко) — чтобы «слышать» паузы и музыку.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def ts(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:04.1f}"


def loudness(path: str) -> list[str]:
    """Секунды тишины по ffmpeg silencedetect."""
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
         "silencedetect=noise=-35dB:d=0.6", "-f", "null", "-"],
        capture_output=True, text=True)
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            out.append(f"тишина {ts(start)}–{ts(float(m.group(1)))}")
            start = None
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default=None, help="ru, kk, en… (по умолчанию — автоопределение)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    from faster_whisper import WhisperModel

    import numpy as np

    # Звук декодируем ffmpeg-ом сами: встроенный декодер faster-whisper
    # ломается при несовпадении версии PyAV.
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", a.src, "-vn", "-ac", "1", "-ar", "16000",
         "-f", "s16le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, info = model.transcribe(audio, language=a.lang, vad_filter=True)
    lines = [f"# Язык: {info.language} ({info.language_probability:.0%}), длина {ts(info.duration)}"]
    for s in segs:
        lines.append(f"[{ts(s.start)}–{ts(s.end)}] {s.text.strip()}")
    sil = loudness(a.src)
    if sil:
        lines.append("# Паузы:")
        lines += sil
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
