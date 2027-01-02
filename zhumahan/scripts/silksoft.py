#!/usr/bin/env python3
"""Реклама полотенца Silksoft. python3 ... [sheet]
Фото и картинки поставщика kat1..6 — input/silksoft/, видео Mixkit (Free License) там же, <номер>.mp4; bag.png — вырезка rembg в work/."""
import os,sys,glob,math,subprocess
import numpy as np
from PIL import Image,ImageOps,ImageDraw
from dayyn_tagam import Ad,R,rounded,pop,ease,ROOT,W,H,GOLD,YEL,DARK,WHITE

WORK=os.path.join(ROOT,'work/zhumahan-silksoft')
# номер видео, начало, где в кадре главное (по ширине)
CUTS={'wipe':('51168',1,.75),'tap':('3891',1,.45),'baby':('49944',2,.7)}
# вырезки из картинок поставщика (скриншоты kat1..kat6, координаты для ширины 923)
SHOTS={'set':(1,(165,828,878,1345)),'sheet':(3,(322,752,882,1218)),'roll':(2,(345,790,845,1295)),
       'wring':(4,(637,722,797,836)),'reuse':(4,(362,806,522,920)),'soak':(4,(338,1124,498,1240)),'wash':(4,(630,1228,790,1342)),
       'relief':(6,(628,798,762,932))}
SCENES=[
 ('Silksoft жұмсақ сүлгісі','Мягкое полотенце Silksoft','Силксофт жұмсақ сүлгісі.'),
 ('50 парақ, 20 × 20 см','50 листов, каждый 20 × 20 см','Бір орамда елу парақ, өлшемі жиырма да жиырма сантиметр.'),
 ('Құрғақ та, дымқыл да','Можно сухим и влажным','Құрғақ күйінде де, сулап та қолданылады.'),
 ('Көп рет қолдануға болады','Многоразовое: отжал и высушил','Көп рет қолдануға болады: сығып, кептіресіз.'),
 ('Жақсы сіңіреді, жыртылмайды','Впитывает, не рвётся, без ворсинок','Суды жақсы сіңіреді, жыртылмайды, түк қалдырмайды.'),
 ('Бетке де, балаға да','Для лица, мам и малышей','Бетке де, ана мен бала күтіміне де ыңғайлы.'),
 ('Бағасы — 1 650 ₸','Цена 1 650 тенге','Бағасы 1650 теңге. «Жұмахан» супермаркетінен алыңыздар.'),
]
MIN=[2.8,3.4,3.4,4.0,3.6,3.0,4.2]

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
        self.shot={}
        from PIL import ImageFilter
        for n,(i,box) in SHOTS.items():
            a=Image.open(f'{ROOT}/input/silksoft/kat{i}.jpg').convert('RGB'); k=a.width/923
            a=a.crop(tuple(int(v*k) for v in box))
            z=980/max(a.size)
            self.shot[n]=a.resize((int(a.width*z),int(a.height*z)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60))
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

    def photo_card(self,c,n,cx,cy,w,s=1.0):
        if s<=.05: return
        a=self.shot[n]; z=w/a.width*s
        a=a.resize((max(1,int(a.width*z)),max(1,int(a.height*z))),Image.BICUBIC)
        x,y=int(cx-a.width/2),int(cy-a.height/2)
        ImageDraw.Draw(c).rounded_rectangle((x-8,y-8,x+a.width+8,y+a.height+8),48,fill=GOLD)
        c.paste(a,(x,y),rounded(a,42))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; L=self.durs[k]; bob=10*math.sin(t*2)
        c=self.back(t)
        def bag(x=815,y=1290,w=390): self.put(c,'bag',x,y+bob,w,5,pop(lt,.4),mh=470)
        if k==0:
            self.photo_card(c,'set',540,760+bob,970,.8+.2*pop(lt,0))
            self.chip(c,'МЯГКОЕ ПОЛОТЕНЦЕ',540,1310,60,pop(lt,.5),ang=-3)
        elif k==1:
            mid=L*.55
            if lt<mid: self.photo_card(c,'roll',540,760+bob,900,.8+.2*pop(lt,0))
            else: self.photo_card(c,'sheet',540,760+bob,970,.8+.2*pop(lt,mid))
            self.chip(c,'50 ПАРАҚ · 50 ЛИСТОВ',540,1290,56,pop(lt,.4),ang=-2)
            self.chip(c,'20 × 20 см',540,1420,56,pop(lt,mid+.2),WHITE,ang=2)
        elif k==2:
            wet=lt>L/2
            self.window(c,'tap' if wet else 'wipe',lt%(L/2)); bag()
            self.chip(c,'СУЛАП · ВЛАЖНЫМ' if wet else 'ҚҰРҒАҚ · СУХИМ',320,1390,48,pop(lt%(L/2),.1),ang=-4)
        elif k==3:
            for i,(n,text) in enumerate((('wring','СЫҒУҒА БОЛАДЫ'),('reuse','КӨП РЕТ'),('soak','ЖАҚСЫ СІҢІРЕДІ'),('wash','10 РЕТКЕ ДЕЙІН ЖУУ'))):
                x,y=(290,790)[i%2],(500,1020)[i//2]
                self.photo_card(c,n,x,y,440,pop(lt,.1+i*.45))
                self.chip(c,text,x,y+190,32,pop(lt,.25+i*.45),WHITE)
            self.chip(c,'МНОГОРАЗОВОЕ · ДО 10 СТИРОК',540,1390,46,pop(lt,2.0))
        elif k==4:
            self.photo_card(c,'relief',540,660+bob,700,.8+.2*pop(lt,0))
            for i,(text,fill) in enumerate((('КӨЛЕМДІ ӨРНЕК · ОБЪЁМНОЕ ТИСНЕНИЕ',YEL),('ЖЫРТЫЛМАЙДЫ · НЕ РВЁТСЯ',WHITE),('ТҮКСІЗ · БЕЗ ВОРСИНОК',WHITE))):
                self.chip(c,text,540,1130+i*135,46,pop(lt,.4+i*.6),fill,ang=(-2,2,-1)[i])
        elif k==5:
            self.window(c,'baby',lt); bag()
        else:
            self.photo_card(c,'set',540,700+bob,960,.8+.2*pop(lt,0))
            self.chip(c,'1 650 ₸',540,1230,150,pop(lt,.4)*(1+.02*math.sin(t*6)),ang=-4)
            self.chip(c,'БІЗДЕ БАР · БЕРИТЕ У НАС!',540,1420,46,pop(lt,.9),WHITE)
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
