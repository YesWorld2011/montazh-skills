# Объявление о продлении 29–30.12 в зелёном стиле, 4:5.
# Нужна присланная афиша input/zhumahan-29/poster.jpg (из неё берётся снеговик с тележкой).
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from rembg import remove
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H,GOLD,DARK=1080,1350,(255,212,90),(6,44,22)
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-520)/900,0,1)[...,None]
c=Image.fromarray((np.array((24,138,68))*(1-d)+np.array((5,56,30))*d).astype(np.uint8));D=ImageDraw.Draw(c)
for px,py,r in np.random.default_rng(5).random((110,3)):
    D.ellipse((px*W-1-3*r,py*H-1-3*r,px*W+1+3*r,py*H+1+3*r),fill=(255,235,215))
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(cx,cy,t,weight,size,fill,mw=990,stroke=3):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((cx,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=(3,40,20))
def pill(box,fill,outline=None):
    D.rounded_rectangle(box,(box[3]-box[1])//2,fill=fill,outline=outline,width=5)
text(540,78,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,'white')
pill((110,130,970,214),(255,255,255),GOLD)
text(540,172,'Көпшіліктің өтініші бойынша!','Black',46,(10,92,46),820,0)
text(540,285,'29 және 30 желтоқсан','Black',86,GOLD)
text(540,366,'жұмыс уақыты ұзартылды!','Bold',56,'white')
D.rounded_rectangle((60,420,1020,610),60,fill=(255,212,10),outline='white',width=7)
text(540,515,'08:00 – 22:00','Black',160,DARK,890,0)
text(540,660,'Жаңа жылдық дастарқаныңызға керектінің бәрін','SemiBold',38,'white')
text(540,710,'өзіңізге ыңғайлы уақытта сатып алыңыздар!','SemiBold',38,'white')
D.line((80,758,1000,758),fill=GOLD,width=4)
# снеговик с тележкой из афиши; красные шапку, шарф и варежку перекрашиваем в зелёный
a=Image.open('input/zhumahan-29/poster.jpg').convert('RGB').crop((0,200,478,1095))
cut=remove(a)
hsv=np.array(a.convert('HSV')).astype(int);h,s=hsv[...,0],hsv[...,1]
yy=np.arange(a.height)[:,None]
red=((h<9)|(h>232))&(s>120)&(yy<460)
hsv[...,0]=np.where(red,95,h);hsv[...,2]=np.where(red,hsv[...,2]*.8,hsv[...,2])
g=Image.fromarray(hsv.astype(np.uint8),'HSV').convert('RGB').convert('RGBA');g.putalpha(cut.getchannel('A'))
g=g.crop(g.getbbox());g.thumbnail((420,500),Image.LANCZOS)
c.paste(g,(30,1265-g.height),g)
R=750
text(R,808,'По многочисленным просьбам!','Bold',38,GOLD,560)
text(R,876,'29 и 30 декабря','Black',66,'white',560)
text(R,942,'продлеваем время работы','SemiBold',38,'white',560)
pill((465,985,1035,1105),(255,212,10),'white')
text(R,1045,'с 08:00 до 22:00','Black',58,DARK,510,0)
text(R,1158,'Успевайте купить всё','SemiBold',36,'white',560)
text(R,1204,'к праздничному столу!','SemiBold',36,'white',560)
text(540,1293,'Сіздерді күтеміз!  •  Спасибо, что выбираете нас!','Bold',34,GOLD)
c.save('output/zhumahan/uzartyldy-29-30.jpg',quality=92)
