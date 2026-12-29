#!/usr/bin/env python3
"""Динамичный новогодний ролик «Жумахан» без голоса: склейки в бит, своя мелодия.
  python3 zhumahan/scripts/ny_dynamic.py [sheet]
Из корня репозитория; фото из папки Диска 1bHhrxrSVlkEs-8uYnepTPrY4_Ih9nVCC — в input/."""
import os,sys,glob,wave,subprocess
import numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance

W,H,FPS,SR=1080,1920,30,44100
B=60/132
OUT='output/zhumahan/ny-dinamika.mp4'
WORK='work/zhumahan-ny-dinamika'
IDX={os.path.basename(p):p for p in glob.glob('input/zhumahan*/**/*',recursive=True)}

# (долей на кадр, фото (время 20261225_…), крупно, мелко, переход, вид)
S=[
 (2,'191435 151909',      'ЖАҢА ЖЫЛ!','С Новым годом!','flash',''),
 (2,'151839 153514',      'СЫЙЛЫҒЫҢДЫ ӨЗІҢ ЖИНА!','Собери свой подарок','flash',''),
 (1,'153549 191302 191257 153544','ШОКОЛАД','Шоколад','whip',''),
 (1,'191530 191522 191155 152304','БАТОНЧИК','Батончики','whip',''),
 (1,'191456 191626 191821 191622','ПЕЧЕНЬЕ','Печенье и вафли','whip',''),
 (1,'191525 191556 191604 191237','КӘМПИТТЕР','Конфеты и сладости','whip',''),
 (1,'191329 152421 191407 191326','ТОСЫН СЫЙ','Сюрпризы для детей','whip',''),
 (1,'191344 191356 191400 191420','АЯЗ АТА КЕЛДІ!','Шоколадные Деды Морозы и монеты','flash',''),
 (4,'191435 153514 191425 151839','БӘРІ БІР СӨРЕДЕ!','Всё на одной полке','flash','grid'),
 (7,'191435',             'ЖАҢА ЖЫЛ ҚҰТТЫ БОЛСЫН!','Ждём вас в супермаркете «Жумахан»','flash','end'),
]
shots=[]; t=0; secs=[]
for per,files,kz,ru,tr,kind in S:
    names=['20261225_%s.jpg'%x for x in files.split()]
    missing=[n for n in names if n not in IDX]
    if missing: sys.exit(f'нет фото: {missing}')
    secs.append(t)
    groups=[names] if kind=='grid' else [[n] for n in names]
    for i,g in enumerate(groups):
        d=per*B; shots.append(dict(t=t,d=d,files=g,kz=kz,ru=ru,sec=len(secs)-1,st=secs[-1],kind=kind,tr=tr if i==0 else 'punch')); t+=d
DUR=t

def font(w,s):
    p=f'/usr/share/fonts/opentype/inter/Inter-{w}.otf'
    if not os.path.exists(p): p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return ImageFont.truetype(p,s)

cache={}
def photo(n):
    if n not in cache:
        a=ImageOps.exif_transpose(Image.open(IDX[n])).convert('RGB'); a.thumbnail((2200,2200))
        a=ImageOps.autocontrast(a,cutoff=.4,preserve_tone=True).filter(ImageFilter.UnsharpMask(2,70,3))
        cache[n]=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.18)).enhance(1.05)
    return cache[n]

def cover(a,w,h,z,dx=0,dy=0):
    k=max(w/a.width,h/a.height)*z; bw,bh=w/k,h/k
    x=(a.width-bw)/2+dx*(a.width-bw)/2; y=(a.height-bh)/2+dy*(a.height-bh)/2
    return a.resize((w,h),Image.BICUBIC,box=(x,y,x+bw,y+bh))

def back(x):            # пружинка: перелетает и встаёт
    x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2

y=np.arange(H)
sh=np.zeros((H,W,4),np.uint8); sh[...,:3]=(24,4,12)
sh[...,3]=(np.clip((y-1100)/450,0,1)*205+np.clip((300-y)/300,0,1)*140)[:,None].astype(np.uint8)
SHADE=Image.fromarray(sh)
FLAKES=np.random.default_rng(3).random((70,3))

