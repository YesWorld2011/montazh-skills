# Правка присланной открытки: подпись Қайрата, без «с наступающим». Из корня репозитория.
# Исходник: work/zhumahan-otkrytka/kairat_src.jpg (756x1344), шрифт Bad Script (OFL)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
src=Image.open('work/zhumahan-otkrytka/kairat_src.jpg').convert('RGB')
K=1080/src.width
im=src.resize((1080,1920),Image.LANCZOS)
def erase(x0,y0,x1,y1):  # координаты исходника; заливка фоном сверху и снизу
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
    wx=np.clip(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/40,0,1)[None,:]
    m=(wy*wx)[...,None]
    new[y0:y1,x0:x1]=a[y0:y1,x0:x1]*m+new[y0:y1,x0:x1]*(1-m)
    im=Image.fromarray(new.astype(np.uint8))
erase(60,608,700,636)
erase(50,898,708,926)
erase(150,1112,606,1232)
D=ImageDraw.Draw(im)
I=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf',24)
def line(y,t): D.text((540,y*K),t,font=I,fill=(236,236,240),anchor='mm')
line(622,'Сізді Жаңа 2027 жылмен шын жүректен құттықтаймын!')
line(912.5,'Примите искренние поздравления с Новым 2027 годом!')
# подпись золотом
m=Image.new('L',im.size); M=ImageDraw.Draw(m)
S=ImageFont.truetype('work/zhumahan-otkrytka/badscript.ttf',52)
M.text((540,1140*K),'Құрметпен,',font=S,fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
M.text((540,1187*K),'Қайрат Амантайұлы',font=S,fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
ys=np.arange(1920); col=np.stack([np.interp(ys,[1600,1630,1660,1700,1730],v) for v in ((236,210,236,210,190),(212,180,212,180,160),(150,115,150,115,100))],1)
gold=Image.fromarray(np.repeat(col[:,None,:],1080,1).astype(np.uint8))
im.paste(gold,(0,0),m)
im.save('output/zhumahan/kairat-qurmetpen-2027-v2.jpg',quality=94)
