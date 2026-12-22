#!/usr/bin/env python3
"""Рисованный ролик 9:16: картинки по сценам + голос ElevenLabs (with-timestamps) + субтитры по 2-3 слова.

  python3 tools/story_short.py work/<ролик>/story.json
story.json: {"out": "...mp4", "font": "...ttf", "scenes": [{"img": "img/a.jpg", "at": "первые слова сцены", "move": "in|out|left|right|up"}]}
Рядом со story.json: media/voice.mp3 и media/align.json.
"""
import json, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W, H, FPS = 1080, 1920, 30
cfg_path = os.path.abspath(sys.argv[1]); base = os.path.dirname(cfg_path)
cfg = json.load(open(cfg_path, encoding="utf-8"))
al = json.load(open(os.path.join(base, "media/align.json"), encoding="utf-8"))
text = "".join(al["characters"])
starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
words = [(m.group(), starts[m.start()], ends[m.end() - 1], m.start()) for m in re.finditer(r"\S+", text)]
dur = ends[-1] + 0.8

# начало каждой сцены — по первым словам её фразы
cuts, pos = [], 0
for s in cfg["scenes"]:
    i = text.index(s["at"], pos); pos = i + 1
    cuts.append(max(0.0, starts[i] - 0.15))
cuts[0] = 0.0; cuts.append(dur)

# субтитры: по 2-3 слова, разрыв на знаках препинания
chunks, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    nxt = words[k + 1][0] if k + 1 < len(words) else ""
    long = sum(len(x[0]) for x in cur) + len(nxt) > 17
    if re.search(r"[.,:!?]$", w[0]) or len(cur) == 3 or long:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

font = ImageFont.truetype(os.path.join(base, cfg["font"]), 82)
try: font.set_variation_by_name("Black")
except Exception: pass

def caption(chunk, active):
    lines, line = [], []
    for i, w in enumerate(chunk):
        t = " ".join(chunk[j][0].upper() for j in line + [i])
        if line and font.getlength(t) > 960: lines.append(line); line = []
        line.append(i)
    lines.append(line)
    im = Image.new("RGBA", (W, 110 * len(lines) + 40)); d = ImageDraw.Draw(im)
    for n, ln in enumerate(lines):
        ws = [chunk[i][0].upper().rstrip(".,:") for i in ln]
        x = (W - font.getlength(" ".join(ws))) / 2
        for i, t in zip(ln, ws):
            d.text((x, 20 + 110 * n), t, font=font, fill=(255, 208, 60) if i == active else (255, 255, 255),
                   stroke_width=9, stroke_fill=(12, 10, 14))
            x += font.getlength(t + " ")
    return im

def load(s):
    im = Image.open(os.path.join(base, s["img"])).convert("RGB")
    if s.get("crop"):
        a, b, c, d = s["crop"]; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    return im

imgs = [load(s) for s in cfg["scenes"]]

def shot(n, t):
    s, im = cfg["scenes"][n], imgs[n]
    p = min(1.0, max(0.0, (t - cuts[n]) / max(0.1, cuts[n + 1] - cuts[n])))
    mv = s.get("move", "in")
    fill = max(W / im.width, H / im.height)
    z, dx, dy = 1.06, 0.0, 0.0
    if mv == "in": z = 1.02 + 0.14 * p
    elif mv == "out": z = 1.17 - 0.14 * p
    elif mv == "left": z, dx = 1.14, 0.9 - 1.8 * p
    elif mv == "right": z, dx = 1.14, -0.9 + 1.8 * p
    elif mv == "up": z, dy = 1.14, 0.9 - 1.8 * p
    k = fill * z; cw, ch = W / k, H / k
    x = (im.width - cw) / 2 * (1 + dx); y = (im.height - ch) / 2 * (1 + dy)
    f = im.transform((W, H), Image.AFFINE, (1 / k, 0, x, 0, 1 / k, y), resample=Image.BICUBIC)
    if s.get("dim"): f = ImageEnhance.Brightness(ImageEnhance.Color(f).enhance(0.25)).enhance(0.75)
    return f

# пыль в воздухе и затемнение под субтитрами
rnd = random.Random(5)
dust = [(rnd.random() * W, rnd.random() * H, rnd.uniform(1.5, 4.5), rnd.uniform(15, 60), rnd.uniform(8, 35), rnd.randint(50, 130)) for _ in range(70)]
grad = np.zeros((H, W, 4), np.uint8)
grad[..., 3] = (np.clip(1 - np.abs(np.arange(H) - 1420) / 380, 0, 1) * 120).astype(np.uint8)[:, None]
grad = Image.fromarray(grad, "RGBA")

# тихая подложка: мягкий низкий аккорд
sr = 44100; t = np.arange(int(dur * sr)) / sr
pad = sum(a * np.sin(2 * np.pi * f * t + f) * (0.6 + 0.4 * np.sin(2 * np.pi * r * t))
          for f, a, r in ((73.4, 1.0, .07), (110, .7, .05), (146.8, .45, .09), (174.6, .25, .11)))
pad *= np.clip(t / 2, 0, 1) * np.clip((dur - t) / 2, 0, 1) / np.abs(pad).max() * 0.11
wav = os.path.join(base, "media/pad.f32"); pad.astype(np.float32).tofile(wav)

out = os.path.join(base, cfg["out"])
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", os.path.join(base, "media/voice.mp3"), "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", wav,
    "-filter_complex", "[1:a]apad[v];[v][2:a]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i in range(int(dur * FPS)):
    t = i / FPS
    n = max(k for k in range(len(imgs)) if cuts[k] <= t)
    f = shot(n, t)
    if n and t - cuts[n] < 0.22: f = Image.blend(shot(n - 1, t), f, (t - cuts[n]) / 0.22)
    f = f.convert("RGBA")
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for x, y, r, vx, vy, a in dust:
        px, py = (x + vx * t) % W, (y + vy * t) % H
        d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 236, 200, a))
    f.alpha_composite(lay); f.alpha_composite(grad)
    for c, ch in enumerate(chunks):
        a = ch[0][1]; b = chunks[c + 1][0][1] if c + 1 < len(chunks) else ch[-1][2] + 0.5
        b = min(b, ch[-1][2] + 0.6)
        if a <= t < b:
            act = max([j for j, w in enumerate(ch) if w[1] <= t] or [0])
            cap = caption(ch, act)
            pop = min(1.0, (t - a) / 0.12)
            if pop < 1: cap = cap.resize((int(W * (0.88 + 0.12 * pop)), int(cap.height * (0.88 + 0.12 * pop))))
            f.alpha_composite(cap, ((W - cap.width) // 2, 1420 - cap.height // 2))
            break
    ff.stdin.write(f.convert("RGB").tobytes())
ff.stdin.close(); ff.wait()
print(out, round(dur, 1), ff.returncode)
