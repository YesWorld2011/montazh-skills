#!/usr/bin/env python3
"""Фото-карточка 4:5: два вида яиц. Цены — с ценников в магазине."""
import os,sys
from PIL import Image,ImageDraw,ImageOps,ImageEnhance
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
from render import font

c=Image.new('RGB',(1080,1350),(10,82,44)); d=ImageDraw.Draw(c)
d.rounded_rectangle((14,14,1066,1336),40,outline=(240,200,90),width=5)
d.text((540,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
d.text((540,150),'Жұмыртқаның екі түрі бар',font=font('Black',64),fill=(255,218,90),anchor='mm')
d.text((540,215),'Два вида яиц — выбирайте',font=font('SemiBold',38),fill='white',anchor='mm')

def tile(y,file,box,kz,ru,price,center):
    a=Image.open(os.path.join(ROOT,'input/zhumahan-eggs',file)).convert('RGB').crop(box)
    a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.08)).enhance(1.05)
    t=Image.new('RGB',(1000,515),'white'); td=ImageDraw.Draw(t)
    t.paste(ImageOps.fit(a,(1000,370),Image.LANCZOS,centering=center),(0,0))
    td.text((34,412),kz,font=font('Black',48),fill=(10,60,32),anchor='lm')
    td.text((34,475),ru,font=font('SemiBold',32),fill=(90,100,95),anchor='lm')
    td.rounded_rectangle((690,385,975,500),56,fill=(255,212,10))
    td.text((832,442),f'{price} ₸',font=font('Black',76),fill=(30,10,20),anchor='mm')
    m=Image.new('L',t.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,999,514),32,fill=255)
    c.paste(t,(40,y),m)

tile(260,'aq.jpg',(0,150,1500,1900),'Ақ жұмыртқа','Белое яйцо · 1 шт',65,(.5,.55))
tile(795,'uy-lotok.jpg',(0,200,1148,900),'Үй жұмыртқасы','Домашнее яйцо · 1 шт',90,(.5,.6))
c.save(os.path.join(ROOT,'output/zhumahan/zhumyrtqa-eki-turi.jpg'),quality=90)
