"""Светлые карточки с ценами: картинки из zhumahan/photos-ai, цены из zhumahan/specs/zhemis-baga.json."""
import json,sys
from PIL import Image,ImageDraw
sys.path.insert(0,'.claude/skills/zhumahan'); from render import font
NAMES='mandarin-svit mandarin-marokko mandarin-parafin mandarin-medovka alma-zolotoi alma-naliv grusha-konferencia grusha-dyushes vinograd-huseini vinograd-chernyi vinograd-taifi vinograd-kishmish vinograd-krasnyi vinograd-muskat vinograd-belyi apelsin ananas banan kivi grusha'.split()
items=json.load(open('zhumahan/specs/zhemis-baga.json'))['scenes'][0]['shots']
assert len(items)==len(NAMES)
RED=(200,22,40)
def fit(d,t,w,s,mw):
    while s>18 and d.textlength(t,font=font(w,s))>mw: s-=2
    return font(w,s)
for n in range(5):
    c=Image.new('RGB',(1080,1620),(255,246,232)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((-50,-60,1130,250),60,fill=RED)
    d.text((540,58),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
    d.text((540,138),'Жемістер бағасы',font=font('Black',74),fill=(255,222,90),anchor='mm')
    d.text((540,208),'Цены на фрукты · 26 декабря',font=font('SemiBold',36),fill='white',anchor='mm')
    for i,(it,name) in enumerate(zip(items[n*4:n*4+4],NAMES[n*4:n*4+4])):
        x,y=30+(i%2)*520,280+(i//2)*648
        d.rounded_rectangle((x,y,x+500,y+628),36,fill='white',outline=(240,205,120),width=3)
        a=Image.open(f'zhumahan/photos-ai/{name}.jpg').resize((440,440),Image.LANCZOS)
        a=a.point(lambda v:255 if v>246 else v)   # фон картинки — чисто белый
        c.paste(a,(x+30,y+8))
        d.text((x+250,y+470),it['kz'],font=fit(d,it['kz'],'Black',40,470),fill=(40,15,20),anchor='mm')
        d.text((x+250,y+514),it['ru'],font=fit(d,it['ru'],'SemiBold',28,470),fill=(120,100,100),anchor='mm')
        t=f"{it['price']} ₸"; f=font('Black',68); w=d.textlength(t,font=f)+70
        d.rounded_rectangle((x+250-w/2,y+536,x+250+w/2,y+618),41,fill=RED)
        d.text((x+250,y+577),t,font=f,fill='white',anchor='mm')
    d.text((540,1594),'Сурет — иллюстрация · Фото для иллюстрации',font=font('SemiBold',24),fill=(130,110,100),anchor='mm')
    c.save(f'output/zhumahan/zhemis-svet-{n+1}.jpg',quality=92)
