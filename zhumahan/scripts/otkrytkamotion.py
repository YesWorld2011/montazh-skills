# Моушн-поздравление под музыку пользователя, без голоса.
# Из корня: python3 zhumahan/scripts/otkrytkamotion.py <файл с музыкой> [sheet]
import sys,os,math,subprocess
sys.path[:0]=['zhumahan/scripts']
import otkrytka as o, numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H,FPS,DUR=1152,2048,30,32.0
MARAL='maral' in sys.argv
OUT='output/zhumahan/otkrytka-2027-motion%s.mp4'%('-maral' if MARAL else '')
WHITE,YEL=(255,255,255),(255,224,130)
bg=o.base()

def layer(fn):
    l=Image.new('RGBA',(W,H)); fn(l); box=l.getbbox(); return l.crop(box),box
def T(y,t,size,fill=o.NAVY,style='Bold',mw=1000):
    return layer(lambda c:o.text(c,y,t,size,fill,style,mw))
def logo_fn(c): o.logo(c,285,None)
def box_fn(c):
    ImageDraw.Draw(c).rounded_rectangle((150,1030,1002,1300),40,fill=(255,255,255,238),outline=o.GOLD,width=5)
def E(name,lay,t,kind,d=.8): return dict(im=lay[0],box=lay[1],t=t,kind=kind,d=d,name=name)

els=[
 E('glass',layer(lambda c:o.glass(c,(60,500,1092,1090))),2.4,'fade',1.0),
 E('logo',layer(logo_fn),.6,'drop',1.1),
 E('a',T(555,'Құрметті Қалбатау ауылының',52,style='BoldItalic'),3.2,'wipe',1.3),
 E('b',T(625,'тұрғындары және тұтынушыларымыз!',52,style='BoldItalic'),4.4,'wipe',1.5),
 E('r1',layer(lambda c:o.rule(c,690)),5.9,'grow',.8),
 E('c',T(750,'Сіздерді келе жатқан',48),7.0,'rise'),
]
# крупная строка — по буквам
big='Жаңа 2027 жылмен'; size=92
while o.F(size,'BoldItalic').getlength(big)>980: size-=2
f=o.F(size,'BoldItalic'); x=W/2-f.getlength(big)/2
for i,ch in enumerate(big):
    if ch!=' ':
        def fn(c,px=x+f.getlength(big[:i]),ch=ch):
            ImageDraw.Draw(c).text((px,845),ch,font=f,fill=o.GREEN,anchor='lm',stroke_width=3,stroke_fill=WHITE)
        els.append(E(f'big{i}',layer(fn),8.2+i*.11,'pop',.6))
els+=[
 E('d',T(935,'шын жүректен құттықтаймыз!',52),11.0,'rise'),
 E('r2',layer(lambda c:o.rule(c,1000)),11.8,'grow',.8),
 E('box',layer(box_fn),13.0,'pop',.8),
 E('e',T(1085,'Жаңа жыл әр шаңыраққа',44,mw=790),13.7,'wipe',1.2),
 E('g',T(1143,'береке, молшылық, амандық пен',44,mw=790),15.0,'wipe',1.4),
 E('h',T(1222,'бақыт әкелсін!',68,o.GREEN,'BoldItalic',790),16.8,'pop',.9),
 E('plate',layer(lambda c:o.plate(c,(120,1590,1032,1960))),19.0,'up',1.0),
 E('s1',T(1650,'Ізгі тілектермен,',36,o.CREAM,'BoldItalic'),20.1,'rise'),
 E('s2',T(1718,'Қайрат Амантайұлы,',54,YEL,mw=840),20.9,'wipe',1.1),
 E('s3',T(1788,'Марал Серікқұлқызы',54,YEL,mw=840),22.0,'wipe',1.1),
 E('s4',T(1858,'және «Жұмахан» супермаркетінің',36,o.CREAM,mw=840),23.3,'rise'),
 E('s5',T(1908,'ұжымы!',36,o.CREAM),23.8,'rise'),
]
if MARAL:  # подпись только от Марал
    els=[e for e in els if e['name'] not in('s2','s3')]
    els.append(E('s3',T(1753,'Марал Серікқұлқызы',60,YEL,mw=840),21.2,'pop',1.0))
def back(p): s=1.9; p-=1; return p*p*((s+1)*p+s)+1
def ease(p): return 1-(1-p)**3
def alpha(im,a):
    if a>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(a,0)))); return im
def put(c,im,x,y): c.alpha_composite(im,(int(x),int(y))) if x>=0 and y>=0 else c.paste(im,(int(x),int(y)),im)

rng=np.random.default_rng(5)
flakes=rng.random((90,3)); stars=rng.random((34,3))
bursts=[(t,x,y,col) for t,x,y,col in [(9.6,190,520,(255,200,40)),(10.3,960,600,(20,170,80)),(11.0,600,400,(230,60,60)),
   (17.2,200,1420,(255,200,40)),(17.9,930,1380,(60,140,255)),(24.6,250,470,(255,200,40)),(25.5,900,450,(230,60,60)),
   (26.6,576,1440,(20,170,80)),(27.8,210,1400,(230,60,60)),(28.9,930,1430,(255,200,40))]]
