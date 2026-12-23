from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
S=2160;C=S/2;GOLD=(255,208,70)
def make(top,name,out,prev,city='ҚАЛБАТАУ'):
    y,x=np.mgrid[0:S,0:S];d=np.clip(np.hypot(x-C,y-C*.75)/(S*.62),0,1)[...,None]
    im=Image.fromarray((np.array((232,30,48))*(1-d)+np.array((128,4,24))*d).astype(np.uint8));D=ImageDraw.Draw(im)
    D.ellipse((60,60,S-60,S-60),outline=GOLD,width=26);D.ellipse((112,112,S-112,S-112),outline=(255,255,255),width=8)
    # тележка
    X,Y=C-20,520
    D.line([(X-300,Y-190),(X-190,Y-190),(X-95,Y+120),(X+205,Y+120)],fill='white',width=44,joint='curve')
    D.polygon([(X-150,Y-110),(X+290,Y-110),(X+220,Y+55),(X-100,Y+55)],fill=GOLD)
    for wx in (X-55,X+165): D.ellipse((wx-48,Y+165,wx+48,Y+261),fill='white')
    def fit(t,w,s):
        while F('Black',s).getlength(t)>w: s-=4
        return F('Black',s)
    f=fit(name,1760,460);D.text((C,1185),name,font=f,fill='white',anchor='mm',stroke_width=4,stroke_fill='white')
    D.text((C,1490),top,font=fit(top,1400,190),fill=GOLD,anchor='mm')
    D.rounded_rectangle((C-200,1630,C+200,1646),8,fill=(255,255,255))
    D.text((C,1785),city,font=F('Bold',120),fill='white',anchor='mm')
    im=im.resize((1080,1080),Image.LANCZOS);im.save(out,quality=95)
    m=Image.new('L',(S,S),0);ImageDraw.Draw(m).ellipse((0,0,S-1,S-1),fill=255)
    c=Image.new('RGB',(1080,1080),(12,18,22));c.paste(im,(0,0),m.resize((1080,1080),Image.LANCZOS));c.resize((540,540)).save(prev)
    return c
a=make('СУПЕРМАРКЕТ','ЖУМАХАН','output/zhumahan/avatar-ru.jpg','work/zhumahan-ava/a.png','КАЛБАТАУ')
b=make('СУПЕРМАРКЕТІ','ЖҰМАХАН','output/zhumahan/avatar-kz.jpg','work/zhumahan-ava/b.png')
g=Image.new('RGB',(1300,540),(12,18,22));g.paste(a.resize((540,540)),(0,0));g.paste(b.resize((540,540)),(580,0));g.paste(a.resize((96,96)),(1160,220));g.save('work/zhumahan-ava/sheet.png')
