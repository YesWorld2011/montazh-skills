import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1670
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖУМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТ',F('SemiBold',28),YEL)
mid(188,'КУРИНАЯ ПРОДУКЦИЯ',F('Black',68),YEL)
mid(238,'«Ardager» и не только',F('SemiBold',34),WHITE)
def tile(t,x,y,w,h,b=(0,0,1,1),cy=.5):
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/20261224_{t}.jpg')).convert('RGB')
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageOps.fit(src,(w,h),centering=(.5,cy))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+w-1,y+h-1),24,outline=YEL,width=3)
tile('170506',30,272,505,520,b=(0,.05,1,.85))
tile('170459',545,272,505,520,b=(0,.15,.95,.9))
rows=[('Голень','1 815'),('Крылья','1 815'),('Грудка','1 750'),('Бедро','1 585'),('Окорочка','1 680'),('Филе куриное','1 680'),
 ('Тушка бройлера','1 430'),('Рагу','1 350'),('Сердечки','1 200'),('Желудки','730'),('Печень','700'),('Суповой набор','660')]
for i,(n,p) in enumerate(rows):
    x=30+(i//6)*515; y=812+(i%6)*112
    d.rounded_rectangle((x,y,x+505,y+100),26,fill=YEL)
    d.text((x+24,y+50),n,font=F('Bold',34),fill=DARK,anchor='lm')
    d.text((x+481,y+50),p+' ₸',font=F('Black',38),fill=RED,anchor='rm')
d.rounded_rectangle((60,1500,1020,1650),40,fill=RED)
mid(1550,'Ждём вас!',F('Black',54),WHITE)
mid(1610,'Супермаркет «Жумахан»',F('Bold',34),YEL)
c.save('output/zhumahan/kurica-post.jpg',quality=92)
