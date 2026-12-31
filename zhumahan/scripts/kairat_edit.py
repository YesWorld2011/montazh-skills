# Правка присланной открытки: подпись Қайрата, без «с наступающим». Из корня репозитория.
# Исходник: work/zhumahan-otkrytka/kairat_src.jpg (756x1344), шрифт Bad Script (OFL)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
src=Image.open('work/zhumahan-otkrytka/kairat_src.jpg').convert('RGB')
K=1080/src.width
im=src.resize((1080,1920),Image.LANCZOS)
def erase(x0,y0,x1,y1,f=40):  # координаты исходника; заливка фоном сверху и снизу
    global im
    x0,y0,x1,y1=[int(v*K) for v in (x0,y0,x1,y1)]
    a=np.array(im).astype(float)
    top=a[y0-6:y0,x0:x1].mean(0); bot=a[y1:y1+6,x0:x1].mean(0)
    k=np.ones(121)/121
    top,bot=[np.stack([np.convolve(np.pad(r[:,c],60,mode='edge'),k,'valid') for c in range(3)],1) for r in (top,bot)]
    w=np.linspace(0,1,y1-y0)[:,None,None]
    n=np.random.default_rng(1).normal(0,1.2,(y1-y0,x1-x0,1))
    a[y0:y1,x0:x1]=np.clip(top[None]*(1-w)+bot[None]*w+n,0,255)
    new=np.array(im).astype(float)
    wy=np.clip(np.minimum(np.arange(y1-y0),np.arange(y1-y0)[::-1])/6,0,1)[:,None]
    wx=np.clip(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/f,0,1)[None,:]
    m=(wy*wx)[...,None]
    new[y0:y1,x0:x1]=a[y0:y1,x0:x1]*m+new[y0:y1,x0:x1]*(1-m)
    im=Image.fromarray(new.astype(np.uint8))
erase(60,608,700,636)
erase(50,898,708,926)
erase(150,1112,606,1232)
D=ImageDraw.Draw(im)
I=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf',24)
def line(y,t): D.text((540,y*K),t,font=I,fill=(236,236,240),anchor='mm')
line(622,'Сізді Жаңа жылмен шын жүректен құттықтаймын!')
line(912.5,'Примите искренние поздравления с Новым годом!')
# подпись золотом
m=Image.new('L',im.size); M=ImageDraw.Draw(m)
S=ImageFont.truetype('work/zhumahan-otkrytka/badscript.ttf',52)
M.text((540,1140*K),'Құрметпен,',font=S,fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
M.text((540,1187*K),'Қайрат Амантайұлы',font=S,fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
ys=np.arange(1920); col=np.stack([np.interp(ys,[1600,1630,1660,1700,1730],v) for v in ((236,210,236,210,190),(212,180,212,180,160),(150,115,150,115,100))],1)
gold=Image.fromarray(np.repeat(col[:,None,:],1080,1).astype(np.uint8))
im.paste(gold,(0,0),m)
# заголовки без «2027»: вырезаем число и сдвигаем слова к центру (координаты уже 1080x1920)
from PIL import ImageFilter
def headline(y0,y1,left,right,gap=17):
    global im
    A,B=im.crop((left[0]-6,y0,left[1]+6,y1)),im.crop((right[0]-6,y0,right[1]+6,y1))
    erase(60/K,y0/K,1020/K,y1/K,20)
    x=(1080-(A.width-12+gap+B.width-12))//2-6
    for p in (A,B):
        m=Image.new('L',p.size,0); ImageDraw.Draw(m).rectangle((4,4,p.width-5,p.height-5),fill=255)
        im.paste(p,(x,y0),m.filter(ImageFilter.GaussianBlur(2)))
        x+=p.width-12+gap
# заголовок «Жаңа жыл құтты болсын» убран, казахский текст поднят на его место
block=im.crop((80,866,1000,1034))
erase(60/K,778/K,1020/K,850/K,20)
erase(70/K,866/K,1010/K,1034/K,20)
mk=Image.new('L',block.size,0); ImageDraw.Draw(mk).rectangle((10,6,block.width-11,block.height-7),fill=255)
im.paste(block,(80,824),mk.filter(ImageFilter.GaussianBlur(4)))
headline(1193,1262,(260,493),(634,816))
# лошадь убираем: на месте нуля рисуем обычный золотой «0»
a0=np.array(im).astype(float)
x0,y0,x1,y1=341,300,561,610
orig=np.array(im)
import cv2  # стираем только пиксели лошади и старого нуля, узор за ними остаётся
reg0=orig[y0:y1,x0:x1].astype(int)
horse=cv2.dilate(((reg0[...,0]-reg0[...,2]>-5)&(reg0[...,0]>55)).astype(np.uint8),np.ones((13,13),np.uint8))
full=np.zeros(orig.shape[:2],np.uint8); full[y0:y1,x0:x1]=horse*255
im=Image.fromarray(cv2.inpaint(orig,full,9,cv2.INPAINT_TELEA))
# золото берём с соседних цифр: по строкам средний цвет ярких пикселей
reg=orig[y0:y1,565:735].astype(float)
on=(reg[...,0]>140)&(reg[...,0]-reg[...,2]>50)
col=np.array([reg[i][on[i]].mean(0) if on[i].sum()>4 else (np.nan,)*3 for i in range(y1-y0)])
i=np.arange(y1-y0); ok=~np.isnan(col[:,0])
col=np.stack([np.interp(i,i[ok],col[ok,c]) for c in range(3)],1)
col=np.stack([np.convolve(np.pad(col[:,c],14,mode='edge'),np.ones(29)/29,'valid') for c in range(3)],1)
F=ImageFont.truetype('work/zhumahan-otkrytka/playfair.ttf',400); F.set_variation_by_axes([600])
g=Image.new('L',(600,600)); ImageDraw.Draw(g).text((300,300),'O',font=F,fill=255,anchor='mm')
g=g.crop(g.getbbox()).resize((184,268),Image.LANCZOS)
m=Image.new('L',im.size); m.paste(g,(362,320))
sh=Image.new('L',im.size); sh.paste(g,(367,328))
im.paste((8,16,30),(0,0),sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.65)))
fill=np.zeros((1920,1080,3)); fill[y0:y1]=col[:,None,:]
mm=np.array(m).astype(float)/255; bl=np.array(m.filter(ImageFilter.GaussianBlur(3))).astype(float)/255
rel=(np.roll(bl,(4,3),(0,1))-np.roll(bl,(-4,-3),(0,1)))  # фаска: свет сверху слева
fill=np.clip(fill-rel[...,None]*np.array((110,95,70)),0,255)
out=np.array(im).astype(float)*(1-mm[...,None])+fill*mm[...,None]
im=Image.fromarray(out.astype(np.uint8))
im.save('output/zhumahan/kairat-qurmetpen-2027-v4.jpg',quality=94)
