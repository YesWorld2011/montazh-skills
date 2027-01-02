#!/usr/bin/env python3
"""Реклама яблочного сока Amal Bio 3 л. python3 ... [sheet]
Фото упаковки — input/sok/front.jpg, видео из Диска пользователя — input/sok/video/."""
import os,sys,glob,math,subprocess
import numpy as np
from PIL import Image,ImageOps,ImageDraw
from dayyn_tagam import Ad,R,rounded,pop,ease,ROOT,W,H,GOLD,YEL,DARK,WHITE

WORK=os.path.join(ROOT,'work/zhumahan-alma-shyryny')
SRC='input/sok/video/VID_20270102_144254_543.mp4'
# начало, длина; верх и низ кадра с чужими надписями отрезаны
CUTS={'pour':(13.2,5.6),'tap':(6.0,5.4),'front':(35.1,4.5),'box':(0.2,3.4)}
SCENES=[
 ('Нағыз алма шырыны','Настоящий яблочный сок','Нағыз алма шырыны.'),
 ('3 литрде — 5 келі алма','Из 5 кг яблок, 3 литра','Үш литр шырын бес келі алмадан жасалған.'),
 ('Қантсыз, сусыз, консервантсыз','Без сахара, воды и консервантов','Тікелей сығылған. Қант, су, консервант қосылмаған.'),
 ('Қазақстанда жасалған','Сделано в Казахстане','Қазақстанда жасалған табиғи шырын.'),
 ('Краннан құйып ішесіз','Открыл краник и налил','Краннан құйып ішесіз. Ішер алдында шайқаңыз.'),
 ('Бағасы — 3 120 ₸','Цена 3 120 тенге, коробка 3 л','Бағасы 3120 теңге. «Жұмахан» супермаркетінен алыңыздар.'),
]
MIN=[2.6,3.4,3.6,3.4,4.0,4.2]

class Sok(Ad):
    def __init__(self,voice):
        self.s={}; self.work=WORK; self.theme='calm'; self.beat=60/R.BPM['calm']; self.cache={}
        self.voices=[self.tts('[calm] '+v) if voice else None for _,_,v in SCENES]
        self.durs=[]
        for m,v in zip(MIN,self.voices):
            need=max(m,len(v)/R.SR+.35 if v is not None else 0)
            self.durs.append(float(np.ceil(need/(self.beat/2))*(self.beat/2)))
        self.durs[-1]+=.8
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        # передняя сторона коробки, выровненная по углам
        a=ImageOps.exif_transpose(Image.open(f'{ROOT}/input/sok/front.jpg')).convert('RGB')
        k=a.width/1500
        quad=(3,178, 205,1925, 1355,1975, 1467,150)
        box=a.transform((900,1230),Image.QUAD,[v*k for v in quad],Image.BICUBIC)
        self.p={'pack':rounded(box,24)}
        self.clips={}
        for n,(ss,ln) in CUTS.items():
            d=f'{WORK}/cut_{n}'; os.makedirs(d,exist_ok=True)
            if not glob.glob(d+'/*.jpg'):
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(ln),'-i',f'{ROOT}/{SRC}',
                    '-vf','fps=30,crop=576:558:0:256,scale=980:-2:flags=lanczos,unsharp=5:5:0.6','-q:v','2',d+'/%04d.jpg'],check=True)
            self.clips[n]=sorted(glob.glob(d+'/*.jpg'))
        yy,xx=np.mgrid[0:H//4,0:W//4]*4
        d=np.clip(np.hypot(xx-540,yy-880)/1300,0,1)[...,None]
        self.bg=Image.fromarray((np.array((30,150,76))*(1-d)+np.array((5,48,28))*d).astype(np.uint8)).resize((W,H))
        rays=Image.new('L',(2600,2600),0); dr=ImageDraw.Draw(rays)
        for i in range(18): dr.pieslice((0,0,2600,2600),i*20,i*20+8,fill=20)
        self.rays=rays.resize((650,650))

    def window(self,c,n,lt,h=950):
        a=ImageOps.fit(self.cut(n,lt),(980,h),Image.BILINEAR)
        d=ImageDraw.Draw(c); d.rounded_rectangle((42,272,1038,288+h),58,fill=GOLD)
        c.paste(a,(50,280),rounded(a,52))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; L=self.durs[k]; bob=10*math.sin(t*2)
        c=self.back(t)
        if k==0:
            self.window(c,'pour',1.6+lt,1150)
            self.chip(c,'АЛМА ШЫРЫНЫ',540,390,80,.7+.3*pop(lt,0),ang=-3)
        elif k==1:
            self.window(c,'front',lt)
            self.chip(c,'5 КЕЛІ АЛМА · 5 КГ ЯБЛОК',540,1270,54,pop(lt,.4),ang=-3)
            self.chip(c,'100% НАТУРАЛЬНЫЙ',540,1400,50,pop(lt,1.0),WHITE,ang=2)
        elif k==2:
            self.put(c,'pack',540,740+bob,640,-3,.75+.25*pop(lt,0),mh=880)
            for i,(text,fill) in enumerate((('ҚАНТСЫЗ · БЕЗ САХАРА',YEL),('СУ ҚОСЫЛМАҒАН · БЕЗ ВОДЫ',WHITE),('КОНСЕРВАНТСЫЗ · ГМО-СЫЗ',WHITE))):
                self.chip(c,text,540,1230+i*115,46,pop(lt,.4+i*.5),fill,ang=(-2,2,-1)[i])
        elif k==3:
            self.window(c,'box',lt)
            self.chip(c,'5 СҰРЫПТЫ АЛМА · 5 СОРТОВ',540,1265,50,pop(lt,.3),ang=-2)
            for i,text in enumerate(('Гренни Смит','Голден Делишес','Ред Делишес','Бребурн','Топаз')):
                x,y=((200,1375),(540,1375),(880,1375),(370,1475),(710,1475))[i]
                self.chip(c,text,x,y,34,pop(lt,.7+i*.15),WHITE)
        elif k==4:
            half=L*.42
            if lt<half: self.window(c,'tap',1.0+lt,1150)
            else: self.window(c,'pour',lt-half+1.8,1150)
            self.chip(c,'12 АЙ САҚТАЛАДЫ · 12 МЕСЯЦЕВ',540,1445,44,pop(lt,.5),WHITE)
        else:
            self.put(c,'pack',540,760+bob,700,2,.75+.25*pop(lt,0),mh=920)
            self.chip(c,'3 120 ₸',540,1270,150,pop(lt,.4)*(1+.02*math.sin(t*6)),ang=-4)
            self.chip(c,'3 литр · БІЗДЕ БАР',540,1450,46,pop(lt,.9),WHITE)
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
    v=Sok(not sheet)
    if sheet:
        g=Image.new('RGB',(360*3,640*2))
        for k in range(len(v.durs)): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.93)).resize((360,640)),((k%3)*360,(k//3)*640))
        g.save(f'{WORK}/sheet.jpg'); sys.exit()
    v.audio(f'{WORK}/mix.wav')
    out=os.path.join(ROOT,'output/zhumahan/alma-shyryny.mp4')
    rate=int(min(3500,14*8*1024/v.dur-160))
    R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
    print(f'{out} {v.dur:.1f} с {os.path.getsize(out)/1e6:.1f} МБ')
