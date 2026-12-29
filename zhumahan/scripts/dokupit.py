# Напоминалка «что докупить к Новому году» 4:5. Запуск из корня: python3 zhumahan/scripts/dokupit.py
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H=1080,1350;GOLD=(255,212,90);DARK=(5,56,30)
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-500)/900,0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array((5,56,30))*d).astype(np.uint8));D=ImageDraw.Draw(c)
for px,py,r in np.random.default_rng(7).random((150,3)):
    D.ellipse((px*W-1-3*r,py*H-1-3*r,px*W+1+3*r,py*H+1+3*r),fill=(255,235,215))
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(cy,t,weight,size,fill,mw=980):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=3,stroke_fill=(3,40,20))
text(95,'Ұмытып кетпеңіз!','Black',88,GOLD)
text(175,'Не забудьте докупить к Новому году','SemiBold',40,'white')
items=[('Майонез, қаймақ','Майонез, сметана'),('Жасыл бұршақ, жүгері','Горошек, кукуруза'),
 ('Жұмыртқа','Яйца'),('Нан, таба нан','Хлеб, лепёшки'),('Аскөк, лимон','Зелень, лимоны'),
 ('Шырын, лимонад','Соки, лимонад'),('Майлық, бір реттік ыдыс','Салфетки, одноразовая посуда'),
 ('Майшам, батарейка','Свечи, батарейки')]
for i,(kz,ru) in enumerate(items):
    t=225+i*112
    D.rounded_rectangle((60,t,1020,t+98),26,fill='white',outline=GOLD,width=4)
    D.ellipse((88,t+19,148,t+79),fill=(27,138,68))
    D.line((103,t+50,114,t+61,134,t+37),fill='white',width=8,joint='curve')
    D.text((178,t+36),kz,font=F('ExtraBold',42),fill=DARK,anchor='lm')
    D.text((178,t+75),ru,font=F('Medium',27),fill=(70,100,82),anchor='lm')
text(1155,'Жаңа жылыңызбен!','Black',60,'white')
D.rounded_rectangle((90,1205,990,1305),50,fill=GOLD)
D.text((540,1255),'«Жұмахан» супермаркеті',font=F('Black',52),fill=DARK,anchor='mm')
c.save('output/zhumahan/umytpanyz.jpg',quality=92)