def star(D,x,y,r,a):
    q=r*.22
    D.polygon([(x,y-r),(x+q,y-q),(x+r,y),(x+q,y+q),(x,y+r),(x-q,y+q),(x-r,y),(x-q,y-q)],fill=(255,214,90,int(a)))

def frame(t):
    z=1+.08*(1-ease(min(t/6,1)))
    w,h=W/z,H/z
    c=bg.transform((W,H),Image.EXTENT,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2),Image.BICUBIC)
    for e in els:
        p=(t-e['t'])/e['d']
        if p<=0: continue
        p=min(p,1); im=e['im']; x0,y0,x1,y1=e['box']; x,y=x0,y0; k=e['kind']
        if k=='fade': im=alpha(im,p)
        elif k=='drop': y=-(y1-y0)+(y0+(y1-y0))*back(p)
        elif k=='up': y=H+(y0-H)*back(p)
        elif k=='rise': y=y0+50*(1-ease(p)); im=alpha(im,p*1.6)
        elif k in('pop','grow'):
            if p<1:
                s=max(back(p),.05); nw,nh=im.width,im.height
                sx,sy=(max(ease(p),.02),1) if k=='grow' else (s,s)
                im=im.resize((max(1,int(nw*sx)),max(1,int(nh*sy))),Image.BICUBIC)
                x=(x0+x1)/2-im.width/2; y=(y0+y1)/2-im.height/2
                im=alpha(im,p*2)
        elif k=='wipe' and p<1:
            edge=p*(im.width+90)
            ramp=np.clip((edge-np.arange(im.width))/90,0,1)
            a=(np.asarray(im.getchannel('A'))*ramp).astype(np.uint8)
            im=im.copy(); im.putalpha(Image.fromarray(a))
        if x>=0 and y>=0 and x+im.width<=W and y+im.height<=H: c.alpha_composite(im,(int(x),int(y)))
        else: c.paste(im,(int(x),int(y)),im)
    fx=Image.new('RGBA',(W,H)); D=ImageDraw.Draw(fx)
    for tb,bx,by,col in bursts:
        a=t-tb
        if 0<=a<1.5:
            r=190*ease(a/1.5)
            for i in range(26):
                ang=i*math.tau/26; rr=r*(1 if i%2 else .62)
                px,py=bx+rr*math.cos(ang),by+rr*math.sin(ang)+60*a*a
                d=7*(1-a/1.5)+2
                D.line((px-.18*rr*math.cos(ang),py-.18*rr*math.sin(ang),px,py),fill=col+(int(255*(1-a/1.5)),),width=max(2,int(d*.7)))
                D.ellipse((px-d,py-d,px+d,py+d),fill=col+(int(255*(1-a/1.5)),))
    for x,y,s in stars:  # мерцающие блёстки по краям
        v=math.sin(t*3+s*40)
        if v>0:
            px=x*120+(0 if s<.5 else W-120); star(D,px,250+y*1700,8+18*v,235*v)
    for x,y,s in flakes:
        px=(x*W+28*math.sin(t+s*9))%W; py=(y*H+t*(45+100*s))%H; r=2+4*s
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255,210))
    c.alpha_composite(fx)
    # блик по плашкам
    for t0,box in ((2.0,(300,285,852,475)),(18.0,(150,1030,1002,1300)),(25.0,(120,1590,1032,1960)),(28.5,(300,285,852,475))):
        p=(t-t0)/1.1
        if 0<p<1:
            x0,y0,x1,y1=box; bw,bh=x1-x0,y1-y0
            g=Image.new('L',(bw,bh)); d=ImageDraw.Draw(g); px=-200+p*(bw+400)
            d.polygon([(px,0),(px+80,0),(px-40,bh),(px-120,bh)],fill=120)
            m=Image.new('L',(bw,bh)); ImageDraw.Draw(m).rounded_rectangle((0,0,bw-1,bh-1),48,fill=255)
            g=Image.composite(g.filter(ImageFilter.GaussianBlur(12)),Image.new('L',(bw,bh)),m)
            s=Image.new('RGBA',(bw,bh),(255,250,220,0)); s.putalpha(g); c.alpha_composite(s,(x0,y0))
    return c.convert('RGB').resize((1080,1920),Image.BICUBIC)

if 'sheet' in sys.argv:
    g=Image.new('RGB',(2160,960))
    for i,t in enumerate((1.2,9.0,10.6,17.4,21.3,30)): g.paste(frame(t).resize((360,640)),(i*360,0))
    g.crop((0,0,2160,640)).save('work/zhumahan-otkrytka/motion.jpg'); sys.exit()
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i',sys.argv[1],
    '-map','0:v','-map','1:a','-t',str(DUR),'-af',f'alimiter=limit=0.95,afade=t=out:st={DUR-1.5}:d=1.5',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-maxrate','3600k','-bufsize','7200k','-preset','slow','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): enc.stdin.write(frame(i/FPS).tobytes())
enc.stdin.close()
if enc.wait(): sys.exit('ffmpeg error')
print(os.path.getsize(OUT)/1e6)
