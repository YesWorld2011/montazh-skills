# Объявление «сегодня до 22:00», 4:5. Запуск из корня репозитория: python3 zhumahan/scripts/today22.py
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H,GOLD=1080,1350,(255,212,90)
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-620)/900,0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array((5,56,30))*d).astype(np.uint8));D=ImageDraw.Draw(c)
for px,py,r in np.random.default_rng(5).random((120,3)):
    D.ellipse((px*W-1-3*r,py*H-1-3*r,px*W+1+3*r,py*H+1+3*r),fill=(255,235,215))
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(cy,t,weight,size,fill,mw=960):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=3,stroke_fill=(3,40,20))
text(120,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,'white')
text(330,'БҮГІН','Black',150,'white')
D.rounded_rectangle((70,440,1010,800),70,fill=(255,212,10),outline='white',width=8)
D.text((540,620),'22:00',font=F('Black',270),fill=(6,44,22),anchor='mm')
text(885,'-ге дейін жұмыс істейміз!','Black',72,GOLD)
text(990,'Келіңіздер, күтеміз!','Bold',56,'white')
D.line((240,1085,840,1085),fill=GOLD,width=4)
text(1160,'Сегодня работаем до 22:00','Bold',56,'white')
text(1240,'Ждём вас!','SemiBold',42,(255,230,170))
c.save('output/zhumahan/bugin-22.jpg',quality=92)
