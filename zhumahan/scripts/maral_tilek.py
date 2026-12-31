# Личное поздравление Марал Серікқұлқызы (без плашки магазина), моушн под музыку, без голоса.
# Из корня: python3 zhumahan/scripts/otkrytkamotion.py <файл с музыкой> [sheet]
import sys,os,math,subprocess
sys.path[:0]=['zhumahan/scripts']
import otkrytka as o, numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W,H,FPS,DUR=1152,2048,30,56.0
OUT='output/zhumahan/maral-tilek-2027.mp4'
WHITE,YEL=(255,255,255),(255,224,130)
bg=o.base()

def layer(fn):
    l=Image.new('RGBA',(W,H)); fn(l); box=l.getbbox(); return l.crop(box),box
def T(y,t,size,fill=o.NAVY,style='Bold',mw=1000):
    return layer(lambda c:o.text(c,y,t,size,fill,style,mw))
o.F=lambda s,n='Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-{n}.ttf',s)
def E(name,lay,t,kind,d=.8): return dict(im=lay[0],box=lay[1],t=t,kind=kind,d=d,name=name)
els=[E('glass',layer(lambda c:o.glass(c,(45,385,1107,1770),232)),.3,'fade',1.0)]
y,t=460,1.0
def add(lines,size,col=o.NAVY,style='BoldItalic',step=64,kind='wipe',d=1.6,every=2.0,gap=44):
    global y,t
    for line in lines:
        els.append(E('l%d'%len(els),T(y,line,size,col,style,1010),t,kind,d)); y+=step; t+=every
    y+=gap
add(['2027 ЖЫЛ ӨМІРІҢДЕГІ','ЕҢ ӘДЕМІ ЖЫЛ БОЛСЫН...'],64,o.GREEN,'Bold',76,'pop',.9,1.1,14)
add(['2027 жыл берекелі жыл болсын.','Үйіңнен күлкі, дастарқаныңнан береке үзілмесін.','Жақындарың аман болып, бір дастарқан басында','асықпай әңгімелесетін кештерің көп болсын.'],42)
add(['Көптен күткен жақсы хабарың келіп,','қуанышыңды кімге бірінші айтарыңды','білмей қалатын','бақытты сәттерің көп болсын.'],42)
add(['Алла жүрегіңдегі ең аяулы тілегіңді','қайырымен нәсіп етсін.','Бір күні осы жылды еске алып,','«2027 жыл менің өмірімдегі ең әдемі жыл болды»','деп күлімсіреп отырғайсың.'],42)
add(['Келер жылы «Аллаға шүкір, мен бақыттымын»','дейтін күндерің көп болсын. Әумин.'],42,o.GREEN)
els+=[E('plate',layer(lambda c:o.plate(c,(190,1785,962,1975))),t,'up',1.0),
      E('s1',T(1842,'Ізгі тілекпен,',38,o.CREAM,'BoldItalic'),t+.9,'rise'),
      E('s2',T(1915,'Марал Серікқұлқызы',56,YEL,mw=700),t+1.6,'pop',1.0)]
print('конец текста',y,'подпись на',t)
def back(p): s=1.9; p-=1; return p*p*((s+1)*p+s)+1
def ease(p): return 1-(1-p)**3
def alpha(im,a):
    if a>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(a,0)))); return im
def put(c,im,x,y): c.alpha_composite(im,(int(x),int(y))) if x>=0 and y>=0 else c.paste(im,(int(x),int(y)),im)

rng=np.random.default_rng(5)
flakes=rng.random((90,3)); stars=rng.random((34,3))
bursts=[(t,x,y,col) for t,x,y,col in [(2.2,190,420,(255,200,40)),(2.8,960,430,(230,60,60)),(48.5,200,1700,(255,200,40)),(49.6,950,1690,(20,170,80)),(52,230,420,(230,60,60)),(53.2,930,430,(255,200,40)),(55.5,576,1720,(60,140,255))]]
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
            px=x*26+(8 if s<.5 else W-34); star(D,px,250+y*1700,7+13*v,235*v)
    for x,y,s in flakes:
        px=(x*W+28*math.sin(t+s*9))%W; py=(y*H+t*(45+100*s))%H; r=2+4*s
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255,210))
    c.alpha_composite(fx)
    # блик по плашкам
    for t0,box in ((47.0,(190,1785,962,1975)),(54.0,(190,1785,962,1975))):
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
    for i,t in enumerate((2.5,12,24,36,48,58)): g.paste(frame(t).resize((360,640)),(i*360,0))
    g.crop((0,0,2160,640)).save('work/zhumahan-otkrytka/maral.jpg'); sys.exit()
frame(59.0).save('output/zhumahan/maral-tilek-2027.jpg',quality=92)
if 'card' in sys.argv: sys.exit()
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i',sys.argv[1],
    '-map','0:v','-map','1:a','-t',str(DUR),'-af',f'alimiter=limit=0.95,afade=t=out:st={DUR-1.5}:d=1.5',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-maxrate','3600k','-bufsize','7200k','-preset','slow','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): enc.stdin.write(frame(i/FPS).tobytes())
enc.stdin.close()
if enc.wait(): sys.exit('ffmpeg error')
print(os.path.getsize(OUT)/1e6)
