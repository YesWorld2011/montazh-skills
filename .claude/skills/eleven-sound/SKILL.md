---
name: eleven-sound
description: Звук для монтажа через ElevenLabs (подключён в облаке, ключ не нужен; тратит кредиты ElevenLabs) — звуковые эффекты по описанию (вжухи, удары, клики, глитч, атмосфера), фоновая музыка по описанию без авторских прав, студийное выделение голоса из грязной записи (улица, музыка, эхо), замена голоса с сохранением интонации и тайминга, озвучка текста. Используй, когда просят «сделай звук вжуха/удара», «звуковые эффекты», «SFX», «музыку без авторских», «фоновую музыку», «вытащи голос», «убери музыку/шум за голосом», «поменяй голос», «озвучь текст», «голос за кадром», или скиллу монтажа не хватает звуков.
---

# Звук через ElevenLabs (eleven-sound)

Скрипт: `.claude/skills/eleven-sound/scripts/eleven.py`. Ключ подставляет облако само. **Каждый вызов тратит кредиты** — не генерируй лишнего, сначала короткий вариант.

## Команды
| Задача | Команда |
|---|---|
| Эффект | `eleven.py sfx --prompt "fast cinematic whoosh transition" --sec 1 --out work/<имя>/sfx/whoosh.mp3` |
| Музыка | `eleven.py music --prompt "dark cinematic drone, slow, tense" --sec 30 --out work/<имя>/music.mp3` |
| Только голос | `eleven.py isolate --in <видео> --out work/<имя>/voice_only.mp4` |
| Другой голос | `eleven.py restyle --in <видео> --voice <id> --out work/<имя>/new_voice.mp4` |
| Озвучка | `eleven.py tts --text-file script.txt --voice <id> --out work/<имя>/vo.mp3` |
| Голоса | `eleven.py voices` или `eleven.py voices --search russian` |

- Описания для `sfx` и `music` пиши **по-английски** — так точнее. Эффект: тип + характер + длина («deep cinematic boom impact», «soft paper swoosh», «digital glitch stutter», «UI click pop», «camera shutter»). Музыка: жанр + настроение + темп + инструменты («lo-fi chill hip hop, 85 bpm, mellow piano»). Без названий реальных песен и исполнителей.
- `--loop` у `sfx` — для фоновой атмосферы (гул, дождь), который зацикливается.
- `isolate` и `restyle` с выходом `.mp4` подменяют звук в видео (картинка не пережимается); с `.mp3` — отдают звук. После них прогони через **clean-audio** `--level light` для громкости под Reels.
- Русский голос в библиотеке: `gJEfHTTiifXEDmO687lC` (Prince Nur, мужской). Для женского/казахского — `voices --search`.
- Музыку под голос подкладывай скиллом **beat-sync** (`fx`, `--music-db -20`), она сама приглушается под речь.

## Библиотека звуков
Удачные эффекты складывай в `assets/sfx/<название>.mp3` (это можно коммитить: файлы маленькие) — в следующий раз бери готовые, не трать кредиты.

## Ошибки
- `audio_too_short` — исправлено в скрипте (добивает тишиной до 5 с).
- `subscription_required` / `output_format_not_allowed` — функция не входит в тариф ElevenLabs пользователя; скажи об этом просто, предложи бесплатную замену (clean-audio вместо isolate).
- `quota_exceeded` — кончились кредиты ElevenLabs.
