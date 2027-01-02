"""Средство SAAD от жира и нагара: моушн-ролик в стиле ролика про салфетки.
  python3 zhumahan/scripts/saad_spray_video.py [sheet]"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import saad_motion as M
R=M.R; ROOT=M.ROOT; GOLD=M.GOLD
R.VOICE='ymDCYd8puC7gYjxIamPt'   # Marina, спокойный русский женский
WORK=f'{ROOT}/work/saad-spray'; os.makedirs(WORK,exist_ok=True)
# (озвучка, крупная подпись, мелкая казахская)
SC=[('Устали оттирать жир и нагар?','Устали оттирать жир и нагар?','Май мен қақты ысудан шаршадыңыз ба?'),
 ('Есть средство SAAD для очистки жира и нагара.','Средство SAAD от жира и нагара','SAAD — май мен қақты кетіретін құрал'),
 ('Оно удаляет сильно въевшуюся грязь и пятна красок.','Въевшаяся грязь и пятна красок','Қатты сіңген кір мен бояу дағы'),
 ('В составе нет фосфора.','Не содержит фосфора','Құрамында фосфор жоқ'),
 ('Удобный распылитель: нажали — и средство на месте.','Удобный распылитель','Ыңғайлы бүріккіш'),
 ('Цена — три тысячи двести тенге.','Цена — 3200 тенге','Бағасы — 3200 теңге'),
 ('Приходите в наш супермаркет!','Приходите в наш супермаркет!','Біздің супермаркетке келіңіздер!')]

def logo_card():
    a=Image.new('RGBA',(190,176),(0,0,0,0)); ImageDraw.Draw(a).rounded_rectangle((0,0,189,175),40,fill='white',outline=GOLD,width=4)
    g=Image.open(f'{ROOT}/zhumahan/saad-logo.png'); k=min(160/g.width,156/g.height)
    g=g.resize((int(g.width*k),int(g.height*k)),Image.LANCZOS); a.alpha_composite(g,((190-g.width)//2,(176-g.height)//2)); return a
LOGO=logo_card()

def icon(kind,size=300):
    a=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(a); g=(12,100,52)
    d.ellipse((0,0,size-1,size-1),fill='white',outline=GOLD,width=10)
    if kind=='грязь':
        for x,y,r in ((150,155,62),(100,120,30),(205,130,26),(195,205,34),(100,200,24),(150,75,14),(240,175,12)):
            d.ellipse((x-r,y-r,x+r,y+r),fill=g)
    if kind=='краска':
        d.polygon([(150,55),(95,165),(205,165)],fill=g); d.ellipse((92,122,208,238),fill=g)
    if kind=='фосфор':
        d.line((125,65,175,65),fill=g,width=14); d.line((135,65,135,130,85,225,215,225,165,130,165,65),fill=g,width=14,joint='curve')
        d.line((65,65,235,235),fill=(225,45,45),width=22)
    return a
ICONS={k:icon(k) for k in ('грязь','краска','фосфор')}
SPOTS=np.random.default_rng(7).random((26,3))

def pop(c,name,cx,cy,q,size):
    z=M.ease(q/.4)
    if q<=0 or z<.05: return
    n=int(size*z); c.alpha_composite(ICONS[name].resize((n,n),Image.LANCZOS),(int(cx-n/2),int(cy-n/2)))

class V(R.Video):
    def __init__(self,voice):
        self.theme='calm'; self.beat=60/R.BPM['calm']; self.work=WORK
        self.voices=[self.tts(s[0]) if voice else None for s in SC]
        self.durs=[max((len(x)/R.SR+.35) if x is not None else 3.0,2.0) for x in self.voices]; self.durs[-1]+=1.0
        self.starts=np.cumsum([0]+self.durs); self.dur=float(self.starts[-1])
    def frame(self,t):
        k=max(i for i in range(len(SC)) if self.starts[i]<=t+1e-6); lt=t-self.starts[k]
        c=M.background(t*.4); dr=ImageDraw.Draw(c); M.sparkles(dr,t*.35)
        if k==0:      # жирные пятна, которые «стирает» полоса
            wipe=max(lt-(self.durs[0]-.8),0)/.7*1300-100
            for i,(x,y,z) in enumerate(SPOTS):
                px,py,r=60+x*960,330+y*1050,(25+65*z)*min(M.ease((lt+.5-i*.04)/.35),1.15)
                if px>wipe and r>2:
                    dr.ellipse((px-r,py-r*.8,px+r,py+r*.8),fill=(130,86,28))
                    dr.ellipse((px-r*.5,py-r*.5,px,py-r*.15),fill=(185,135,60))
            M.put(c,'spray',540,900,520,900,t+.9,t*.6,0)
            if wipe>-100: dr=ImageDraw.Draw(c); dr.line((wipe+90,300,wipe-90,1420),fill=(255,255,255),width=34)
        elif k==2:
            M.put(c,'spray',540,1060,500,700,t+.9,t*.6,0)
            for name,x,when,label in (('грязь',290,.9,'Въевшаяся грязь'),('краска',790,1.9,'Пятна красок')):
                pop(c,name,x,440,lt-when,240); M.pill(c,x,610,label,34,lt,when+.15,fill=(255,255,255),ink=(10,92,46))
        elif k==3:
            M.put(c,'spray',540,1085,500,660,t+.9,t*.6,0)
            pop(c,'фосфор',540,450,lt-.2,300); M.pill(c,540,660,'Без фосфора',56,lt,.5)
        elif k==4:
            M.put(c,'spray',470,920,560,980,t+.9,t*.6,0); dr=ImageDraw.Draw(c)
            for i in range(44):   # капли из распылителя
                u=(lt*1.3+i/44)%1; yy=(i*37%100)/100-.5
                if lt>.4: 
                    px,py,r=375-260*u,505+yy*260*u+40*u*u,4+8*u
                    dr.ellipse((px-r,py-r,px+r,py+r),fill=(225,245,255,int(255*(1-u))))
        else:
            M.put(c,'spray',540,870 if k==5 else 900,520,840,t+.9,t*.6,0)
            if k==1: M.pill(c,540,370,'От жира и нагара',60,lt,.6)
            if k==5: M.pill(c,540,1330,'3200 ₸',140,lt,.2,tilt=-5)
            if k==6:
                M.pill(c,540,370,'Средство SAAD',56,lt,.2,fill=(255,255,255),ink=(10,92,46))
                M.pill(c,800,1320,'3200 ₸',92,lt+1,0,tilt=-5)
        if k in (0,1): M.pill(c,890,330 if k==0 else 520,'3200 ₸',56,t+1,0,tilt=-6)
        c.alpha_composite(LOGO,(34,47)); dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,50,830,220),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,105),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,175),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,SC[k][1],SC[k][2],(1-min(lt/.3,1))**3*30)
        return c.convert('RGB')

sheet=sys.argv[1:]==['sheet']
v=V(not sheet)
if sheet:
    g=Image.new('RGB',(1440,1280))
    for k in range(len(SC)): g.paste(v.frame(float(v.starts[k]+v.durs[k]*(.55 if k==0 else .85))).resize((360,640),Image.LANCZOS),((k%4)*360,(k//4)*640))
    g.save(f'{WORK}/sheet.jpg'); sys.exit()
if v.dur>30: sys.exit(f'длиннее 30 с: {v.dur}')
v.audio(f'{WORK}/mix.wav',music=.08)
out=f'{ROOT}/output/zhumahan/saad-spray-video.mp4'
R.encode(v,out,['-i',f'{WORK}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate','3800k','-bufsize','7600k','-c:a','aac','-b:a','128k'])
print(out,round(v.dur,1),'с',round(os.path.getsize(out)/1e6,1),'МБ')
