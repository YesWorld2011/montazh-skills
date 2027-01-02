"""Салфетки SAAD: живое видео + озвучка пользователя + моушн.
Исходники: input/saad-mailyq/v1..v3.mp4, вырезка work/zhumahan-saad/cut/wipes.png
  python3 zhumahan/scripts/saad_mailyq_video.py [sheet]"""
import os,sys,glob,subprocess
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import saad_motion as M
R=M.R; ROOT=M.ROOT; SR=R.SR; GOLD=M.GOLD
IN=f'{ROOT}/input/saad-mailyq'; W_=f'{ROOT}/work/saad-mailyq'; os.makedirs(f'{W_}/fr',exist_ok=True)

# куски озвучки: (файл, что оставить) — паузы и повтор фразы вырезаны
PARTS=[('v1',[(1.45,7.35),(7.81,9.0)]),('v2',[(.75,5.93)]),('v2',[(5.93,9.86)]),('v2',[(9.86,13.9)]),
       ('v3',[(2.05,5.4)]),('v3',[(6.02,8.36),(8.74,10.6)])]
def clean(f):
    # готовый чистый голос eqN.wav: adeclip → ElevenLabs audio-isolation → выравнивание частот
    # (спикер говорил слишком близко к микрофону: перегруз, гул внизу, мало верхов)
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{W_}/eq{f[1]}.wav','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.int16).astype(float)/32768
def voice(src,spans):
    out=[]; n=int(.015*SR)
    for a,b in spans:
        x=src[int(a*SR):int(b*SR)].copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); out.append(x)
    return np.concatenate(out)
# подписи: (кусок, начало в исходнике, крупно — как сказано, мелко по-казахски)
CAPS=[(0,1.15,'Устали мыть и сушить кухонные тряпки?','Ас үй шүберегін жуып-кептіруден шаршадыңыз ба?'),
 (0,4.16,'С влажными салфетками уборка — дело одной минуты','Ылғалды майлықпен тазалау — бір минуттық іс'),
 (1,.7,'Эффективно против жира','Майға қарсы тиімді'),
 (1,2.26,'Для плиты, столешниц, микроволновки и стола','Пеш, үстел беті, микротолқынды пеш пен асүй үстеліне'),
 (2,5.93,'Экономичная упаковка — целых 80 салфеток','Үнемді қаптама — 80 майлық'),
 (3,9.86,'Удобный клапан защищает от высыхания','Ыңғайлы қақпақ кеуіп кетуден сақтайды'),
 (4,2.05,'Никаких лишних губок и спреев','Артық ысқыш пен спрей керек емес'),
 (4,3.9,'Протёрли и выбросили','Сүрттіңіз де, тастадыңыз'),
 (5,6.02,'Приходите в супермаркет «Жумахан»','«Жұмахан» супермаркетіне келіңіздер'),
 (5,7.56,'Успейте купить — 2100 тенге','Алып қалыңыз — 2100 теңге')]

def icon(kind,size=200):
    a=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(a); g=(12,100,52)
    d.ellipse((0,0,size-1,size-1),fill='white',outline=GOLD,width=8)
    L=lambda *p,w=9: d.line(p,fill=g,width=w,joint='curve')
    B=lambda box,r=10,fill=None: d.rounded_rectangle(box,r,outline=g,width=9,fill=fill)
    if kind=='плита':
        B((45,55,155,160)); L(45,90,155,90)
        for x in (70,100,130): d.ellipse((x-7,66,x+7,80),fill=g)
        B((68,108,132,142),6)
    if kind=='стол':
        L(35,80,165,80,w=14); L(55,85,45,155); L(145,85,155,155); d.ellipse((75,52,125,72),outline=g,width=8)
    if kind=='столешница':
        B((35,95,165,120),4,fill=g); B((48,122,152,160),4); L(100,122,100,160); L(75,92,75,55,100,55,w=8)
    if kind=='микроволновка':
        B((35,60,165,140)); B((50,75,122,125),6)
        for y in (80,100,120): d.ellipse((137,y-6,149,y+6),fill=g)
    if kind=='губка':
        B((45,75,155,135),22)
        for x,y in ((72,95),(105,112),(130,92),(90,118)): d.ellipse((x-6,y-6,x+6,y+6),fill=g)
    if kind=='спрей':
        B((75,95,130,165),14); B((88,70,117,95),2); B((70,45,125,70),6,fill=g); L(80,70,62,100)
    return a
ICONS={k:icon(k) for k in 'плита стол столешница микроволновка губка спрей'.split()}

def logo_card():
    a=Image.new('RGBA',(190,176),(0,0,0,0)); d=ImageDraw.Draw(a)
    d.rounded_rectangle((0,0,189,175),40,fill='white',outline=GOLD,width=4)
    g=Image.open(f'{ROOT}/zhumahan/saad-logo.png'); k=min(160/g.width,156/g.height)
    g=g.resize((int(g.width*k),int(g.height*k)),Image.LANCZOS); a.alpha_composite(g,((190-g.width)//2,(176-g.height)//2))
    return a
LOGO=logo_card()

def pop(c,im,cx,cy,q):
    z=M.ease(q/.35)
    if q<=0 or z<.05: return
    b=im.resize((int(im.width*z),int(im.height*z)),Image.BICUBIC); c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))

