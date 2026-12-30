# Утренний фотопост 30.12 «список к новогоднему столу» 4:5. Из корня: python3 zhumahan/scripts/tizim.py
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
W,H=1080,1620;GOLD=(255,212,90);DARK=(5,56,30)
c=Image.new('RGB',(W,H),(10,82,44));D=ImageDraw.Draw(c)
D.rounded_rectangle((14,14,W-14,H-14),40,outline=GOLD,width=5)
def text(cy,t,weight,size,fill,mw=1000):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm')
text(66,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',46,'white')
text(145,'Қайырлы таң! Тізім дайын ба?','Black',68,GOLD)
text(212,'Что купить к новогоднему столу — сохраните список','SemiBold',34,'white')
# (номер снимка в отсортированном списке, область кадра l,t,r,b в долях, қазақша, по-русски)
items=[(117,(0,.1,1,.95),'Мандарин, жеміс','Мандарины, фрукты'),(3,(.05,.1,.95,.8),'Уылдырық','Икра'),
 (225,(0,.05,1,.9),'Балық','Рыба'),(237,(0,.08,1,.9),'Тауық еті','Курица'),
 (180,(0,0,1,.74),'Бұршақ, жүгері','Горошек, кукуруза'),(101,(0,.05,1,.82),'Қаймақ','Сметана'),
 (272,(0,.08,1,.92),'Нан','Хлеб'),(146,(0,.08,1,.9),'Торт','Торт'),(322,(0,.04,1,.96),'Тәттілер','Сладости')]
files=sorted(f for f in __import__('glob').glob('input/zhumahan-2/*') if f.lower().endswith(('.jpg','.jpeg','.png')))
cw,ch,g=325,390,16
for i,(n,box,kz,ru) in enumerate(items):
    a=ImageOps.exif_transpose(Image.open(files[n])).convert('RGB')
    a=a.crop((int(box[0]*a.width),int(box[1]*a.height),int(box[2]*a.width),int(box[3]*a.height)))
    a=ImageEnhance.Brightness(ImageOps.fit(a,(cw,ch-100),Image.LANCZOS)).enhance(1.07)
    t=Image.new('RGB',(cw,ch),'white');T=ImageDraw.Draw(t);t.paste(a,(0,0))
    s=34
    while F('ExtraBold',s).getlength(kz)>cw-70: s-=1
    T.rounded_rectangle((14,ch-78,46,ch-46),6,outline=(27,138,68),width=4)
    T.text((56,ch-62),kz,font=F('ExtraBold',s),fill=DARK,anchor='lm')
    T.text((56,ch-26),ru,font=F('Medium',24),fill=(80,105,90),anchor='lm')
    m=Image.new('L',(cw,ch),0);ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),24,fill=255)
    c.paste(t,(37+(i%3)*(cw+g)-0,252+(i//3)*(ch+g)),m)
D.rounded_rectangle((36,1474,1044,1584),30,fill='white',outline=GOLD,width=4)
text(1508,'Тағы: майонез, жұмыртқа, аскөк, лимон, шырын, майлық','ExtraBold',32,DARK,970)
text(1552,'Ещё: майонез, яйца, зелень, лимоны, соки, салфетки','Medium',27,(80,105,90),970)
c.save('output/zhumahan/tan-tizim-30.jpg',quality=90)
