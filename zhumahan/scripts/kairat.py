# Фото-поздравление от Қайрата (қаз + рус). Из корня: python3 zhumahan/scripts/kairat.py
# Фон (нейросеть): work/zhumahan-otkrytka/bg_blue.jpg
import math, numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1152,2048
WHITE,GOLD,LINE=(255,255,255),(255,214,110),(222,176,72)
def F(s,n=''): return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed{'-'+n if n else ''}.ttf",s)
a=np.array(Image.open('work/zhumahan-otkrytka/bg_blue.jpg').convert('HSV'))
h=a[...,0].astype(int); blue=(h>=120)&(h<=200)  # синий фон перекрашиваем в зелёный
a[...,0][blue]=102
a[...,2][blue]=np.minimum(a[...,2][blue].astype(float)*1.05,255).astype(np.uint8)
c=Image.fromarray(a,'HSV').convert('RGBA'); D=ImageDraw.Draw(c)
def T(y,t,size,fill=WHITE,style='',mw=800):
    while F(size,style).getlength(t)>mw: size-=2
    D.text((W/2,y),t,font=F(size,style),fill=fill,anchor='mm',stroke_width=2,stroke_fill=(2,30,16))
def rule(y):
    D.line((340,y,540,y),fill=LINE,width=3); D.line((612,y,812,y),fill=LINE,width=3)
    for k in range(6):
        a=k*math.pi/3; D.line((576,y,576+20*math.cos(a),y+20*math.sin(a)),fill=LINE,width=4)
# 2027 золотым градиентом
m=Image.new('L',(W,300)); ImageDraw.Draw(m).text((W/2,150),'2027',font=F(250,'Bold'),fill=255,anchor='mm')
ys=np.arange(300)
rgb=np.stack([np.interp(ys,[60,130,170,240],v) for v in ((255,240,180,255),(240,205,140,215),(180,100,40,120))],1)
g=Image.fromarray(np.repeat(rgb[:,None,:],W,1).astype(np.uint8)).convert('RGBA'); g.putalpha(m)
c.alpha_composite(g,(0,100))
CREAM,GREEN,RED=(255,249,232),(10,86,44),(170,24,34)
D.rounded_rectangle((105,400,1047,1650),46,fill=CREAM,outline=LINE,width=8)
D.rounded_rectangle((123,418,1029,1632),34,outline=LINE,width=2)
def P(y,t,size,fill=GREEN,style='',mw=850):
    while F(size,style).getlength(t)>mw: size-=2
    D.text((W/2,y),t,font=F(size,style),fill=fill,anchor='mm')
P(490,'Жаңа 2027 жылмен',52,GREEN,'Bold'); P(556,'құттықтаймын!',52,GREEN,'Bold')
y=660
for l in ['Жаңа жыл отбасыңызға амандық,','шаңырағыңызға береке,','ісіңізге сәттілік әкелсін!','Денсаулығыңыз мықты,','көңіліңіз көтеріңкі болсын!']:
    P(y,l,44); y+=66
P(y+30,'ЖАҢА ЖЫЛ ҚҰТТЫ БОЛСЫН!',56,RED,'Bold'); y+=122
rule(y); y+=86
P(y,'Поздравляю с Новым 2027 годом!',46,GREEN,'Bold'); y+=88
for l in ['Пусть он принесёт в ваш дом','мир и достаток, в дела — удачу,','а вашим близким — крепкое здоровье','и много радости!']:
    P(y,l,42); y+=66
P(y+40,'С НОВЫМ ГОДОМ!',56,RED,'Bold')
print('низ панели',y+62)
T(1725,'Құрметпен,',50,WHITE,'BoldItalic',540); T(1815,'Қайрат Амантайұлы',60,GOLD,'BoldItalic',560)
c.convert('RGB').save('output/zhumahan/kairat-qurmetpen-2027.jpg',quality=93)
