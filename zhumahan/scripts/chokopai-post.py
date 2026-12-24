import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1886
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
c=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(c)
def mid(y,text,font,fill): d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,18,830,140),34,fill=RED,outline=YEL,width=3)
mid(63,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(112,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(188,'ЧОКОПАЙДЫҢ ТҮР-ТҮРІ',F('Black',64),YEL)
mid(236,'Чокопай на любой вкус',F('SemiBold',34),WHITE)
from PIL import ImageFilter,ImageEnhance
items=[('20261224_152206','1 450 ₸',(0,.05,1,.75)),('cor_152129','650 ₸',(0,0,1,.82)),('20261224_152135','650 ₸',(0,.1,1,.76)),
 ('20261224_152157','1 350 ₸',(.22,.1,.82,.74)),('20261224_152712',None,(0,.18,1,.7)),('cor_halley12','1 240 ₸',(0,0,1,.82)),
 ('cor_halley8','830 ₸',(0,0,1,.82)),('cor_dream','1 490 ₸',(0,0,1,.85)),('cor_orion','700 ₸',(0,0,1,.86)),
 ('cor_yashkino','500 ₸',(0,0,1,.82)),('cor_tondi','520 ₸',(0,0,1,.82)),('cor_mini','480 ₸',(0,0,1,.82))]
TW,TH=330,345
for i,(n,p,b) in enumerate(items):
    x=30+(i%3)*345; y=268+(i//3)*358
    src=ImageOps.exif_transpose(Image.open(f'input/zhumahan-2/{n}.jpg')).convert('RGB')
    src=src.crop((int(src.width*b[0]),int(src.height*b[1]),int(src.width*b[2]),int(src.height*b[3])))
    im=ImageEnhance.Brightness(ImageOps.fit(src,(TW,TH)).filter(ImageFilter.GaussianBlur(16))).enhance(.55)
    fg=ImageOps.contain(src,(TW,TH-62)); im.paste(fg,((TW-fg.width)//2,(TH-62-fg.height)//2))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,TW-1,TH-1),24,fill=255)
    c.paste(im,(x,y),m);d.rounded_rectangle((x,y,x+TW-1,y+TH-1),24,outline=YEL,width=3)
    if p:
        d.rounded_rectangle((x+75,y+TH-62,x+TW-75,y+TH-6),28,fill=YEL)
        d.text((x+TW/2,y+TH-34),p,font=F('Black',36),fill=DARK,anchor='mm')
d.rounded_rectangle((60,1716,1020,1866),40,fill=RED)
mid(1766,'Сіздерді күтеміз!',F('Black',54),WHITE)
mid(1826,'Ждём вас в супермаркете «Жумахан»',F('Bold',32),YEL)
c.save('output/zhumahan/chokopai-post.jpg',quality=93)
