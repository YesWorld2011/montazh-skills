#!/usr/bin/env python3
"""Расшифровка длинного видео по словам — для выбора моментов в шортсы.

python3 transcribe_long.py <видео> <папка> [--lang ru] [--model small]

В папке:
  words.json      — формат clean-cut: {"duration", "words": [{i, w, s, e}]} + "p" (слово со знаками)
  transcript.txt  — читаемый текст: по фразе на строку  [мм:сс | #номер_первого_слова] фраза
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


def ts(t: float) -> str:
    h, r = divmod(int(t), 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("outdir")
    ap.add_argument("--lang", default=None)
    ap.add_argument("--model", default="small", help="small — быстро; medium/large-v3-turbo — точнее, медленнее")
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)

    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    from faster_whisper import WhisperModel

    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(x, language=a.lang, word_timestamps=True, vad_filter=True)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"i": len(words), "w": t.lower().strip(".,!?«»…:;\"()"),
                              "p": t, "s": round(w.start, 2), "e": round(w.end, 2)})
        print(f"\r{ts(s.end)} / {ts(len(x) / 16000)}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
    dur = round(len(x) / 16000, 2)
    (out / "words.json").write_text(json.dumps({"duration": dur, "language": info.language, "words": words},
                                               ensure_ascii=False, indent=0), encoding="utf-8")

    # фразы: конец по знаку . ? ! … или паузе > 0.7 с
    lines, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        end = w["p"].endswith((".", "?", "!", "…")) or nxt is None or nxt["s"] - w["e"] > 0.7
        if end:
            lines.append(f"[{ts(cur[0]['s'])} | #{cur[0]['i']}–{cur[-1]['i']}] " + " ".join(c["p"] for c in cur))
            cur = []
    (out / "transcript.txt").write_text(
        f"# Язык: {info.language}, длина {ts(dur)}, слов: {len(words)}\n" + "\n".join(lines) + "\n",
        encoding="utf-8")
    print(f"Готово: {len(words)} слов, {len(lines)} фраз, язык {info.language}, длина {ts(dur)} → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
