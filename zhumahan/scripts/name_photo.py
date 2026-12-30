#!/usr/bin/env python3
"""Крупное фото товара с названием, без плашки цены (цена видна на самом товаре).
python3 zhumahan/scripts/name_photo.py список.json   # [[фото, выход, қазақша, по-русски], …]"""
import json,sys
from PIL import Image,ImageOps,ImageDraw,ImageFont
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def fit(d,t,w,s):
    while d.textlength(t,font=font(w,s))>1020: s-=2
    return font(w,s)
for src,out,kz,ru in json.load(open(sys.argv[1],encoding='utf-8')):
    a=ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert('RGB'),(1080,1440),Image.LANCZOS)
    c=Image.new('RGB',(1080,1920),(10,82,44)); c.paste(a,(0,210)); d=ImageDraw.Draw(c)
    d.text((540,80),'«ЖҰМАХАН»',font=font('Black',76),fill='white',anchor='mm')
    d.text((540,160),'СУПЕРМАРКЕТІ',font=font('SemiBold',42),fill=(255,230,170),anchor='mm')
    d.text((540,1745),kz,font=fit(d,kz,'Black',84),fill=(255,218,90),anchor='mm')
    d.text((540,1845),ru,font=fit(d,ru,'SemiBold',48),fill='white',anchor='mm')
    c.save(out,quality=92)
