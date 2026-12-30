#!/usr/bin/env python3
"""Ролик 9:16 для супермаркета «Жумахан».
  python3 render.py zhumahan/specs/<имя>.json check   # только проверка цен и текстов
  python3 render.py zhumahan/specs/<имя>.json sheet   # лист кадров (без озвучки)
  python3 render.py zhumahan/specs/<имя>.json         # готовое видео
  python3 render.py zhumahan/specs/<имя>.json card    # картинки с ценами (до 4 товаров на одной)
  python3 render.py zhumahan/specs/<имя>.json gif     # гифка: до 6 с без звука
Пути к фото и клипам — от корня репозитория."""
import os,sys,json,glob,re,wave,hashlib,datetime,subprocess,urllib.request
import numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
W,H,FPS,SR=1080,1920,30,44100
VOICE='biokABXKofsvZPlKbROC'   # Azhar, женский, казахский
BPM={'calm':112,'bright':132,'newyear':120}

def load(path):
    s=json.load(open(path,encoding='utf-8'))
    s['name']=s.get('name') or os.path.splitext(os.path.basename(path))[0]
    return s

def check(s):
    err,warn=[],[]
    if not re.fullmatch(r'[a-z0-9-]+',s['name']): err.append('name: только латиница, цифры и дефис')
    if s.get('music','calm') not in BPM: err.append('music: calm, bright или newyear')
    until=s.get('until')
    if until:
        try:
            if datetime.date.fromisoformat(until)<datetime.date.today(): err.append(f'акция уже закончилась: {until}')
        except ValueError: err.append('until: дата в виде ГГГГ-ММ-ДД')
    if not s.get('scenes'): err.append('нет ни одной сцены')
    texts=[]
    for n,sc in enumerate(s.get('scenes',[]),1):
        for key in ('kz','ru'):
            if not sc.get(key): err.append(f'сцена {n}: нет надписи {key}')
        texts+=[(n,k,sc.get(k,'')) for k in ('kz','ru','voice')]
        texts+=[(n,'подпись товара',sh.get(k,'')) for sh in sc.get('shots',[]) for k in ('kz','ru')]
        if not sc.get('shots'): err.append(f'сцена {n}: нет кадров')
        for sh in sc.get('shots',[]):
            if not os.path.isfile(os.path.join(ROOT,sh.get('file',''))): err.append(f'сцена {n}: нет файла {sh.get("file")}')
            if sh.get('price') and sh.get('source') not in ('ценник','пользователь'):
                err.append(f'сцена {n}: цена {sh["price"]} без источника (source: "ценник" или "пользователь")')
    for n,k,t in texts:
        low=t.lower()
        # «Жұмаханда», «Жумахане» без слова «супермаркет» рядом
        for m in re.finditer(r'ж[ұу]махан\w*',low):
            near=low[max(0,m.start()-20):m.end()+20]
            if 'супермаркет' not in near: err.append(f'сцена {n}, {k}: «{t}» — название без слова «супермаркет»')
        if re.search(r'темек|табак|сигарет|вейп|\bарақ|водк|\bпив[оа]\b|сыра\b|коньяк|шарап|\bвино\b|алкогол',low):
            err.append(f'сцена {n}, {k}: табак и алкоголь не показываем')
        if re.search(r'(\+7|\b8)[\s(-]*7\d\d[\s)-]*\d{3}[\s-]*\d\d[\s-]*\d\d',t): err.append(f'сцена {n}, {k}: номер телефона не пишем')
        # суммы в тексте должны совпадать с проверенными ценами
        for m in re.finditer(r'(\d[\d ]*)\s*(₸|тенге|теңге)',low):
            if int(m[1].replace(' ','')) not in prices(s): err.append(f'сцена {n}, {k}: сумма «{m[0]}» не из списка цен')
    if s.get('promo') and not until: err.append('акция без срока: добавьте until')
    if prices(s) and not until: warn.append('срок цен не указан — сверьте с полкой перед публикацией')
    return err,warn

def prices(s):
    return {int(re.sub(r'\D','',str(sh['price']))) for sc in s.get('scenes',[]) for sh in sc.get('shots',[]) if sh.get('price')}

def font(weight,size):
    p=f'/usr/share/fonts/opentype/inter/Inter-{weight}.otf'
    if not os.path.exists(p): p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return ImageFont.truetype(p,size)

