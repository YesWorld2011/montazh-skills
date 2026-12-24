import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,2186
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖУМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТ',F('SemiBold',28),YEL)
mid(188,'СОУСЫ И ПРИПРАВЫ',F('Black',68),YEL)
mid(236,'Для новогоднего стола',F('SemiBold',34),WHITE)
items=[('160955','1 450 ₸'),('161007','2 750 ₸'),('160817','2 550 ₸'),('161017','900 ₸'),('161031','760 ₸'),('161025','460 ₸'),
 ('161147','680 ₸'),('161133','650 ₸'),('161128','680 ₸'),('160844','580 ₸'),('161108','820 ₸'),('160943','3 050 ₸')]
TW,TH=330,345
def tile(t,x,y,w,h,p,b=(0,0,1,.76)):
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/20261224_{t}.jpg')).convert('RGB')
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageOps.fit(src,(w,h),centering=(.5,.5))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+w-1,y+h-1),24,outline=YEL,width=3)
    if p:
        d.rounded_rectangle((x+w-180,y+h-64,x+w-8,y+h-8),28,fill=YEL,outline=DARK,width=3)
        d.text((x+w-94,y+h-36),p,font=F('Black',36),fill=DARK,anchor='mm')
for i,(t,pr) in enumerate(items):
    tile(t,30+(i%3)*345,268+(i//3)*358,TW,TH,pr)
tile('160934',30,1700,1020,300,None,(0,.05,1,.7))
d.rounded_rectangle((60,2016,1020,2166),40,fill=RED)
mid(2066,'Ждём вас!',F('Black',54),WHITE)
mid(2126,'Супермаркет «Жумахан»',F('Bold',34),YEL)
c.save('output/zhumahan/sousy-post.jpg',quality=92)
