#!/usr/bin/env python3
"""Моушн-реклама «Детские каши Nestlé». Запуск из корня репозитория:
  python3 zhumahan/scripts/motion-botqa.py sheet   # лист кадров без озвучки
  python3 zhumahan/scripts/motion-botqa.py         # готовое видео"""
import os,sys,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'.claude/skills/zhumahan')
import render as R
W,H,FPS=R.W,R.H,R.FPS
A='zhumahan/assets/botqa/'
def shots(*n): return [{'file':A+x+'.png'} for x in n]
spec={'name':'botqa-motion','music':'calm','scenes':[
 {'kz':'Балаңызға қандай ботқа?','ru':'Какую кашу взять малышу?','voice':'[excited] Балаңызға қандай ботқа аласыз?','shots':shots('oat','buck','pear')},
 {'kz':'Дәмі әртүрлі','ru':'Гречневая, овсяная, с фруктами и тыквой','voice':'Нестле ботқалары: қарақұмық, сұлы, алма-банан, асқабақ.','shots':shots('buck','oat','apple','honey','pumpkin')},
 {'kz':'Жасына қарай','ru':'С 6, 8 и 9 месяцев','voice':'Алты, сегіз және тоғыз айдан бастап.','shots':shots('pear','straw','honey')},
 {'kz':'Бағасы','ru':'Каша Nestlé, пакет 200 г','voice':'Екі жүз грамдық ботқа — 1480 теңге.',
  'shots':[{'file':A+'oat.png','price':'1 480','source':'ценник'},{'file':A+'apple.png'},{'file':A+'pumpkin.png'}]},
 {'kz':'Қораптағы ботқалар да бар','ru':'Есть и каши в коробках','voice':'Қораптағы ботқалар да бар.','shots':shots('box','box2')},
 {'kz':'Келіңіздер!','ru':'Приходите за кашами для малышей','voice':'[excited] «Жұмахан» супермаркетіне келіңіздер!','shots':shots('box','oat','pear')},
]}
BG=[((255,190,60),(232,93,36)),((70,150,240),(22,52,140)),((80,185,120),(12,82,60)),((214,30,56),(100,6,30)),((250,184,40),(200,92,10)),((70,150,240),(22,52,140))]
# для каждой сцены: товар, центр x, низ y, высота, наклон, задержка
LAY=[   # ряды по общей нижней линии: пакеты стоят на полке
 [('oat',215,1400,440,-6,.15),('pear',865,1400,440,6,.3),('buck',540,1400,640,0,0)],
 [('buck',300,1030,500,-3,0),('oat',780,1030,500,3,.35),('apple',195,1610,410,-2,.7),('pumpkin',885,1610,410,2,1.2),('honey',540,1610,440,0,.95)],
 [('pear',195,1340,420,-3,.1),('straw',540,1340,420,0,.55),('honey',885,1340,420,3,1.0)],
 [('apple',215,1350,450,-5,.15),('pumpkin',865,1350,450,5,.25),('oat',540,1350,620,0,0)],
 [('box',300,1450,720,-3,0),('box2',780,1450,720,3,.25)],
 [('pear',190,1030,390,-5,.15),('pumpkin',890,1030,390,5,.25),('oat',540,1030,470,0,.05),('box',340,1600,500,-3,.35),('box2',740,1600,500,3,.45)],
]
def back(x):
    x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2

