#!/usr/bin/env python3
"""Моушн-реклама готовых блюд KazFood и Hot Box. python3 ... [sheet]
Фото лежат в input/kazfood/, ролик производителя — в input/kazvideo/ (из Диска пользователя),
видео в input/stock/ (Mixkit, только Free License), вырезки (png) делаются через rembg в work/."""
import os,sys,math,glob,subprocess
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import numpy as np, render as R
from PIL import Image,ImageOps,ImageDraw,ImageFilter
W,H=R.W,R.H
WORK=os.path.join(ROOT,'work/zhumahan-dayyn-tagam'); PH=os.path.join(ROOT,'input/kazfood')
GOLD=(240,200,90); YEL=(255,214,40); DARK=(8,58,30); WHITE=(255,255,255); RED=(225,55,40)
SCENES=[
 ('Тамақ пісіруге уақыт жоқ па?','Нет времени готовить?','Тамақ пісіруге уақыт жоқ па?'),
 ('Дайын сорпа мен екінші тағам','KazFood: супы и вторые блюда, 350 г','Дайын сорпа мен екінші тағам бар!'),
 ('Тоңазытқышсыз сақталады','Хранится без холодильника, без консервантов','Консервантсыз, тоңазытқышсыз сақталады.'),
 ('Қалай жылытамыз?','Как разогреть KazFood','Ыдысқа салып жылытыңыз, немесе пакетті ашпай ыстық суға салыңыз.'),
 ('Hot Box: от та, ток та керек емес','Греет сам: без огня и розетки','Ал Hot Box өзі жылиды: от та, ток та керек емес!'),
 ('Суық су құйсаңыз болды','Залил холодную воду и подождал','Суық су құйсаңыз, он бес минутқа дейін дайын. Қазан кебаб 4320 теңге.'),
 ('Жолға, жұмысқа, вахтаға','В дорогу, на работу, на вахту. Берите у нас!','Жолға, жұмысқа таптырмас. «Жұмахан» супермаркетінен алыңыз!'),
]
MIN=[2.8,5.2,3.0,5.2,3.0,5.2,4.4]
KAZ='input/kazvideo/VID_20270102_141017_657.mp4'
CUTS={'spoon':(20.7,3.7,706),'pour':(3.65,.8,600),'meat':(31.85,2.5,706),'trays':(44.1,2.9,706),'stacks':(16.9,1.5,690)}
CLIPS={'snow':('3384',0.5),'road':('50134',2.0),'truck':('44284',1.0),'camp':('43165',1.0)}

def clamp(x): return min(max(x,0),1)
def pop(t,at,d=.35):
    x=clamp((t-at)/d); return 0 if x<=0 else 1+2.7*(x-1)**3+1.7*(x-1)**2
def ease(t,at,d=.4): return 1-(1-clamp((t-at)/d))**3

def rounded(a,r=50):
    m=Image.new('L',a.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,a.width-1,a.height-1),r,fill=255)
    a=a.convert('RGBA'); a.putalpha(m); return a

def photo(n,box):
    a=ImageOps.exif_transpose(Image.open(f'{PH}/{n}.jpg')).convert('RGB'); k=a.width/1500
    return a.crop(tuple(int(v*k) for v in box))

