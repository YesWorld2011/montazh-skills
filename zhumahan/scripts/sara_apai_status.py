# -*- coding: utf-8 -*-
# Короткая версия для статуса WhatsApp. Берёт титры и плашку из sara_apai.py.
# Запуск из корня после sara_apai.py: python3 zhumahan/scripts/sara_apai_status.py <исходник.mp4> <очищенный_звук.mp3>
import re, sys, subprocess
SRC, VOICE = sys.argv[1], sys.argv[2]
W = 'work/zhumahan-sara'; OUT = 'output/zhumahan/sara-apai-status.mp4'
SEGS = [(4.30, 12.15), (45.45, 54.30), (80.80, 85.60), (85.80, 93.35), (100.00, 101.42), (115.38, 119.70)]
base = open('zhumahan/scripts/sara_apai.py', encoding='utf-8').read()
ns = {}
exec(base[base.index('SUBS = ['):base.index('# плашка')], ns)
SUBS = ns['SUBS']
# в коротком куске нет начала фразы «Сондықтан…»
SUBS = [s if s[0] != 77.10 else (80.96, 85.50, "«Жұмахан» торговый центрінің коллективін келе жатқан Жаңа жылмен құттықтаймын!", s[3]) for s in SUBS]
head = open(f'{W}/subs.ass', encoding='utf-8').read().split('Dialogue:')[0]
def t(x):
    cs = round(x * 100); return f'0:{cs//6000:02d}:{cs//100%60:02d}.{cs%100:02d}'
ass, off = head, 0.0
for a, b in SEGS:
    for x, y, kz, ru in SUBS:
        x2, y2 = max(x, a), min(y, b)
        if y2 - x2 > 0.5:
            ass += f'Dialogue: 0,{t(off+x2-a)},{t(off+y2-a)},S,,0,0,0,,{kz}\\N{{\\fs40\\c&H7FE4FF&\\bord5}}{ru}\n'
    off += b - a
open(f'{W}/status.ass', 'w', encoding='utf-8').write(ass)
fc = ''
for i, (a, b) in enumerate(SEGS):
    d = b - a
    zoom = 'crop=1000:1778:40:0,' if i % 2 else ''   # чередуем план, чтобы склейки не дёргались
    fc += f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{zoom}scale=720:1280[v{i}];'
    fc += f'[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={d-0.06}:d=0.06[a{i}];'
fc += ''.join(f'[v{i}][a{i}]' for i in range(len(SEGS))) + f'concat=n={len(SEGS)}:v=1:a=1[cv][ca];'
fc += f'[2:v]scale=720:1280[p];[cv][p]overlay,ass={W}/status.ass[v];'
fc += ('[ca]highpass=f=70,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2,'
       'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-i', VOICE, '-i', f'{W}/plashka.png',
    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23',
    '-maxrate', '2800k', '-bufsize', '5600k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
    '-movflags', '+faststart', OUT], check=True)
