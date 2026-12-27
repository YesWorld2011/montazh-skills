# Новогодняя карточка «Режим работы» 4:5. Запуск из корня репозитория: python3 zhumahan/scripts/hours.py
import math,random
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
def flake(px,py,r,fill=(215,238,225),w=2):
    for k in range(6):
        a=math.radians(k*60);ex,ey=px+r*math.cos(a),py+r*math.sin(a)
        line((px,py),(ex,ey),w,fill)
        mx,my=px+r*.6*math.cos(a),py+r*.6*math.sin(a)
        for t in (-.8,.8): line((mx,my),(mx+r*.3*math.cos(a+t),my+r*.3*math.sin(a+t)),w,fill)
rnd=random.Random(5)
for _ in range(230): dot(rnd.uniform(25,W-25),rnd.uniform(25,H-25),rnd.uniform(1,4),fill=(200,232,212))
for px,py,r in ((110,480,34),(970,540,26),(195,620,18),(900,300,20),(215,300,26),(985,650,16),(85,655,14),(865,450,30)): flake(px,py,r)
box((18,18,W-18,H-18),36,outline=GOLD,width=5)
text(540,188,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,WHITE)
# часы, стрелки на 8:00
cx,cy,R=540,400,145
dot(cx,cy,R+18,fill=GOLD);dot(cx,cy,R,fill=WHITE)
def at(h,r): a=math.radians(h*30-90);return (cx+r*math.cos(a),cy+r*math.sin(a))
for h in range(1,13):
    line(at(h,R-22),at(h,R-10),5,DARK); text(*at(h,R-44),str(h),'Bold',27,DARK,stroke=0)
line((cx,cy),at(8,62),16,DARK);line((cx,cy),at(12,74),10,DARK);dot(cx,cy,15,fill=GOLD)
text(540,605,'Жұмыс уақыты','Black',76,WHITE)
text(540,665,'Режим работы','SemiBold',40,(255,230,200))
box((60,705,1020,890),60,fill=GOLD)
text(540,798,'8:00 – 21:00','Black',156,DARK,mw=890,stroke=0)
for top,kz,ru in ((915,'Түскі үзіліссіз','Без обеда'),(1055,'Демалыссыз','Без выходных')):
    box((60,top,1020,top+122),40,fill=WHITE,outline=GOLD,width=4)
    dot(135,top+61,38,fill=(24,138,68))
    line((117,top+62),(130,top+76),9,WHITE);line((130,top+76),(155,top+47),9,WHITE)
    text(575,top+44,kz,'Black',58,DARK,mw=780,stroke=0)
    text(575,top+96,ru,'SemiBold',32,(70,100,82),stroke=0)
text(540,1228,'Жаңа жылыңызбен!','Black',62,GOLD)
text(540,1291,'С Новым 2027 годом!','Bold',34,WHITE)
# еловые ветки по верхним углам
def branch(x0,y0,ang,L):
    a=math.radians(ang);ex,ey=x0+L*math.cos(a),y0+L*math.sin(a)
    line((x0,y0),(ex,ey),7,(70,52,30))
    for i in range(4,int(L),6):
        px,py=x0+i*math.cos(a),y0+i*math.sin(a);n=62*(1-i/L)+22
        for side in (-1,1):
            b=a+side*math.radians(rnd.uniform(35,70));q=n*rnd.uniform(.7,1.1)
            line((px,py),(px+q*math.cos(b),py+q*math.sin(b)),3,rnd.choice([(58,168,88),(34,128,66),(96,190,112),(22,100,52)]))
for ang,L in ((8,300),(40,210),(80,200)): branch(0,8,ang,L)
for ang,L in ((172,300),(140,210),(100,200)): branch(W,8,ang,L)
# гирлянда
prev=None
for i in range(0,101):
    t=i/100;px=150+780*t;py=42+52*math.sin(math.pi*t*3)**2
    if prev: line(prev,(px,py),3,(10,45,25))
    prev=(px,py)
    if i%6==3:
        col=[(255,214,70),(255,255,255),(120,205,255),(255,150,90)][(i//6)%4]
        for r in (17,13): dot(px,py+13,r,outline=col,width=1)
        dot(px,py+13,9,fill=col)
def ball(px,py,r,top,base,light):
    line((px,top),(px,py-r),3,(230,200,110))
    box((px-10,py-r-12,px+10,py-r+6),4,fill=(214,170,60))
    for k in range(12):
        f=k/11;rr=r*(1-.72*f)
        dot(px-r*.3*f,py-r*.3*f,rr,fill=tuple(int(u+(v-u)*f) for u,v in zip(base,light)))
G=((196,142,30),(255,240,180));V=((150,165,178),(255,255,255));RD=((168,28,36),(255,150,140))
ball(95,315,46,90,*G);ball(178,248,30,70,*RD);ball(985,330,46,90,*RD);ball(900,248,30,70,*V)
# сугробы и подарки
def gift(px,py,w,h,col,rib):
    box((px,py,px+w,py+h),8,fill=col);box((px+w/2-8,py,px+w/2+8,py+h),0,fill=rib)
    box((px-6,py-14,px+w+6,py+6),6,fill=col);box((px+w/2-8,py-14,px+w/2+8,py+6),0,fill=rib)
    for s_ in (-1,1): dot(px+w/2+s_*15,py-24,13,outline=rib,width=6)
gift(52,1232,82,68,(190,36,44),GOLD);gift(128,1262,56,44,(240,245,242),(190,36,44))
gift(944,1232,82,68,(214,170,60),WHITE);gift(894,1262,56,44,(190,36,44),GOLD)
for px,r in ((40,55),(130,42),(215,30),(865,30),(950,42),(1040,55)): dot(px,H+8,r,fill=(244,250,247))
box((0,H-22,W,H+10),0,fill=(244,250,247))
c.resize((W,H),Image.LANCZOS).save('output/zhumahan/zhumys-uaqyty-zhana-zhyl.jpg',quality=92)
