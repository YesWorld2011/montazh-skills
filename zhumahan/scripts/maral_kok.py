# Фото-поздравление «Құрметпен, Марал» на тёмно-синем фоне. Из корня: python3 zhumahan/scripts/maral_kok.py
# Фон (нейросеть): work/zhumahan-otkrytka/bg_blue.jpg
import math, numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1152,2048
WHITE,GOLD,LINE=(255,255,255),(255,214,110),(222,176,72)
def F(s,n=''): return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed{'-'+n if n else ''}.ttf",s)
c=Image.open('work/zhumahan-otkrytka/bg_blue.jpg').convert('RGBA'); D=ImageDraw.Draw(c)
def T(y,t,size,fill=WHITE,style='',mw=800):
    while F(size,style).getlength(t)>mw: size-=2
    D.text((W/2,y),t,font=F(size,style),fill=fill,anchor='mm',stroke_width=2,stroke_fill=(3,14,40))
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
T(440,'Жаңа жыл құтты болсын!',66,GOLD,'Bold',700)
y=525
for lines,col,st in [
    (['Жаңа жыл – жаңа үміт,','жаңа мүмкіндік, жаңа бақыт!'],WHITE,''),
    (['Әр күніміз қуанышқа,','әр шаңырақ шаттыққа,','әр бастамамыз сәттілікке толы болсын!'],WHITE,''),
    (['Отбасыңызға амандық, зор денсаулық,','бақыт, құт-береке мен молшылық','тілеймін!'],WHITE,''),
    (['Жаңа жыл игі','бастамаларымен келіп,','барша арман-тілектеріңіз','орындалсын!'],GOLD,'Bold')]:
    rule(y); y+=64
    for l in lines: T(y,l,44,col,st); y+=56
    y+=12
rule(y); y+=90
T(y,'Құрметпен,',52,WHITE,'BoldItalic',560); T(y+84,'Марал Серікқұлқызы',60,GOLD,'BoldItalic',600)
print('низ',y+120)
c.convert('RGB').save('output/zhumahan/maral-qurmetpen-2027.jpg',quality=93)
