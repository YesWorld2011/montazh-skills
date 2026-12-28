#!/usr/bin/env python3
"""Крупные фото-карточки: один товар — одна картинка с названием. Запуск из корня репозитория."""
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageEnhance
W,H=1080,1680
ITEMS=[('medovyi',19363,'Медовый','сметанковый торт'),('den-i-noch',19366,'День и ночь','торт'),
 ('nezhnyi-miks',19365,'Нежный микс','четыре вкуса'),('balqaimaq',19360,'Балқаймақ','с орехами и сухофруктами'),
 ('slezy-angela',19359,'Слезы ангела','четыре цвета крема'),('oreshki',19364,'Орешки','с варёной сгущёнкой'),
 ('oreshki-tusti',19358,'Түрлі түсті орешки','разноцветные орешки'),('palochki',19361,'Палочки корекс','с творогом'),
 ('muraveinik',19367,'Муравейник','корекс'),('assorti',19362,'Фирмалық ассорти','фирменный ассорти')]
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def fit(d,t,w,s):
    while d.textlength(t,font=font(w,s))>1000: s-=2
    return font(w,s)
for slug,n,kz,ru in ITEMS:
    a=ImageOps.exif_transpose(Image.open(f'input/novinki/{n}.jpg')).convert('RGB')
    a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.1)).enhance(1.05)
    c=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(c)
    d.text((540,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',54),fill='white',anchor='mm')
    p=ImageOps.fit(a,(1048,1350),Image.LANCZOS,centering=(.5,.5))
    m=Image.new('L',p.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,1047,1349),36,fill=255)
    c.paste(p,(16,140),m)
    d.rounded_rectangle((16,140,1063,1489),36,outline=(240,200,90),width=6)
    d.text((540,1555),kz,font=fit(d,kz,'Black',112),fill=(255,218,90),anchor='mm')
    d.text((540,1640),ru,font=fit(d,ru,'SemiBold',48),fill='white',anchor='mm')
    c.save(f'output/zhumahan/foto-{slug}.jpg',quality=90)
