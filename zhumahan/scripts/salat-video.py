# Короткий ролик из двух фотокарточек (банки + масла). Запуск из корня: python3 zhumahan/scripts/salat-video.py [sheet]
import sys, os
sys.path.insert(0,'.claude/skills/zhumahan')
import numpy as np, render as R
from PIL import Image, ImageDraw
W,H=1080,1920
R.VOICE='YjESejviApN7SHrbfnA2'   # Nastya, женский, русский (по просьбе пользователя)
work='work/zhumahan-salat-dastarkhan'; os.makedirs(work,exist_ok=True)
A=Image.open('output/zhumahan/salatqa-bankiler.jpg').convert('RGB')
B=Image.open('output/zhumahan/salatqa-maylar.jpg').convert('RGB')
# что подсвечивать: прямоугольники на карточке, по очереди внутри сцены
rows=[(20,272+i*406,1060,272+i*406+406) for i in range(4)]
tile=lambda r,c0,c1:(22+c0*259,272+r*813,30+c1*259+243+8,272+r*813+813)
scenes=[(A,[],'Всё для праздничного салата — в супермаркете «Жумахан»!'),
 (A,rows,'Кукуруза, горошек, фасоль и шампиньоны.'),
 (B,[tile(0,0,3),tile(1,0,1),tile(1,2,3)],'Оливковое, льняное и кунжутное масло, а ещё уксус.'),
 (None,[],'Приходите в супермаркет «Жумахан»!')]
final=Image.new('RGB',(W,H),(10,82,44)); d=ImageDraw.Draw(final)
d.rounded_rectangle((12,12,W-12,H-12),40,outline=(240,200,90),width=5)
d.text((540,150),'«ЖҰМАХАН»',font=R.font('Black',110),fill='white',anchor='mm')
d.text((540,255),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',60),fill=(255,230,170),anchor='mm')
for card,x,y,ang in ((A,45,420,4),(B,535,470,-4)):
    p=card.resize((500,889),Image.LANCZOS).convert('RGBA'); q=Image.new('RGBA',(512,901),(240,200,90,255)); q.paste(p,(6,6))
    q=q.rotate(ang,expand=True,resample=Image.BICUBIC); final.paste(q,(x+250-q.width//2,y+450-q.height//2),q)
d.text((540,1530),'Келіңіздер!',font=R.font('Black',120),fill=(255,218,90),anchor='mm')
d.text((540,1660),'Приходите в супермаркет «Жумахан»',font=R.font('SemiBold',46),fill='white',anchor='mm')
d.text((540,1780),'Салатқа бәрі бар · Всё для салата',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')

SPEED=1.18   # пользователь просил говорить побыстрее
class V(R.Video):
    def tts(self,text):
        super().tts('[excited] '+text)
        key=R.hashlib.md5((R.VOICE+'[excited] '+text).encode()).hexdigest()[:12]
        raw=R.subprocess.run(['ffmpeg','-v','error','-i',f'{work}/voice_{key}.mp3','-af',
            f'silenceremove=start_periods=1:start_threshold=-45dB,atempo={SPEED}','-f','s16le','-ac','1','-ar',str(R.SR),'-'],capture_output=True,check=True).stdout
        return np.frombuffer(raw,np.int16).astype(float)/32768
    def __init__(self,voice):
        self.work=work; self.theme='newyear'; self.beat=60/R.BPM['newyear']
        self.voices=[self.tts(t) if voice else None for _,_,t in scenes]
        mins=[1.8,3.0,2.7,2.0]
        self.durs=[max(m,len(v)/R.SR+.25 if v is not None else 0) for m,v in zip(mins,self.voices)]
        self.durs[-1]+=.8
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
    def frame(self,t):
        k=max(i for i in range(4) if self.starts[i]<=t+1e-6); lt=t-self.starts[k]
        card,boxes,_=scenes[k]; d=self.durs[k]
        if card is None:
            z=1+.03*(1-lt/d); c=final.resize((W,H),Image.BICUBIC,box=(W/2-W/2/z,H/2-H/2/z,W/2+W/2/z,H/2+H/2/z))
        elif not boxes:
            c=card.copy()
        else:
            step=d/len(boxes); j=min(int(lt/step),len(boxes)-1); e=min((lt-j*step)/.25,1)
            x0,y0,x1,y1=boxes[j]
            c=Image.blend(card,Image.new('RGB',(W,H),(3,30,15)),.62*(e if j==0 else 1))
            part=card.crop(boxes[j]); s=1+(min(1.06,1072/(x1-x0))-1)*e
            part=part.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.BICUBIC)
            px=int((x0+x1)/2-part.width/2); py=int((y0+y1)/2-part.height/2)
            c.paste(part,(px,py))
            ImageDraw.Draw(c).rounded_rectangle((px,py,px+part.width-1,py+part.height-1),30,outline=(255,212,10),width=8)
        if k and lt<.3:   # плавный переход
            prev=scenes[k-1][0]
            if prev is not card: c=Image.blend(prev,c,lt/.3)
        return c

sheet=len(sys.argv)>1
v=V(not sheet)
if sheet:
    g=Image.new('RGB',(1440,640))
    for k in range(4): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.7)).resize((360,640)),(k*360,0))
    g.save(work+'/sheet.jpg'); sys.exit()
v.audio(work+'/mix.wav')
out='output/zhumahan/salat-dastarkhan.mp4'
R.encode(v,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
print(round(v.dur,1),'с',round(os.path.getsize(out)/1e6,1),'МБ',[round(x,1) for x in v.durs])
