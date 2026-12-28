"""Карточки «Арай» без отдельной плашки цены: только фото (с наклейками) и названия."""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
from render import font
from PIL import Image,ImageDraw,ImageOps

# какую часть снимка брать (на фото 1500x2000): товар и наклейка видны целиком
BOX={'qazy':(0,50,1500,1697),'shuzhyq':(0,300,1500,1947),'karpachcho':(0,420,1500,1678),
 'tos':(0,250,1500,1897),'san':(0,300,1500,1558),'orama':(0,120,1500,1767)}

def photo(n,size):
    a=Image.open(f'{ROOT}/input/zhumahan-2/1228-orig-{n}.jpg').convert('RGB').resize((1500,2000),Image.LANCZOS)
    return ImageOps.fit(a.crop(BOX[n]),size,Image.LANCZOS)

def card(out,title,sub,items):
    c=Image.new('RGB',(1080,1920),(10,82,44)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((14,14,1066,1906),40,outline=(240,200,90),width=5)
    for y,t,w,s,col in ((70,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,'white'),(150,title,'Black',64,(255,218,90)),(215,sub,'SemiBold',38,'white')):
        d.text((540,y),t,font=font(w,s),fill=col,anchor='mm')
    boxes=[(40,260,530,920),(550,260,1040,920),(40,930,1040,1880)]
    for (n,kz,ru),(x,y,x2,y2) in zip(items,boxes):
        w,h=x2-x,y2-y
        t=Image.new('RGB',(w,h),(6,44,22)); t.paste(photo(n,(w,h-112)),(0,0)); od=ImageDraw.Draw(t)
        od.rectangle((0,h-112,w,h),fill=(6,44,22))
        size=38
        while od.textlength(kz,font=font('Black',size))>w-30: size-=2
        od.text((w/2,h-74),kz,font=font('Black',size),fill=(255,218,90),anchor='mm')
        od.text((w/2,h-30),ru,font=font('SemiBold',28),fill='white',anchor='mm')
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),30,fill=255)
        c.paste(t,(x,y),m)
    c.save(f'{ROOT}/output/zhumahan/{out}.jpg',quality=90)

card('arai-delikates-foto','Арай: қазы, шұжық, карпаччо','Мясные деликатесы «Арай»',
 [('qazy','Қазы','Казы'),('shuzhyq','Шұжық','Шужык'),('karpachcho','Құйрық майынан карпаччо','Карпаччо из курдюка')])
card('arai-tauyq-foto','Арай: тауық өнімдері','Курица «Арай»',
 [('tos','Тауық төс еті','Куриная грудка'),('orama','Тауық етінен орама','Руляда куриная'),('san','Тауық сан еті','Куриный окорочок')])
