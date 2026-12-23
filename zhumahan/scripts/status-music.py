import os,glob,subprocess,sys,wave,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30;IN='../../input/zhumahan-2/'
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
for n,src in (('t1','20261223_162513.mp4'),('t2','20261223_162537.mp4'),('g','20261223_153213.mp4'),('c','VID-20261223-WA0091.mp4')):
    os.makedirs(f'fr/{n}',exist_ok=True)
    if not os.path.exists(f'fr/{n}/0001.jpg'):
        cut=['-t','8'] if n=='c' else []
        subprocess.run(['ffmpeg','-v','error',*cut,'-i',IN+src,'-vf','fps=30,scale=1080:1944,crop=1080:1920,eq=saturation=1.12:gamma=1.05','-q:v','2',f'fr/{n}/%04d.jpg'],check=True)
def ph(n):
    a=ImageOps.exif_transpose(Image.open(f'{IN}20261223_{n}.jpg')).convert('RGB');a.thumbnail((2400,2400));return a
P={n:ph(n) for n in ('153242','153356')}
# (источник, начало, длина, надпись, перевод, эллипс резкости)
B=60/120   # доля такта, склейки под музыку
S=[('t1',0.2,7,"Жаңа жыл жақындады!","Новый год всё ближе!",(540,1060,500,860)),
   ('t2',0.0,7,"Шыршалар келді","Новогодние ёлочки",((600,720,200,460),(540,1420,500,520))),
   ('y',11.3,6,"Аяз атасы бар сыйлық — 500 ₸","Подарок с Дедом Морозом — 500 ₸",(470,1545)),
   ('y',14.0,5,"Үлкен сыйлық — 4 100 ₸","Большой подарочный набор",(470,1545)),
   ('y',4.9,5,"Балаларға таңдау өте көп","Большой выбор для детей",(250,1340)),
   ('y',23.3,7,"Сыйлыққа тапсырыс аламыз","Мешки на заказ: 25+1 и 50+2 в подарок",(250,1040)),
   ('g',0.0,5,"Faberlic сыйлықтары","Подарочные коробки",None),
   ('c',2.6,5,"Жаңа жылдық торттар","Торты «2027»",None),
   ('t1',2.2,9,"Жаңа жылыңыз құтты болсын!","С наступающим Новым годом!",(540,1060,520,880))]
os.makedirs('fr/y',exist_ok=True)
if not os.path.exists('fr/y/0001.jpg'):
    subprocess.run(['ffmpeg','-v','error','-i','podarki.mp4','-vf','fps=30','-q:v','2','fr/y/%04d.jpg'],check=True)
