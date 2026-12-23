import os,glob,subprocess,sys,json,wave,urllib.request,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30;IN='../../input/zhumahan-2/'
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
P=lambda *a:[(f'{n}',None) for n in a]
S=[
 (P('171257','170038','171250','171434','171241','171301'),"Сыйлықты өзің жина!","Собери новогодний подарок сам!","[excited] Жаңа жылдық сыйлықты өзіңіз жинаңыз!",'full'),
 (P('171253','171305','171301','171250','171257'),"1. Қорап таңда","Шаг 1: выбери коробку или пакет","[excited] Бірінші: әдемі қорап таңдаңыз!",'full'),
 (P('171323','171329','171333','171336','171420','171513','171516','171349'),"2. Шоколад сал","Шаг 2: положи шоколадки","[excited] Екінші: Сникерс, Марс, Баунти, қалағаныңызды салыңыз!",'full'),
 (P('170032','170014','170058','171312','171316','171247','170116'),"Kinder, Oreo, Барни","Всё, что любят дети","[excited] Киндер, Орео, Барни!",'full'),
 (P('170045','171241','170038','165954','170002','165949'),"Аяз ата мен алтын тиындар","Шоколадные Деды Морозы и монеты","[excited] Аяз ата шоколадтары мен алтын тиындар!",'full'),
 (P('171434','171449','171454','171459','171506','171510','171425','171518','171529','171342'),"Түр-түрі бар!","Мелкие сладости на любой вкус","[excited] Ұсақ тәттілердің түр-түрі бар!",'full'),
 (P('171250','170038','171301','171257','171253'),"Жұмаханға кел!","Приходи в «Жумахан»! С наступающим!","[excited] Тез келіңіздер! Жұмаханда өз сыйлығыңызды жинаңыз! Жаңа жыл құтты болсын!",'full'),
]
fs={}
SR=44100;voices=[]
for k,s in enumerate(S):
    f=f'media/v{k}.mp3'
    if not os.path.exists(f):
        r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/biokABXKofsvZPlKbROC?output_format=mp3_44100_128",
          json.dumps({"text":s[3],"model_id":"eleven_v4"}).encode(),{"Content-Type":"application/json"})
        b=urllib.request.urlopen(r,timeout=300).read();open(f,'wb').write(b)
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-af','atempo=1.08','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    voices.append(np.frombuffer(raw,np.int16).astype(float)/32768)
B=60/132
durs=[np.ceil(max(len(voices[k])/SR+.25,len(s[0])*.42)/(B/2))*(B/2) for k,s in enumerate(S)]
durs[-1]+=.9;starts=np.cumsum([0]+durs);DUR=float(starts[-1])
cache={}
def photo(i):
    if i not in cache:
        a=ImageOps.exif_transpose(Image.open(IN+f'20261223_{i}.jpg')).convert('RGB');a.thumbnail((1700,1700))
        a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.12)).enhance(1.06);cache[i]=a
    return cache[i]
bgs={}
def bg(i):
    if i not in bgs:
        a=ImageOps.fit(photo(i),(270,480)).filter(ImageFilter.GaussianBlur(9)).resize((W,H));bgs[i]=a.point(lambda v:int(v*.42))
    return bgs[i]
def shot(k,j,lt):
    ids,*_,mode=S[k];i,price=ids[j];d=durs[k]/len(ids);p=lt/d;a=photo(i)
    if mode=='full':
        z=1.03+.1*(p if j%2 else 1-p)+.12*(1-min(lt/.14,1))**2;s=max(W/a.width,H/a.height)*z;bw,bh=W/s,H/s
        return a.resize((W,H),Image.BICUBIC,box=((a.width-bw)/2,(a.height-bh)/2,(a.width+bw)/2,(a.height+bh)/2))
    c=bg(i).copy();s=min(1020/a.width,1200/a.height);sz=(int(a.width*s),int(a.height*s))
    z=1+.05*p;bw,bh=a.width/z,a.height/z
    fg=a.resize(sz,Image.BICUBIC,box=((a.width-bw)/2,(a.height-bh)/2,(a.width+bw)/2,(a.height+bh)/2))
    m=Image.new('L',sz,0);ImageDraw.Draw(m).rounded_rectangle((0,0,sz[0]-1,sz[1]-1),40,fill=255)
    x=(W-sz[0])//2;y=880-sz[1]//2
    e=1-(1-min(lt/.22,1))**3;x=int(x+(1-e)*(W if j%2 else -W)*.6)
    ImageDraw.Draw(c).rounded_rectangle((x-7,y-7,x+sz[0]+7,y+sz[1]+7),46,fill=(240,200,90));c.paste(fg,(x,y),m);return c
shade=np.zeros((H,W,4),np.uint8);shade[...,:3]=(20,5,12)
shade[...,3]=(np.clip((np.arange(H)-1380)/380,0,1)*215+np.clip((330-np.arange(H))/330,0,1)*150)[:,None].astype(np.uint8);shade=Image.fromarray(shade)
ease=lambda x:1-(1-min(max(x,0),1))**3
def back(x):
    x=min(max(x,0),1);return 1+3.2*(x-1)**3+2.2*(x-1)**2
