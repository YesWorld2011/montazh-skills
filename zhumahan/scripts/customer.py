# Поздравление покупателя в зелёной новогодней рамке. Из корня репозитория:
# python3 zhumahan/scripts/customer.py [2] [sheet]   (нужны input/zhumahan-30/customer*.mp4)
import sys,os,math,wave,subprocess
sys.path.insert(0,'.claude/skills/zhumahan')
import render
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1080,1920,30,44100
GOLD,DARK,GREEN=(255,212,90),(4,45,24),(18,122,60)
SPEED=1.1
# KEEP — куски без долгих пауз (секунды исходника), END_AT — когда менять нижнюю плашку, DOWN — сдвиг кадра вниз
CLIPS={'1':dict(src='customer',out='satyp-alushy-quttyqtau',end_at=28.3,down=0,
        keep=[(.75,4.1),(5.15,7.15),(7.7,11.3),(12.0,14.7),(15.5,18.05),(18.75,19.9),(20.3,21.7),(22.45,25.05),(25.7,31.5)]),
    '2':dict(src='customer2',out='satyp-alushy-quttyqtau-2',end_at=8.3,down=190,keep=[(.45,1.5),(2.45,12.1)])}
C=CLIPS['2' if '2' in sys.argv[1:] else '1']
KEEP,DOWN=C['keep'],C['down']
SRC=f"input/zhumahan-30/{C['src']}.mp4"; WORK=f"work/zhumahan-{C['src']}"; OUT=f"output/zhumahan/{C['out']}.mp4"
os.makedirs(WORK,exist_ok=True)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
rng=np.random.default_rng(3)

# 1. склейка: кадры, крупность на стыках чуть меняется
parts,fc=[],''
for i,(a,b) in enumerate(KEEP):
    z=1.06 if i%2 else 1.0
    fc+=(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS,scale={int(W*z)//2*2}:{int(H*z)//2*2}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.3,setsar=1[v{i}];'
         f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-.03:.3f}:d=0.03[a{i}];')
    parts.append(f'[v{i}][a{i}]')
fc+=''.join(parts)+f'concat=n={len(KEEP)}:v=1:a=1[v][a];[v]setpts=PTS/{SPEED},fps={FPS}[vo];[a]atempo={SPEED},highpass=f=80,loudnorm=I=-15:TP=-1.5,aresample={SR}[ao]'
subprocess.run(['ffmpeg','-y','-v','error','-i',SRC,'-filter_complex',fc,'-map','[vo]','-c:v','libx264','-crf','14','-preset','fast',f'{WORK}/cut.mp4',
    '-map','[ao]','-ac','1',f'{WORK}/voice.wav'],check=True)
with wave.open(f'{WORK}/voice.wav') as w: voice=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
DUR=len(voice)/SR
def new_t(src):  # время исходника -> время ролика
    acc=0
    for a,b in KEEP:
        if src<b: return (acc+max(src-a,0))/SPEED
        acc+=b-a
    return acc/SPEED

# 2. тихие колокольчики под речь
class A: pass
a=A(); a.dur=DUR; a.theme='newyear'; a.beat=60/render.BPM['newyear']; a.voices=[]; a.durs=[DUR]; a.starts=np.array([0])
render.Video.audio(a,f'{WORK}/music.wav')
with wave.open(f'{WORK}/music.wav') as w: music=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
n=min(len(voice),len(music)); mix=voice[:n]+music[:n]*.09
mix/=max(1,np.abs(mix).max()/.95)
with wave.open(f'{WORK}/mix.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32000).astype(np.int16).tobytes())

# 3. оформление
def branch(D,x,y,ang,ln):
    ex,ey=x+ln*math.cos(ang),y+ln*math.sin(ang)
    D.line((x,y,ex,ey),fill=(92,62,36),width=7)
    for k in range(int(ln/9)):
        t=k/(ln/9); px,py=x+(ex-x)*t,y+(ey-y)*t
        for s in (-1,1):
            q=ang+s*(.85+rng.random()*.25); l=58*(1-t*.55)+rng.random()*12
            D.line((px,py,px+l*math.cos(q),py+l*math.sin(q)),fill=[(20,104,52),(34,135,66),(12,82,42)][rng.integers(3)],width=4)
def ball(D,x,y,r,col):
    D.rectangle((x-9,y-r-10,x+9,y-r+4),fill=(190,150,60))
    D.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=(255,240,200),width=3)
    D.ellipse((x-r*.55,y-r*.6,x-r*.1,y-r*.15),fill=(255,255,255,200))
def garland(D,left,top,right):
    for x,a0 in ((left,1),(right,-1)):
        base=0 if a0>0 else math.pi
        branch(D,x,top,base+a0*.15,190); branch(D,x,top,base+a0*.75,150); branch(D,x,top,base+a0*1.35,120)
def plate(D,box,r):
    D.rounded_rectangle(box,r,fill=GREEN,outline=GOLD,width=7)
    D.rounded_rectangle((box[0]+13,box[1]+13,box[2]-13,box[3]-13),r-13,outline=(255,232,160),width=2)
def text(D,cy,t,weight,size,fill,mw=690):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=3,stroke_fill=DARK)
def layer():
    l=Image.new('RGBA',(W,H),(0,0,0,0)); return l,ImageDraw.Draw(l)