starts=np.cumsum([0]+[s[2]*B for s in S]);DUR=float(starts[-1])
masks={}
def emask(e):
    if e not in masks:
        yy,xx=np.mgrid[0:H:4,0:W:4]
        parts=e if isinstance(e[0],tuple) else (e,)
        d=np.minimum.reduce([np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2) for cx,cy,rx,ry in parts])
        masks[e]=Image.fromarray((np.clip((1.12-d)/.24,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    return masks[e]
rng=np.random.default_rng(7);flakes=rng.random((110,4))
def dot(r,col,a):
    g=Image.new('RGBA',(r*4,r*4),(0,0,0,0));ImageDraw.Draw(g).ellipse((r,r,r*3,r*3),fill=col+(a,));return g.filter(ImageFilter.GaussianBlur(r*.45))
snow=[dot(r,(255,255,255),215) for r in (4,7,11)]
cols=[(255,190,40),(255,60,60),(60,220,110),(80,160,255)]
bulb={}
for i,col in enumerate(cols):
    off=dot(17,col,90);bulb[(i,0)]=off
    halo=dot(28,col,110);halo.alpha_composite(dot(17,col,255),((halo.width-68)//2,(halo.height-68)//2));bulb[(i,1)]=halo
def decor(c,t):
    for x,y,s,ph_ in flakes:
        i=int(s*3);px=int((x*W+40*np.sin(t*1.3+ph_*7))%W);py=int((y*H+t*(70+160*s))%H)-30
        c.paste(snow[i],(px-10,py),snow[i])
    dr=ImageDraw.Draw(c)
    for side,y0 in ((0,28),):
        pts=[(x,y0+30+28*abs(np.sin(x/1080*np.pi*4))) for x in range(0,1081,20)]
        dr.line(pts,fill=(30,70,35),width=5)
        for n,x in enumerate(range(40,1080,80)):
            b=bulb[(n%4,int((t*2+n)%2<1.2))];y=int(y0+30+28*abs(np.sin(x/1080*np.pi*4)))
            c.paste(b,(x-b.width//2,y+18-b.height//2),b)
    g=(236,190,75)
    dr.rounded_rectangle((18,18,W-18,H-18),46,outline=g,width=4)
ease=lambda x:1-(1-min(max(x,0),1))**3
shade=np.zeros((H,W,4),np.uint8);shade[...,:3]=(12,8,20)
shade[...,3]=(np.clip((np.arange(H)-1300)/420,0,1)*205+np.clip((340-np.arange(H))/340,0,1)*140)[:,None].astype(np.uint8);shade=Image.fromarray(shade)
def lines(dr,text,y,f,fill,mw=950):
    out=['']
    for w in text.split():
        q=(out[-1]+' '+w).strip()
        if dr.textlength(q,font=f)<=mw or not out[-1]: out[-1]=q
        else: out.append(w)
    for l in out: dr.text((W/2,y),l,font=f,fill=fill,anchor='ma',stroke_width=4,stroke_fill=(60,10,15));y+=int(f.size*1.16)
    return y
def scene(k,lt):
    src,at,beats,kk,ru,el=S[k];p=lt/(beats*B)
    if src[0]=='p':
        a=P[src[1:]];z=1.02+.12*p;s=max(W/a.width,H/a.height)*z;bw,bh=W/s,H/s
        return a.resize((W,H),Image.BICUBIC,box=((a.width-bw)/2,(a.height-bh)/2,(a.width+bw)/2,(a.height+bh)/2))
    fs=sorted(glob.glob(f'fr/{src}/*.jpg'));c=Image.open(fs[min(int((at+lt)*FPS),len(fs)-1)]).convert('RGB')
    if src=='y':   # кусок вчерашнего ролика без старых надписей
        a=c.crop((0,el[0],W,el[1]));bg=a.resize((270,480)).filter(ImageFilter.GaussianBlur(9)).resize((W,H)).point(lambda v:int(v*.5))
        z=1+.05*p;fg=a.resize((W,a.height),Image.BICUBIC,box=(W/2-W/2/z,a.height/2-a.height/2/z,W/2+W/2/z,a.height/2+a.height/2/z))
        y=870-a.height//2;bg.paste(fg,(0,y));return bg
    if el:
        soft=c.resize((270,480)).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR).point(lambda v:int(v*.72))
        c=Image.composite(c,soft,emask(el))
    z=1.0+.07*p;return c.resize((W,H),Image.BICUBIC,box=(W/2-W/2/z,H/2-H/2/z,W/2+W/2/z,H/2+H/2/z))
def frame(t):
    k=max(i for i in range(len(S)) if starts[i]<=t+1e-6);lt=t-starts[k]
    c=scene(k,lt)
    if k and lt<.4: c=Image.blend(scene(k-1,S[k-1][2]*B),c,lt/.4)
    r,g,b=c.split();c=Image.merge('RGB',(r.point(lambda v:min(255,int(v*1.05))),g,b.point(lambda v:int(v*.95))))
    c=c.convert('RGBA');c.alpha_composite(shade);c=c.convert('RGB');decor(c,t);dr=ImageDraw.Draw(c)
    dr.rounded_rectangle((290,150,790,262),56,fill=(196,22,40),outline=(236,190,75),width=4);dr.text((540,206),"ЖҰМАХАН",font=F('Black',64),fill='white',anchor='mm')
    o=(1-ease(lt/.45))*70;big=k==len(S)-1
    y=lines(dr,S[k][3],int((1450 if big else 1550)+o),F('Black',92 if big else 72),(255,222,110))
    lines(dr,S[k][4],y+16,F('SemiBold',40),(255,255,255))
    return c
if len(sys.argv)>1:
    g=Image.new('RGB',(270*len(S),480))
    for k in range(len(S)): g.paste(frame(float(starts[k]+S[k][2]*B*.7)).resize((270,480)),(k*270,0))
    g.save('sheet.jpg');print(DUR);sys.exit()
# Jingle Bells (народная мелодия 1857 г.) — колокольчики, бубенцы, бас
SR=44100;N=int(DUR*SR);m=np.zeros(N+SR*2)
tt=lambda l:np.arange(int(l*SR))/SR
def add(at,x,g):
    i=int(at*SR)
    if i<N: m[i:i+len(x)]+=g*x[:len(m)-i]
NT={'C':523.25,'D':587.33,'E':659.25,'F':698.46,'G':783.99}
bell=lambda f:sum(a*np.sin(2*np.pi*f*h*tt(1.2))*np.exp(-tt(1.2)*(3+h*1.2)) for h,a in ((1,1),(2,.35),(3,.12),(4.2,.08)))*np.minimum(tt(1.2)*300,1)
mel="E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2 E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 G1 G1 F1 D1 C4".split()
beat=0
for x in mel:
    n,d=x[0],float(x[1:])
    if beat*B>=DUR-1.5: break
    add(beat*B,bell(NT[n]),.3);add(beat*B,bell(NT[n]*2),.06);beat+=d
jin=lambda:np.diff(np.random.default_rng(int(rng.integers(1e6))).standard_normal(int(.12*SR)+1))*np.exp(-tt(.12)*32)+.3*np.sin(2*np.pi*6200*tt(.12))*np.exp(-tt(.12)*30)
bass=[131,131,131,131,175,131,147,196]
for b in range(int(DUR/B)):
    add(b*B,jin(),.07);add(b*B+B/2,jin(),.035)
    if b%2==0: add(b*B,np.sin(2*np.pi*bass[(b//4)%8]*tt(.7))*np.exp(-tt(.7)*5)*np.minimum(tt(.7)*200,1),.28)
m=m[:N]*np.minimum(1,(DUR-np.arange(N)/SR)/1.2);m/=np.abs(m).max()
with wave.open('music.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*29000).astype(np.int16).tobytes())
out='../../output/zhumahan/status-zhana-zhyl.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','music.wav',
 '-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-c:v','libx264','-crf','23','-maxrate','3500k','-bufsize','7000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-t',str(DUR),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait();print(p.returncode,DUR,os.path.getsize(out)/1e6)
