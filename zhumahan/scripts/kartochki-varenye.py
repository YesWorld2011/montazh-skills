#!/usr/bin/env python3
"""Карточки по 4 товара, цена — только где есть ценник. Запуск из корня репозитория."""
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageEnhance
W,H=1440,2100
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
CARDS=[[('m-malina',None,'Таңқурай джемі','малиновый, Махеевъ'),('m-lesnye',None,'Орман жидектері','лесные ягоды, Махеевъ'),
  ('m-abrikos',None,'Өрік джемі','абрикосовый, Махеевъ'),('yabloko',None,'Алма джемі','яблочный, Эко 7 · 1 кг')],
 [('a-klubnika',None,'Құлпынай тосабы','клубничное, Alatau · 850 г'),('a-malina',None,'Таңқурай тосабы','малиновое, Alatau · 850 г'),
  ('a-smorodina',None,'Қарақат тосабы','смородиновое, Alatau · 850 г'),('noyan',None,'Грек жаңғағы тосабы','грецкий орех, Noyan · 450 г')],
 [('s-smorodina',None,'Қарақат тосабы','смородиновое, Сапалы · 4 кг'),('s-malina',None,'Таңқурай тосабы','малиновое, Сапалы · 4 кг'),
  ('imbir',None,'Зімбір мен лимон','имбирь-лимон, HI Food'),('laim',None,'Жалбыз бен лайм','лайм-мята, Sweet Berry · 850 г')],
 [('povidlo',None,'Алма, алмұрт повидлосы','яблочное и грушевое · 800 г'),('vitvit',None,'Жас жаңғақ тосабы','молодой орех, Vit Vit')]]
for k,part in enumerate(CARDS,1):
    c=Image.new('RGB',(W,H if len(part)>2 else 140+975),(10,82,44)); d=ImageDraw.Draw(c)
    d.text((W/2,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',68),fill='white',anchor='mm')
    for i,(n,price,kz,ru) in enumerate(part):
        x,y=16+(i%2)*712,140+(i//2)*975; cw,ph=696,840
        a=ImageOps.exif_transpose(Image.open(f'input/varenye/{n}.jpg')).convert('RGB')
        a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.1)).enhance(1.05)
        m=Image.new('L',(cw,ph),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ph-1),32,fill=255)
        c.paste(ImageOps.fit(a,(cw,ph),Image.LANCZOS,centering=(.5,.55)),(x,y),m)
        d.rounded_rectangle((x,y,x+cw-1,y+ph-1),32,outline=(240,200,90),width=5)
        if price:
            f=font('Black',96); text=f'{price} ₸'; bw=int(f.getlength(text))+70
            d.rounded_rectangle((x+cw-bw-18,y+ph-150,x+cw-18,y+ph-18),66,fill=(255,212,10),outline='white',width=5)
            d.text((x+cw-18-bw/2,y+ph-84),text,font=f,fill=(30,10,20),anchor='mm')
        def fit(t,w,s):
            while d.textlength(t,font=font(w,s))>cw-20: s-=2
            return font(w,s)
        d.text((x+cw/2,y+ph+45),kz,font=fit(kz,'Black',68),fill=(255,218,90),anchor='mm')
        d.text((x+cw/2,y+ph+105),ru,font=fit(ru,'SemiBold',36),fill='white',anchor='mm')
    c.save(f'output/zhumahan/foto-varenye-{k}.jpg',quality=90)
