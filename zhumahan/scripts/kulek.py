#!/usr/bin/env python3
"""Распродажа новогодних кульков. python3 ... [sheet]  Видео — input/kulek/1..3.mp4 (от пользователя)."""
import os,sys,glob,math,subprocess
import numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageEnhance
from dayyn_tagam import Ad,R,rounded,pop,ease,ROOT,W,H,GOLD,YEL,DARK,WHITE,RED

WORK=os.path.join(ROOT,'work/zhumahan-kulek')
CUTS={'shelf':(1,2.2,4.2),'k2000':(2,0.0,3.6),'k1500':(3,0.0,3.9)}
SCENES=[
 ('Кулектер сатылымы!','Распродажа новогодних кульков','Жаңажылдық кулектер арзан бағада!'),
 ('Тәтті кулек — 2 000 ₸','Кульки по 1000, 1200 и 2000 тенге','1000, 1200 және 2000 теңге.'),
 ('Үлкен кулек — 1 500 ₸','Большой кулёк — 1 500 тенге','Үлкен кулек 1500 теңге.'),
 ('Таусылмай тұрғанда алыңыз!','Успейте, пока есть','Таусылмай тұрғанда алып қалыңыздар.'),
]
MIN=[3.4,3.4,3.0,3.0]

class Sale(Ad):
    def __init__(self,voice):
        self.s={}; self.work=WORK; self.theme='calm'; self.beat=60/R.BPM['calm']; self.cache={}
        self.voices=[self.tts('[calm] '+v) if voice else None for _,_,v in SCENES]
        self.durs=[]
        for m,v in zip(MIN,self.voices):
            need=max(m,len(v)/R.SR+.25 if v is not None else 0)
            self.durs.append(float(np.ceil(need/(self.beat/2))*(self.beat/2)))
        self.durs[-1]+=.5
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        self.clips={}
        for n,(i,ss,ln) in CUTS.items():
            d=f'{WORK}/cut_{n}'; os.makedirs(d,exist_ok=True)
            if not glob.glob(d+'/*.jpg'):
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(ln),'-i',f'{ROOT}/input/kulek/{i}.mp4',
                    '-vf','fps=30,scale=1080:1920,eq=brightness=0.04:saturation=1.15','-q:v','3',d+'/%04d.jpg'],check=True)
            self.clips[n]=sorted(glob.glob(d+'/*.jpg'))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]
        if k==0:
            # ценник-лист внизу кадра: показываем окном, чтобы подписи его не закрывали
            f=self.cut('shelf',lt); c=self.dimmed('shelf',lt,.72)
            a=f.crop((0,470,1080,1760)).resize((980,1170),Image.BICUBIC)
            ImageDraw.Draw(c).rounded_rectangle((42,272,1038,1458),58,fill=GOLD)
            c.paste(a,(50,280),rounded(a,52))
            self.chip(c,'РАСПРОДАЖА!',540,340,88,.7+.3*pop(lt,0),RED,WHITE,ang=-4)
        elif k==1:
            c=self.cut('k2000',lt).convert('RGBA')
            self.chip(c,'2 000 ₸',540,1420,120,pop(lt,.3),ang=-4)
        elif k==2:
            c=self.cut('k1500',lt).convert('RGBA')
            self.chip(c,'1 500 ₸',540,1420,120,pop(lt,.3),ang=3)
        else:
            c=self.dimmed('k2000',lt,.62)
            for i,text in enumerate(('1 000 ₸','1 200 ₸','1 500 ₸','2 000 ₸')):
                self.chip(c,text,(300,780)[i%2],(620,920)[i//2],88,pop(lt,.1+i*.25),ang=(-4,3)[i%2])
            self.chip(c,'БІЗДЕ БАР · БЕРИТЕ У НАС!',540,1250,48,pop(lt,1.2),WHITE)
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill=WHITE,anchor='mm')
        dr.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        # тёмная подложка под подписями поверх видео
        if k in (1,2):
            sh=Image.new('RGBA',(W,H-1510),(4,30,16,170)); c.alpha_composite(sh,(0,1510)); dr=ImageDraw.Draw(c)
        self.captions(dr,SCENES[k][0],SCENES[k][1],(1-ease(lt,0,.3))*40)
        if k and lt<.22:
            x=int(-400+lt/.22*1900); dr.polygon([(x,0),(x+260,0),(x+20,H),(x-240,H)],fill=YEL)
        return c.convert('RGB')

if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True)
    sheet='sheet' in sys.argv
    v=Sale(not sheet)
    if sheet:
        g=Image.new('RGB',(360*4,640))
        for k in range(4): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.85)).resize((360,640)),(k*360,0))
        g.save(f'{WORK}/sheet.jpg'); sys.exit()
    v.audio(f'{WORK}/mix.wav')
    out=os.path.join(ROOT,'output/zhumahan/kulek-satylymy.mp4')
    R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(f'{out} {v.dur:.1f} с {os.path.getsize(out)/1e6:.1f} МБ')
