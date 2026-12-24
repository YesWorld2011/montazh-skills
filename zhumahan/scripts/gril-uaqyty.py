import os
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H=1080,1350
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
YEL=(255,214,72);RED=(196,22,44);WHITE=(255,255,255);DARK=(28,10,8)
ph=Image.open('input/zhumahan-2/gril_frame.jpg').convert('RGB')
ph=ImageEnhance.Color(ImageEnhance.Brightness(ph).enhance(1.07)).enhance(1.1)
c=Image.new('RGB',(W,H),DARK)
c.paste(ImageOps.fit(ph,(W,740),centering=(.5,.55)),(0,0))
d=ImageDraw.Draw(c)
def mid(y,text,font,fill):
    d.text((W/2,y),text,font=font,fill=fill,anchor='mm')
d.rounded_rectangle((250,28,830,150),34,fill=RED,outline=YEL,width=3)
mid(73,'«ЖҰМАХАН»',F('Black',54),WHITE); mid(122,'СУПЕРМАРКЕТІ',F('SemiBold',28),YEL)
mid(800,'ЫСТЫҚ ГРИЛЬ ДАЙЫН БОЛАДЫ',F('Black',54),YEL)
mid(852,'Горячий гриль будет готов',F('SemiBold',32),WHITE)
for i,t in enumerate(('11:30','13:00','16:00')):
    x=60+i*330
    d.rounded_rectangle((x,900,x+300,1040),32,fill=YEL)
    d.text((x+150,970),t,font=F('Black',88),fill=DARK,anchor='mm')
d.rounded_rectangle((60,1080,1020,1300),40,fill=RED)
mid(1140,'Ыстықтай алып қалыңыз!',F('Black',60),WHITE)
mid(1210,'Успейте взять горячим!',F('Bold',42),YEL)
mid(1262,'Приходите к этому времени',F('Medium',30),WHITE)
c.save('output/zhumahan/gril-uaqyty.jpg',quality=93)
