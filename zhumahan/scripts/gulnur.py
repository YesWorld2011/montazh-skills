# «Гүлнұр тізіммен жүр»: два клипа + список покупок с галочками. Из корня:
#   python3 zhumahan/scripts/gulnur.py sheet   # кадры без озвучки
#   python3 zhumahan/scripts/gulnur.py         # видео
import os,sys,numpy as np
sys.path.insert(0,'.claude/skills/zhumahan')
import render as R
from PIL import Image,ImageDraw,ImageFilter

D='input/zhumahan-gulnur/'
S={'name':'gulnur-tizim','music':'calm','scenes':[
 {'kz':'Гүлнұр тізіммен жүр','ru':'Гульнур идёт со списком',
  'voice':'Гүлнұр тізімін алып, дүкен аралап жүр.','shots':[{'file':D+'zhuru.mp4'}]},
 {'kz':'Тағы не алу керек?','ru':'Что ещё взять?',
  'voice':'Ал, тағы не алу керек екен?','shots':[{'file':D+'telefon.mp4'}]},
 {'kz':'Ештеңені ұмытпаңыз!','ru':'Ничего не забудьте!',
  'voice':'Сіз де ештеңені ұмытпаңыз! «Жұмахан» супермаркетіне келіңіздер!','shots':[{'file':D+'zhuru.mp4','start':4.5}]},
]}
ITEMS=[('Майонез','Майонез'),('Жасыл бұршақ','Горошек'),('Жұмыртқа','Яйца'),
       ('Нан','Хлеб'),('Шырын','Соки'),('Майлық','Салфетки')]
GOLD,GREEN,DARK=(255,212,90),(20,128,62),(5,56,30)

def checklist(times,t,w):
    """Листок со списком; times — когда ставится каждая галочка."""
    k=w/520; p=lambda v:int(v*k)
    im=Image.new('RGBA',(w,p(110+6*98+16)),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,im.height-1),p(34),fill=(255,255,255,240),outline=GOLD,width=p(6))
    d.rounded_rectangle((p(14),p(14),w-p(14),p(96)),p(24),fill=GREEN)
    d.text((w/2,p(55)),'Тізім · Список',font=R.font('Black',p(44)),fill='white',anchor='mm')
    for i,(kz,ru) in enumerate(ITEMS):
        y=p(110+i*98); on=t>=times[i]
        d.rounded_rectangle((p(28),y+p(22),p(82),y+p(76)),p(14),fill=GREEN if on else 'white',outline=GREEN,width=p(5))
        if on: d.line((p(39),y+p(49),p(51),y+p(62),p(72),y+p(35)),fill='white',width=p(9),joint='curve')
        d.text((p(104),y+p(34)),kz,font=R.font('ExtraBold',p(44)),fill=DARK,anchor='lm')
        d.text((p(104),y+p(74)),ru,font=R.font('Medium',p(28)),fill=(80,110,92),anchor='lm')
    return im

class V(R.Video):
    def source(self,shot,lt):
        a=super().source(shot,lt)
        if not shot.get('start'):   # клип короче сцены — чуть замедляем, а не замораживаем
            path=os.path.join(R.ROOT,shot['file'])
            fr=next(v for d,v in self.cache.items() if d.endswith(R.hashlib.md5(f'{path}0'.encode()).hexdigest()[:10]))
            k=[s['shots'][0]['file'] for s in S['scenes']].index(shot['file'])
            stretch=max(1,self.durs[k]/(len(fr)/R.FPS))
            a=Image.open(fr[min(int(lt/stretch*R.FPS),len(fr)-1)]).convert('RGB')
        return a

    def frame(self,t):
        k=max(i for i in range(3) if self.starts[i]<=t+1e-6)
        sc=S['scenes'][k]; lt=t-self.starts[k]; d=self.durs[k]
        a=self.source(sc['shots'][0],lt)
        z=1.0+.05*min(lt/d,1); s=max(R.W/a.width,R.H/a.height)*z; bw,bh=R.W/s,R.H/s
        c=a.resize((R.W,R.H),Image.BICUBIC,box=((a.width-bw)/2,(a.height-bh)/2,(a.width+bw)/2,(a.height+bh)/2))
        if k==2: c=c.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.5))
        c=c.convert('RGBA'); c.alpha_composite(self.shade)
        times=[self.durs[0]*f for f in (.3,.55,.8)]+[self.starts[2]+f for f in (.5,1.2,1.9)]
        if k==0: c.alpha_composite(checklist(times,t,430),(30,280))
        if k==2: c.alpha_composite(checklist(times,t,720),(180,300))
        dr=ImageDraw.Draw(c)
        top=1290 if k==1 else 70          # на крупном плане плашка не закрывает лицо
        dr.rounded_rectangle((250,top,830,top+170),60,fill=GREEN,outline=(240,200,90),width=4)
        dr.text((540,top+55),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,top+125),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,sc['kz'],sc['ru'],(1-min(lt/.3,1))**3*40)
        return c.convert('RGB')

err,warn=R.check(S)
if err: sys.exit('\n'.join(err))
sheet='sheet' in sys.argv
work='work/zhumahan-gulnur'; os.makedirs(work,exist_ok=True)
v=V(S,work,with_voice=not sheet)
if sheet:
    g=Image.new('RGB',(1620,960))
    for k in range(3): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.7)).resize((540,960)),(k*540,0))
    g.save(work+'/sheet.jpg')
else:
    v.audio(work+'/mix.wav')
    out='output/zhumahan/gulnur-tizim.mp4'
    R.encode(v,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24',
        '-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(out,round(v.dur,1),'c',round(os.path.getsize(out)/1e6,1),'МБ', [round(x,1) for x in v.durs])
