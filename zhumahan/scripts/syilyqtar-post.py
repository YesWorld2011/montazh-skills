import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,2420
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(188,'ЖАҢА ЖЫЛДЫҚ СЫЙЛЫҚТАР',F('Black',58),YEL)
mid(236,'Новогодние подарки',F('SemiBold',34),WHITE)
def pic(path,x,y,w,h,b):
    src=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageOps.fit(src,(w,h))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+w-1,y+h-1),24,outline=YEL,width=3)
I='input/zhumahan-2/'
items=[('183652','Рахат','400 г','2 140',(0,.08,1,.9)),('183728','Яшкино','500 г','2 600',(0,0,1,.75)),('183814','Яшкино мини','250 г','1 450',(.15,.1,.85,.9)),
 ('183905','Babyfox','239 г','1 480',(0,.25,1,.82)),('184031','Nuts шырша','103 г','1 230',(.12,.15,.95,.95)),('184252','Nuts + Бон Пари','226 г','2 430',(0,.08,1,1)),
 ('184207','Nuts үлкен','398 г','3 200',(.05,.1,.95,.95)),('184109','Milka шұлық','146 г','2 500',(.1,.05,.85,.9)),('184406','Bayan Sulu','Милые овечки','6 100',(.1,.18,1,.8))]
for i,(t,n,g,pr,b) in enumerate(items):
    x=30+(i%3)*345; y=270+(i//3)*520
    pic(I+f'20261224_{t}.jpg',x,y,330,375,b)
    d.rounded_rectangle((x,y+383,x+329,y+505),24,fill=YEL)
    d.text((x+165,y+408),f'{n} · {g}',font=F('Bold',24),fill=DARK,anchor='mm')
    d.text((x+165,y+462),pr+' ₸',font=F('Black',50),fill=RED,anchor='mm')
mid(1862,'Ülker сөмке-сыйлықтары · Рюкзачки Ülker',F('Bold',34),YEL)
for i,t in enumerate(('183546','183558','183614','183626')):
    pic(I+f'cor_{t}.jpg',30+i*258,1896,246,330,(0,.05,1,.82))
d.rounded_rectangle((60,2250,1020,2400),40,fill=RED)
mid(2300,'Сіздерді күтеміз!',F('Black',54),WHITE)
mid(2360,'Ждём вас в супермаркете «Жумахан»',F('Bold',32),YEL)
c.save('output/zhumahan/syilyqtar-post.jpg',quality=92)
