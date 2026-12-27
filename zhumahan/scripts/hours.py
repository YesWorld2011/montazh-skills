# Карточка «Режим работы» 4:5. Запуск из корня репозитория: python3 zhumahan/scripts/hours.py
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
S=2;W,H=1080,1350;GOLD=(255,212,90);WHITE=(255,255,255);DARK=(5,56,30)
y,x=np.mgrid[0:H*S,0:W*S];d=np.clip(np.hypot(x-540*S,y-480*S)/(900*S),0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array(DARK)*d).astype(np.uint8));D=ImageDraw.Draw(c)
def box(b,r,**k):
    if 'width' in k: k['width']*=S
    D.rounded_rectangle([v*S for v in b],r*S,**k)
def text(cx,cy,t,weight,size,fill,mw=960,stroke=3):
    while F(weight,size*S).getlength(t)>mw*S: size-=2
    D.text((cx*S,cy*S),t,font=F(weight,size*S),fill=fill,anchor='mm',stroke_width=stroke*S,stroke_fill=(3,40,20))
def dot(cx,cy,r,**k):
    if 'width' in k: k['width']*=S
    D.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],**k)
def line(a,b,w,fill):
    D.line([a[0]*S,a[1]*S,b[0]*S,b[1]*S],fill=fill,width=w*S)
    for p in (a,b): dot(*p,w/2,fill=fill)
box((18,18,W-18,H-18),36,outline=GOLD,width=5)
text(540,90,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,WHITE)
# часы, стрелки на 8:00
cx,cy,R=540,335,175
dot(cx,cy,R+18,fill=GOLD);dot(cx,cy,R,fill=WHITE)
def at(h,r): a=math.radians(h*30-90);return (cx+r*math.cos(a),cy+r*math.sin(a))
for h in range(1,13):
    line(at(h,R-22),at(h,R-10),5,DARK); text(*at(h,R-52),str(h),'Bold',30,DARK,stroke=0)
line((cx,cy),at(8,78),16,DARK);line((cx,cy),at(12,95),10,DARK);dot(cx,cy,15,fill=GOLD)
text(540,580,'Жұмыс уақыты','Black',80,WHITE)
text(540,645,'Режим работы','SemiBold',40,(255,230,200))
box((60,695,1020,900),60,fill=GOLD)
text(540,798,'8:00 – 21:00','Black',164,DARK,mw=890,stroke=0)
for top,kz,ru in ((940,'Түскі үзіліссіз','Без обеда'),(1095,'Демалыссыз','Без выходных')):
    box((60,top,1020,top+135),40,fill=WHITE,outline=GOLD,width=4)
    dot(135,top+67,38,fill=(24,138,68))
    line((117,top+68),(130,top+82),9,WHITE);line((130,top+82),(155,top+53),9,WHITE)
    text(575,top+50,kz,'Black',58,DARK,mw=780,stroke=0)
    text(575,top+105,ru,'SemiBold',32,(70,100,82),stroke=0)
text(540,1285,'Келіңіздер, күтеміз!  •  Ждём вас!','Bold',38,GOLD)
c.resize((W,H),Image.LANCZOS).save('output/zhumahan/zhumys-uaqyty.jpg',quality=92)
