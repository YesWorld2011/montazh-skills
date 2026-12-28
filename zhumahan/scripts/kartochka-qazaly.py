#!/usr/bin/env python3
"""Карточка казалинских конфет: кадры из видео пользователя. Запуск из корня репозитория."""
import subprocess,io
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter
W,H=1440,2360
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def frame(t):
    b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i','input/qazaly/v.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-'])
    return Image.open(io.BytesIO(b)).convert('RGB')
ITEMS=[(2.5,(40,540,540,940),'Қызыл','малиновые'),(6.0,(20,360,556,920),'Қызғылт сары','оранжевые'),
 (4.0,(20,360,556,900),'Ақ','белые'),(7.5,(20,360,556,820),'Ала','полосатые'),
 (9.0,(20,360,556,960),'Қоңырқай','бежевые'),(11.0,(20,360,556,960),'Сары','жёлтые')]
c=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(c)
def t(y,s,w,size,fill):
    while d.textlength(s,font=font(w,size))>W-60: size-=2
    d.text((W/2,y),s,font=font(w,size),fill=fill,anchor='mm')
t(70,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',64,'white')
t(175,'Қазалы кәмпиті — 7 түрі бар','Black',92,(255,218,90))
t(260,'Казалинские конфеты · история больше 50 лет','SemiBold',46,'white')
for i,(sec,box,kz,ru) in enumerate(ITEMS):
    x,y=16+(i%2)*712,320+(i//2)*620; cw,ph=696,500
    a=ImageOps.fit(frame(sec).crop(box),(cw,ph),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,80,2))
    m=Image.new('L',(cw,ph),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ph-1),32,fill=255)
    c.paste(a,(x,y),m); d.rounded_rectangle((x,y,x+cw-1,y+ph-1),32,outline=(240,200,90),width=5)
    d.text((x+cw/2,y+ph+38),kz,font=font('Black',54),fill=(255,218,90),anchor='mm')
    d.text((x+cw/2,y+ph+88),ru,font=font('SemiBold',34),fill='white',anchor='mm')
t(2240,'Дәмдері: жалбыз · барбарис · саломка · лимон','Black',46,'white')
t(2305,'апельсин · дюшес және басқалары','Black',46,'white')
c.save('output/zhumahan/foto-qazaly-kampiti.jpg',quality=90)