class Ad(R.Video):
    def __init__(self,voice):
        self.s={}; self.work=WORK; self.theme='bright'; self.beat=60/R.BPM['bright']; self.cache={}
        self.voices=[self.tts('[calm] '+v) if voice else None for _,_,v in SCENES]
        self.durs=[]
        for m,v in zip(MIN,self.voices):
            need=max(m,len(v)/R.SR+.35 if v is not None else 0)
            self.durs.append(float(np.ceil(need/(self.beat/2))*(self.beat/2)))
        self.durs[-1]+=.8
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        self.p={n:Image.open(f'{WORK}/{n}.png').convert('RGBA') for n in ('sorpa','rassolnik')}
        self.p['tomyam']=rounded(photo('tomyam',(20,465,1480,1545)))
        self.p['befstrog']=rounded(photo('befstrog',(0,350,1500,1550)))
        self.p['kazan']=rounded(photo('kazan',(40,470,1470,1695)))
        self.clips={}
        for n,(i,ss) in CLIPS.items():
            d=f'{WORK}/clip_{n}'; os.makedirs(d,exist_ok=True)
            if not glob.glob(d+'/*.jpg'):
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t','8','-i',f'{ROOT}/input/stock/{i}.mp4',
                    '-vf','fps=30,scale=-2:1920,crop=1080:1920','-q:v','3',d+'/%04d.jpg'],check=True)
            self.clips[n]=sorted(glob.glob(d+'/*.jpg'))
        for n,(ss,ln,h) in CUTS.items():
            d=f'{WORK}/cut_{n}'; os.makedirs(d,exist_ok=True)
            if not glob.glob(d+'/*.jpg'):
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(ln),'-i',f'{ROOT}/{KAZ}',
                    '-vf',f'fps=30,crop=576:{h}:0:0,scale=980:-2:flags=lanczos,unsharp=5:5:0.6','-q:v','2',d+'/%04d.jpg'],check=True)
            self.clips[n]=sorted(glob.glob(d+'/*.jpg'))
        # фон: зелёный с лучами
        yy,xx=np.mgrid[0:H*1//4,0:W//4]*4
        d=np.clip(np.hypot(xx-540,yy-880)/1300,0,1)[...,None]
        self.bg=Image.fromarray((np.array((30,150,76))*(1-d)+np.array((5,48,28))*d).astype(np.uint8)).resize((W,H))
        rays=Image.new('L',(2600,2600),0); dr=ImageDraw.Draw(rays)
        for i in range(18): dr.pieslice((0,0,2600,2600),i*20,i*20+8,fill=20)
        self.rays=rays.resize((650,650))

    def video(self,n,lt,dim=0.0):
        f=self.clips[n]; c=Image.open(f[min(int(lt*30),len(f)-1)]).convert('RGB')
        if dim: c=Image.blend(c,Image.new('RGB',c.size,(5,45,25)),dim)
        return c.convert('RGBA')

    def cut(self,n,lt):
        f=self.clips[n]; return Image.open(f[min(int(lt*30),len(f)-1)]).convert('RGB')

    def window(self,c,n,lt,zoom=.05):
        a=ImageOps.fit(self.cut(n,lt),(980,1150),Image.BILINEAR)
        if zoom:
            z=1+zoom*min(lt/2,1); w,h=980/z,1150/z
            a=a.resize((980,1150),Image.BICUBIC,box=((980-w)/2,(1150-h)/2,(980+w)/2,(1150+h)/2))
        d=ImageDraw.Draw(c); d.rounded_rectangle((42,262,1038,1428),58,fill=GOLD)
        c.paste(a,(50,270),rounded(a,52))

    def dimmed(self,n,lt,dim):
        a=ImageOps.fit(self.cut(n,lt),(W,H),Image.BILINEAR)
        return Image.blend(a,Image.new('RGB',(W,H),(5,45,25)),dim).convert('RGBA')

    def back(self,t):
        c=self.bg.copy()
        m=self.rays.rotate(t*5,resample=Image.BILINEAR).resize((2600,2600))
        c.paste((255,240,170),(540-1300,880-1300),m)
        return c.convert('RGBA')

    def put(self,c,name,cx,cy,w,ang=0,s=1.0,mh=None):
        if s<=.03: return
        a=self.p[name]; k=w/a.width
        if mh: k=min(k,mh/a.height)
        key=(name,round(k,4))
        if key not in self.cache: self.cache[key]=a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS)
        a=self.cache[key]
        if s!=1: a=a.resize((max(1,int(a.width*s)),max(1,int(a.height*s))),Image.BICUBIC)
        if ang: a=a.rotate(ang,expand=True,resample=Image.BICUBIC)
        sh=Image.new('RGBA',a.size,(0,20,8,0)); sh.putalpha(a.getchannel('A').point(lambda v:v*110//255))
        big=Image.new('RGBA',(a.width+80,a.height+80),(0,0,0,0)); big.paste(sh,(40,40),sh)
        big=big.filter(ImageFilter.BoxBlur(16))
        c.paste(big,(int(cx-big.width/2),int(cy-big.height/2+26)),big)
        c.paste(a,(int(cx-a.width/2),int(cy-a.height/2)),a)

    def chip(self,c,text,cx,cy,size,s=1.0,fill=YEL,ink=DARK,ang=0):
        if s<=.05: return
        f=R.font('Black',size)
        while f.getlength(text)>940: size-=2; f=R.font('Black',size)
        w,h=int(f.getlength(text))+80,int(size*1.7)
        b=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(b)
        d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=fill,outline=WHITE,width=5)
        d.text((w/2,h/2),text,font=f,fill=ink,anchor='mm')
        if s!=1: b=b.resize((max(1,int(w*s)),max(1,int(h*s))),Image.BICUBIC)
        if ang: b=b.rotate(ang,expand=True,resample=Image.BICUBIC)
        c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))

    def step(self,c,num,kz,ru,y,t,at):
        e=ease(t,at)
        if e<=0: return
        x=int(50+(1-e)*1100); d=ImageDraw.Draw(c)
        d.rounded_rectangle((x,y,x+980,y+200),44,fill=WHITE,outline=GOLD,width=5)
        r=68*pop(t,at+.15)
        d.ellipse((x+105-r,y+100-r,x+105+r,y+100+r),fill=YEL)
        d.text((x+105,y+100),num,font=R.font('Black',72),fill=DARK,anchor='mm')
        d.text((x+205,y+68),kz,font=self.fit(d,kz,'Black',50,745),fill=DARK,anchor='lm')
        d.text((x+205,y+140),ru,font=self.fit(d,ru,'SemiBold',34,745),fill=(90,105,95),anchor='lm')

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; L=self.durs[k]; bob=lambda i:12*math.sin(t*2.4+i*1.7)
        c={0:lambda:self.back(t),1:lambda:self.back(t),2:lambda:self.dimmed('trays',lt,.68),
           3:lambda:self.dimmed('meat',lt%2.6,.74),4:lambda:self.video('snow',lt,.15),5:lambda:self.video('snow',lt+2,.65),
           6:lambda:self.back(t)}[k]()
        if k==6:
            part=L*.6/3
            if lt<part*3: j=int(lt/part); c=self.video(('road','truck','camp')[j],lt-j*part)
        if k==0:
            self.window(c,'spoon',lt)
            self.chip(c,'ДАЙЫН ТАҒАМ!',540,380,92,.7+.3*pop(lt,0),ang=-4)
            for i,(n,x,w,a) in enumerate((('tomyam',270,420,-7),('kazan',830,330,7))):
                self.put(c,n,x,1350+bob(i),w,a,pop(lt,.5+i*.3))
        elif k==1:
            # суп наливают → соус крупно → полка с лотками → ассортимент
            marks=(0,.8,2.6,4.0,L); j=max(i for i in range(4) if marks[i]<=lt); jt=lt-marks[j]
            n,kz=(('pour','Сорпа'),('meat','Екінші тағам'),('trays','Түрлері көп'),('stacks','KazFood, 350 г'))[j]
            self.window(c,n,jt)
            self.chip(c,kz,540,1370,60,pop(jt,.08),ang=-3)
        elif k==2:
            self.put(c,'tomyam',540,700+bob(0),1000,-3+2*math.sin(t),.75+.25*pop(lt,0))
            for i,(text,y,fill,ink) in enumerate((('24 АЙ САҚТАЛАДЫ · 24 МЕСЯЦА',1070,YEL,DARK),('121 °C СТЕРИЛИЗАЦИЯ',1180,YEL,DARK),('КОНСЕРВАНТСЫЗ',1290,WHITE,DARK),('ТОҢАЗЫТҚЫШСЫЗ',1400,WHITE,DARK))):
                self.chip(c,text,540,y,50,pop(lt,.3+i*.4),fill,ink,ang=(-2,2,-1,2)[i])
        elif k==3:
            self.step(c,'1','Ыдысқа салып: микротолқынды пеш','Выложить в посуду: микроволновка 1–2 мин',370,lt,.2)
            self.step(c,'2','немесе плита: 3–5 минут','или на плите 3–5 минут',600,lt,1.2)
            self.step(c,'3','немесе ыстық суға: 10–12 минут','или закрытый пакет в горячую воду 10–12 мин',830,lt,2.4)
            self.chip(c,'Пакетті СВЧ-ға салмаңыз!',540,1150,48,pop(lt,3.4),RED,WHITE)
            self.put(c,'rassolnik',540,1365+bob(0),460,0,pop(lt,.6),mh=340)
        elif k==4:
            self.put(c,'kazan',540,860+bob(0),880,4*(1-ease(lt,0,.5))-2,.55+.45*pop(lt,0))
            d=ImageDraw.Draw(c)
            for i in range(3):   # пар
                pts=[(330+i*210+26*math.sin(y/34+t*6+i),y) for y in range(260,410,8)]
                if lt>.4+i*.15: d.line(pts,fill=(235,255,240),width=14,joint='curve')
            self.chip(c,'ӨЗІ ЖЫЛИДЫ · ГРЕЕТ САМ',540,1370,54,pop(lt,.8))
        elif k==5:
            self.step(c,'1','Жылытқыш пакетті үлкен лотокқа','Греющий пакет — в большой лоток',370,lt,.15)
            self.step(c,'2','250–300 мл суық су құйыңыз','Залить 250–300 мл холодной воды',600,lt,.9)
            self.step(c,'3','Асты салып, жабыңыз','Еда в среднем лотке, закрыть. Отверстие для пара открыто',830,lt,1.7)
            self.step(c,'4','12–15 минут — дайын!','Осторожно: горячий пар',1060,lt,2.5)
            self.put(c,'kazan',250,1385+bob(0),280,-6,pop(lt,.4),mh=220)
            self.chip(c,'4320 ₸',750,1345,96,pop(lt,3.2),ang=-4)
            self.chip(c,'Қазан кебаб, 350 г',750,1470,38,pop(lt,3.4),WHITE)
        else:
            if lt<L*.6:
                j=int(lt/(L*.2))
                self.chip(c,('ЖОЛҒА','ЖҰМЫСҚА','ВАХТАҒА')[j],540,420,90,pop(lt-j*L*.2,.05),ang=-3)
                self.put(c,('tomyam','kazan','rassolnik')[j],540,1210+bob(j),560,(-6,6,-4)[j],pop(lt-j*L*.2,.15),mh=480)
            else:
                st=lt-L*.6
                for i,(n,x,y,w,a) in enumerate((('tomyam',320,560,560,-6),('rassolnik',790,660,470,7),('kazan',320,990,470,6),('sorpa',780,1040,500,-7))):
                    self.put(c,n,x,y+bob(i),w,a,pop(st,i*.08))
                self.chip(c,'БІЗДЕ БАР · БЕРИТЕ У НАС!',540,1390,54,pop(st,.4)*(1+.03*math.sin(t*7)))
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill=WHITE,anchor='mm')
        dr.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,SCENES[k][0],SCENES[k][1],(1-ease(lt,0,.3))*40)
        if k and lt<.28:   # переход: жёлтая шторка
            x=int(-400+lt/.28*1900); dr.polygon([(x,0),(x+260,0),(x+20,H),(x-240,H)],fill=YEL)
        return c.convert('RGB')

if __name__=='__main__':
    os.makedirs(WORK,exist_ok=True)
    sheet='sheet' in sys.argv
    v=Ad(not sheet)
    if sheet:
        n=len(v.durs); g=Image.new('RGB',(360*4,640*2))
        for k in range(n): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.92)).resize((360,640)),((k%4)*360,(k//4)*640))
        g.save(f'{WORK}/sheet.jpg'); sys.exit()
    v.audio(f'{WORK}/mix.wav')
    out=os.path.join(ROOT,'output/zhumahan/dayyn-tagam-kazfood.mp4'); os.makedirs(os.path.dirname(out),exist_ok=True)
    rate=int(min(3500,14*8*1024/v.dur-160))
    R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
    print(f'{out} {v.dur:.1f} с {os.path.getsize(out)/1e6:.1f} МБ')
