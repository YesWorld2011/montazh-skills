"""Салфетки SAAD: живое начало + моушн, весь голос — Аружан (ElevenLabs).
Исходники: input/saad-mailyq/v1..v3.mp4, вырезка work/zhumahan-saad/cut/wipes.png
  python3 zhumahan/scripts/saad_mailyq_video.py [sheet]"""
import os,sys,glob,subprocess,json,base64,hashlib,urllib.request
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import saad_motion as M
R=M.R; ROOT=M.ROOT; SR=R.SR; GOLD=M.GOLD
IN=f'{ROOT}/input/saad-mailyq'; W_=f'{ROOT}/work/saad-mailyq'; os.makedirs(f'{W_}/fr',exist_ok=True)

# весь ролик озвучивает Аружан; в начале — те же слова, подогнанные по времени под губы
V1_SPANS=[(1.45,7.35),(7.81,9.0)]
R.VOICE='eXEr1iiK7vnX4qM1sNwu'   # Aruzhan
LIPS=[('Устали постоянно мыть и сушить кухонные тряпки?',1.5,4.1),
      ('С влажными салфетками для кухни уборка становится',4.22,7.3),
      ('делом одной минуты.',7.83,8.99)]
LINES=['Против жира: для плиты, столешниц, микроволновки и стола.',
 'А ещё для вытяжки, кухонной мебели и бытовой техники снаружи.',
 'В упаковке целых восемьдесят салфеток.',
 'Удобный клапан защищает их от высыхания.',
 'Никаких губок и спреев: протёрли и выбросили.',
 'Цена — две тысячи сто тенге. Приходите в наш супермаркет!']
def tts(text):
    key=hashlib.md5((R.VOICE+text).encode()).hexdigest()[:12]; f=f'{W_}/tts_{key}.json'
    if not os.path.exists(f):
        r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{R.VOICE}/with-timestamps?output_format=mp3_44100_128',
            json.dumps({'text':text,'model_id':'eleven_v4'}).encode(),{'Content-Type':'application/json'})
        data=urllib.request.urlopen(r,timeout=300).read(); open(f,'wb').write(data)
    d=json.load(open(f)); al=d['alignment']
    return base64.b64decode(d['audio_base64']),(''.join(al['characters']).lower(),al['character_start_times_seconds'])
def pcm(mp3,af):
    raw=subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-af',af,'-f','s16le','-ac','1','-ar',str(SR),'-'],input=mp3,capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.int16).astype(float)/32768
LOUD='loudnorm=I=-16:TP=-2'
TRIM='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
def v1_time(src):   # время в v1 -> время внутри начала (с учётом вырезанной паузы)
    out=0
    for a,b in V1_SPANS:
        if src<b: return out+max(src-a,0)
        out+=b-a
    return out
def dubbed():
    out=np.zeros(int(v1_time(9.0)*SR))
    for text,a,b in LIPS:
        mp3,_=tts(text); x=pcm(mp3,TRIM); rate=len(x)/SR/(b-a)
        print(f'  «{text}»: темп x{rate:.2f}')
        x=pcm(mp3,f'{TRIM},atempo={min(max(rate,.75),1.35):.3f},{LOUD}')
        i=int(v1_time(a)*SR); x=x[:len(out)-i]; out[i:i+len(x)]+=x
    return out
# подписи: (кусок, когда: секунды в v1 или слово в озвучке, крупно, мелко по-казахски)
CAPS=[(0,1.45,'Устали мыть и сушить кухонные тряпки?','Ас үй шүберегін жуып-кептіруден шаршадыңыз ба?'),
 (0,4.16,'С влажными салфетками уборка — дело одной минуты','Ылғалды майлықпен тазалау — бір минуттық іс'),
 (1,'','Эффективно против жира','Майға қарсы тиімді'),
 (2,'','А ещё вытяжка, кухонная мебель и техника снаружи','Сорғыш, асүй жиһазы, тұрмыстық техниканың сырты'),
 (3,'','В упаковке целых 80 салфеток','Қаптамада 80 майлық'),
 (4,'','Удобный клапан защищает от высыхания','Ыңғайлы қақпақ кеуіп кетуден сақтайды'),
 (5,'','Никаких губок и спреев','Ысқыш пен спрей керек емес'),
 (5,'прот','Протёрли и выбросили','Сүрттіңіз де, тастадыңыз'),
 (6,'','Цена — 2100 тенге','Бағасы — 2100 теңге'),
 (6,'приход','Приходите в наш супермаркет!','Біздің супермаркетке келіңіздер!')]