class V:
    def __init__(self):
        src={f:clean(f) for f in ('v1','v2','v3')}
        self.voices=[voice(src[f],sp) for f,sp in PARTS]
        self.durs=[len(x)/SR for x in self.voices]; self.durs[-1]+=1.0
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        self.theme='calm'; self.beat=60/R.BPM['calm']
        if not glob.glob(f'{W_}/fr/*.jpg'):
            subprocess.run(['ffmpeg','-v','error','-ss','1.15','-t','8','-i',f'{IN}/v1.mp4','-vf',
                'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-q:v','3',f'{W_}/fr/%04d.jpg'],check=True)
        self.fr=sorted(glob.glob(f'{W_}/fr/*.jpg'))
    def at(self,k,src):   # время в исходнике -> время в ролике
        out=0
        for a,b in PARTS[k][1]:
            if src<b: return float(self.starts[k])+.12+out+max(src-a,0)
            out+=b-a
        return float(self.starts[k])+.12+out
    def src(self,k,lt):   # обратно: время внутри куска -> время в исходнике
        x=max(lt-.12,0)
        for a,b in PARTS[k][1]:
            if x<b-a: return a+x
            x-=b-a
        return b+x
    def frame(self,t):
        k=max(i for i in range(6) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; src=self.src(k,lt)
        if k==0:
            a=Image.open(self.fr[min(max(int((src-1.15)*30),0),len(self.fr)-1)]).convert('RGB')
            z=1.09 if src>=7.6 else 1.0   # крупнее после склейки, чтобы прыжок не резал глаз
            if z>1: a=a.resize((1080,1920),Image.BICUBIC,box=(40,70,1040,1848))
            c=a.convert('RGBA'); sh=np.zeros((1920,1080,4),np.uint8); sh[...,:3]=(4,22,12)
            sh[...,3]=(np.clip((np.arange(1920)-1380)/360,0,1)*215)[:,None]; c.alpha_composite(Image.fromarray(sh))
            M.pill(c,890,330,'2100 ₸',60,t+1,0,tilt=-6)
        else:
            c=M.background(t*.4); M.sparkles(ImageDraw.Draw(c),t*.35)
            put=lambda cy,w,h,cx=540: M.put(c,'wipes',cx,cy,w,h,t-self.starts[1]+.1,t*.6,0)
            if k==1:
                put(720,900,600)
                for word,label,when,(x,y) in (('плита','Плита',2.74,(300,1130)),('столешница','Столешница',3.38,(780,1130)),
                        ('микроволновка','Микроволновка',4.1,(300,1380)),('стол','Обеденный стол',4.94,(780,1380))):
                    q=t-self.at(1,when); pop(c,ICONS[word].resize((170,170),Image.LANCZOS),x,y,q)
                    M.pill(c,x,y+112,label,32,q,.1,fill=(255,255,255),ink=(10,92,46))
                M.pill(c,540,330,'Против жира',62,lt,.3)
            if k==2:
                put(820,980,660)
                q=min(max((src-6.8)/1.3,0),1)
                M.pill(c,540,1240,f'{int(round(80*q))} салфеток',96,lt,.2)
                M.pill(c,540,330,'Увеличенный размер',48,lt,.8,fill=(255,255,255),ink=(10,92,46))
            if k==3:
                put(880,1060,720); dr=ImageDraw.Draw(c)
                for i in range(2):
                    u=(t*.8+i*.5)%1; rx,ry=190+90*u,140+70*u
                    dr.ellipse((540-rx,860-ry,540+rx,860+ry),outline=(255,212,10,int(255*(1-u))),width=9)
                M.pill(c,540,330,'Крышка-клапан',56,lt,.3)
                M.pill(c,540,1290,'Без спирта',52,lt,1.3,fill=(255,255,255),ink=(10,92,46))
                M.pill(c,540,1400,'Впитывающая текстура',44,lt,2.0,fill=(255,255,255),ink=(10,92,46))
            if k==4:
                put(1150,900,600); dr=ImageDraw.Draw(c)
                for name,x,when in (('губка',330,3.0),('спрей',750,3.5)):
                    q=t-self.at(4,when); pop(c,ICONS[name].resize((300,300),Image.LANCZOS),x,520,q)
                    u=min(max((q-.55)/.25,0),1)
                    if u>0:
                        dr.line((x-135,385,x-135+270*u,385+270*u),fill=(225,45,45),width=30)
                M.pill(c,540,800,'Протёрли — и всё!',56,t-self.at(4,3.9),0)
            if k==5:
                put(820,940,640)
                M.pill(c,540,1280,'2100 ₸',150,t-self.at(5,8.9),0,tilt=-5)
                M.pill(c,540,370,'Влажные салфетки SAAD',54,lt,.2,fill=(255,255,255),ink=(10,92,46))
        c.alpha_composite(LOGO,(34,47))   # логотип SAAD рядом с названием магазина
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,50,830,220),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,105),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,175),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        cur=[x for x in CAPS if self.at(x[0],x[1])-.15<=t] or CAPS[:1]
        x=cur[-1]; R.Video.captions(self,dr,x[2],x[3],(1-min(max(t-self.at(x[0],x[1])+.15,0)/.25,1))**3*30)
        return c.convert('RGB')
    wrap=R.Video.wrap

v=V()
if sys.argv[1:]==['sheet']:
    ts=[0.3,5.5,v.at(1,5.4),v.at(2,8.8),v.at(3,13),v.at(4,4.5),v.at(5,7),v.dur-.4]
    g=Image.new('RGB',(1440,1280))
    for i,t in enumerate(ts): g.paste(v.frame(t).resize((360,640),Image.LANCZOS),((i%4)*360,(i//4)*640))
    g.save(f'{W_}/sheet.jpg'); sys.exit()
R.Video.audio(v,f'{W_}/mix.wav',music=0.0)
out=f'{ROOT}/output/zhumahan/saad-mailyq-video-5.mp4'
rate=int(min(3800,14*8*1024/v.dur-160))
R.encode(v,out,['-i',f'{W_}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(out,round(v.dur,1),'с',round(os.path.getsize(out)/1e6,1),'МБ')
