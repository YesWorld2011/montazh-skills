# Прайс на муку, рожки и сахар. Запуск из корня: python3 zhumahan/scripts/pricelist.py
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H=1080,1620;GOLD=(255,212,90);DARK=(18,48,30);GREEN=(14,110,56);GREY=(105,125,112)
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-500)/1100,0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array((5,56,30))*d).astype(np.uint8));D=ImageDraw.Draw(c)
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(px,py,t,w,s,fill,anchor='mm'): D.text((px,py),t,font=F(w,s),fill=fill,anchor=anchor)
text(540,78,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',50,'white')
text(540,168,'Ұн мен қант бағасы','Black',80,GOLD)
text(540,238,'Цены на муку и сахар','SemiBold',40,'white')

C1,C2,RH=575,865,76   # центры колонок цен, высота строки
def block(top,title,head,rows):
    hh=150 if head else 84
    bottom=top+hh+RH*len(rows)+12
    D.rounded_rectangle((45,top,W-45,bottom),30,fill='white')
    D.rounded_rectangle((45,top,W-45,top+84),30,fill=GOLD);D.rectangle((45,top+50,W-45,top+84),fill=GOLD)
    text(80,top+43,title,'Black',44,DARK,'lm')
    if head:
        for px,(kz,ru) in zip((C1,C2),head):
            text(px,top+107,kz,'Bold',30,GREEN);text(px,top+137,ru,'Medium',24,GREY)
    yy=top+hh
    for i,(name,*prices) in enumerate(rows):
        if i%2==0: D.rectangle((55,yy,W-55,yy+RH),fill=(234,245,237))
        text(80,yy+RH//2,name,'Bold',38,DARK,'lm')
        for px,p in zip((C1,C2) if head else (C2,),prices): text(px,yy+RH//2,p+' ₸','Black',46,DARK)
        yy+=RH
    return bottom+22
grades=[('Жоғарғы сорт','высший сорт'),('Бірінші сорт','первый сорт')]
t=block(285,'Ұн · Мука «Ақ-Ниет»',grades,[('25 кг','5 950','4 550'),('10 кг','2 700','2 200'),('5 кг','1 480','1 150'),('2 кг','680','520')])
t=block(t,'Ұн · Мука «Элит»',grades,[('25 кг','6 100','4 550'),('10 кг','2 650','1 955')])
t=block(t,'Қант · Сахар',None,[('5 кг','2 500'),('10 кг','5 000'),('25 кг','9 975')])
D.rounded_rectangle((45,t,W-45,t+100),30,fill='white')
text(80,t+34,'Рожки «Ақ-Ниет», 5 кг','Bold',38,DARK,'lm')
text(80,t+74,'2-сорт · 2 сорт','Medium',26,GREY,'lm')
text(C2,t+50,'1 250 ₸','Black',46,DARK)
assert t+100<H-25,t
c.save('output/zhumahan/prais-un-qant.jpg',quality=92)
