# Новогодняя открытка 9:16 (қаз + рус). Из корня: python3 zhumahan/scripts/otkrytka.py
# Фон (нарисован нейросетью): work/zhumahan-otkrytka/bg.jpg
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1152,2048
NAVY,GREEN,DEEP,GOLD,CREAM=(22,36,82),(14,104,52),(6,66,34),(212,166,60),(255,250,236)
F=lambda s,n='Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerif-{n}.ttf',s)

def base():
    return Image.open('work/zhumahan-otkrytka/bg.jpg').convert('RGBA')
def glass(c,box,alpha=215,r=46):
    l=Image.new('RGBA',c.size); ImageDraw.Draw(l).rounded_rectangle(box,r,fill=(255,255,255,alpha))
    c.alpha_composite(l.filter(ImageFilter.GaussianBlur(10)))
def text(c,y,t,size,fill=NAVY,style='Bold',mw=1000):
    D=ImageDraw.Draw(c)
    while F(size,style).getlength(t)>mw: size-=2
    D.text((W/2,y),t,font=F(size,style),fill=fill,anchor='mm',stroke_width=2,stroke_fill=(255,255,255) if fill!=(255,255,255) and fill!=CREAM and fill!=(255,224,130) else DEEP)
def plate(c,box,fill=GREEN):
    D=ImageDraw.Draw(c); x0,y0,x1,y1=box
    D.rounded_rectangle(box,48,fill=fill,outline=GOLD,width=8)
    D.rounded_rectangle((x0+16,y0+16,x1-16,y1-16),34,outline=(250,222,140),width=3)
def rule(c,y):
    D=ImageDraw.Draw(c)
    D.line((300,y,540,y),fill=GOLD,width=4); D.line((612,y,852,y),fill=GOLD,width=4)
    D.polygon([(576,y-18),(594,y),(576,y+18),(558,y)],fill=GOLD)
def logo(c,top,small):
    plate(c,(300,top,852,top+190))
    text(c,top+72,'«ЖҰМАХАН»' if not small else '«ЖУМАХАН»',68,(255,255,255))
    text(c,top+138,small or 'супермаркеті',40,(255,224,130))

def kz(maral=False):
    c=base(); glass(c,(60,500,1092,1090))
    logo(c,285,None)
    text(c,555,'Құрметті Қалбатау ауылының',52,style='BoldItalic')
    text(c,625,'тұрғындары және тұтынушыларымыз!',52,style='BoldItalic')
    rule(c,690)
    text(c,750,'Сіздерді келе жатқан',48)
    text(c,845,'Жаңа 2027 жылмен',92,GREEN,'BoldItalic')
    text(c,935,'шын жүректен құттықтаймыз!',52)
    rule(c,1000)
    glass(c,(150,1030,1002,1300),235)
    D=ImageDraw.Draw(c); D.rounded_rectangle((150,1030,1002,1300),40,outline=GOLD,width=5)
    text(c,1085,'Жаңа жыл әр шаңыраққа',44,mw=790)
    text(c,1143,'береке, молшылық, амандық пен',44,mw=790)
    text(c,1222,'бақыт әкелсін!',68,GREEN,'BoldItalic',790)
    plate(c,(120,1590,1032,1960))
    text(c,1650,'Ізгі тілектермен,',36,CREAM,'BoldItalic')
    if maral:
        text(c,1753,'Марал Серікқұлқызы',60,(255,224,130),mw=840)
    else:
        text(c,1718,'Қайрат Амантайұлы,',54,(255,224,130),mw=840)
        text(c,1788,'Марал Серікқұлқызы',54,(255,224,130),mw=840)
    text(c,1858,'және «Жұмахан» супермаркетінің',36,CREAM,mw=840)
    text(c,1908,'ұжымы!',36,CREAM)
    return c

def ru():
    c=base(); glass(c,(55,475,1097,1600),228)
    logo(c,270,'супермаркет')
    y=530
    def p(lines,size=37,col=NAVY,style='Bold',step=52,gap=26):
        nonlocal y
        for t in lines: text(c,y,t,size,col,style,980); y+=step
        y+=gap
    p(['Уважаемые жители села Калбатау','и дорогие наши покупатели!'],44,style='BoldItalic',step=58,gap=12)
    p(['От всей души поздравляем вас с наступающим'],37,gap=10)
    p(['Новым 2027 годом!'],76,GREEN,'BoldItalic',80,14)
    p(['Искренне благодарим каждого из вас за доверие,','поддержку и выбор супермаркета «Жумахан»','на протяжении всего года!'],35,step=48,gap=12)
    rule(c,y-14); y+=26
    p(['Пусть Новый год принесёт в каждый дом счастье,','крепкое здоровье, мир, благополучие и достаток.','Пусть ваши семьи будут окружены любовью','и теплом, столы всегда будут полными,','а сердца — наполнены радостью!','Желаем всем добра, спокойствия','и исполнения самых заветных желаний!'],35,step=48,gap=12)
    rule(c,y-14); y+=26
    p(['Спасибо, что выбираете нас и остаётесь с нами!','Будем рады и дальше видеть вас','среди наших покупателей!'],35,GREEN,step=48,gap=0)
    print('низ текста',y)
    plate(c,(110,1640,1042,1975))
    text(c,1698,'С наилучшими пожеланиями,',36,CREAM,'BoldItalic')
    text(c,1766,'Кайрат Амантаевич,',52,(255,224,130),mw=860)
    text(c,1834,'Марал Сериккуловна',52,(255,224,130),mw=860)
    text(c,1902,'и коллектив супермаркета «Жумахан»!',36,CREAM,mw=860)
    return c

if __name__=='__main__':
    kz(True).convert('RGB').save('output/zhumahan/otkrytka-2027-maral.jpg',quality=92)
    kz().convert('RGB').save('output/zhumahan/otkrytka-2027-kz.jpg',quality=92)
    ru().convert('RGB').save('output/zhumahan/otkrytka-2027-ru.jpg',quality=92)
