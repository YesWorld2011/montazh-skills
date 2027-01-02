#!/usr/bin/env python3
"""Реклама полотенца Silksoft. python3 ... [sheet]
Фото — input/silksoft/, видео Mixkit (Free License) там же, <номер>.mp4; bag.png — вырезка rembg в work/."""
import os,sys,glob,math,subprocess
import numpy as np
from PIL import Image,ImageOps,ImageDraw
from dayyn_tagam import Ad,R,rounded,pop,ease,ROOT,W,H,GOLD,YEL,DARK,WHITE

WORK=os.path.join(ROOT,'work/zhumahan-silksoft')
# номер видео, начало, где в кадре главное (по ширине)
CUTS={'face':('51185',2,.5),'wipe':('51168',1,.75),'tap':('3891',1,.45),'baby':('49944',2,.7),'clean':('5319',2,.25)}
SCENES=[
 ('Бетіңізге жұмсақ күтім','Мягкий уход за лицом','Бетіңізге жұмсақ күтім.'),
 ('Silksoft жұмсақ сүлгісі','Мягкое полотенце Silksoft','Силксофт жұмсақ сүлгісі. Тоқыма емес матадан жасалған.'),
 ('Құрғақ та, дымқыл да','Можно сухим и влажным','Құрғақ күйінде де, сулап та қолдануға болады.'),
 ('Бетті тазалауға','Очистить лицо, освежиться','Бетті тазалауға, сергуге ыңғайлы.'),
 ('Ана мен бала күтіміне','Для ухода за мамами и малышами','Ана мен бала күтіміне арналған.'),
 ('Сосын шүберек болады','Потом пригодится как тряпка','Бетті сүрткен соң, шүберек ретінде де жарайды.'),
 ('Бағасы — 1 650 ₸','Цена 1 650 тенге','Бағасы 1650 теңге. «Жұмахан» супермаркетінен алыңыздар.'),
]
MIN=[2.6,3.4,3.4,3.0,3.0,3.4,4.0]

class Towel(Ad):
    def __init__(self,voice):
        self.s={}; self.work=WORK; self.theme='calm'; self.beat=60/R.BPM['calm']; self.cache={}
        self.voices=[self.tts('[calm] '+v) if voice else None for _,_,v in SCENES]
        self.durs=[]
        for m,v in zip(MIN,self.voices):
            need=max(m,len(v)/R.SR+.3 if v is not None else 0)
            self.durs.append(float(np.ceil(need/(self.beat/2))*(self.beat/2)))
        self.durs[-1]+=.8
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        self.p={'bag':Image.open(f'{WORK}/bag.png').convert('RGBA')}
        self.clips={}; self.at={}
        for n,(i,ss,x) in CUTS.items():
            d=f'{WORK}/cut_{n}'; os.makedirs(d,exist_ok=True)
            if not glob.glob(d+'/*.jpg'):
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t','7','-i',f'{ROOT}/input/silksoft/{i}.mp4',
                    '-vf','fps=30,scale=-2:1080','-q:v','3',d+'/%04d.jpg'],check=True)
            self.clips[n]=sorted(glob.glob(d+'/*.jpg')); self.at[n]=x
        yy,xx=np.mgrid[0:H//4,0:W//4]*4
        d=np.clip(np.hypot(xx-540,yy-880)/1300,0,1)[...,None]
        self.bg=Image.fromarray((np.array((30,150,76))*(1-d)+np.array((5,48,28))*d).astype(np.uint8)).resize((W,H))
        rays=Image.new('L',(2600,2600),0); dr=ImageDraw.Draw(rays)
        for i in range(18): dr.pieslice((0,0,2600,2600),i*20,i*20+8,fill=20)
        self.rays=rays.resize((650,650))

    def window(self,c,n,lt,h=1060):
        a=ImageOps.fit(self.cut(n,lt),(980,h),Image.BICUBIC,centering=(self.at[n],.5))
        d=ImageDraw.Draw(c); d.rounded_rectangle((42,272,1038,288+h),58,fill=GOLD)
        c.paste(a,(50,280),rounded(a,52))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; L=self.durs[k]; bob=10*math.sin(t*2)
        c=self.back(t)
        def bag(x=815,y=1290,w=390): self.put(c,'bag',x,y+bob,w,5,pop(lt,.4),mh=470)
        if k==0:
            self.window(c,'face',lt); bag()
        elif k==1:
            self.put(c,'bag',540,780+bob,800,-3,.75+.25*pop(lt,0),mh=1000)
            for i,(text,fill) in enumerate((('СПАНЛЕЙС · НЕТКАНЫЙ МАТЕРИАЛ',YEL),('20 × 20 см · 200 г',WHITE),('3 ЖЫЛ САҚТАЛАДЫ · 3 ГОДА',WHITE))):
                self.chip(c,text,540,1300+i*105,44,pop(lt,.4+i*.5),fill,ang=(-2,2,-1)[i])
        elif k==2:
            wet=lt>L/2
            self.window(c,'tap' if wet else 'wipe',lt%(L/2)); bag()
            self.chip(c,'СУЛАП · ВЛАЖНЫМ' if wet else 'ҚҰРҒАҚ · СУХИМ',320,1390,48,pop(lt%(L/2),.1),ang=-4)
        elif k==3:
            self.window(c,'wipe',lt+3); bag()
        elif k==4:
            self.window(c,'baby',lt); bag()
        elif k==5:
            self.window(c,'clean',lt); bag()
        else:
            self.put(c,'bag',540,750+bob,700,2,.75+.25*pop(lt,0),mh=920)
            self.chip(c,'1 650 ₸',540,1300,150,pop(lt,.4)*(1+.02*math.sin(t*6)),ang=-4)
            self.chip(c,'БІЗДЕ БАР · БЕРИТЕ У НАС!',540,1465,46,pop(lt,.9),WHITE)
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill=WHITE,anchor='mm')
        dr.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,SCENES[k][0],SCENES[k][1],(1-ease(lt,0,.3))*40)
        if k and lt<.28:
            x=int(-400+lt/.28*1900); dr.polygon([(x,0),(x+260,0),(x+20,H),(x-240,H)],fill=YEL)
        return c.convert('RGB')

if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True)
    sheet='sheet' in sys.argv
    v=Towel(not sheet)
    if sheet:
        g=Image.new('RGB',(360*4,640*2))
        for k in range(len(v.durs)): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.93)).resize((360,640)),((k%4)*360,(k//4)*640))
        g.save(f'{WORK}/sheet.jpg'); sys.exit()
    v.audio(f'{WORK}/mix.wav')
    out=os.path.join(ROOT,'output/zhumahan/silksoft-sulgi.mp4')
    rate=int(min(3500,14*8*1024/v.dur-160))
    R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
    print(f'{out} {v.dur:.1f} с {os.path.getsize(out)/1e6:.1f} МБ')
