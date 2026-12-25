#!/usr/bin/env python3
"""Фото-пост «Жеміс себеттері» с бесплатным фото (Pexels 235294, без вырезки).
python3 zhumahan/scripts/korzina-post.py <фото> <выход.jpg>"""
import sys
from PIL import Image,ImageOps,ImageDraw,ImageFont
src=Image.open(sys.argv[1]).convert('RGB')
c=Image.new('RGB',(1080,1350),(120,14,28)); d=ImageDraw.Draw(c)
c.paste(ImageOps.fit(src,(1080,940),Image.LANCZOS,centering=(.66,.5)),(0,300))
F=lambda w,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
d.text((540,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=F('Black',54),fill='white',anchor='mm')
d.text((540,185),'Жеміс себеттері',font=F('Black',104),fill=(255,218,90),anchor='mm')
d.line((0,298,1080,298),fill=(240,200,90),width=5); d.line((0,1242,1080,1242),fill=(240,200,90),width=5)
d.text((540,1296),'Біз жеміс себеттерін жинаймыз!',font=F('Black',50),fill='white',anchor='mm')
d.rounded_rectangle((920,1196,1068,1232),18,fill=(255,255,255))
d.text((994,1214),'үлгі сурет',font=F('SemiBold',24),fill=(90,60,30),anchor='mm')
c.save(sys.argv[2],quality=93)
