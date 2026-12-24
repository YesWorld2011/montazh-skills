import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,2222
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖУМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТ',F('SemiBold',28),YEL)
mid(188,'ОВОЩИ И ФРУКТЫ',F('Black',72),YEL)
mid(236,'Всё свежее!',F('SemiBold',34),WHITE)
def tile(n,x,y,w,h,price=None,b=(0,0,1,1),cy=.5):
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/{n}.jpg')).convert('RGB')
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageOps.fit(src,(w,h),centering=(.5,cy))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+w-1,y+h-1),24,outline=YEL,width=3)
    if price:
        d.rounded_rectangle((x+w-180,y+h-64,x+w-8,y+h-8),28,fill=YEL,outline=DARK,width=3)
        d.text((x+w-94,y+h-36),price,font=F('Black',36),fill=DARK,anchor='mm')
tile('cor_veg_1',30,268,1020,420,cy=.55)
tile('cor_veg_4',30,700,335,300,b=(0,.2,1,.9))
tile('cor_veg_5',373,700,335,300,b=(0,.1,1,.9))
tile('cor_veg_3',716,700,334,300)
h='20261224_'
items=[('083444','950 ₸',(0,0,1,.85)),('083557','1 380 ₸',(0,.52,1,.96)),('083636','850 ₸',(0,.5,1,1)),
 ('083437','1 680 ₸',(0,.05,1,1)),('083629','1 750 ₸',(0,0,1,1)),('083451','1 480 ₸',(0,.45,1,.95)),
 ('083622','1 420 ₸',(0,0,1,.9)),('083657','1 350 ₸',(0,0,1,.75)),('083528',None,(0,0,1,1))]
for i,(t,pr,b) in enumerate(items):
    tile(h+t,30+(i%3)*345,1012+(i//3)*342,330,330,pr,b)
d.rounded_rectangle((60,2052,1020,2202),40,fill=RED)
mid(2102,'Ждём вас!',F('Black',54),WHITE)
mid(2162,'Супермаркет «Жумахан»',F('Bold',34),YEL)
c.save('output/zhumahan/ovoshchi-post.jpg',quality=92)
