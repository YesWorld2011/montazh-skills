"""Прайс выпечки 1080x1920 (цены с листа «Выпечка от Жумахан», фото 25.12)."""
import sys
sys.path.insert(0,'.claude/skills/zhumahan')
from render import font
from PIL import Image,ImageDraw
ROWS='''Алма қосылған құмды печенье|Песочное печенье с яблоками|120
Қуырылған бәліш|Пирожки жареные|250
Духовкада піскен бәліш|Пирожки в духовке|300
Үлкен бауырсақ|Баурсаки большие|60
Жастықша бауырсақ|Баурсаки-подушечки|1 500
Орташа бауырсақ|Баурсаки средние|2 000
Ши бауырсақ|Баурсаки ши|2 000
Самса|Самса|150
Үшпұшмақ|Учпучмак|500
Кармашки|Кармашки|500
Пицца|Пицца|350
Қамырдағы сосиска|Сосиски в тесте|250
Пончик|Пончики|250
Шағын таба нан|Мини-лепёшка|100
Қарапайым тоқаш|Булочки простые|80
Салмасы бар тоқаш|Булочки с начинкой|150
Плюшка|Плюшка|100
Қуырылған сирақ, қанат, сан|Жареные голень, крылья, бедро|4 000
Бал торты|Медовый торт|3 900
Дамские пальчики|Дамские пальчики|1 150
Шарлотка|Шарлотка|1 700
Салмақпен рогалик|Рогалики (весовые)|2 000'''.split('\n')
c=Image.new('RGB',(1080,1920),(120,14,28)); d=ImageDraw.Draw(c)
d.rounded_rectangle((14,14,1066,1906),40,outline=(240,200,90),width=5)
d.text((540,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
d.text((540,145),'Пісірме бағалары',font=font('Black',64),fill=(255,218,90),anchor='mm')
d.text((540,208),'Прайс на выпечку',font=font('SemiBold',36),fill='white',anchor='mm')
d.rounded_rectangle((36,250,1044,1886),30,fill='white')
h=1606/len(ROWS)
for i,row in enumerate(ROWS):
    kz,ru,price=row.split('|'); y=258+i*h
    if i%2: d.rectangle((36,y,1044,y+h),fill=(252,240,215))
    same=kz==ru
    d.text((64,y+h/2 if same else y+h*.32),kz,font=font('Black',32),fill=(40,10,20),anchor='lm')
    if not same: d.text((64,y+h*.74),ru,font=font('SemiBold',24),fill=(100,80,85),anchor='lm')
    d.text((1016,y+h/2),f'{price} ₸',font=font('Black',42),fill=(150,16,30),anchor='rm')
c.save('output/zhumahan/vypechka-price.jpg',quality=92)
