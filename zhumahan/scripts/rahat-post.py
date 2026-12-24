import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1704
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(188,'RAHAT ЖАҢАЛЫҒЫ!',F('Black',68),YEL)
mid(236,'Новинки от Rahat: Chocolate Pie',F('SemiBold',34),WHITE)
def tile(n,x,y,w,h,price=None,cen=(.5,.5),box=(0,0,1,1)):
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/{n}.jpg'))
    src=src.crop((int(src.width*box[0]),int(src.height*box[1]),int(src.width*box[2]),int(src.height*box[3])))
    im=ImageOps.fit(src,(w,h),centering=cen)
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),30,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+w-1,y+h-1),30,outline=YEL,width=3)
    if price:
        d.rounded_rectangle((x+w-190,y+h-72,x+w-8,y+h-8),30,fill=YEL,outline=DARK,width=3)
        d.text((x+w-99,y+h-40),price,font=F('Black',38),fill=DARK,anchor='mm')
h='20261224_'
tile(h+'152206',30,272,1020,560,'1 450 ₸',box=(.0,.0,1,.78))
tile(h+'152135',30,842,505,330,'650 ₸',box=(0,.1,1,.78))
tile(h+'152157',545,842,505,330,'1 350 ₸',box=(.2,.1,.85,.75))
tile('cor_152129',30,1182,505,330,'650 ₸',box=(0,0,1,.82))
tile(h+'152712',545,1182,505,330,None,box=(0,.18,1,.7))
d.rounded_rectangle((60,1530,1020,1684),40,fill=RED)
mid(1581,'Сіздерді күтеміз!',F('Black',54),WHITE)
mid(1643,'Ждём вас в супермаркете «Жумахан»',F('Bold',32),YEL)
c.save('output/zhumahan/rahat-post.jpg',quality=93)
