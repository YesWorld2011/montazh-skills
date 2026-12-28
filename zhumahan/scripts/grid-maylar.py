# Фотокарточка без цен: масла и уксус, сетка 4x2, бутылки выровнены. Запуск из корня репозитория.
import math
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageEnhance
W,H=1080,1920
def font(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
Z=('Зәйтүн майы','Оливковое масло')
# номер фото, верх и низ бутылки (пиксели оригинала 1500x2000), ширина, названия
items=[(1,(1000,20),(455,1990),720,Z),
 (8,(728,0),(690,1999),580,Z),
 (5,(1170,80),(360,1930),450,('Зәйтүн майы, pomace','Оливковое, pomace')),
 (6,(1215,0),(440,1999),470,('Зәйтүн майы, pomace','Оливковое, pomace')),
 (4,(1035,0),(525,1999),660,('Зығыр майы','Льняное масло')),
 (7,(990,20),(580,1990),560,('Күнжіт майы','Кунжутное масло')),
 (2,(1190,80),(510,1930),500,('Бальзамик','Бальзамический')),
 (3,(1130,20),(495,1870),510,('Ақ сірке суы','Уксус белый винный'))]
c=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(c)
d.rounded_rectangle((12,12,W-12,H-12),40,outline=(240,200,90),width=5)
d.text((540,75),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
d.text((540,160),'Салатқа май таңдаңыз!',font=font('Black',68),fill=(255,218,90),anchor='mm')
d.text((540,232),'Масла и уксус для салата · супермаркет «Жумахан»',font=font('SemiBold',32),fill='white',anchor='mm')
top,g=280,16
cw=(W-60-g*3)//4; ch=(H-30-top-g)//2
for i,(n,a0,a1,bw,(kz,ru)) in enumerate(items):
    r,col=divmod(i,4)
    a=ImageOps.exif_transpose(Image.open(f'input/zhumahan-maylar/{n}.jpg')).convert('RGB').resize((1500,2000),Image.LANCZOS)
    a=ImageOps.expand(a,300,fill=(236,238,234))
    mx,my=(a0[0]+a1[0])/2+300,(a0[1]+a1[1])/2+300; L=math.dist(a0,a1)
    ang=math.degrees(math.atan2(a0[0]-a1[0],a1[1]-a0[1]))
    a=a.rotate(ang,resample=Image.BICUBIC,center=(mx,my),fillcolor=(236,238,234))
    a=a.crop((int(mx-bw/2),int(my-L/2),int(mx+bw/2),int(my+L/2)))
    a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.05)).enhance(1.04)
    t=Image.new('RGB',(cw,ch),'white'); td=ImageDraw.Draw(t)
    q=ImageOps.contain(a,(cw-8,ch-120),Image.LANCZOS)
    t.paste(q,((cw-q.width)//2,6+(ch-120-q.height)//2))
    y=ch-106
    for text,w,s,fill in ((kz,'Black',27,(10,70,36)),(ru,'SemiBold',21,(90,90,90))):
        words=text.split(); lines=[text]
        if td.textlength(text,font=font(w,s))>cw-14 and len(words)>1: lines=[' '.join(words[:-1]),words[-1]]
        for l in lines:
            k=s
            while td.textlength(l,font=font(w,k))>cw-12: k-=1
            td.text((cw/2,y),l,font=font(w,k),fill=fill,anchor='ma'); y+=s+4
        y+=4
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),28,fill=255)
    c.paste(t,(30+col*(cw+g),top+r*(ch+g)),m)
c.save('output/zhumahan/salatqa-maylar.jpg',quality=90)
