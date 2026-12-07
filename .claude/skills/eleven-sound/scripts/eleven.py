#!/usr/bin/env python3
"""ElevenLabs для монтажа: эффекты, музыка, чистый голос, смена голоса, озвучка.
Ключ подставляет облачный прокси сам (в запросе — заглушка). Тратит кредиты ElevenLabs.

  sfx     --prompt "soft whoosh transition" --sec 1.2 --out whoosh.mp3 [--influence 0.5] [--loop]
  music   --prompt "dark cinematic drone, slow" --sec 30 --out bg.mp3 [--vocals]
  isolate --in видео_или_звук --out voice.mp3            # оставить только голос (студийно)
  restyle --in видео_или_звук --voice <id> --out new.mp3 # другой голос, та же интонация и тайминг
  tts     --text "…" | --text-file f.txt --voice <id> --out vo.mp3 [--model eleven_multilingual_v2]
  voices  [--search ru]                                   # список голосов: id, имя, язык

isolate/restyle с выходом .mp4 — подменяет звук в видео (картинка без пережатия).
Идея — из claude-code-video-toolkit (digitalsamba, MIT); код свой, через curl.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

API = "https://api.elevenlabs.io"
HDR = ["-H", "xi-api-key: proxy-injected"]


def curl(path: str, out: Path | None, json_body: dict | None = None,
         form: dict | None = None, file_field: tuple[str, Path] | None = None, method: str = "POST") -> bytes:
    cmd = ["curl", "-sS", "-X", method, API + path, *HDR, "-w", "\n%{http_code}"]
    if json_body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", json.dumps(json_body)]
    for k, v in (form or {}).items():
        cmd += ["--form-string", f"{k}={v}"]
    if file_field:
        cmd += ["-F", f"{file_field[0]}=@{file_field[1]}"]
    tmp = Path(tempfile.mkstemp()[1])
    cmd += ["-o", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    code = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "000"
    data = tmp.read_bytes()
    tmp.unlink(missing_ok=True)
    if r.returncode or not code.startswith("2"):
        msg = data[:600].decode("utf-8", "replace")
        raise SystemExit(f"ElevenLabs ответил {code}: {msg or r.stderr[-400:]}")
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    return data


def to_audio(src: str) -> Path:
    """Видео → mp3 моно 44.1k для отправки (меньше трафика и кредитов)."""
    p = Path(tempfile.mkstemp(suffix=".mp3")[1])
    # короче 5 с сервис не принимает — добиваем тишиной (лишнее потом отрезается по длине видео)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "44100",
                    "-af", "apad=whole_dur=5", "-b:a", "128k", str(p)], check=True)
    return p


def put_back(video: str, audio: Path, out: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(audio), "-map", "0:v:0",
                    "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)


def dur(p: Path | str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(p)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def audio_job(a, path: str, form: dict) -> None:
    src = to_audio(a.inp)
    out = Path(a.out)
    is_video = out.suffix.lower() in {".mp4", ".mov", ".m4v", ".mkv"}
    target = Path(tempfile.mkstemp(suffix=".mp3")[1]) if is_video else out
    curl(path, target, form=form, file_field=("audio", src))
    d = dur(a.inp)
    if not is_video and d and dur(target) > d + 0.3:   # убрать добитую тишину
        tmp = target.with_suffix(".cut" + target.suffix)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(target), "-t", f"{d:.3f}", str(tmp)], check=True)
        tmp.replace(target)
    if is_video:
        put_back(a.inp, target, out)
    print(f"Готово: {out} ({dur(out):.1f} с)")


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sfx")
    s.add_argument("--prompt", required=True)
    s.add_argument("--sec", type=float, default=None, help="0.5–30; без него — сама решит")
    s.add_argument("--influence", type=float, default=0.4)
    s.add_argument("--loop", action="store_true")
    s.add_argument("--out", required=True)
    m = sub.add_parser("music")
    m.add_argument("--prompt", required=True)
    m.add_argument("--sec", type=float, default=30)
    m.add_argument("--vocals", action="store_true")
    m.add_argument("--out", required=True)
    for name in ("isolate", "restyle"):
        p = sub.add_parser(name)
        p.add_argument("--in", dest="inp", required=True)
        p.add_argument("--out", required=True)
        if name == "restyle":
            p.add_argument("--voice", required=True)
            p.add_argument("--model", default="eleven_multilingual_sts_v2")
            p.add_argument("--keep-noise", action="store_true")
    t = sub.add_parser("tts")
    t.add_argument("--text")
    t.add_argument("--text-file")
    t.add_argument("--voice", required=True)
    t.add_argument("--model", default="eleven_multilingual_v2")
    t.add_argument("--stability", type=float, default=0.5)
    t.add_argument("--speed", type=float, default=1.0)
    t.add_argument("--out", required=True)
    v = sub.add_parser("voices")
    v.add_argument("--search", default="")
    a = ap.parse_args()

    if a.cmd == "sfx":
        body = {"text": a.prompt, "prompt_influence": a.influence}
        if a.sec:
            body["duration_seconds"] = max(0.5, min(30, a.sec))
        if a.loop:
            body["loop"] = True
        curl("/v1/sound-generation", Path(a.out), json_body=body)
        print(f"Готово: {a.out} ({dur(a.out):.1f} с)")
    elif a.cmd == "music":
        body = {"prompt": a.prompt, "music_length_ms": int(max(3, min(300, a.sec)) * 1000),
                "force_instrumental": not a.vocals}
        curl("/v1/music", Path(a.out), json_body=body)
        print(f"Готово: {a.out} ({dur(a.out):.1f} с)")
    elif a.cmd == "isolate":
        audio_job(a, "/v1/audio-isolation", {})
    elif a.cmd == "restyle":
        form = {"model_id": a.model, "remove_background_noise": "false" if a.keep_noise else "true"}
        audio_job(a, f"/v1/speech-to-speech/{a.voice}?output_format=mp3_44100_128", form)
    elif a.cmd == "tts":
        text = a.text if a.text else Path(a.text_file).read_text(encoding="utf-8")
        body = {"text": text, "model_id": a.model,
                "voice_settings": {"stability": a.stability, "similarity_boost": 0.8, "speed": a.speed}}
        curl(f"/v1/text-to-speech/{a.voice}?output_format=mp3_44100_128", Path(a.out), json_body=body)
        print(f"Готово: {a.out} ({dur(a.out):.1f} с)")
    elif a.cmd == "voices":
        q = f"?search={a.search}&page_size=50" if a.search else "?page_size=50"
        data = json.loads(curl("/v2/voices" + q, None, method="GET"))
        for x in data.get("voices", []):
            lab = x.get("labels") or {}
            print(f"{x['voice_id']}  {x['name']:<28} {lab.get('gender', '')} {lab.get('accent', '')} "
                  f"{lab.get('language', '')} {x.get('category', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