class Motion(R.Video):
    def __init__(self,*a):
        super().__init__(*a)
        self.img={n:Image.open(A+n+'.png').convert('RGBA') for sc in LAY for n,*_ in sc}
        self.sized={}; self.bgs=[]
        yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.hypot(xx-W/2,yy-800)/1200,0,1)[...,None]
        for c0,c1 in BG: self.bgs.append(Image.fromarray((np.array(c0)*(1-r)+np.array(c1)*r).astype(np.uint8)))
    def item(self,n,h):
        if (n,h) not in self.sized:
            a=self.img[n]; a=a.resize((int(a.width*h/a.height),h),Image.LANCZOS)
            p=Image.new('RGBA',(a.width+80,h+80)); sh=Image.new('RGBA',p.size)
            sh.paste((20,0,0,120),(52,58),a.getchannel('A'))
            p.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); p.alpha_composite(a,(40,40))
            self.sized[n,h]=p
        return self.sized[n,h]
    def shelf(self,c,y):
        sh=Image.new('RGBA',(W,110)); d=ImageDraw.Draw(sh)
        d.rounded_rectangle((50,24,W-50,82),20,fill=(40,0,0,90)); sh=sh.filter(ImageFilter.GaussianBlur(9))
        d=ImageDraw.Draw(sh); d.rounded_rectangle((40,8,W-40,58),18,fill=(255,255,255,255)); d.rectangle((58,44,W-58,50),fill=(240,200,90,255))
        c.alpha_composite(sh,(0,int(y)-12))
    def scene(self,k,lt,t):
        c=self.bgs[k].convert('RGBA')
        deco=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(deco)
        for i in range(14):                       # вращающиеся лучи
            a=t*.18+i*math.tau/14
            d.polygon([(540,900),(540+1800*math.cos(a),900+1800*math.sin(a)),(540+1800*math.cos(a+.2),900+1800*math.sin(a+.2))],fill=(255,255,255,20))
        for i in range(26):                       # летящие зёрна
            x=(i*397)%W+40*math.sin(t*1.3+i); y=(i*571-t*(70+i%5*25))%H
            g=Image.new('RGBA',(46,46)); ImageDraw.Draw(g).ellipse((13,2,33,44),fill=(255,232,160,150))
            deco.alpha_composite(g.rotate((t*60+i*47)%360),(int(x)%(W-46),int(y)%(H-46)))
        c.alpha_composite(deco)
        for j,(n,x,base,h,ang,delay) in enumerate(LAY[k]):
            if j==len(LAY[k])-1 or LAY[k][j+1][2]!=base: shelf=base
            else: shelf=None
            q=(lt-delay)/.55
            if q<=0: q=0
            e=back(q)
            if q==0:
                if shelf: self.shelf(c,shelf)
                continue
            p=self.item(n,h)
            sway=.8*math.sin(t*2.1+x)
            p=p.rotate(ang+sway+(1-e)*(25 if x>540 else -25),resample=Image.BICUBIC,expand=True)
            z=.3+.7*e
            p=p.resize((max(1,int(p.width*z)),max(1,int(p.height*z))),Image.BICUBIC)
            y=base-h/2+(1-e)*900-abs(7*math.sin(t*2.4+x*.01))+14
            c.alpha_composite(p,(int(x-p.width/2),int(y-p.height/2)))
            if shelf: self.shelf(c,shelf)
        return c
    def words(self,c,text,y,size,fill,lt,delay,mw=1000):
        dr=ImageDraw.Draw(c); f=R.font('Black',size)
        lines=self.wrap(dr,text,f,mw); i=0
        for line in lines:
            x=540-dr.textlength(line,font=f)/2
            for w in line.split():
                q=(lt-delay-i*.11)/.3; i+=1
                adv=dr.textlength(w+' ',font=f)
                if q>0: dr.text((x,y+(1-back(q))*90),w,font=f,fill=fill,stroke_width=6,stroke_fill=(45,8,12))
                x+=adv
            y+=int(size*1.12)
        return y
    def pill(self,c,text,cx,cy,size,bg,fg,q,ang=0):
        if q<=0: return
        f=R.font('Black',size); tw=int(f.getlength(text))+80; th=int(size*1.7)
        b=Image.new('RGBA',(tw,th)); d=ImageDraw.Draw(b)
        d.rounded_rectangle((0,0,tw-1,th-1),th//2,fill=bg,outline='white',width=5)
        d.text((tw/2,th/2),text,font=f,fill=fg,anchor='mm')
        z=max(.05,back(q))
        b=b.resize((int(tw*z),int(th*z)),Image.BICUBIC).rotate(ang,expand=True,resample=Image.BICUBIC)
        c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))
    def one(self,k,lt,t):
        sc=self.s['scenes'][k]; c=self.scene(k,lt,t)
        self.pill(c,'«ЖҰМАХАН» СУПЕРМАРКЕТІ',540,120,40,(196,22,40),'white',1)
        y=self.words(c,sc['kz'],215,86,(255,255,255),lt,0 if k else -1)
        self.words(c,sc['ru'],y+8,42,(255,234,150),lt,.25 if k else -1)
        if k==2:
            for i,(x,n,col) in enumerate(((195,'6+',(40,140,60)),(540,'8+',(230,120,10)),(885,'9+',(190,30,40)))):
                self.pill(c,n+' ай',x,1460,62,col,'white',(lt-.3-i*.45)/.4)
        if k==3: self.pill(c,'1 480 ₸',540,1590,150,(255,212,10),(35,10,15),(lt-.5)/.4,-4+1.5*math.sin(t*5))
        if k==5:
            self.pill(c,'«ЖҰМАХАН» СУПЕРМАРКЕТІ',540,1700,52,(196,22,40),'white',(lt-.7)/.4,2*math.sin(t*4))
            self.pill(c,'Қосымша тамақ жөнінде педиатрмен кеңесіңіз',540,1810,28,(255,255,255),(20,45,120),(lt-1.0)/.4)
            self.pill(c,'О прикорме посоветуйтесь с педиатром',540,1874,26,(255,255,255),(20,45,120),(lt-1.1)/.4)
        return c
    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; c=self.one(k,lt,t)
        if k and lt<.35:                          # переход: новая сцена раскрывается кругом
            e=1-(1-lt/.35)**3; r=int(60+1500*e)
            old=self.one(k-1,self.durs[k-1],t)
            m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse((540-r,960-r,540+r,960+r),fill=255)
            old.paste(c,(0,0),m); ImageDraw.Draw(old).ellipse((540-r,960-r,540+r,960+r),outline=(255,255,255),width=14)
            c=old
        return c.convert('RGB')

err,warn=R.check(spec)
for x in warn+err: print(x)
if err: sys.exit(1)
work='work/zhumahan-'+spec['name']; os.makedirs(work,exist_ok=True)
sheet='sheet' in sys.argv
v=Motion(spec,work,not sheet)
if sheet:
    g=Image.new('RGB',(450*len(v.durs),800))
    for k,d in enumerate(v.durs): g.paste(v.frame(float(v.starts[k]+d*.93)).resize((450,800)),(k*450,0))
    g.save(work+'/sheet.jpg'); print(v.durs); sys.exit()
print(v.durs,v.dur)
if v.dur>30: sys.exit('длиннее 30 с')
v.audio(work+'/mix.wav')
out='output/zhumahan/botqa-motion.mp4'
rate=int(min(3500,14*8*1024/v.dur-160))
R.encode(v,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23',
    '-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
v.frame(2.2).save(work+'/cover.jpg',quality=90)
print(out,os.path.getsize(out)/1e6,'МБ')
