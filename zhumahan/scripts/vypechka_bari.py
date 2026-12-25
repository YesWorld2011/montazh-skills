"""Вся выпечка на одной картинке 1080x1920 (цены берутся из specs)."""
import json,sys,os
sys.path.insert(0,'.claude/skills/zhumahan')
from render import font
from PIL import Image,ImageDraw,ImageOps,ImageEnhance
shots=[sh for n in ('vypechka-dayyn','bulochki-bagasy')
       for sh in json.load(open(f'zhumahan/specs/{n}.json'))['scenes'][0]['shots']]
c=Image.new('RGB',(1080,1920),(120,14,28)); d=ImageDraw.Draw(c)
d.rounded_rectangle((14,14,1066,1906),40,outline=(240,200,90),width=5)
def text(x,y,t,w,s,fill,mw=1000):
    while d.textlength(t,font=font(w,s))>mw: s-=2
    d.text((x,y),t,font=font(w,s),fill=fill,anchor='mm')
text(540,70,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,'white')
text(540,150,'Жаңа піскен тағамдар дайын!','Black',66,(255,218,90))
text(540,215,'Свежая выпечка готова!','SemiBold',38,'white')
# 2 + 2 + 1 широкая
boxes=[(40,260,530,800),(550,260,1040,800),(40,820,530,1360),(550,820,1040,1360),(40,1380,1040,1880)]
for sh,(x0,y0,x1,y1) in zip(shots,boxes):
    w,h=x1-x0,y1-y0
    t=Image.new('RGB',(w,h),'white')
    a=ImageOps.exif_transpose(Image.open(sh['file'])).convert('RGB')
    a=ImageEnhance.Color(a).enhance(1.1)
    t.paste(ImageOps.fit(a,(w,h-180),Image.LANCZOS),(0,0))
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),30,fill=255)
    c.paste(t,(x0,y0),m)
    cx=(x0+x1)//2
    text(cx,y1-153,sh['kz'],'Black',36,(40,10,20),w-24)
    if sh.get('ru'): text(cx,y1-115,sh['ru'],'SemiBold',26,(110,90,95),w-24)
    p=f"{sh['price']} ₸"; bw=int(d.textlength(p,font=font('Black',58)))+60
    d.rounded_rectangle((cx-bw//2,y1-92,cx+bw//2,y1-12),40,fill=(255,212,10))
    text(cx,y1-52,p,'Black',58,(30,10,20))
c.save('output/zhumahan/vypechka-bari.jpg',quality=90)