words={}
def word(text,ru,size=170):
    key=(text,ru)
    if key not in words:
        lines=[text]
        d=ImageDraw.Draw(Image.new('L',(1,1)))
        if d.textlength(text,font=font('Black',size))>980 and ' ' in text:
            w=text.split(); m=(len(w)+1)//2; lines=[' '.join(w[:m]),' '.join(w[m:])]
        while max(d.textlength(l,font=font('Black',size)) for l in lines)>980: size-=4
        rs=50
        while d.textlength(ru,font=font('SemiBold',rs))>940: rs-=2
        h=int(len(lines)*size*1.12)+110
        im=Image.new('RGBA',(W,h),(0,0,0,0)); d=ImageDraw.Draw(im); yy=0
        for l in lines:
            d.text((W/2+7,yy+9),l,font=font('Black',size),fill=(150,12,30),anchor='ma',stroke_width=8,stroke_fill=(150,12,30))
            d.text((W/2,yy),l,font=font('Black',size),fill=(255,216,50),anchor='ma',stroke_width=8,stroke_fill=(50,6,16))
            yy+=int(size*1.12)
        tw=d.textlength(ru,font=font('SemiBold',rs))
        d.rounded_rectangle((W/2-tw/2-34,yy+18,W/2+tw/2+34,yy+100),41,fill=(196,22,40))
        d.text((W/2,yy+59),ru,font=font('SemiBold',rs),fill='white',anchor='mm')
        words[key]=im
    return words[key]

def plate(c,big):
    d=ImageDraw.Draw(c); top=90
    d.rounded_rectangle((250,top,830,top+170),60,fill=(196,22,40),outline=(240,200,90),width=5)
    d.text((540,top+55),'«ЖҰМАХАН»',font=font('Black',62),fill='white',anchor='mm')
    d.text((540,top+125),'СУПЕРМАРКЕТІ',font=font('SemiBold',38),fill=(255,230,170),anchor='mm')

