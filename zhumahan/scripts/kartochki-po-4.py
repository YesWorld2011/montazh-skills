#!/usr/bin/env python3
"""Фото-карточки по 4 товара (крупно фото и название). Запуск из корня репозитория."""
from PIL import Image,ImageOps,ImageDraw,ImageEnhance
exec(open('zhumahan/scripts/kartochki-krupno.py',encoding='utf-8').read().split('for slug,n,kz,ru in ITEMS:')[0])
W,H=1440,2100
for k in range(3):
    part=ITEMS[k*4:k*4+4]
    c=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(c)
    d.text((W/2,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',68),fill='white',anchor='mm')
    two=len(part)==2
    cw,ph=(1000,840) if two else (696,840)
    for i,(slug,n,kz,ru) in enumerate(part):
        x,y=((W-cw)//2,140+i*975) if two else (16+(i%2)*712,140+(i//2)*975)
        a=ImageOps.exif_transpose(Image.open(f'input/novinki/{n}.jpg')).convert('RGB')
        a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.1)).enhance(1.05)
        p=ImageOps.fit(a,(cw,ph),Image.LANCZOS,centering=(.5,.55))
        m=Image.new('L',p.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ph-1),32,fill=255)
        c.paste(p,(x,y),m)
        d.rounded_rectangle((x,y,x+cw-1,y+ph-1),32,outline=(240,200,90),width=5)
        def fitw(t,w,s):
            while d.textlength(t,font=font(w,s))>cw-20: s-=2
            return font(w,s)
        d.text((x+cw/2,y+ph+45),kz,font=fitw(kz,'Black',70),fill=(255,218,90),anchor='mm')
        d.text((x+cw/2,y+ph+105),ru,font=fitw(ru,'SemiBold',36),fill='white',anchor='mm')
    c.save(f'output/zhumahan/foto-po4-{k+1}.jpg',quality=90)
