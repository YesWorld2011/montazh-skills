#!/usr/bin/env python3
"""Фото-пост «Жеміс себеттері»: вырезанная корзина на праздничном фоне.
python3 zhumahan/scripts/korzina-post.py <фото> <выход.jpg>   (нужен rembg)"""
import sys,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance
from rembg import remove,new_session
from scipy import ndimage
W,H=1080,1350
src=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); src.thumbnail((2200,2200))
cut=remove(src,session=new_session('isnet-general-use'),post_process_mask=True)
al=cut.getchannel('A').point(lambda v:0 if v<90 else v).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
# убрать мелкие крошки фона вокруг и закрыть точечные дырки на фруктах
m=np.array(al); lab,n=ndimage.label(m>40); size=np.bincount(lab.ravel())
m[(lab>0)&(size[lab]<3000)]=0
holes,n=ndimage.label(m<=128); size=np.bincount(holes.ravel())
m[(holes>0)&(size[holes]<900)]=255
al=Image.fromarray(m).filter(ImageFilter.GaussianBlur(.6))
rgb=cut.convert('RGB')
# сочные цвета: насыщенность, объём и резкость — сами фрукты не меняются
rgb=ImageEnhance.Color(rgb).enhance(1.2)
rgb=ImageEnhance.Contrast(rgb).enhance(1.04)
rgb=rgb.filter(ImageFilter.UnsharpMask(radius=14,percent=15,threshold=2)).filter(ImageFilter.UnsharpMask(radius=2,percent=35,threshold=2))
fr=rgb.convert('RGBA'); fr.putalpha(al); fr=fr.crop(al.getbbox())
k=min(990/fr.width,930/fr.height); fr=fr.resize((int(fr.width*k),int(fr.height*k)),Image.LANCZOS)
# фон: тёплое свечение, огоньки, деревянный стол
yy,xx=np.mgrid[0:H,0:W].astype(float)
g=np.clip(1-np.hypot((xx-540)/760,(yy-720)/760),0,1)[...,None]
bg=np.array((48,6,14.))+g*(np.array((190,70,40.))-np.array((48,6,14.)))
rng=np.random.default_rng(7)
T=1130
grain=np.repeat(rng.normal(0,1,(H-T,W//40+1)),40,1)[:,:W]
rows=rng.normal(0,1,(H-T,1))
wood=np.array((112,62,32.))+rows[...,None]*7+grain[...,None]*4
wood*=np.linspace(1.12,.55,H-T)[:,None,None]
bg[T:]=wood
bg=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert('RGBA')
bok=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(bok)
for _ in range(90):
    x,y,r=rng.uniform(0,W),rng.uniform(200,T-150),rng.uniform(8,34)
    d.ellipse((x-r,y-r,x+r,y+r),fill=(255,int(rng.uniform(170,225)),90,int(rng.uniform(30,90))))
bg.alpha_composite(bok.filter(ImageFilter.GaussianBlur(6)))
x,y=(W-fr.width)//2,1225-fr.height
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((x+40,1165,x+fr.width-40,1260),fill=190)
bg.paste((20,4,4),(0,0),sh.filter(ImageFilter.GaussianBlur(22)))
bg.alpha_composite(fr,(x,y))
d=ImageDraw.Draw(bg)
F=lambda w,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
d.rounded_rectangle((250,34,830,176),55,fill=(196,22,40),outline=(240,200,90),width=4)
d.text((540,82),'«ЖҰМАХАН»',font=F('Black',56),fill='white',anchor='mm')
d.text((540,140),'СУПЕРМАРКЕТІ',font=F('SemiBold',34),fill=(255,230,170),anchor='mm')
d.text((540,245),'Жеміс себеттері',font=F('Black',94),fill=(255,218,90),anchor='mm',stroke_width=4,stroke_fill=(50,8,18))
d.text((540,1290),'Біз жеміс себеттерін жинаймыз!',font=F('Black',50),fill='white',anchor='mm',stroke_width=4,stroke_fill=(50,8,18))
bg.convert('RGB').save(sys.argv[2],quality=93)
