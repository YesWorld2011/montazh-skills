"""Моушн-реклама SAAD. Вырезанные товары — work/zhumahan-saad/cut/*.png
  python3 zhumahan/scripts/saad_motion.py sheet | (без аргумента — видео)"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import render as R
W,H=R.W,R.H; GOLD=(240,200,90); YEL=(255,212,10); DARK=(6,44,22)
WORK=os.path.join(ROOT,'work/zhumahan-saad')

def cut(n):
    a=Image.open(f'{WORK}/cut/{n}.png').convert('RGBA')
    if n=='day':   # место, где упаковку закрывал палец
        k=a.width/580; p=np.array(a); box=p[int(28*k):int(160*k),int(4*k):int(92*k)]
        ref=p[int(200*k):int(215*k),int(30*k):int(60*k),:3].reshape(-1,3)
        hole=box[...,3]<200; box[hole,:3]=np.median(ref,0); box[hole,3]=255; a=Image.fromarray(p)
    if n=='powder':   # чёрный рукав над пакетом
        p=np.array(a); top=p[:int(a.height*.22)]; top[top[...,:3].max(-1)<85,3]=0; a=Image.fromarray(p); a=a.crop(a.getbbox())
    return ImageEnhance.Brightness(a).enhance(1.05)
IMG={n:cut(n) for n in 'spray powder daily day night wipes'.split()}

def sc(kind,kz,ru,voice,n=2): return dict(kind=kind,kz=kz,ru=ru,voice=voice,shots=[{}]*n)
S=dict(music='bright',scenes=[
 sc('intro','SAAD өнімдері','Товары SAAD','[excited] «Жұмахан» супермаркетінде Саад өнімдері бар!'),
 sc('spray','Май мен қақты кетіретін құрал','Средство от жира и нагара','Май мен қақты кетіретін құрал — 3200 теңге.'),
 sc('powder','Кір жуатын ұнтақ','Стиральный порошок','Кір жуатын ұнтақ — 7500 теңге.'),
 sc('wipes','Ас үйге арналған ылғалды майлықтар','Влажные салфетки для кухни','Ас үйге арналған ылғалды майлықтар, 80 дана — 2100 теңге.'),
 sc('pads','Aime төсемдері','Прокладки Aime · 6 слоёв','Эйм төсемдері: күнделікті — 2400 теңге, күндізгі мен түнгі — 1200 теңгеден.',3),
 sc('outro','«Жұмахан» супермаркетіне келіңіздер!','Ждём вас в супермаркете «Жумахан»!','[excited] «Жұмахан» супермаркетіне келіңіздер!'),
])

def ease(x): x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2
yy,xx=np.mgrid[0:H//4,0:W//4]*4.0
R2=np.hypot(xx-540,yy-880); ANG=np.arctan2(yy-880,xx-540)
def background(t):
    g=np.clip(1-R2/1250,0,1)[...,None]
    base=np.array((5,58,30))+g*np.array((22,100,48))
    rays=(np.clip(np.sin(ANG*12+t*.5)*3,0,1)*np.clip(1-R2/1100,0,1))[...,None]*18
    return Image.fromarray((base+rays).clip(0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR).convert('RGBA')

DOTS=np.random.default_rng(5).random((28,3))
def sparkles(dr,t):
    for i,(x,y,z) in enumerate(DOTS):
        px=(x*W+40*np.sin(t+i))%W; py=(y*H-t*(30+70*z))%H
        r=(5+13*z)*(.6+.4*np.sin(t*3+i))
        dr.polygon([(px,py-r),(px+r*.25,py-r*.25),(px+r,py),(px+r*.25,py+r*.25),(px,py+r),(px-r*.25,py+r*.25),(px-r,py),(px-r*.25,py-r*.25)],fill=(255,228,150))

CACHE={}
def fit(n,w,h):
    k=(n,w,h)
    if k not in CACHE:
        a=IMG[n]; s=min(w/a.width,h/a.height); CACHE[k]=a.resize((int(a.width*s),int(a.height*s)),Image.LANCZOS)
    return CACHE[k]

def put(c,n,cx,cy,w,h,lt,t,delay=0,dx=0,dy=0,rot=0,shine=True):
    q=(lt-delay)/.45
    if q<=0: return
    e=ease(q); a=fit(n,w,h)
    if shine:
        u=((lt-delay-.7)%2.2)/.6
        if 0<u<1:
            gx=int(-200+u*(a.width+400)); band=Image.new('L',a.size,0)
            ImageDraw.Draw(band).polygon([(gx,0),(gx+90,0),(gx-60,a.height),(gx-150,a.height)],fill=90)
            band=Image.composite(band,Image.new('L',a.size,0),a.getchannel('A')).filter(ImageFilter.GaussianBlur(14))
            a=a.copy(); al=a.getchannel('A'); a.paste((255,255,255,255),(0,0),band); a.putalpha(al)
    a=a.rotate(rot+(1-e)*25+1.5*np.sin(t*1.7+delay*5),expand=True,resample=Image.BICUBIC)
    x=int(cx+(1-e)*dx-a.width/2); y=int(cy+(1-e)*dy+10*np.sin(t*2.2+delay*4)-a.height/2)
    sh=Image.new('RGBA',(a.width+120,a.height+120),(0,0,0,0))
    sh.paste((0,20,8,130),(60,60),a.getchannel('A'))
    sh=sh.resize((sh.width//4,sh.height//4)).filter(ImageFilter.GaussianBlur(6)).resize(sh.size)
    c.paste(sh,(x-60+14,y-60+30),sh); c.paste(a,(x,y),a)

def pill(c,cx,cy,text,size,lt,delay,fill=YEL,ink=(30,10,20),tilt=0):
    z=ease((lt-delay)/.3)
    if lt<=delay or z<.05: return
    f=R.font('Black',size); w=int(f.getlength(text))+int(size*.95); h=int(size*1.6)
    b=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(b)
    d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=fill,outline='white',width=max(3,size//18))
    d.text((w/2,h/2),text,font=f,fill=ink,anchor='mm')
    b=b.resize((max(1,int(w*z)),max(1,int(h*z))),Image.BICUBIC).rotate(tilt,expand=True,resample=Image.BICUBIC)
    c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))

def chips(c,items,lt):
    for i,s in enumerate(items):
        e=ease((lt-.5-i*.25)/.35)
        if lt>.5+i*.25: pill(c,540+(1-e)*(900 if i else -900),300+i*86,s,40,lt,.5+i*.25,fill=(255,255,255),ink=(10,92,46))

class Motion(R.Video):
    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        s=self.s['scenes'][k]; lt=t-self.starts[k]; kind=s['kind']
        if k==0: lt+=.9   # первый кадр — обложка: товары уже на месте
        c=background(t); dr=ImageDraw.Draw(c); sparkles(dr,t)
        if kind in ('intro','outro'):
            put(c,'wipes',830,610,440,520,lt,t,.15,dx=700,shine=False)
            put(c,'day',290,560,480,360,lt,t,.05,dx=-700,rot=8,shine=False)
            put(c,'daily',270,1290,470,300,lt,t,.25,dx=-700,rot=-6,shine=False)
            put(c,'night',810,1290,480,360,lt,t,.35,dx=700,rot=5,shine=False)
            put(c,'powder',650,960,520,680,lt,t,.1,dy=900)
            put(c,'spray',290,940,300,760,lt,t,.2,dy=900)
            if kind=='intro': pill(c,540,298,'Үйге керек тауарлар',50,lt,.6,fill=(255,255,255),ink=(10,92,46))
        elif kind=='pads':
            rows=[('daily',520,'2400','Күнделікті · 30 дана'),('day',890,'1200','Күндізгі · 10 дана'),('night',1260,'1200','Түнгі · 8 дана')]
            for i,(n,y,price,name) in enumerate(rows):
                d=.1+i*.55
                put(c,n,375,y,600,310,lt,t,d,dx=-900)
                pill(c,875,y-20,f'{price} ₸',70,lt,d+.25,tilt=-5)
                pill(c,790,y+100,name,30,lt,d+.35,fill=(255,255,255),ink=(10,92,46))
        else:
            box,items,price,pos={'spray':((520,1000),['Фосфорсыз · без фосфора','Қатты сіңген кірге'],'3200',(805,1300)),
                'powder':((900,960),['Сезімтал теріге арналған','Үнемді · экономичный'],'7500',(800,1360)),
                'wipes':((900,960),['80 дана · 80 штук','Ас үйге · для кухни'],'2100',(800,1360))}[kind]
            rr=430+14*np.sin(t*3); dr.ellipse((540-rr,900-rr,540+rr,900+rr),outline=GOLD,width=5)
            put(c,kind,540,945,*box,lt,t,0,dy=1100)
            chips(c,items,lt)
            if price: pill(c,*pos,f'{price} ₸',112,lt,.45,tilt=-6)
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,50,830,220),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,105),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,175),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,s['kz'],s['ru'],(1-min(lt/.3,1))**3*60)
        # переход: косая полоса
        for b in self.starts[1:-1]:
            u=(t-b+.18)/.36
            if 0<u<1:
                x=-1700+u*3400
                for off,col in ((0,GOLD),(130,(20,128,62)),(1000,GOLD)):
                    wd=130 if off!=130 else 870
                    dr.polygon([(x+off,0),(x+off+wd,0),(x+off+wd-350,H),(x+off-350,H)],fill=col)
        return c.convert('RGB')

os.makedirs(WORK,exist_ok=True)
sheet=sys.argv[1:]==['sheet']
v=Motion(S,WORK,with_voice=not sheet)
if sheet:
    n=len(v.durs); g=Image.new('RGB',(360*3,640*2))
    for k in range(n): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.8)).resize((360,640),Image.LANCZOS),((k%3)*360,(k//3)*640))
    g.save(f'{WORK}/sheet.jpg'); sys.exit()
print('длина',v.dur)
if v.dur>30: sys.exit('длиннее 30 с')
v.audio(f'{WORK}/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/saad-motion.mp4')
rate=int(min(4000,14*8*1024/v.dur-160))
R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','22','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(out,os.path.getsize(out)/1e6,'МБ')