def icon(kind,size=200):
    a=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(a); g=(12,100,52)
    d.ellipse((0,0,size-1,size-1),fill='white',outline=GOLD,width=8)
    L=lambda *p,w=9: d.line(p,fill=g,width=w,joint='curve')
    B=lambda box,r=10,fill=None: d.rounded_rectangle(box,r,outline=g,width=9,fill=fill)
    if kind=='плита':
        B((45,55,155,160)); L(45,90,155,90)
        for x in (70,100,130): d.ellipse((x-7,66,x+7,80),fill=g)
        B((68,108,132,142),6)
    if kind=='стол':
        L(35,80,165,80,w=14); L(55,85,45,155); L(145,85,155,155); d.ellipse((75,52,125,72),outline=g,width=8)
    if kind=='столешница':
        B((35,95,165,120),4,fill=g); B((48,122,152,160),4); L(100,122,100,160); L(75,92,75,55,100,55,w=8)
    if kind=='микроволновка':
        B((35,60,165,140)); B((50,75,122,125),6)
        for y in (80,100,120): d.ellipse((137,y-6,149,y+6),fill=g)
    if kind=='вытяжка':
        L(85,40,85,85); L(115,40,115,85); d.polygon([(70,85),(130,85),(170,130),(30,130)],outline=g,width=9); B((30,130,170,155),4)
    if kind=='мебель':
        B((45,45,155,155),8); L(100,45,100,155); L(85,90,85,115); L(115,90,115,115)
    if kind=='техника':
        B((60,30,140,170),10); L(60,85,140,85); L(78,55,78,68); L(78,105,78,130)
    if kind=='губка':
        B((45,75,155,135),22)
        for x,y in ((72,95),(105,112),(130,92),(90,118)): d.ellipse((x-6,y-6,x+6,y+6),fill=g)
    if kind=='спрей':
        B((75,95,130,165),14); B((88,70,117,95),2); B((70,45,125,70),6,fill=g); L(80,70,62,100)
    return a
ICONS={k:icon(k) for k in 'плита стол столешница микроволновка вытяжка мебель техника губка спрей'.split()}

def logo_card():
    a=Image.new('RGBA',(190,176),(0,0,0,0)); d=ImageDraw.Draw(a)
    d.rounded_rectangle((0,0,189,175),40,fill='white',outline=GOLD,width=4)
    g=Image.open(f'{ROOT}/zhumahan/saad-logo.png'); k=min(160/g.width,156/g.height)
    g=g.resize((int(g.width*k),int(g.height*k)),Image.LANCZOS); a.alpha_composite(g,((190-g.width)//2,(176-g.height)//2))
    return a
LOGO=logo_card()

def pop(c,im,cx,cy,q):
    z=M.ease(q/.35)
    if q<=0 or z<.05: return
    b=im.resize((int(im.width*z),int(im.height*z)),Image.BICUBIC); c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))

