# Три варианта поздравления от Қайрата (қаз + рус). Из корня репозитория.
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1152,2048
def F(s,n=''): return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed{'-'+n if n else ''}.ttf",s)
def recolor(hue,val=1.0):  # синий фон в другой цвет
    a=np.array(Image.open('work/zhumahan-otkrytka/bg_blue.jpg').convert('HSV'))
    h=a[...,0].astype(int); blue=(h>=120)&(h<=200)
    a[...,0][blue]=hue; a[...,2][blue]=np.clip(a[...,2][blue]*val,0,255).astype(np.uint8)
    return Image.fromarray(a,'HSV').convert('RGBA')
V={
 '1':dict(bg=recolor(102,1.05),text=(255,255,255),accent=(255,214,110),edge=(2,30,16),light=False,
   kz=(['Жаңа жыл қуанышпен келсін!'],['Шаңырағыңыз шаттыққа,','дастарханыңыз берекеге толсын!','Ағайын-туыс аман болып,','әр күніңіз жақсылықпен басталсын!']),
   ru=(['Пусть год начнётся с радости!'],['Пусть в доме звучит смех,','на столе будет достаток,','родные будут рядом и здоровы,','а каждый день приносит добрые вести!'])),
 '2':dict(bg=Image.open('work/zhumahan-otkrytka/bg.jpg').convert('RGBA'),text=(22,36,82),accent=(10,100,50),edge=(255,255,255),light=True,
   kz=(['Ақ тілегім сіздерге!'],['Денсаулық мықты болсын,','көңіл шат болсын,','еңбектеріңіз жемісті болып,','мақсаттарыңызға жетіңіздер!']),
   ru=(['Мои самые добрые пожелания!'],['Крепкого здоровья,','хорошего настроения,','пусть труд приносит плоды,','а задуманное исполняется!'])),
 '3':dict(bg=recolor(246,0.95),text=(255,255,255),accent=(255,214,110),edge=(46,4,14),light=False,
   kz=(['Жылы лебізбен құттықтаймын!'],['Өткен жылдың жақсысы қалып,','ауыртпалығы артта кетсін.','Үйіңізге тыныштық,','жүрегіңізге қуаныш тілеймін!']),
   ru=(['Тепло поздравляю вас!'],['Пусть всё хорошее останется с вами,','а трудности уйдут','вместе со старым годом.','Желаю мира вашему дому','и радости вашему сердцу!'])),
}
for name,v in V.items():
    c=v['bg'].copy()
    if v['light']:
        l=Image.new('RGBA',c.size); ImageDraw.Draw(l).rounded_rectangle((80,510,1072,1600),50,fill=(255,255,255,228))
        c.alpha_composite(l.filter(ImageFilter.GaussianBlur(14)))
    D=ImageDraw.Draw(c)
    def T(y,t,size,fill,style='',mw=780,edge=None):
        while F(size,style).getlength(t)>mw: size-=1
        D.text((W/2,y),t,font=F(size,style),fill=fill,anchor='mm',stroke_width=2,stroke_fill=edge or v['edge'])
    m=Image.new('L',(W,300)); ImageDraw.Draw(m).text((W/2,150),'2027',font=F(250,'Bold'),fill=255,anchor='mm')
    ys=np.arange(300)
    rgb=np.stack([np.interp(ys,[60,130,170,240],q) for q in (((214,170,70,214) if v['light'] else (255,240,180,255)),((170,128,38,170) if v['light'] else (240,205,140,215)),((70,45,10,70) if v['light'] else (180,100,40,120)))],1)
    g=Image.fromarray(np.repeat(rgb[:,None,:],W,1).astype(np.uint8)).convert('RGBA'); g.putalpha(m); c.alpha_composite(g,(0,215 if v['light'] else 100))
    y=600 if v['light'] else 540
    for lang,(head,body) in enumerate((v['kz'],v['ru'])):
        for t in head: T(y,t,56,v['accent'],'Bold'); y+=92
        for t in body: T(y,t,44,v['text']); y+=68 if v['light'] else 72
        if not lang:
            y+=10
            D.line((340,y,540,y),fill=(214,170,70),width=3); D.line((612,y,812,y),fill=(214,170,70),width=3)
            D.regular_polygon((576,y,18),6,fill=(214,170,70)); y+=84
    sy=1690 if v['light'] else 1640
    white=(255,255,255)
    if v['light']:
        D.rounded_rectangle((266,sy-60,886,sy+128),40,fill=(14,104,52),outline=(212,166,60),width=6)
    T(sy,'Құрметпен,',48,white,'BoldItalic',540,(3,40,20) if v['light'] else None)
    T(sy+76,'Қайрат Амантайұлы',56,(255,214,110),'BoldItalic',560,(3,40,20) if v['light'] else None)
    c.convert('RGB').save(f'output/zhumahan/kairat-variant-{name}.jpg',quality=93)
g=Image.new('RGB',(1620,960))
for i,n in enumerate('123'): g.paste(Image.open(f'output/zhumahan/kairat-variant-{n}.jpg').resize((540,960)),(i*540,0))
g.save('work/zhumahan-otkrytka/varianty.jpg',quality=92)
