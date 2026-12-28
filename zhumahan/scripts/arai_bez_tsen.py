"""Карточки «Арай» без цен: фото заполняет всю рамку, наклейки с ценой размыты."""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
from render import font
from PIL import Image,ImageDraw,ImageFilter,ImageOps

# наклейки с ценой на снимках (точки на фото 1500x2000)
STICKER={'shuzhyq':[(330,1045),(778,690),(1020,968),(592,1345)],
 'tos':[(515,708),(1140,1132),(862,1548),(242,1108)],
 'san':[(645,815),(1178,992),(1036,1400),(482,1192)],
 'orama':[(318,338),(1062,385),(1040,985),(318,950)]}
# какую часть снимка брать
BOX={'qazy':(0,150,1500,1900),'shuzhyq':(0,330,1500,1900),'karpachcho':(440,705,1500,1420),
 'tos':(0,100,1500,2000),'san':(0,480,1500,1520),'orama':(80,80,1300,1900)}

def photo(n,size):
    a=Image.open(f'{ROOT}/input/zhumahan-2/1228-orig-{n}.jpg').convert('RGB').resize((1500,2000),Image.LANCZOS)
    if n in STICKER:
        m=Image.new('L',a.size,0); ImageDraw.Draw(m).polygon(STICKER[n],fill=255)
        a.paste(a.filter(ImageFilter.GaussianBlur(34)),(0,0),m.filter(ImageFilter.GaussianBlur(5)))
    return ImageOps.fit(a.crop(BOX[n]),size,Image.LANCZOS)

def card(out,title,sub,items):
    c=Image.new('RGB',(1080,1620),(10,82,44)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((14,14,1066,1606),40,outline=(240,200,90),width=5)
    for y,t,w,s,col in ((70,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',52,'white'),(150,title,'Black',64,(255,218,90)),(215,sub,'SemiBold',38,'white')):
        d.text((540,y),t,font=font(w,s),fill=col,anchor='mm')
    boxes=[(40,260,530,920),(550,260,1040,920),(40,940,1040,1580)]
    for (n,kz,ru),(x,y,x2,y2) in zip(items,boxes):
        w,h=x2-x,y2-y
        t=photo(n,(w,h)).convert('RGBA'); o=Image.new('RGBA',(w,h)); od=ImageDraw.Draw(o)
        od.rectangle((0,h-112,w,h),fill=(6,44,22,215))
        size=38
        while od.textlength(kz,font=font('Black',size))>w-30: size-=2
        od.text((w/2,h-74),kz,font=font('Black',size),fill=(255,218,90),anchor='mm')
        od.text((w/2,h-30),ru,font=font('SemiBold',28),fill='white',anchor='mm')
        t.alpha_composite(o)
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),30,fill=255)
        c.paste(t.convert('RGB'),(x,y),m)
    c.save(f'{ROOT}/output/zhumahan/{out}.jpg',quality=90)

card('arai-delikates-bez-tsen','Арай: қазы, шұжық, карпаччо','Мясные деликатесы «Арай»',
 [('qazy','Қазы','Казы'),('shuzhyq','Шұжық','Шужык'),('karpachcho','Құйрық майынан карпаччо','Карпаччо из курдюка')])
card('arai-tauyq-bez-tsen','Арай: тауық өнімдері','Курица «Арай»',
 [('tos','Тауық төс еті','Куриная грудка'),('orama','Тауық етінен орама','Руляда куриная'),('san','Тауық сан еті','Куриный окорочок')])
