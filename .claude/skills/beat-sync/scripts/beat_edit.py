#!/usr/bin/env python3
"""Монтаж под бит.

Режим cut — нарезка клипов в долю музыки:
  python3 beat_edit.py cut --music track.mp3 --clips a.mp4 b.mp4 c.mp4 --out out.mp4
        [--every 2] [--length 15] [--music-start 0] [--flash] [--punch] [--size 1080x1920]
        [--speedup-on-drop]
  Клипы чередуются по кругу, из каждого берётся следующий кусок. --every: склейка раз в N долей
  (1 — каждая доля, 2 — через одну, 4 — раз в такт). После дропа можно резать чаще: --after-drop 1.

Режим fx — эффекты в бит поверх готового видео (говорящая голова, готовый рилс):
  python3 beat_edit.py fx --video in.mp4 --music track.mp3 --out out.mp4
        [--on downbeats|beats|hits] [--flash] [--punch] [--music-db -20] [--no-duck] [--music-start 0]
  Музыка подкладывается под голос и приглушается, когда человек говорит.

Биты берутся из beats.py (считаются автоматически, или --beats beats.json).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 30


def sh(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("Ошибка:\n" + " ".join(cmd[:6]) + " …\n" + r.stderr[-1200:])
    return r.stdout


def duration(path: str) -> float:
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                     "-of", "csv=p=0", path]).strip())


def has_audio(path: str) -> bool:
    return bool(sh(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                    "stream=index", "-of", "csv=p=0", path]).strip())


def get_beats(music: str, beats_json: str | None, start: float, end: float) -> dict:
    if beats_json:
        return json.loads(Path(beats_json).read_text(encoding="utf-8"))
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        out = f.name
    cmd = [sys.executable, str(HERE / "beats.py"), music, "--out", out, "--start", str(start)]
    if end:
        cmd += ["--end", str(end)]
    print(sh(cmd).strip())
    return json.loads(Path(out).read_text(encoding="utf-8"))


def fx_expr(times: list[float], flash: bool, punch: bool, size: tuple[int, int]) -> str:
    """Фильтры вспышек и толчков камеры на заданных секундах (время видео)."""
    w, h = size
    f = []
    if punch and times:
        # толчок: +7% и плавный возврат за ~0.35 с
        terms = "+".join(f"0.07*exp(-(t-{x:.3f})*9)*between(t,{x:.3f},{x + 0.6:.3f})" for x in times)
        f.append(f"scale=w='trunc({w}*(1+{terms})/2)*2':h='trunc({h}*(1+{terms})/2)*2':eval=frame")
        f.append(f"crop={w}:{h}:(iw-{w})/2:(ih-{h})/2")
    if flash and times:
        en = "+".join(f"between(t,{x:.3f},{x + 0.067:.3f})" for x in times)
        f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.55:t=fill:enable='{en}'")
    return ",".join(f)


def fit(size: tuple[int, int]) -> str:
    w, h = size
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"setsar=1,fps={FPS},format=yuv420p")


def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def render_with_fx(src: str, dst: str, times: list[float], flash: bool, punch: bool,
                   size: tuple[int, int], extra: list[str]) -> None:
    """Длинные выражения ffmpeg тормозят — эффекты накладываем кусками по 40 событий."""
    cur = src
    groups = list(chunks(sorted(times), 40)) or [[]]
    tmpd = Path(tempfile.mkdtemp())
    for gi, g in enumerate(groups):
        last = gi == len(groups) - 1
        out = dst if last else str(tmpd / f"fx{gi}.mp4")
        vf = fx_expr(g, flash, punch, size) or "null"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", cur, "-vf", vf, "-c:v", "libx264", "-preset", "medium",
               "-crf", "18" if not last else "20", "-pix_fmt", "yuv420p", "-c:a", "copy"]
        sh(cmd + (extra if last else []) + [out])
        cur = out


def cmd_cut(a) -> None:
    size = tuple(int(x) for x in a.size.split("x"))
    b = get_beats(a.music, a.beats, a.music_start, a.music_start + a.length + 5 if a.length else 0)
    beats = [t - a.music_start for t in b["beats"] if t >= a.music_start]
    drop = None if b.get("drop") is None else b["drop"] - a.music_start
    if a.length:
        beats = [t for t in beats if t <= a.length + 0.01]
    if len(beats) < 3:
        raise SystemExit("Мало долей — проверь музыку или --length.")

    # точки склейки
    cuts, i = [beats[0]], 0
    while True:
        step = a.after_drop if (drop is not None and a.after_drop and beats[i] >= drop - 0.05) else a.every
        i += step
        if i >= len(beats):
            break
        cuts.append(beats[i])
    end = a.length if a.length else beats[-1]
    if end - cuts[-1] > 0.2:
        cuts.append(end)
    if cuts[0] > 0.05:            # до первой доли — продолжаем первым клипом
        cuts.insert(0, 0.0)

    frames = [round(t * FPS) for t in cuts]
    tmpd = Path(tempfile.mkdtemp())
    pos = {c: a.clip_offset for c in a.clips}
    durs = {c: duration(c) for c in a.clips}
    parts = []
    for k in range(len(frames) - 1):
        n = frames[k + 1] - frames[k]
        if n <= 0:
            continue
        clip = a.clips[k % len(a.clips)]
        seg = n / FPS
        if pos[clip] + seg > durs[clip]:
            pos[clip] = 0.0
        p = tmpd / f"p{k:04d}.mp4"
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{pos[clip]:.3f}", "-i", clip, "-an",
            "-vf", fit(size), "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "16", str(p)])
        pos[clip] += seg + 0.2
        parts.append(p)
    lst = tmpd / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    total = frames[-1] / FPS
    joined = tmpd / "joined.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-ss", f"{a.music_start}", "-i", a.music, "-map", "0:v", "-map", "1:a",
        "-af", f"afade=t=out:st={max(0, total - 0.6):.2f}:d=0.6,loudnorm=I=-14:TP=-1",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", str(joined)])
    fx_times = [t for t in (cuts[1:-1] if a.fx_on == "cuts" else
                            [x - a.music_start for x in b["hits"]]) if 0 < t < total]
    render_with_fx(str(joined), a.out, fx_times, a.flash, a.punch, size, ["-movflags", "+faststart"])
    print(f"Готово: {a.out} — {total:.1f} с, склеек: {len(parts) - 1}, темп {b['bpm']} BPM")


def cmd_fx(a) -> None:
    vd = duration(a.video)
    w, h = (int(x) for x in sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height", "-of", "csv=p=0", a.video]).strip().split(",")[:2])
    size = (w - w % 2, h - h % 2)
    b = get_beats(a.music, a.beats, a.music_start, a.music_start + vd + 1)
    key = {"downbeats": "downbeats", "beats": "beats", "hits": "hits"}[a.on]
    times = sorted(t - a.music_start for t in b[key] if a.music_start <= t < a.music_start + vd)
    tmpd = Path(tempfile.mkdtemp())
    mixed = tmpd / "mixed.mp4"
    mus = (f"[1:a]atrim=0:{vd:.3f},asetpts=PTS-STARTPTS,volume={a.music_db}dB,"
           f"afade=t=out:st={max(0, vd - 1):.2f}:d=1[m]")
    if has_audio(a.video):
        if a.no_duck:
            fc = f"{mus};[0:a][m]amix=inputs=2:duration=first:normalize=0[o]"
        else:
            fc = (f"{mus};[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:"
                  f"attack=20:release=400[md];[v][md]amix=inputs=2:duration=first:normalize=0[o]")
    else:
        fc = f"{mus.replace(f'volume={a.music_db}dB,', '')};[m]anull[o]"
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-ss", f"{a.music_start}", "-i", a.music,
        "-filter_complex", fc + ";[o]alimiter=limit=0.89[oa]", "-map", "0:v", "-map", "[oa]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{vd:.3f}", str(mixed)])
    render_with_fx(str(mixed), a.out, times, a.flash, a.punch, size, ["-movflags", "+faststart"])
    print(f"Готово: {a.out} — эффектов: {len(times)} ({a.on}), темп {b['bpm']} BPM")


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    c = sub.add_parser("cut")
    c.add_argument("--music", required=True)
    c.add_argument("--clips", nargs="+", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--every", type=int, default=2)
    c.add_argument("--after-drop", type=int, default=0)
    c.add_argument("--length", type=float, default=15)
    c.add_argument("--music-start", type=float, default=0)
    c.add_argument("--clip-offset", type=float, default=0.3, help="пропустить начало каждого клипа, с")
    c.add_argument("--flash", action="store_true")
    c.add_argument("--punch", action="store_true")
    c.add_argument("--fx-on", choices=["cuts", "hits"], default="cuts")
    c.add_argument("--size", default="1080x1920")
    c.add_argument("--beats", default=None)
    f = sub.add_parser("fx")
    f.add_argument("--video", required=True)
    f.add_argument("--music", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--on", choices=["downbeats", "beats", "hits"], default="downbeats")
    f.add_argument("--flash", action="store_true")
    f.add_argument("--punch", action="store_true")
    f.add_argument("--music-db", type=float, default=-18)
    f.add_argument("--no-duck", action="store_true")
    f.add_argument("--music-start", type=float, default=0)
    f.add_argument("--beats", default=None)
    a = ap.parse_args()
    for p in ([a.music] + (a.clips if a.mode == "cut" else [a.video])):
        if not Path(p).exists():
            raise SystemExit(f"Нет файла: {p}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    (cmd_cut if a.mode == "cut" else cmd_fx)(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
