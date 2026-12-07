#!/usr/bin/env python3
"""Где лицо по горизонтали — для вертикального кадрирования (параметр --x у clean-cut).

python3 face_x.py <видео> [--start 0] [--end 0] [--samples 24]

Печатает: x (0 — левый край, 0.5 — центр, 1 — правый), сколько кадров с лицом, разброс,
и предупреждение, если в кадре двое (подкаст) или человек много ходит.
Детектор — встроенный в OpenCV (Haar), ничего не скачивает.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

import cv2
import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=0)
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args()

    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "csv=p=0", a.src], capture_output=True, text=True).stdout.strip())
    end = a.end or dur
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    xs, multi, found = [], 0, 0
    for t in np.linspace(a.start, end, a.samples + 2)[1:-1]:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", a.src, "-frames:v", "1",
                              "-vf", "scale=640:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        h, w = img.shape
        faces = det.detectMultiScale(img, 1.1, 6, minSize=(w // 14, w // 14))
        if len(faces) == 0:
            continue
        found += 1
        big = sorted(faces, key=lambda f: -f[2] * f[3])
        if len(big) > 1 and big[1][2] > 0.6 * big[0][2]:
            multi += 1
        x, _, fw, _ = big[0]
        xs.append((x + fw / 2) / w)
    if not xs:
        print(json.dumps({"x": 0.5, "faces": 0, "note": "лицо не найдено — посмотри кадр и подбери x вручную"},
                         ensure_ascii=False))
        return 0
    xs = np.array(xs)
    res = {"x": round(float(np.median(xs)), 3), "faces": f"{found}/{a.samples}",
           "spread": round(float(np.percentile(xs, 90) - np.percentile(xs, 10)), 3)}
    notes = []
    if multi > found * 0.3:
        notes.append("в кадре двое — выбери, кого показывать, или кадрируй по говорящему кусками")
    if res["spread"] > 0.15:
        notes.append("человек сильно двигается — дели на куски с разным x")
    if notes:
        res["note"] = "; ".join(notes)
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
