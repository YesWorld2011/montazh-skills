"""Моушн-реклама гирлянды «бахрома» 25 м. Нужны input/bahroma/front.png и work/bahroma/v0..v6.mp3, input/bahroma/box50.png.
python3 zhumahan/scripts/bahroma.py [sheet]"""
import sys,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,SR=1080,1920,30,44100
D='work/bahroma'
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.int16)/32768
V=[pcm(f'{D}/v{i}.mp3') for i in range(7)]
dur=[len(v)/SR+.5 for v in V]; dur[-1]+=1.2
T=np.cumsum([0]+dur); TOTAL=T[-1]
front=Image.open('input/bahroma/front.png').convert('RGB')
big=Image.open('input/bahroma/box50.png').convert('RGB')
house=front.crop((150,530,1390,1190))
def F(s,w='Black'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
YEL=(255,212,10); GOLD=(240,200,90)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def back(x): x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2
g=np.linspace(0,1,H)[:,None,None]
BG=Image.fromarray(np.repeat((np.array([3,26,18])*(1-g)+np.array([12,92,50])*g),W,1).astype(np.uint8)).convert('RGBA')
rng=np.random.default_rng(4); SNOW=rng.random((70,3))
def glow(r,col):
    a=np.hypot(*np.mgrid[-r:r+1,-r:r+1])/r
    im=np.zeros((2*r+1,2*r+1,4),np.uint8); im[...,:3]=col
    im[...,3]=(np.clip(1-a,0,1)**2*230).astype(np.uint8)
    return Image.fromarray(im)
GL=glow(26,(255,205,110))
def bulb(c,x,y,a):
    if a>.05:
        g_=GL.copy(); g_.putalpha(g_.getchannel('A').point(lambda v:int(v*a)))
        c.alpha_composite(g_,(int(x)-26,int(y)-26))
    ImageDraw.Draw(c).ellipse((x-5,y-5,x+5,y+5),fill=(255,246,215) if a>.4 else (190,170,120))
def twinkle(t,i): return .65+.35*np.sin(t*2.2+i*1.7)
def top_garland(c,t):
    d=ImageDraw.Draw(c); d.line((0,262,W,262),fill=(5,8,6),width=5)
    n=0
    for i,x in enumerate(range(18,W,38)):
        L=[60,110,150,90,120][i%5]*ease(t/1.4-i*.008)
        d.line((x,262,x,262+L),fill=(5,8,6),width=3)
        y=290
        while y<262+L+1: bulb(c,x,y,twinkle(t,n)); y+=30; n+=1
def text(c,s,y,size,fill='white',w='Black',a=1,mw=1000):
    d=ImageDraw.Draw(c)
    while d.textlength(s,font=F(size,w))>mw: size-=2
    if a<=0: return
    layer=Image.new('RGBA',(W,int(size*1.6)),(0,0,0,0))
    ImageDraw.Draw(layer).text((W/2,size*.8),s,font=F(size,w),fill=fill,anchor='mm',stroke_width=3,stroke_fill=(3,30,18))
    if a<1: layer.putalpha(layer.getchannel('A').point(lambda v:int(v*a)))
    c.alpha_composite(layer,(0,int(y-size*.8+(1-ease(a))*40)))
def rounded(im,r):
    im=im.convert('RGBA'); m=Image.new('L',im.size,0)
    ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im.putalpha(m); return im
def put(c,im,cx,cy,ang=0,frame=True):
    if frame:
        f=Image.new('RGBA',(im.width+14,im.height+14),(0,0,0,0))
        ImageDraw.Draw(f).rounded_rectangle((0,0,f.width-1,f.height-1),36,fill=GOLD)
        f.alpha_composite(rounded(im,30),(7,7)); im=f
    if ang: im=im.rotate(ang,expand=True,resample=Image.BICUBIC)
    c.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def price(c,cx,cy,size,z):
    if z<.05: return
    f=F(size); tw=int(f.getlength('6500 ₸'))+int(size*.9); h=int(size*1.55)
    b=Image.new('RGBA',(tw,h),(0,0,0,0)); d=ImageDraw.Draw(b)
    d.rounded_rectangle((0,0,tw-1,h-1),h//2,fill=YEL,outline='white',width=6)
    d.text((tw/2,h/2),'6500 ₸',font=f,fill=(20,30,20),anchor='mm')
    put(c,b.resize((max(1,int(tw*z)),max(1,int(h*z))),Image.BICUBIC),cx,cy,-4,False)
def captions(c,ru,kz,t,y=1630):
    text(c,ru,y,82,YEL,a=ease(t/.4)); text(c,kz,y+105,46,w='SemiBold',a=ease((t-.15)/.4))
def frame(t):
    k=max(i for i in range(7) if T[i]<=t+1e-6); lt=t-T[k]; p=lt/dur[k]
    c=BG.copy(); d=ImageDraw.Draw(c)
    for x,y,z in SNOW:
        px=(x*W+25*np.sin(t+z*9))%W; py=(y*H+t*(30+60*z))%H; r=2+4*z
        d.ellipse((px-r,py-r,px+r,py+r),fill=(150,190,165))
    if k==0:
        z=1.0+.1*p; cw,ch=house.width/z,house.height/z
        im=house.resize((1020,int(1020*house.height/house.width)),Image.BICUBIC,box=((house.width-cw)/2,(house.height-ch)/2,(house.width+cw)/2,(house.height+ch)/2)).convert('RGBA')
        r2=np.random.default_rng(9)
        for i,(x,y) in enumerate(r2.random((45,2))):
            a=max(0,np.sin(t*3+i*2.3))
            if a>.3: im.alpha_composite(glow(int(10+22*a),(255,235,170)),(int(x*960),int(y*520)))
        put(c,im,540,900)
        price(c,800,1330,92,1)
        captions(c,'Дом — как в сказке','Үйіңіз ертегідей болсын',lt+.4)
    elif k==1:
        e=back(lt/.6); im=front.resize((880,930),Image.LANCZOS)
        put(c,im,540+(1-e)*900,975+8*np.sin(t*1.5),(1-e)*-14)
        captions(c,'«Бахрома» · 25 метров','Көше гирляндасы · 25 метр',lt-.2)
    elif k==2:
        put(c,front.resize((540,571),Image.LANCZOS),540,735+6*np.sin(t*1.5))
        for i,(a,b,kz) in enumerate([('IP44','защита от влаги','ылғалдан қорғалған'),('220 В','работает от розетки','розеткадан қосылады'),('Уличная','для дома и двора','үй мен аулаға')]):
            x=ease((lt-.2-i*1.2)/.5)
            if x<=0: continue
            y=1100+i*200; ox=int((1-x)*1100)
            d=ImageDraw.Draw(c)
            d.rounded_rectangle((60+ox,y,1020+ox,y+170),44,fill=(255,255,255),outline=GOLD,width=5)
            d.text((225+ox,y+85),a,font=F(54 if i<2 else 46),fill=(10,92,46),anchor='mm')
            d.text((405+ox,y+58),b,font=F(44,'Bold'),fill=(20,30,24),anchor='lm')
            d.text((405+ox,y+116),kz,font=F(36,'SemiBold'),fill=(90,110,98),anchor='lm')
    elif k==3:
        d.rounded_rectangle((50,520,1030,1480),60,fill=(238,244,236),outline=GOLD,width=6)
        d.text((540,605),'25 м',font=F(80),fill=(10,92,46),anchor='mm')
        d.line((100,690,980,690),fill=(8,10,8),width=8)
        lens=[1,2,3,2,1,3,2,1,2,3,1,2,3]
        for i,n in enumerate(lens):
            x=130+i*68; L=n*170*ease((lt-.1-i*.06)/1.4)
            d.line((x,690,x,690+L),fill=(8,10,8),width=5)
            y=750
            while y<=690+L+1:
                bulb(c,x,y,twinkle(t,i*7+y)); d.ellipse((x-9,y-9,x+9,y+9),outline=(150,110,20),width=2); y+=55
        for i,s in enumerate(['30 см','50 см','70 см']):
            x=ease((lt-1.4-i*.7)/.4)
            if x>0:
                bx=200+i*340; d.rounded_rectangle((bx-120,1300,bx+120,1420),60,fill=YEL)
                d.text((bx,1360),s,font=F(int(30+28*back(x))),fill=(20,30,20),anchor='mm')
        captions(c,'Чёрный провод','Қара сым · жіптері 3 түрлі ұзындықта',lt)
    elif k==4:
        put(c,front.resize((700,740),Image.LANCZOS),540,780+6*np.sin(t*1.5))
        for i in range(14):
            a=i*np.pi*2/14+t*.5; r=ease(lt/.8)
            bulb(c,540+r*470*np.cos(a),1360+r*190*np.sin(a),twinkle(t*2,i))
        price(c,540,1360,190,back((lt-.15)/.5))
        captions(c,'Бахрома 25 м','Бағасы — 6500 теңге',lt-.3)
    elif k==5:
        e=back(lt/.6); im=big.resize((940,int(940*big.height/big.width)),Image.LANCZOS)
        put(c,im,540+(1-e)*900,930+8*np.sin(t*1.5),(1-e)*-12)
        x=back((lt-.6)/.5)
        if x>.05:
            b=Image.new('RGBA',(420,170),(0,0,0,0)); bd=ImageDraw.Draw(b)
            bd.rounded_rectangle((0,0,419,169),85,fill=YEL,outline='white',width=6)
            bd.text((210,85),'50 м',font=F(100),fill=(20,30,20),anchor='mm')
            put(c,b.resize((int(420*x),int(170*x)),Image.BICUBIC),540,1450,-4,False)
        captions(c,'Есть и 50 метров','50 метрлік түрі де бар',lt-.2)
    else:
        d.rounded_rectangle((90,540,990,1010),70,fill=(20,128,62),outline=GOLD,width=6)
        text(c,'СУПЕРМАРКЕТ',660,58,(255,230,170),'Bold',ease(lt/.4))
        text(c,'«ЖУМАХАН»',780,118,a=ease((lt-.1)/.4),mw=840)
        text(c,'«Жұмахан» супермаркеті',915,48,(255,230,170),'SemiBold',ease((lt-.3)/.4))
        put(c,front.resize((360,381),Image.LANCZOS),300,1300,5)
        price(c,760,1300,100,back((lt-.4)/.5))
        captions(c,'Ждём вас!','Келіңіздер!',lt-.4)
    top_garland(c,t)
    d=ImageDraw.Draw(c)
    if k<6:
        d.rounded_rectangle((230,75,850,215),55,fill=(20,128,62),outline=GOLD,width=4)
        d.text((540,118),'НОВОГОДНИЕ ОГНИ',font=F(44),fill='white',anchor='mm')
        d.text((540,174),'Жаңа жылдық шамдар',font=F(32,'SemiBold'),fill=(255,230,170),anchor='mm')
    return c.convert('RGB')
def audio():
    N=int(TOTAL*SR); v=np.zeros(N+SR); m=np.zeros(N+SR*4)
    for i,x in enumerate(V): j=int((T[i]+.2)*SR); v[j:j+len(x)]+=x
    tt=lambda l:np.arange(int(l*SR))/SR
    chords=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
    for n,at in enumerate(np.arange(0,TOTAL,2.4)):
        ch=chords[n%4]; j=int(at*SR); x=tt(3.2)
        pad=sum(np.sin(2*np.pi*f*x) for f in ch)*np.minimum(x/.8,1)*np.minimum((3.2-x)/.8,1)*.12
        m[j:j+len(x)]+=pad
        for b,f in enumerate((ch[0],ch[2],ch[1],ch[2])):
            y=tt(1.2); q=int((at+b*.6)*SR)
            m[q:q+len(y)]+=np.sin(2*np.pi*f*4*y)*np.exp(-y*5)*np.minimum(y*300,1)*.12
    m=m[:N]*np.minimum(1,(TOTAL-np.arange(N)/SR)/1.5); m/=np.abs(m).max()
    mix=v[:N]/np.abs(v).max()*.85+m*.13; mix/=max(1,np.abs(mix).max()/.95)
    with wave.open(f'{D}/mix.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32000).astype(np.int16).tobytes())
if 'sheet' in sys.argv:
    s=Image.new('RGB',(2160,1920))
    for k in range(7): s.paste(frame(T[k]+dur[k]*.85).resize((540,960)),((k%4)*540,(k//4)*960))
    s.save(f'{D}/sheet.jpg')
else:
    audio()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{D}/mix.wav',
        '-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-crf','23','-maxrate','3500k','-bufsize','7000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',
        '-t',str(TOTAL),'-movflags','+faststart',f'{D}/full.mp4'],stdin=subprocess.PIPE)
    for i in range(int(TOTAL*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0
    print(TOTAL)