class V:
    def __init__(self):
        made=[tts(x) for x in LINES]
        self.voices=[dubbed()]+[pcm(m[0],LOUD) for m in made]; self.marks=[None]+[m[1] for m in made]
        self.durs=[len(x)/SR+(.25 if i else 0) for i,x in enumerate(self.voices)]; self.durs[-1]+=1.0
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
        self.theme='calm'; self.beat=60/R.BPM['calm']
        if not glob.glob(f'{W_}/fr/*.jpg'):
            subprocess.run(['ffmpeg','-v','error','-ss','1.15','-t','8','-i',f'{IN}/v1.mp4','-vf',
                'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-q:v','3',f'{W_}/fr/%04d.jpg'],check=True)
        self.fr=sorted(glob.glob(f'{W_}/fr/*.jpg'))
    def at(self,k,mark):   # слово (или секунда v1) -> время в ролике
        if k==0: return .12+v1_time(mark)
        text,times=self.marks[k]
        i=text.find(mark) if mark else 0
        assert i>=0,(mark,text)
        return float(self.starts[k])+.12+(times[i] if mark else 0)
    def src(self,lt):   # время внутри начала -> время в v1
        x=max(lt-.12,0)
        for a,b in V1_SPANS:
            if x<b-a: return a+x
            x-=b-a
        return b+x
    def icons(self,c,t,k,items,size=170):
        for word,kind,label,x,y in items:
            q=t-self.at(k,word); pop(c,ICONS[kind].resize((size,size),Image.LANCZOS),x,y,q)
            M.pill(c,x,y+112,label,32,q,.1,fill=(255,255,255),ink=(10,92,46))
    def frame(self,t):
        k=max(i for i in range(7) if self.starts[i]<=t+1e-6); lt=t-self.starts[k]
        if k==0:
            src=self.src(lt)
            a=Image.open(self.fr[min(max(int((src-1.15)*30),0),len(self.fr)-1)]).convert('RGB')
            if src>=7.6: a=a.resize((1080,1920),Image.BICUBIC,box=(40,70,1040,1848))   # крупнее после склейки
            c=a.convert('RGBA'); sh=np.zeros((1920,1080,4),np.uint8); sh[...,:3]=(4,22,12)
            sh[...,3]=(np.clip((np.arange(1920)-1380)/360,0,1)*215)[:,None]; c.alpha_composite(Image.fromarray(sh))
            M.pill(c,890,330,'2100 ₸',60,t+1,0,tilt=-6)
        else:
            c=M.background(t*.4); M.sparkles(ImageDraw.Draw(c),t*.35)
            put=lambda cy,w,h,cx=540: M.put(c,'wipes',cx,cy,w,h,t-self.starts[1]+.1,t*.6,0)
            if k==1:
                put(720,900,600)
                self.icons(c,t,1,[('плиты','плита','Плита',300,1130),('столешниц','столешница','Столешница',780,1130),
                    ('микроволновки','микроволновка','Микроволновка',300,1380),('стола','стол','Обеденный стол',780,1380)])
                M.pill(c,540,330,'Против жира',62,lt,.3)
            if k==2:
                put(720,900,600)
                self.icons(c,t,2,[('вытяжки','вытяжка','Вытяжка',230,1200),('кухонной','мебель','Кухонная мебель',540,1330),
                    ('бытовой','техника','Техника снаружи',850,1200)],200)
                M.pill(c,540,330,'А ещё',62,lt,.2)
            if k==3:
                put(820,980,660)
                q=min(max((t-self.at(3,'цел'))/1.1,0),1)
                M.pill(c,540,1240,f'{int(round(80*q))} салфеток',96,lt,.15)
                M.pill(c,540,330,'Увеличенный размер',48,lt,.6,fill=(255,255,255),ink=(10,92,46))
            if k==4:
                put(880,1060,720); dr=ImageDraw.Draw(c)
                for i in range(2):
                    u=(t*.8+i*.5)%1; rx,ry=190+90*u,140+70*u
                    dr.ellipse((540-rx,860-ry,540+rx,860+ry),outline=(255,212,10,int(255*(1-u))),width=9)
                M.pill(c,540,330,'Крышка-клапан',56,lt,.2)
                M.pill(c,540,1290,'Без спирта',52,lt,.8,fill=(255,255,255),ink=(10,92,46))
                M.pill(c,540,1400,'Впитывающая текстура',44,lt,1.4,fill=(255,255,255),ink=(10,92,46))
            if k==5:
                put(1150,900,600); dr=ImageDraw.Draw(c)
                for name,x,word in (('губка',330,'губ'),('спрей',750,'спре')):
                    q=t-self.at(5,word); pop(c,ICONS[name].resize((300,300),Image.LANCZOS),x,520,q)
                    u=min(max((q-.45)/.25,0),1)
                    if u>0: dr.line((x-135,385,x-135+270*u,385+270*u),fill=(225,45,45),width=30)
                M.pill(c,540,800,'Протёрли — и всё!',56,t-self.at(5,'прот'),0)
            if k==6:
                put(820,940,640)
                M.pill(c,540,1280,'2100 ₸',150,lt,.25,tilt=-5)
                M.pill(c,540,370,'Влажные салфетки SAAD',54,lt,.2,fill=(255,255,255),ink=(10,92,46))
        c.alpha_composite(LOGO,(34,47))   # логотип SAAD рядом с названием магазина
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,50,830,220),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,105),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,175),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        cur=[x for x in CAPS if self.at(x[0],x[1])-.15<=t] or CAPS[:1]
        x=cur[-1]; R.Video.captions(self,dr,x[2],x[3],(1-min(max(t-self.at(x[0],x[1])+.15,0)/.25,1))**3*30)
        return c.convert('RGB')
    wrap=R.Video.wrap

v=V()
if sys.argv[1:]==['sheet']:
    ts=[.3]+[float(v.starts[k]+v.durs[k]*.9) for k in range(7)]
    g=Image.new('RGB',(1440,1280))
    for i,t in enumerate(ts): g.paste(v.frame(t).resize((360,640),Image.LANCZOS),((i%4)*360,(i//4)*640))
    g.save(f'{W_}/sheet.jpg'); sys.exit()
R.Video.audio(v,f'{W_}/mix.wav',music=0.0)
out=f'{ROOT}/output/zhumahan/saad-mailyq-video-7.mp4'
rate=int(min(3800,14*8*1024/v.dur-160))
R.encode(v,out,['-i',f'{W_}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(out,round(v.dur,1),'с',round(os.path.getsize(out)/1e6,1),'МБ')