def lines(dr,text,y,f,fill,mw=980):
    out=['']
    for w in text.split():
        q=(out[-1]+' '+w).strip()
        if dr.textlength(q,font=f)<=mw or not out[-1]: out[-1]=q
        else: out.append(w)
    for l in out: dr.text((W/2,y),l,font=f,fill=fill,anchor='ma',stroke_width=4,stroke_fill=(50,8,18));y+=int(f.size*1.15)
    return y
rng=np.random.default_rng(2);flakes=rng.random((60,3))
def frame(t):
    k=max(i for i in range(len(S)) if starts[i]<=t+1e-6);lt=t-starts[k];ids,kk,ru,_,mode=S[k]
    d=durs[k]/len(ids);j=min(int(lt/d),len(ids)-1);jt=lt-j*d
    c=shot(k,j,jt)
    if mode=='full' and jt<.1: c=Image.blend(c,Image.new('RGB',(W,H),'white'),(1-jt/.1)*.45)
    c=c.convert('RGBA');c.alpha_composite(shade);dr=ImageDraw.Draw(c)
    for x,y,s in flakes:
        px=(x*W+30*np.sin(t+s*9))%W;py=(y*H+t*(60+120*s))%H;r=3+5*s;dr.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255))
    dr.rounded_rectangle((300,80,780,200),60,fill=(196,22,40),outline=(240,200,90),width=4);dr.text((540,140),"ЖҰМАХАН",font=F('Black',66),fill='white',anchor='mm')
    price=ids[j][1]
    if price:
        f=F('Black',112);tw=int(f.getlength(price+' ₸'))+100
        b=Image.new('RGBA',(tw,180),(0,0,0,0));bd=ImageDraw.Draw(b);bd.rounded_rectangle((0,0,tw-1,179),90,fill=(255,212,10),outline='white',width=6);bd.text((tw/2,90),price+' ₸',font=f,fill=(30,10,20),anchor='mm')
        sc=back(jt/.3)
        if sc>.05:
            b=b.resize((int(tw*sc),int(180*sc)),Image.BICUBIC).rotate(-5,expand=True,resample=Image.BICUBIC)
            c.alpha_composite(b,(int(W-40-tw/2-b.width/2),int(1425-b.height/2)))
    o=(1-ease(lt/.3))*60
    y=lines(dr,kk,int(1590+o),F('Black',78),(255,218,90));lines(dr,ru,y+14,F('SemiBold',38),(255,255,255))
    return c.convert('RGB')
if len(sys.argv)>1:
    g=Image.new('RGB',(270*len(S),480))
    for k in range(len(S)): g.paste(frame(float(starts[k]+durs[k]*.5)).resize((270,480)),(k*270,0))
    g.save('media/sheet.jpg');print(DUR,[round(float(x),1) for x in durs]);sys.exit()
N=int(DUR*SR);v=np.zeros(N+SR)
for k,x in enumerate(voices):
    i=int((starts[k]+.12)*SR);v[i:i+len(x)]+=x[:len(v)-i]
m=np.zeros(N+SR*2);tt=lambda l:np.arange(int(l*SR))/SR
def add(at,x,g):
    i=int(at*SR)
    if i<N: m[i:i+len(x)]+=g*x[:len(m)-i]
pl=lambda f,l=.45:(np.sin(2*np.pi*f*tt(l))+.4*np.sin(4*np.pi*f*tt(l))+.15*np.sin(8*np.pi*f*tt(l)))*np.exp(-tt(l)*8)*np.minimum(tt(l)*400,1)
kick=np.sin(2*np.pi*(52*tt(.2)+2*(1-np.exp(-tt(.2)*30))))*np.exp(-tt(.2)*15)
bell=lambda:np.diff(rng.standard_normal(int(.12*SR)+1))*np.exp(-tt(.12)*35)*(1+np.sin(2*np.pi*31*tt(.12)))
clap=rng.standard_normal(int(.12*SR))*np.exp(-tt(.12)*40)
E,G,C,D,Fq=659.3,784,523.3,587.3,698.5
mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(D,.5),(E,4),(Fq,1),(Fq,1),(Fq,1.5),(Fq,.5),(Fq,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G,2)]
t0=0;n=0
while t0<DUR:
    f,l=mel[n%len(mel)];add(t0,pl(f*2,.5),.16);add(t0,pl(f,.5),.1);t0+=l*B/1;n+=1
for b in range(int(DUR/B)):
    add(b*B,kick,.5);add(b*B,bell(),.07);add(b*B+B/2,bell(),.12);add(b*B,pl([130.8,130.8,174.6,196][(b//4)%4],.35),.28)
    if b%2: add(b*B,clap,.1)
for k in range(1,len(S)): add(starts[k],pl(1568,.6),.2)
m=m[:N]*np.minimum(1,(DUR-np.arange(N)/SR)/1.3);m/=np.abs(m).max()
v=v[:N];v/=np.abs(v).max()
mix=v*.85+m*.2;mix/=max(1,np.abs(mix).max()/.95)
with wave.open('media/mix.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32000).astype(np.int16).tobytes())
out='../../output/zhumahan/syilyq-zhina.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','media/mix.wav',
 '-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-crf','24','-maxrate','2000k','-bufsize','4000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-t',str(DUR),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait();print(p.returncode,DUR,os.path.getsize(out)/1e6)
