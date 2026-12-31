# Видео из казахской открытки: голос Azhar, снег, колокольчики. Из корня: python3 zhumahan/scripts/otkrytkavideo.py
import sys,os,json,math,wave,subprocess
sys.path[:0]=['.claude/skills/zhumahan','zhumahan/scripts']
import render, otkrytka, numpy as np
from PIL import Image,ImageDraw
W,H,FPS,SR,WD=1080,1920,30,44100,'work/zhumahan-otkrytka'
TEXT='''[excited] Құрметті Қалбатау ауылының тұрғындары және тұтынушыларымыз!

Сіздерді келе жатқан Жаңа жылмен шын жүректен құттықтаймыз!

Жаңа жыл әр шаңыраққа береке, молшылық, амандық пен бақыт әкелсін!

Ізгі тілектермен, Қайрат Амантайұлы, Марал Серікқұлқызы және «Жұмахан» супермаркетінің ұжымы!'''
if not os.path.exists(f'{WD}/voice.mp3'):
    json.dump({'text':TEXT,'model_id':'eleven_v4'},open(f'{WD}/tts.json','w'),ensure_ascii=False)
    subprocess.run(['curl','-sf','-o',f'{WD}/voice.mp3','-H','Content-Type: application/json','-X','POST',
        'https://api.elevenlabs.io/v1/text-to-speech/biokABXKofsvZPlKbROC?output_format=mp3_44100_128','--data-binary',f'@{WD}/tts.json'],check=True)
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{WD}/voice.mp3','-af','loudnorm=I=-15:TP=-1.5','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout
voice=np.frombuffer(raw,np.int16).astype(float)/32768
DUR=len(voice)/SR+2.2
class A: pass
a=A(); a.dur=DUR; a.theme='newyear'; a.beat=60/render.BPM['newyear']; a.voices=[]; a.durs=[DUR]; a.starts=np.array([0])
render.Video.audio(a,f'{WD}/music.wav')
with wave.open(f'{WD}/music.wav') as w: music=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
mix=np.zeros(int(DUR*SR)); n=min(len(mix),len(music)); mix[:n]=music[:n]*.16
s=int(.6*SR); mix[s:s+len(voice)]+=voice
mix/=max(1,np.abs(mix).max()/.95)
with wave.open(f'{WD}/mix.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32000).astype(np.int16).tobytes())
card=otkrytka.kz().convert('RGB').resize((W,H),Image.LANCZOS)
flakes=np.random.default_rng(3).random((90,3))
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WD}/mix.wav',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','23','-preset','slow','-maxrate','3000k','-bufsize','6000k','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',
    'output/zhumahan/otkrytka-2027.mp4'],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
    t=i/FPS; z=1+.035*(.5-.5*math.cos(math.pi*t/DUR))
    w,h=W/z,H/z
    f=card.transform((W,H),Image.EXTENT,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2),Image.BICUBIC)
    D=ImageDraw.Draw(f,'RGBA')
    for x,y,s_ in flakes:
        px=(x*W+28*math.sin(t+s_*9))%W; py=(y*H+t*(45+100*s_))%H; r=2+4*s_
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255,210))
    enc.stdin.write(f.tobytes())
enc.stdin.close()
if enc.wait(): sys.exit('ffmpeg error')
print(round(DUR,1),os.path.getsize('output/zhumahan/otkrytka-2027.mp4')/1e6)
