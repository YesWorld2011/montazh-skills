# Открытка Қайрата: простой текст қаз + рус на том же дизайне. Из корня репозитория.
# Основа: output/zhumahan/kairat-qurmetpen-2027-v4.jpg
import numpy as np
from PIL import Image,ImageDraw,ImageFont
im=Image.open('output/zhumahan/kairat-qurmetpen-2027-v4.jpg').convert('RGB')
def erase(y0,y1,x0=82,x1=998):  # заливка фоном
    global im
    a=np.array(im).astype(float)
    k=np.ones(161)/161
    top,bot=[np.stack([np.convolve(np.pad(r[:,c],80,mode='edge'),k,'valid') for c in range(3)],1)
             for r in (a[y0-8:y0,x0:x1].mean(0),a[y1:y1+8,x0:x1].mean(0))]
    w=np.linspace(0,1,y1-y0)[:,None,None]
    new=top[None]*(1-w)+bot[None]*w+np.random.default_rng(1).normal(0,1.2,(y1-y0,x1-x0,1))
    wy=np.clip(np.minimum(np.arange(y1-y0),np.arange(y1-y0)[::-1])/8,0,1)[:,None]
    wx=np.clip(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/14,0,1)[None,:]
    m=(wy*wx)[...,None]
    a[y0:y1,x0:x1]=new*m+a[y0:y1,x0:x1]*(1-m)
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
erase(798,1062)
erase(1176,1492)
D=ImageDraw.Draw(im)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
WHITE,GOLD=(240,240,244),(231,204,146)
def line(y,t,size=38,col=WHITE,n='Regular'):
    while F(n,size).getlength(t)>860: size-=1
    D.text((540,y),t,font=F(n,size),fill=col,anchor='mm')
# сверху по-казахски, под снежинкой по-русски
line(830,'Жаңа жылыңызбен',46,GOLD,'SemiBold')
line(888,'шын жүректен құттықтаймын!',46,GOLD,'SemiBold')
for y,t in zip((950,996,1042),('Жаңа жыл әр үйге тыныштық, береке әкелсін!',
    'Денсаулығыңыз мықты, ісіңіз алға бассын,','дастарханыңыз мол болсын!')): line(y,t,34)
line(1215,'От всей души поздравляю вас',42,GOLD,'SemiBold')
line(1270,'с Новым годом!',42,GOLD,'SemiBold')
for y,t in zip((1335,1381,1427,1473),('Пусть в каждом доме будут мир и достаток,',
    'здоровье крепким, дела — успешными,','а стол всегда полным!','Пусть сбываются ваши мечты!')): line(y,t,34)
im.save('output/zhumahan/kairat-qurmetpen-2027-v6.jpg',quality=94)