class Video:
    def __init__(self,s,work,with_voice):
        self.s,self.work=s,work
        self.theme=s.get('music','calm')
        self.voice=s.get('voice_id',VOICE)
        self.beat=60/BPM[self.theme]
        self.cache={}
        self.voices=[(self.original(sc) if sc.get('sound') else self.tts(sc.get('voice'))) if with_voice else None for sc in s['scenes']]
        durs=[]
        for sc,v in zip(s['scenes'],self.voices):
            per={'calm':1.25,'bright':.6,'newyear':1.4}[self.theme]
            need=max(len(sc['shots'])*per,2.5, len(v)/SR+.45 if v is not None else 0)
            durs.append(float(np.ceil(need/(self.beat/2))*(self.beat/2)))
        durs[-1]+=1.0
        self.durs=durs; self.starts=np.cumsum([0]+durs); self.dur=float(self.starts[-1])
        sh=np.zeros((H,W,4),np.uint8); sh[...,:3]=(4,22,12)
        y=np.arange(H)
        sh[...,3]=(np.clip((y-1340)/380,0,1)*215+np.clip((330-y)/330,0,1)*150)[:,None].astype(np.uint8)
        self.shade=Image.fromarray(sh)
        self.flakes=np.random.default_rng(2).random((60,3))
        if self.theme=='newyear': self.fir=self.branches()

    def branches(self):
        """Еловые ветки в верхних углах."""
        im=Image.new('RGBA',(W,520),(0,0,0,0)); dr=ImageDraw.Draw(im); rng=np.random.default_rng(5)
        for x0,side in ((0,1),(W,-1)):
            for ex,ey in ((300,40),(230,190),(90,330)):
                for i in range(70):
                    p=i/70; x=x0+side*ex*p; y=(ey*p*p+ey*p)/2
                    for s in (-1,1):
                        ln=(1-p*.6)*rng.uniform(45,80); ang=np.arctan2(ey,side*ex)+s*rng.uniform(.5,1.1)
                        col=(int(rng.uniform(8,40)),int(rng.uniform(95,160)),int(rng.uniform(45,80)),255)
                        dr.line((x,y,x+ln*np.cos(ang),y+ln*np.sin(ang)),fill=col,width=4)
            for bx,by,col in ((150,120,(214,40,48)),(60,260,(240,190,60))):
                cx=x0+side*bx
                dr.ellipse((cx-34,by-34,cx+34,by+34),fill=col,outline=(255,235,180),width=3)
                dr.ellipse((cx-18,by-22,cx-4,by-8),fill=(255,255,255,210))
        return im

    def holiday(self,c,dr,t):
        c.alpha_composite(self.fir)
        cols=((255,80,70),(255,210,60),(90,200,255),(120,255,140))
        pts=[(x,28+34*abs(np.sin(x/W*np.pi*4))) for x in range(0,W+1,12)]
        dr.line(pts,fill=(20,60,35),width=5)
        for i,(x,y) in enumerate(pts[3::6]):
            col=cols[i%4]; on=(int(t*2.5)+i)%3
            if on:
                for r,al in ((30,45),(21,80)):
                    g=Image.new('RGBA',(2*r,2*r),(0,0,0,0)); ImageDraw.Draw(g).ellipse((0,0,2*r-1,2*r-1),fill=col+(al,))
                    c.alpha_composite(g,(max(int(x-r),0),max(int(y+14-r),0)))
            dr.ellipse((x-11,y,x+11,y+30),fill=col if on else tuple(v//2 for v in col))

    def tts(self,text):
        if not text: return None
        key=hashlib.md5((self.voice+text).encode()).hexdigest()[:12]
        f=f'{self.work}/voice_{key}.mp3'
        if not os.path.exists(f):
            r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{self.voice}?output_format=mp3_44100_128',
                json.dumps({'text':text,'model_id':'eleven_v4'}).encode(),{'Content-Type':'application/json'})
            data=urllib.request.urlopen(r,timeout=300).read()
            open(f,'wb').write(data)
        raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
        return np.frombuffer(raw,np.int16).astype(float)/32768

    def original(self,sc):
        """Свой звук из клипа (sound: [с, по] в секундах), очищенный от шума."""
        a,b=sc['sound']; path=os.path.join(ROOT,sc['shots'][0]['file'])
        key=hashlib.md5(f'{path}{a}{b}'.encode()).hexdigest()[:12]
        src,f=f'{self.work}/orig_{key}.wav',f'{self.work}/clean_{key}.mp3'
        if not os.path.exists(f):
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',path,'-vn','-ac','1','-ar',str(SR),src],check=True)
            part=f'{f}.part'
            subprocess.run(['curl','-sf','-X','POST','https://api.elevenlabs.io/v1/audio-isolation','-F',f'audio=@{src}','-o',part],check=True)
            os.rename(part,f)
        raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'highpass=f=80,loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.05,afade=t=out:st={b-a-0.1:.2f}:d=0.1',
            '-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
        return np.frombuffer(raw,np.int16).astype(float)/32768

    def source(self,shot,lt):
        path=os.path.join(ROOT,shot['file'])
        if path.lower().endswith(('.mp4','.mov','.m4v','.3gp')):
            speed=shot.get('speed',1)
            key=hashlib.md5(f'{path}{shot.get("start",0)}{speed}'.encode()).hexdigest()[:10]
            d=f'{self.work}/fr_{key}'
            if d not in self.cache:
                os.makedirs(d,exist_ok=True)
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(shot.get('start',0)),'-t',str(12*speed),'-i',path,
                    '-vf',f'setpts=PTS/{speed},fps={FPS},scale=1440:1440:force_original_aspect_ratio=decrease','-q:v','3',f'{d}/%04d.jpg'],check=True)
                self.cache[d]=sorted(glob.glob(f'{d}/*.jpg'))
                if not self.cache[d]: sys.exit(f'Из клипа {shot["file"]} не получилось кадров (проверьте start)')
            fr=self.cache[d]
            return Image.open(fr[min(int(lt*FPS),len(fr)-1)]).convert('RGB')
        if path not in self.cache:
            a=ImageOps.exif_transpose(Image.open(path)).convert('RGB'); a.thumbnail((1700,1700))
            self.cache[path]=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.1)).enhance(1.05)
        return self.cache[path]

    def picture(self,shot,j,lt,d):
        a=self.source(shot,lt); p=min(lt/d,1)
        if shot.get('crop'):   # [x0,y0,x1,y1] в долях кадра
            x0,y0,x1,y1=shot['crop']; a=a.crop((int(x0*a.width),int(y0*a.height),int(x1*a.width),int(y1*a.height)))
        if shot.get('mode','full')=='full':
            z=1.03+.1*(p if j%2 else 1-p); k=max(W/a.width,H/a.height)*z; bw,bh=W/k,H/k
            return a.resize((W,H),Image.BICUBIC,box=((a.width-bw)/2,(a.height-bh)/2,(a.width+bw)/2,(a.height+bh)/2))
        # card: товар целиком в золотой рамке на размытом фоне
        bg=ImageOps.fit(a,(270,480)).filter(ImageFilter.GaussianBlur(9)).resize((W,H)).point(lambda v:int(v*.42))
        k=min(1020/a.width,1150/a.height); sz=(int(a.width*k),int(a.height*k))
        fg=a.resize(sz,Image.BICUBIC)
        m=Image.new('L',sz,0); ImageDraw.Draw(m).rounded_rectangle((0,0,sz[0]-1,sz[1]-1),40,fill=255)
        e=1-(1-min(lt/.22,1))**3
        x=int((W-sz[0])//2+(1-e)*(W if j%2 else -W)*.6); y=850-sz[1]//2
        ImageDraw.Draw(bg).rounded_rectangle((x-7,y-7,x+sz[0]+7,y+sz[1]+7),46,fill=(240,200,90))
        bg.paste(fg,(x,y),m)
        return bg

    def wrap(self,dr,text,f,mw=980):
        out=['']
        for w in text.split():
            q=(out[-1]+' '+w).strip()
            if dr.textlength(q,font=f)<=mw or not out[-1]: out[-1]=q
            else: out.append(w)
        return out

    def captions(self,dr,kz,ru,offset):
        # уменьшаем шрифт, пока обе надписи не поместятся
        for size in range(78,43,-4):
            a,b=font('Black',size),font('SemiBold',max(32,size//2))
            la,lb=self.wrap(dr,kz,a),self.wrap(dr,ru,b)
            h=len(la)*int(a.size*1.15)+14+len(lb)*int(b.size*1.15)
            if h<=360: break
        y=int(min(1560,H-60-h)+offset)
        for lines,f,col in ((la,a,(255,218,90)),(lb,b,(255,255,255))):
            for l in lines:
                dr.text((W/2,y),l,font=f,fill=col,anchor='ma',stroke_width=4,stroke_fill=(6,44,22)); y+=int(f.size*1.15)
            y+=14

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        sc=self.s['scenes'][k]; lt=t-self.starts[k]
        d=self.durs[k]/len(sc['shots']); j=min(int(lt/d),len(sc['shots'])-1); jt=lt-j*d
        shot=sc['shots'][j]
        if k==0 and j==0: jt+=.35   # первый кадр — обложка в WhatsApp: товар и цена сразу на месте
        c=self.picture(shot,j,jt,d)
        if jt<.1 and self.theme=='bright': c=Image.blend(c,Image.new('RGB',(W,H),'white'),(1-jt/.1)*.45)
        c=c.convert('RGBA'); c.alpha_composite(self.shade); dr=ImageDraw.Draw(c)
        if self.theme=='newyear':
            for x,y,z in self.flakes:
                px=(x*W+30*np.sin(t+z*9))%W; py=(y*H+t*(60+120*z))%H; r=3+5*z
                dr.ellipse((px-r,py-r,px+r,py+r),fill=(255,255,255))
        if self.theme=='newyear': self.holiday(c,dr,t)
        # плашка с названием
        dr.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=(240,200,90),width=4)
        ru=self.s.get('lang')=='ru'
        top=('СУПЕРМАРКЕТ','SemiBold',38,(255,230,170)) if ru else ('«ЖҰМАХАН»','Black',62,'white')
        low=('«ЖУМАХАН»','Black',62,'white') if ru else ('СУПЕРМАРКЕТІ','SemiBold',38,(255,230,170))
        for (text,w,size,col),y in ((top,110 if ru else 125),(low,182 if ru else 195)):
            dr.text((540,y),text,font=font(w,size),fill=col,anchor='mm')
        if shot.get('price'):
            text=f'{shot["price"]} ₸'; f=font('Black',112); tw=int(f.getlength(text))+100
            b=Image.new('RGBA',(tw,180),(0,0,0,0)); bd=ImageDraw.Draw(b)
            bd.rounded_rectangle((0,0,tw-1,179),90,fill=(255,212,10),outline='white',width=6)
            bd.text((tw/2,90),text,font=f,fill=(30,10,20),anchor='mm')
            x=min(max(jt/.3,0),1); z=1+3.2*(x-1)**3+2.2*(x-1)**2
            if z>.05:
                b=b.resize((int(tw*z),int(180*z)),Image.BICUBIC).rotate(-5,expand=True,resample=Image.BICUBIC)
                c.alpha_composite(b,(int(W-40-tw/2-b.width/2),int(1400-b.height/2)))
        if self.theme=='newyear':
            dr.rounded_rectangle((140,262,940,362),50,fill=(255,250,235),outline=(240,200,90),width=6)
            big,small='ЖАҢА ЖЫЛ ҚҰТТЫ БОЛСЫН!','С Новым годом!'
            if self.s.get('lang')=='ru': big,small='С НОВЫМ ГОДОМ!','Жаңа жыл құтты болсын!'
            dr.text((540,296),big,font=font('Black',42),fill=(10,92,46),anchor='mm')
            dr.text((540,338),small,font=font('SemiBold',30),fill=(185,30,40),anchor='mm')
        if self.s.get('until') and k==len(self.durs)-1:   # срок цен — отдельной плашкой
            day=datetime.date.fromisoformat(self.s['until']).strftime('%d.%m')
            dy=120 if self.theme=='newyear' else 0
            dr.rounded_rectangle((270,260+dy,810,340+dy),40,fill=(255,255,255),outline=(240,200,90),width=4)
            dr.text((540,300+dy),f'{day} дейін · до {day}',font=font('Black',40),fill=(10,92,46),anchor='mm')
        self.captions(dr,sc['kz'],sc['ru'],(1-min(lt/.3,1))**3*40)
        return c.convert('RGB')

    def audio(self,path):
        N=int(self.dur*SR); B=self.beat; rng=np.random.default_rng(2)
        v=np.zeros(N+SR); m=np.zeros(N+SR*2)
        for k,x in enumerate(self.voices):
            if x is None: continue
            i=int((self.starts[k]+.12)*SR); v[i:i+len(x)]+=x[:len(v)-i]
        tt=lambda l:np.arange(int(l*SR))/SR
        def add(at,x,g):
            i=int(at*SR)
            if i<N: m[i:i+len(x)]+=g*x[:len(m)-i]
        pl=lambda f,l=.45:(np.sin(2*np.pi*f*tt(l))+.4*np.sin(4*np.pi*f*tt(l))+.15*np.sin(8*np.pi*f*tt(l)))*np.exp(-tt(l)*8)*np.minimum(tt(l)*400,1)
        kick=np.sin(2*np.pi*(52*tt(.2)+2*(1-np.exp(-tt(.2)*30))))*np.exp(-tt(.2)*15)
        hat=np.diff(rng.standard_normal(int(.07*SR)+1))*np.exp(-tt(.07)*60)
        if self.theme=='newyear':   # Jingle Bells, народная мелодия 1857 г.
            note={'C':523.25,'D':587.33,'E':659.25,'F':698.46,'G':783.99}
            mel='E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2'.split()
            at=n=0
            while at<self.dur-1:
                x=mel[n%len(mel)]; add(at,pl(note[x[0]]*2,.9),.22); at+=float(x[1:])*B; n+=1
            for b in range(int(self.dur/B)): add(b*B,hat,.12); add(b*B+B/2,hat,.06)
        else:
            ch=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
            for b in range(int(self.dur/B)):
                c=ch[(b//4)%4]; add(b*B,kick,.45); add(b*B+B/2,hat,.1)
                add(b*B,pl(c[b%3]*2),.17); add(b*B+B/2,pl(c[(b+2)%3]*4),.07); add(b*B,pl(c[0]/2),.25)
        for k in range(1,len(self.durs)): add(self.starts[k],pl(1568,.6),.2)
        m=m[:N]*np.minimum(1,(self.dur-np.arange(N)/SR)/1.3); m/=max(np.abs(m).max(),1e-9)
        v=v[:N]
        if np.abs(v).max()>0: mix=v/np.abs(v).max()*.85+m*.15
        else: mix=m*.85
        mix/=max(1,np.abs(mix).max()/.95)
        with wave.open(path,'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32000).astype(np.int16).tobytes())

    def fit(self,dr,text,weight,size,mw):
        while size>20 and dr.textlength(text,font=font(weight,size))>mw: size-=2
        return font(weight,size)

    def card(self,shots,title_kz,title_ru):
        CW,CH=1080,(1620 if len(shots)>2 else 1350)
        c=Image.new('RGB',(CW,CH),(10,82,44)); dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((14,14,CW-14,CH-14),40,outline=(240,200,90),width=5)
        dr.text((540,70),'«ЖҰМАХАН» СУПЕРМАРКЕТІ',font=font('Black',52),fill='white',anchor='mm')
        dr.text((540,150),title_kz,font=self.fit(dr,title_kz,'Black',68,1000),fill=(255,218,90),anchor='mm')
        dr.text((540,215),title_ru,font=self.fit(dr,title_ru,'SemiBold',38,1000),fill='white',anchor='mm')
        top,bottom=260,CH-40
        if self.s.get('until'):
            day=datetime.date.fromisoformat(self.s['until']).strftime('%d.%m'); bottom=CH-130
            dr.rounded_rectangle((270,CH-115,810,CH-35),40,fill='white',outline=(240,200,90),width=4)
            dr.text((540,CH-75),f'{day} дейін · до {day}',font=font('Black',40),fill=(10,92,46),anchor='mm')
        n=len(shots); cols=1 if n<=2 else 2; rows=(n+cols-1)//cols; gap=20
        cw=(CW-80-gap*(cols-1))//cols; ch=(bottom-top-gap*(rows-1))//rows
        for i,sh in enumerate(shots):
            r,col=divmod(i,cols); x=40+col*(cw+gap); y=top+r*(ch+gap)
            if i==n-1 and n%cols: x=(CW-cw)//2
            tile=Image.new('RGB',(cw,ch),'white'); td=ImageDraw.Draw(tile)
            names=[(sh.get('kz'),'Black',38,(40,10,20)),(sh.get('ru'),'SemiBold',26,(110,90,95))]
            names=[v for v in names if v[0]]
            price=sh.get('price'); under=sum(v[2]+10 for v in names)+(100 if price else 0)+(16 if names or price else 0)
            a=ImageOps.contain(self.source(sh,0),(cw-20,ch-under-20),Image.LANCZOS)
            tile.paste(a,((cw-a.width)//2,10+(ch-under-20-a.height)//2))
            ty=ch-under
            for text,w,size,fill in names:
                td.text((cw/2,ty),text,font=self.fit(td,text,w,size,cw-24),fill=fill,anchor='ma'); ty+=size+10
            if price:
                f=self.fit(td,f'{price} ₸','Black',70,cw-80); bw=int(f.getlength(f'{price} ₸'))+60
                td.rounded_rectangle(((cw-bw)//2,ch-104,(cw+bw)//2,ch-10),46,fill=(255,212,10))
                td.text((cw/2,ch-57),f'{price} ₸',font=f,fill=(30,10,20),anchor='mm')
            m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),30,fill=255)
            c.paste(tile,(x,y),m)
        return c

def encode(video,out,extra_in,extra_out):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*extra_in,
        *extra_out,'-c:v','libx264','-pix_fmt','yuv420p','-t',str(video.dur),'-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(video.dur*FPS)): p.stdin.write(video.frame(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg не смог собрать видео')

def main():
    if len(sys.argv)<2: sys.exit(__doc__)
    s=load(sys.argv[1]); mode=sys.argv[2] if len(sys.argv)>2 else 'render'
    if mode not in ('check','sheet','render','card','gif'): sys.exit(__doc__)
    err,warn=check(s)
    for w in warn: print('ВНИМАНИЕ:',w)
    for e in err: print('ОШИБКА:',e)
    if err: sys.exit(1)
    if mode=='check': print('Проверка пройдена'); return
    work=os.path.join(ROOT,'work','zhumahan-'+s['name']); os.makedirs(work,exist_ok=True)
    video=Video(s,work,with_voice=(mode=='render'))
    outdir=os.path.join(ROOT,'output/zhumahan')
    if mode=='card':
        os.makedirs(outdir,exist_ok=True)
        shots=[sh for sc in s['scenes'] for sh in sc['shots']]
        parts=[shots[i:i+4] for i in range(0,len(shots),4)]
        first=s['scenes'][0]
        for n,part in enumerate(parts,1):
            out=os.path.join(outdir,s['name']+(f'-{n}' if len(parts)>1 else '')+'.jpg')
            video.card(part,first['kz'],first['ru']).save(out,quality=88)
            print(f'Карточка: {out} — {os.path.getsize(out)/1e3:.0f} КБ')
        return
    if mode=='gif':
        total=sum(len(sc['shots']) for sc in s['scenes'])
        if total>6: sys.exit(f'В гифке {total} кадров — оставьте не больше 6')
        per=min(1.5,5.5/total)
        video.durs=[len(sc['shots'])*per for sc in s['scenes']]
        video.starts=np.cumsum([0]+video.durs); video.dur=float(video.starts[-1])
        os.makedirs(outdir,exist_ok=True)
        out=os.path.join(outdir,s['name']+'-gif.mp4')
        encode(video,out,[],['-vf','scale=720:1280','-an','-crf','26'])
        print(f'Гифка: {out} — {video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
        real=out[:-len('-gif.mp4')]+'.gif'   # настоящий .gif: WhatsApp сам отправляет его как гифку
        subprocess.run(['ffmpeg','-y','-v','error','-i',out,'-vf',
            'fps=10,scale=480:-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',real],check=True)
        print(f'Файл .gif: {real} — {os.path.getsize(real)/1e6:.1f} МБ')
        return
    if mode=='sheet':
        n=len(video.durs); g=Image.new('RGB',(360*n,640))
        for k in range(n): g.paste(video.frame(float(video.starts[k]+video.durs[k]*.6)).resize((360,640)),(k*360,0))
        g.save(f'{work}/sheet.jpg'); print('Лист кадров:',f'{work}/sheet.jpg'); return
    mx=s.get('max_dur',30)
    if video.dur>mx: sys.exit(f'Ролик {video.dur:.1f} с — длиннее {mx} с. Уберите сцены или сократите озвучку.')
    video.audio(f'{work}/mix.wav')
    os.makedirs(os.path.join(ROOT,'output/zhumahan'),exist_ok=True)
    out=os.path.join(ROOT,'output/zhumahan',s['name']+'.mp4')
    # битрейт с запасом, чтобы файл уложился в 16 МБ (WhatsApp)
    rate=int(min(3500,14*8*1024/video.dur-160))
    encode(video,out,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24',
        '-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
    mb=os.path.getsize(out)/1e6
    print(f'Готово: {out} — {video.dur:.1f} с, {mb:.1f} МБ')
    if mb>16: sys.exit('Файл больше 16 МБ — для WhatsApp надо сжать')

if __name__=='__main__': main()