def plaque(y0,y1,rows):
    l,D=layer(); plate(D,(60,y0,1020,y1),60)
    for r in rows: text(D,*r)
    garland(D,48,y0+6,1032)
    for x,y,col in ((112,y0+88,(200,36,44)),(172,y0+40,(236,180,40)),(968,y0+88,(236,180,40)),(908,y0+40,(200,36,44))):
        ball(D,x,y,26,col)
    return l
TOP=plaque(62,292,[(145,'«ЖҰМАХАН»','Black',92,'white',720),(232,'СУПЕРМАРКЕТІ','Bold',46,GOLD,720)])
LOW=plaque(1565,1825,[(1650,'Сатып алушыларымыз','Black',62,'white'),(1720,'құттықтайды!','Black',62,GOLD),(1780,'Наши покупатели поздравляют нас','SemiBold',34,'white')])
END=plaque(1530,1845,[(1628,'Жаңа жылыңызбен!','Black',84,GOLD),(1715,'2027','Black',80,'white'),(1795,'С Новым годом!','SemiBold',42,'white')])
FL=rng.random((70,3))
T_END=new_t(C['end_at'])
def decorate(c,t):
    if DOWN:
        b=Image.new('RGBA',(W,H),DARK+(255,)); b.paste(c,(0,DOWN)); c=b
    D=ImageDraw.Draw(c)
    for x,y,z in FL:
        px=(x*W+26*math.sin(t+z*9))%W; py=(y*H+t*(50+110*z))%H; r=2+4*z
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255))
    c.alpha_composite(TOP)
    c.alpha_composite(END if t>=T_END else LOW)
    for i in range(36):  # мигающая гирлянда по краям
        on=(i+int(t*3))%3==0
        for x in (16,W-16):
            y=330+i*44
            D.ellipse((x-8,y-8,x+8,y+8),fill=(255,222,110) if on else (20,110,56))
    D.rounded_rectangle((4,4,W-5,H-5),30,outline=GREEN,width=8)
    return c.convert('RGB')

dec=subprocess.Popen(['ffmpeg','-v','error','-i',f'{WORK}/cut.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
sheet='sheet' in sys.argv[1:]
if not sheet:
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WORK}/mix.wav',
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','23','-preset','slow','-maxrate','3600k','-bufsize','7200k','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
shots,i=[],0
marks=[int(FPS*x) for x in (.5,DUR*.25,DUR*.6,DUR-.5)]
while True:
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    if not sheet or i in marks:
        f=decorate(Image.frombytes('RGB',(W,H),raw).convert('RGBA'),i/FPS)
        if sheet: shots.append(f.resize((540,960)))
        else: enc.stdin.write(f.tobytes())
    i+=1
if sheet:
    g=Image.new('RGB',(540*len(shots),960))
    for k,s in enumerate(shots): g.paste(s,(k*540,0))
    g.save(f'{WORK}/sheet.jpg'); print(DUR,T_END)
else:
    enc.stdin.close()
    if enc.wait(): sys.exit('ffmpeg error')
    print(OUT,round(DUR,1),os.path.getsize(OUT)/1e6)
