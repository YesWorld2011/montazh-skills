import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1560
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(188,'САЛАТҚА БӘРІ БАР',F('Black',68),YEL)
mid(236,'Всё для новогодних салатов',F('SemiBold',34),WHITE)
# фото, цена с ценника (None — ценника в кадре нет), вырезка (доли кадра)
full=(0,0,1,.76)
items=[('142235','580 ₸',full),('142240','920 ₸',full),('142305',None,full),
 ('142318',None,(0,0,1,.68)),('142323',None,(0,0,1,.75)),('142337',None,(0,.05,1,.80)),
 ('142344','730 ₸',(0,.27,.5,.62)),('142344','580 ₸',(.48,.27,.98,.62)),('142415','780 ₸',(.28,.2,1,.76)),
 ('142419','1 100 ₸',(0,.25,.7,.80)),('142435','580 ₸',(0,.12,.95,.78)),('142448','950 ₸',(0,.08,1,.80))]
for i,(t,p,b) in enumerate(items):
    x=30+(i%3)*345; y=268+(i//3)*280
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/20261224_{t}.jpg'))
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageOps.fit(src,(330,270))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,329,269),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+329,y+269),24,outline=YEL,width=3)
    if p:
        d.rounded_rectangle((x+150,y+205,x+322,y+262),28,fill=YEL,outline=DARK,width=3)
        d.text((x+236,y+233),p,font=F('Black',36),fill=DARK,anchor='mm')
d.rounded_rectangle((60,1402,1020,1540),40,fill=RED)
mid(1449,'Сіздерді күтеміз!',F('Black',52),WHITE)
mid(1505,'Ждём вас в супермаркете «Жумахан»',F('Bold',32),YEL)
c.save('output/zhumahan/konserv-post.jpg',quality=93)
