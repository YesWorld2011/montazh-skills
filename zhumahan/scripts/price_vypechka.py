#!/usr/bin/env python3
"""Прайс на выпечку (зелёный). Цены менять в списке ниже. Запуск из корня репозитория."""
from PIL import Image, ImageDraw, ImageFont
ROWS='''Алма қосылған құмды печенье|Песочное печенье с яблоками|120
Қуырылған бәліш|Пирожки жареные|250
Духовкада піскен бәліш|Пирожки в духовке|300
Үлкен бауырсақ|Баурсаки большие|60
Жастықша бауырсақ|Баурсаки-подушечки|1 500
Орташа бауырсақ|Баурсаки средние|2 000
Ши бауырсақ|Баурсаки ши|2 000
Самса||150
Үшпұшмақ|Учпучмак|500
Кармашки||500
Пицца||350
Қамырдағы сосиска|Сосиски в тесте|250
Пончик|Пончики|250
Шағын таба нан|Мини-лепёшка|100
Қарапайым тоқаш|Булочки простые|80
Салмасы бар тоқаш|Булочки с начинкой|150
Плюшка||100
Қуырылған сирақ, қанат, сан|Жареные голень, крылья, бедро|4 000
Бал торты|Медовый торт|3 900
Дамские пальчики||1 150
Шарлотка||1 700
Салмақпен рогалик|Рогалики (весовые)|2 000'''
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
im=Image.new('RGB',(1080,1920),(10,82,44)); d=ImageDraw.Draw(im)
d.rounded_rectangle((16,16,1063,1903),40,outline=(240,200,90),width=5)
for y,t,w,s,c in ((70,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',50,'white'),(146,'Пісірме бағалары','Black',60,(255,218,90)),(208,'Прайс на выпечку','SemiBold',36,'white')):
    d.text((540,y),t,font=font(w,s),fill=c,anchor='mm')
rows=[r.split('|') for r in ROWS.split('\n')]
top,bot=250,1878; h=(bot-top)/len(rows)
table=Image.new('RGB',(1008,bot-top),'white'); t=ImageDraw.Draw(table)
for i,(kz,ru,p) in enumerate(rows):
    y=i*h
    if i%2: t.rectangle((0,y,1008,y+h),fill=(230,244,233))
    if ru:
        t.text((28,y+h*.33),kz,font=font('Bold',31),fill=(12,40,24),anchor='lm')
        t.text((28,y+h*.74),ru,font=font('Medium',23),fill=(80,100,88),anchor='lm')
    else: t.text((28,y+h/2),kz,font=font('Bold',31),fill=(12,40,24),anchor='lm')
    t.text((980,y+h/2),p+' ₸',font=font('ExtraBold',37),fill=(14,110,52),anchor='rm')
m=Image.new('L',table.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,1007,table.height-1),28,fill=255)
im.paste(table,(36,top),m)
im.save('output/zhumahan/vypechka-bagasy.jpg',quality=92)
