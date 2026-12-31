# Видео из казахской открытки с музыкой пользователя, без голоса.
# Из корня: python3 zhumahan/scripts/otkrytkamusic.py <файл с музыкой>
import sys,os,math,subprocess
sys.path[:0]=['zhumahan/scripts']
import otkrytka, numpy as np
from PIL import Image,ImageDraw
W,H,FPS,DUR=1080,1920,30,80.8   # конец песни, дальше тишина
OUT='output/zhumahan/otkrytka-2027-muzyka.mp4'
card=otkrytka.kz().convert('RGB').resize((W,H),Image.LANCZOS)
flakes=np.random.default_rng(3).random((90,3))
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sys.argv[1],
    '-map','0:v','-map','1:a','-t',str(DUR),'-af',f'alimiter=limit=0.95,afade=t=out:st={DUR-1.2}:d=1.2',
    '-c:v','libx264','-pix_fmt','yuv420p','-b:v','1300k','-maxrate','1600k','-bufsize','3200k','-preset','slow','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
    t=i/FPS; z=1+.035*(.5-.5*math.cos(2*math.pi*t/40))
    w,h=W/z,H/z
    f=card.transform((W,H),Image.EXTENT,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2),Image.BICUBIC)
    D=ImageDraw.Draw(f,'RGBA')
    for x,y,s in flakes:
        px=(x*W+28*math.sin(t+s*9))%W; py=(y*H+t*(45+100*s))%H; r=2+4*s
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255,210))
    enc.stdin.write(f.tobytes())
enc.stdin.close()
if enc.wait(): sys.exit('ffmpeg error')
print(os.path.getsize(OUT)/1e6)