def garland(c,t):
    g=Image.new('RGBA',(W,120),(0,0,0,0)); d=ImageDraw.Draw(g)
    cols=[(255,60,60),(255,205,40),(60,210,110),(70,160,255)]
    d.line([(x,14+34*abs(np.sin(x/W*np.pi*4))) for x in range(0,W+1,12)],fill=(30,70,40,255),width=5)
    for i,x in enumerate(range(30,W,68)):
        yy=14+34*abs(np.sin(x/W*np.pi*4)); col=cols[i%4]; on=(int(t/B)+i)%2==0
        d.ellipse((x-14,yy+6,x+14,yy+42),fill=tuple(v if on else v//2 for v in col)+(255,))
    c.alpha_composite(g,(0,0))

def base(s,i,lt):
    p=min(lt/s['d'],1)
    if s['kind']=='grid':
        c=Image.new('RGB',(W,H),(120,14,28))
        for n,f in enumerate(s['files']):
            e=back((lt-n*B*.5)/.22)
            if e<=.02: continue
            tile=cover(photo(f),520,700,1.04+.08*p)
            tile=ImageOps.expand(tile,8,(240,200,90)).resize((int(536*e),int(716*e)),Image.BICUBIC)
            cx=274+532*(n%2); cy=640+730*(n//2)
            c.paste(tile,(cx-tile.width//2,cy-tile.height//2))
        return c
    punch=(1-min(lt/.2,1))**2
    if s['kind']=='end': return cover(photo(s['files'][0]),W,H,1.03+.09*p+.2*punch)
    z=1.06+.22*punch+.07*p
    return cover(photo(s['files'][0]),W,H,z,dx=(.25 if i%2 else -.25)*(1-p))

def frame(t):
    i=max(k for k,s in enumerate(shots) if s['t']<=t+1e-6)
    s=shots[i]; lt=t-s['t']
    c=base(s,i,lt)
    if s['tr']=='whip' and lt<.16 and i:          # рывок в сторону со смазом
        e=1-(1-lt/.16)**3; off=int(W*(1-e))
        prev=shots[i-1]; a=base(prev,i-1,prev['d'])
        both=Image.new('RGB',(W*2,H)); both.paste(a,(0,0)); both.paste(c,(W,0))
        c=both.crop((W-off,0,2*W-off,H))
        k=max(1,int(70*(1-e)))
        c=c.resize((max(8,W//k),H),Image.BILINEAR).resize((W,H),Image.BILINEAR) if k>1 else c
    if s['tr']=='punch' and lt<.09 or s['tr']=='flash' and lt<.14:
        c=Image.blend(c,Image.new('RGB',(W,H),'white'),(1-lt/(.14 if s['tr']=='flash' else .09))*(.75 if s['tr']=='flash' else .25))
    beat=(t%B)/B
    if lt<.2 and s['tr']=='flash':                # тряска на ударе
        a=int(26*(1-lt/.2)); dx=int(a*np.sin(t*91)); dy=int(a*np.cos(t*77))
        c=c.crop((30+dx,53+dy,W-30+dx,H-53+dy)).resize((W,H),Image.BILINEAR)
    c=c.convert('RGBA'); c.alpha_composite(SHADE); d=ImageDraw.Draw(c)
    for x,yy,z in FLAKES:
        px=(x*W+40*np.sin(t*2+z*9))%W; py=(yy*H+t*(180+260*z))%H; r=2+5*z
        d.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255))
    garland(c,t)
    if s['sec'] in (0,len(S)-1): plate(c,True)
    st=t-s['st']
    im=word(s['kz'],s['ru'])
    z=back(st/.22)*(1+.045*(1-beat)**3)
    z*=1+.5*(1-min(st/.12,1))
    if z>.05:
        r=im.resize((int(W*z),int(im.height*z)),Image.BICUBIC).rotate((-3 if s['sec']%2 else 3)*(s['kind']!='end'),expand=True,resample=Image.BICUBIC)
        cy=1540 if s['kind']!='end' else 1500
        c.alpha_composite(r.crop((max(0,(r.width-W)//2),0,max(0,(r.width-W)//2)+min(r.width,W),r.height)),
                          (max(0,(W-r.width)//2),int(cy-r.height/2)))
    return c.convert('RGB')

def audio(path):
    N=int(DUR*SR); m=np.zeros(N+SR*3); rng=np.random.default_rng(5)
    tt=lambda l:np.arange(int(l*SR))/SR
    def add(at,x,g):
        i=int(at*SR)
        if i<N: m[i:i+len(x)]+=g*x[:len(m)-i]
    def bell(f,l=.7):
        x=tt(l); return sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*d) for k,a,d in ((1,1,6),(2,.45,8),(3.01,.25,11),(4.2,.12,15)))*np.minimum(x*500,1)
    def noise(l,dec,n=1):
        a=rng.standard_normal(int(l*SR)+n)
        for _ in range(n): a=np.diff(a)
        return a*np.exp(-tt(l)[:len(a)]*dec)
    x=tt(.3); kick=np.sin(2*np.pi*(50*x+3*(1-np.exp(-x*30))))*np.exp(-x*11)
    def clap():
        c=np.zeros(int(.2*SR))
        for off in (0,.011,.022):
            z=noise(.17,28); i=int(off*SR); c[i:i+len(z)]+=z[:len(c)-i]
        return c
    hat=noise(.06,70,2)
    jingle=sum(np.sin(2*np.pi*f*tt(.13)+rng.random()*6) for f in (4180,5270,6340,7460))*np.exp(-tt(.13)*30)
    note={'C':523.25,'D':587.33,'E':659.25,'F':698.46,'G':783.99}
    mel='E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2'.split()
    at=n=0; final=shots[-1]['t']
    while at<final-.01:                       # Jingle Bells, народная мелодия 1857 г.
        v=mel[n%len(mel)]; add(at,bell(note[v[0]]*2),.30); add(at,bell(note[v[0]]),.14); at+=float(v[1:])*B; n+=1
    for k,v in enumerate(['G1','G1','F1','D1','C3']):   # концовка
        at=final+k*B; add(at,bell(note[v[0]]*2,1.8),.32); add(at,bell(note[v[0]],1.8),.16)
    bass=[130.8,130.8,174.6,196.0]
    for b in range(int(DUR/B)):
        at=b*B; end=at>=final+4*B
        if not end:
            add(at,kick,.85); add(at+B/2,hat,.11)
            if b%2: add(at,clap(),.20)
            f=bass[(b//4)%4]; x=tt(B*.45)
            add(at+B/2,(np.sin(2*np.pi*f/2*x)+.35*np.sin(2*np.pi*f*x))*np.exp(-x*5)*np.minimum(x*300,1),.42)
        for h in (0,.5): add(at+h*B,jingle,.045 if h else .075)
    for sec in sorted({s['st'] for s in shots})[1:]:   # свист перед переходом и тарелка на ударе
        x=tt(.3); add(sec-.3,noise(.3,0,1)[:len(x)]*(x/.3)**3,.20)
        add(sec,noise(.5,9,1),.10)
    add(final,kick,1.0); add(final,noise(1.6,3,1),.16)
    m=m[:N]; m*=np.minimum(1,(DUR-np.arange(N)/SR)/.8); m=np.tanh(m*1.2); m/=np.abs(m).max()
    with wave.open(path,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*31000).astype(np.int16).tobytes())

os.makedirs(WORK,exist_ok=True)
if 'sheet' in sys.argv:
    st=sorted({s['st'] for s in shots}); g=Image.new('RGB',(360*5,640*2))
    for k,a in enumerate(st):
        n=sum(1 for s in shots if s['st']==a)
        g.paste(frame(a+(B*3.2 if shots[[s['st'] for s in shots].index(a)]['kind'] else B*.7)).resize((360,640)),((k%5)*360,(k//5)*640))
    g.save(f'{WORK}/sheet.jpg'); print(f'{DUR:.1f} с'); sys.exit()
audio(f'{WORK}/mix.wav')
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WORK}/mix.wav',
    '-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:v','libx264','-preset','slow','-crf','23','-maxrate','5500k','-bufsize','11000k',
    '-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',str(DUR),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close()
if p.wait(): sys.exit('ffmpeg не смог собрать видео')
print(f'Готово: {OUT} — {DUR:.1f} с, {os.path.getsize(OUT)/1e6:.1f} МБ')
