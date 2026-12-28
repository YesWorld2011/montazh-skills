# Фотокарточка без цен: 12 банок, сетка 3x4. Запуск из корня репозитория.
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageEnhance
W,H=1080,1920
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf' if __import__('os').path.exists(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf') else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
C,P,F,M=('Жүгері','Кукуруза'),('Көк бұршақ','Горошек'),None,('Шампиньон','Шампиньоны')
# номер фото, рамка банки (доли ширины и высоты), названия
items=[(1,(.05,.13,.91,.89),C),(2,(.04,.14,.85,.87),C),(5,(.07,.11,.92,.88),C),
 (8,(.0,.08,.89,.93),C),(3,(.0,.06,.95,.95),P),(4,(.02,.03,.95,.91),P),
 (7,(.0,.09,.91,.95),P),(6,(.02,.08,.92,.92),('Қызыл үрмебұршақ','Фасоль красная')),(9,(.02,.07,.89,.90),('Ақ үрмебұршақ','Фасоль белая')),
 (10,(.06,.0,.83,1.0),M),(11,(.11,.03,.85,1.0),M),(12,(.10,.02,.87,.99),M)]
c=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(c)
d.rounded_rectangle((12,12,W-12,H-12),40,outline=(240,200,90),width=5)
d.text((540,75),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
d.text((540,160),'Салатқа бәрі бар!',font=font('Black',78),fill=(255,218,90),anchor='mm')
d.text((540,232),'Всё для салата · супермаркет «Жумахан»',font=font('SemiBold',34),fill='white',anchor='mm')
top,cols,g=280,3,16
cw=(W-60-g*2)//3; ch=(H-30-top-g*3)//4
for i,(n,b,(kz,ru)) in enumerate(items):
    r,col=divmod(i,cols)
    a=ImageOps.exif_transpose(Image.open(f'input/zhumahan-banki/{n}.jpg')).convert('RGB')
    a=a.crop((int(b[0]*a.width),int(b[1]*a.height),int(b[2]*a.width),int(b[3]*a.height)))
    a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.08)).enhance(1.04)
    t=Image.new('RGB',(cw,ch),'white'); td=ImageDraw.Draw(t)
    ph=ch-84
    q=ImageOps.contain(a,(cw-10,ph-10),Image.LANCZOS)
    t.paste(q,((cw-q.width)//2,5+(ph-10-q.height)//2))
    for text,w,s,y,fill in ((kz,'Black',31,ch-80,(10,70,36)),(ru,'SemiBold',24,ch-38,(90,90,90))):
        while td.textlength(text,font=font(w,s))>cw-16: s-=1
        td.text((cw/2,y),text,font=font(w,s),fill=fill,anchor='ma')
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),28,fill=255)
    c.paste(t,(30+col*(cw+g),top+r*(ch+g)),m)
c.save('output/zhumahan/salatqa-bankiler.jpg',quality=90)
