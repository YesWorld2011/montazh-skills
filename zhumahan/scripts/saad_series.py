"""Отдельный спокойный ролик на каждый товар SAAD / Aime.
  python3 zhumahan/scripts/saad_series.py [sheet]"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import saad_motion as M
R=M.R
R.VOICE='fDXfKqxEHiRSijqyeO06'   # Bibi, разговорный казахский женский (выбрал пользователь)
BUY='Біздің супермаркетке келіңіздер!'
def item(key,price,box,pos,name_kz,name_ru,v1,d_kz,d_ru,v2,chips):
    mk=lambda kz,ru,voice:dict(kz=kz,ru=ru,voice=voice,shots=[{}])
    return dict(key=key,price=price,box=box,pos=pos,chips=chips,music='calm',scenes=[
        mk(name_kz,name_ru,v1), mk(d_kz,d_ru,v2),
        mk(BUY,'Ждём вас в нашем супермаркете!',f'Бағасы — {price} теңге. {BUY}')])
TALL,WIDE=(560,880),(960,720)
def pads(key,price,n_kz,n_ru,kz_word,mm,count,level):
    return item(key,price,WIDE,(790,1340),n_kz,n_ru,f'Мынау — Эймнің {kz_word} төсемдері.',
        '6 қабатты төсем','Шесть слоёв',f'Алты қабатты, ұзындығы {mm} миллиметр. Бір қаптамада {count} дана.',
        [f'6 қабат · 6 слоёв',f'{mm} мм · {count} дана',f'Сіңіру · впитываемость {level}/5'])
ITEMS={
 'saad-spray':item('spray',3200,TALL,(800,1330),'Май мен қақты кетіретін құрал','Средство от жира и нагара',
    'Мынау — Саад құралы. Май мен қақты кетіреді.','Құрамында фосфор жоқ','Не содержит фосфора',
    'Құрамында фосфор жоқ. Қатты сіңіп қалған кірді де, бояудың дағын да кетіреді.',
    ['Фосфорсыз · без фосфора','Бояу дағына · пятна красок','Қатты сіңген кірге']),
 'saad-untaq':item('powder',7500,(900,880),(800,1350),'Кір жуатын ұнтақ','Стиральный порошок',
    'Мынау — Саадтың кір жуатын ұнтағы.','Сезімтал теріге арналған','Для чувствительной кожи',
    'Сезімтал теріге арналған, әрі үнемді. Қаптамасында экологиялық таза формула деп жазылған.',
    ['Сезімтал теріге','Үнемді · экономичный','Эко формула']),
 'saad-mailyq':item('wipes',2100,WIDE,(780,1290),'Ас үйге арналған ылғалды майлықтар','Влажные салфетки для кухни',
    'Мынау — Саадтың ылғалды майлықтары.','Бір қаптамада 80 дана','80 штук в упаковке',
    'Ас үйге арналған. Ішінде 80 дана бар, қақпағы да бар.',
    ['80 дана · 80 штук','Ас үйге · для кухни','Қақпағы бар · с крышкой']),
 'aime-kundelikti':pads('daily',2400,'Aime күнделікті төсемдері','Ежедневные прокладки Aime','күнделікті',155,30,1),
 'aime-kundizgi':pads('day',1200,'Aime күндізгі төсемдері','Дневные прокладки Aime','күндізгі',245,10,3),
 'aime-tungi':pads('night',1200,'Aime түнгі төсемдері','Ночные прокладки Aime','түнгі',290,8,4),
}

class One(R.Video):
    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        S=self.s; s=S['scenes'][k]; lt=t-self.starts[k]
        c=M.background(t*.4); dr=ImageDraw.Draw(c); M.sparkles(dr,t*.35)
        rr=440+8*np.sin(t*1.5); dr.ellipse((540-rr,940-rr,540+rr,940+rr),outline=M.GOLD,width=4)
        M.put(c,S['key'],540,960,*S['box'],t+.9,t*.6,0)
        if k==1:
            for i,text in enumerate(S['chips']):
                M.pill(c,540,300+i*84,text,38,lt,.25+i*.6,fill=(255,255,255),ink=(10,92,46))
        M.pill(c,*S['pos'],f'{S["price"]} ₸',108 if k==2 else 92,t+1,0,tilt=-5)
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,50,830,220),60,fill=(20,128,62),outline=M.GOLD,width=4)
        dr.text((540,105),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        dr.text((540,175),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,s['kz'],s['ru'],(1-min(lt/.5,1))**3*30)
        return c.convert('RGB')

sheet=sys.argv[1:]==['sheet']
rows=[]
for name,S in ITEMS.items():
    work=os.path.join(M.WORK,name); os.makedirs(work,exist_ok=True)
    v=One(S,work,with_voice=not sheet)
    if sheet:
        g=Image.new('RGB',(1080,640))
        for k in range(3): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.85)).resize((360,640),Image.LANCZOS),(k*360,0))
        rows.append(g); continue
    if v.dur>30: sys.exit(f'{name}: длиннее 30 с')
    v.audio(f'{work}/mix.wav')
    out=os.path.join(M.ROOT,f'output/zhumahan/{name}-2.mp4')
    R.encode(v,out,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(name,round(v.dur,1),'с',round(os.path.getsize(out)/1e6,1),'МБ',flush=True)
if sheet:
    g=Image.new('RGB',(2160,1920))
    for i,r in enumerate(rows): g.paste(r,((i%2)*1080,(i//2)*640))
    g.save(f'{M.WORK}/series.jpg')
