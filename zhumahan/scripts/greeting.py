# Новогодняя открытка 4:5. Запуск из корня репозитория: python3 zhumahan/scripts/greeting.py
import numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageEnhance
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H=1080,1350;GOLD=(255,212,90)
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-500)/900,0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array((5,56,30))*d).astype(np.uint8));D=ImageDraw.Draw(c)
rng=np.random.default_rng(7)
for px,py,r in rng.random((150,3)):
    D.ellipse((px*W-1-3*r,py*H-1-3*r,px*W+1+3*r,py*H+1+3*r),fill=(255,235,215))
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(cy,t,weight,size,fill,mw=980):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=3,stroke_fill=(3,40,20))
text(80,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',48,'white')
def photo(name,box,cx=.5,cy=.5):
    w,h=box[2]-box[0],box[3]-box[1]
    a=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/{name}')).convert('RGB')
    a=ImageEnhance.Brightness(ImageOps.fit(a,(w,h),Image.LANCZOS,centering=(cx,cy))).enhance(1.08)
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),28,fill=255)
    D.rounded_rectangle((box[0]-5,box[1]-5,box[2]+5,box[3]+5),32,fill=GOLD)
    c.paste(a,box[:2],m)
photo('20261224_100128.jpg',(45,135,1035,765),cy=.3)
photo('20261224_100220.jpg',(45,785,365,1055),cy=.45)
photo('20261224_083528.jpg',(380,785,700,1055),cy=.45)
photo('20261224_100050.jpg',(715,785,1035,1055),cy=.45)
text(1130,'Жаңа жылыңызбен!','Black',84,GOLD)
text(1205,'Дастарханыңыз мол, отбасыңыз аман болсын!','SemiBold',36,'white')
text(1278,'С Новым 2027 годом! Достатка вашему дому','SemiBold',32,(255,230,200))
c.save('output/zhumahan/zhana-zhyl-quttyqtau.jpg',quality=90)
