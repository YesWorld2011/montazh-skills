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
mid(188,'ДАСТАРХАНҒА ШЫРЫНДАР',F('Black',62),YEL)
mid(236,'Соки к вашему столу',F('SemiBold',34),WHITE)
# фото, цена с ценника, центр кадра
items=[('102003','1 300 ₸',.4),('102011','1 400 ₸',.4),('102200','1 250 ₸',.45),('102211','1 180 ₸',.4),('102145','890 ₸',.4),('102132','1 050 ₸',.5),('102238','580 ₸',.5),('102228','350 ₸',.5),('102256','200 ₸',.5)]
for i,(t,p,cy) in enumerate(items):
    x=30+(i%3)*345; y=268+(i//3)*303
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/20261224_{t}.jpg'))
    src=src.crop((0,0,src.width,int(src.height*.82)))   # без бумажного ценника снизу
    im=ImageOps.fit(src,(330,293),centering=(.5,cy))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,329,292),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+329,y+292),24,outline=YEL,width=3)
    d.rounded_rectangle((x+150,y+228,x+322,y+285),28,fill=YEL,outline=DARK,width=3)
    d.text((x+236,y+256),p,font=F('Black',36),fill=DARK,anchor='mm')
d.rounded_rectangle((60,1196,1020,1334),40,fill=RED)
mid(1243,'Сіздерді күтеміз!',F('Black',52),WHITE)
mid(1299,'Ждём вас в супермаркете «Жумахан»',F('Bold',32),YEL)
c.save('output/zhumahan/shyryn-post.jpg',quality=93)
