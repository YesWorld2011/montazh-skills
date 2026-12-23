import os,glob,subprocess,sys,json,wave,urllib.request,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30;IN='../../input/zhumahan-2/'
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
fs=sorted(glob.glob(IN+'IMG-*.jpg'))+[IN+f'20261223_{n}.jpg' for n in ('145810','145820','145832')]
# кадры (номер, цена), надпись, перевод, озвучка, режим
S=[
 ([(9,None),(8,None),(10,None),(4,None),(0,None),(7,None)],"Рахат тәттілері!","Сладости «Рахат»","Жұмаханда Рахат тәттілері!",'full'),
 ([(5,None),(9,None),(7,None),(6,None)],"Сүйікті кәмпиттер","Достык, Маска, Буревестник, Гармония","Достық, Маска, Буревестник, Гармония — сүйікті кәмпиттердің бәрі бар.",'full'),
 ([(10,None),(8,None),(11,None),(15,None),(13,None),(1,None),(2,None)],"Өлшеп аласыз","Большой выбор развесных конфет","Таңдау өте көп, өзіңізге ұнағанын өлшеп аласыз.",'full'),
 ([(44,'1 250'),(42,'1 320'),(43,'1 320')],"Қара шоколад","Perfection: 65, 70 и 80% какао","Қара шоколад: құрамында алпыс бес, жетпіс және сексен пайыз какао.",'card'),
 ([(46,'980'),(45,None),(28,None)],"Қазақстан шоколады","Шоколад «Алматы» и «Казахстан»","Алматы және Қазақстан шоколадтары.",'card'),
 ([(56,'1 560'),(37,'1 720'),(55,'1 430'),(33,'1 420')],"Қорап кәмпиттер","Ажар, Allegro, трюфели, грецкий орех","Сыйлыққа лайық қорап кәмпиттер: Ажар, Аллегро, трюфель.",'card'),
 ([(38,'1 620'),(40,'1 900'),(41,'2 120'),(34,'2 240'),(35,'2 240')],"Сыйлық жинақтары","Подарочные коробки","Ұлттық нақыштағы және жаңа жылдық сыйлық жинақтары.",'card'),
 ([(53,'2 140'),(51,'2 260'),(52,'3 990'),(50,'7 990'),(49,'8 600')],"Балаларға сыйлық","Новогодние подарки детям","Балаларға арналған жаңа жылдық сыйлықтар да дайын.",'card'),
 ([(47,None),(48,None)],"Печенье мен вафли","Печенье — 1 200 ₸/кг, вафли","Шайға печенье мен вафли де бар.",'card'),
 ([(49,None),(41,None),(5,None),(9,None)],"Тәтті Жаңа жыл!","Сладкий Новый год — в «Жумахане»","Тәтті Жаңа жыл Жұмаханнан басталады!",'card'),
]
SR=44100;voices=[]
for k,s in enumerate(S):
    f=f'media/v{k}.mp3'
    if not os.path.exists(f):
        r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/biokABXKofsvZPlKbROC?output_format=mp3_44100_128",
          json.dumps({"text":s[3],"model_id":"eleven_v4"}).encode(),{"Content-Type":"application/json"})
        b=urllib.request.urlopen(r,timeout=300).read();open(f,'wb').write(b)
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    voices.append(np.frombuffer(raw,np.int16).astype(float)/32768)
B=60/112
durs=[]
for k,s in enumerate(S):
    per=.55 if s[4]=='full' else 1.25
    need=max(len(voices[k])/SR+.45,len(s[0])*per)
    durs.append(np.ceil(need/(B/2))*(B/2))
durs[-1]+=1.2;starts=np.cumsum([0]+durs);DUR=float(starts[-1])
cache={}
def photo(i):
    if i not in cache:
        a=ImageOps.exif_transpose(Image.open(fs[i])).convert('RGB');a.thumbnail((1700,1700))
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
        z=1.04+.12*(p if j%2 else 1-p);s=max(W/a.width,H/a.height)*z;bw,bh=W/s,H/s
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
hat=np.diff(rng.standard_normal(int(.07*SR)+1))*np.exp(-tt(.07)*60)
ch=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
for b in range(int(DUR/B)):
    c=ch[(b//4)%4];add(b*B,kick,.45);add(b*B+B/2,hat,.1)
    add(b*B,pl(c[b%3]*2),.17);add(b*B+B/2,pl(c[(b+2)%3]*4),.07);add(b*B,pl(c[0]/2),.25)
for k in range(1,len(S)): add(starts[k],pl(1568,.6),.2)
m=m[:N]*np.minimum(1,(DUR-np.arange(N)/SR)/1.3);m/=np.abs(m).max()
v=v[:N];v/=np.abs(v).max()
mix=v*.85+m*.14;mix/=max(1,np.abs(mix).max()/.95)
with wave.open('media/mix.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32000).astype(np.int16).tobytes())
out='../../output/zhumahan/rahat-tattileri.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','media/mix.wav',
 '-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-crf','24','-maxrate','2000k','-bufsize','4000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-t',str(DUR),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait();print(p.returncode,DUR,os.path.getsize(out)/1e6)
