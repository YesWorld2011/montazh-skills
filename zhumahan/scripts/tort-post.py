import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1350
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(188,'ЖАҢА ЖЫЛДЫҚ ТОРТТАР',F('Black',62),YEL)
mid(236,'Новогодние торты',F('SemiBold',34),WHITE)
for i,t in enumerate(('100334','100407','100522','100220')):
    x=30+(i%2)*515; y=270+(i//2)*420
    im=ImageOps.fit(Image.open(f'input/zhumahan-2/tort_{t}.jpg'),(505,410),centering=(.5,.5))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,504,409),30,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+504,y+409),30,outline=YEL,width=3)
mid(1140,'Корпоративке · Үйге · Өзіңізге',F('Bold',42),WHITE)
mid(1188,'На корпоратив, домой и для себя',F('Medium',30),WHITE)
d.rounded_rectangle((60,1222,1020,1330),36,fill=RED)
mid(1258,'Тортқа тапсырыс беріңіз!',F('Black',48),WHITE)
mid(1304,'Закажите торт заранее!',F('Bold',30),YEL)
c.save('output/zhumahan/tort-post.jpg',quality=93)
