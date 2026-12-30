#!/usr/bin/env python3
"""Дед Мороз в супермаркете (30.12.2026): основной ролик и два пожелания.
  python3 zhumahan/scripts/dedmoroz.py [sheet]"""
import os,sys,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
from render import Video,font,W,H,FPS,SR

SRC=ROOT+'/input/dedmoroz/20261230_{}.mp4'
B=60/128

def S(clip,a,b,caps=(),vol=1.0,zoom=(1.0,1.06),cy=.45):
    return dict(clip=clip,a=a,b=b,caps=caps,vol=vol,zoom=zoom,cy=cy)
def M(clip,a,beats=3,zoom=(1.0,1.12)):   # короткая склейка под музыку
    return S(clip,a,a+beats*B,vol=.25,zoom=zoom)

MAIN=[
 S('183237',.6,5.1,[(.6,3.0,'Ооо, халық қауымы!','О, честной народ!'),
     (3.0,5.1,'Келе жатқан Жаңа жыл құтты болсын!','С наступающим Новым годом!')],zoom=(1.0,1.08)),
 S('183237',5.9,11.3,[(5.9,11.3,'«Жұмахан» дүкенінің атынан Аяз ата сіздерге сыйлықтар алып келді!','Дед Мороз принёс вам подарки от супермаркета «Жумахан»!')],zoom=(1.14,1.06)),
 S('183237',12.7,15.7,[(12.7,15.7,'Қанекей, халқым, ән, тақпақтарың бар ма?','Ну-ка, есть у вас песни и стихи?')],zoom=(1.0,1.08)),
 S('183237',16.8,19.1,[(16.8,19.1,'Келіп айтыңыздар, сыйлықтарыңызды алыңыздар!','Выходите, рассказывайте и получайте подарки!')],zoom=(1.16,1.1),cy=.55),
 S('183237',20.5,22.6,[(20.5,22.6,'Кішкентай бүлдіршіннен бастайық!','Начнём с самых маленьких!')],zoom=(1.0,1.1)),
 S('183521',19.8,25.9,[(19.8,25.9,'Аяз атаға тақпақ!','Стишок для Деда Мороза')],zoom=(1.0,1.1)),
 S('183521',26.2,30.4,[(26.2,30.4,'Жарайсың! Екі қолыңмен ұста!','Молодец! Держи двумя руками!')],zoom=(1.12,1.02)),
 M('183828',1.6), M('183828',8.7), M('183857',1.1), M('184111',1.3), M('184425',1.0),
 M('184425',4.2,zoom=(1.15,1.28)), M('184323',1.0), M('184744',2.9), M('184754',13.4), M('184608',3.2),
 M('184526',4.3), M('184557',.6), M('184620',.3,4),
 S('184500',1.2,6.4,[(1.2,6.4,'Жаңа жылдарыңызбен!','С Новым 2027 годом!')],vol=.2,zoom=(1.0,1.22),cy=.4),
]
MAN=[
 S('184006',7.5,13.5,[(7.5,13.3,'Қой жылы келді! Жаңа 2027 жылыңыз құтты болсын!','С годом Овцы! С новым 2027 годом!')]),
 S('184006',14.4,23.9,[(14.4,21.9,'«Жұмахан» дүкеніне алдағы уақытта сәттілік, табыс көп болсын!','Супермаркету «Жумахан» — удачи и больших доходов!'),
     (21.9,23.9,'Клиенттеріңіз көп болсын!','Побольше вам покупателей!')],zoom=(1.15,1.2),cy=.5),
 S('184006',25.2,30.7,[(25.2,30.7,'Еліміз аман, жұртымыз тыныш болып, өмір сүре берейік!','Пусть в стране будет мир и спокойствие!')]),
]
WOMAN=[
 S('183713',1.95,8.2,[(1.95,4.0,'Жаңа жылдарыңыз құтты болсын!','С Новым годом!'),
     (4.0,6.5,'Жұмыстарыңыз алға баса берсін деп тілеймін!','Желаю, чтобы дела шли только в гору!'),
     (6.5,8.2,'Жаңа жылыңыз құтты болсын!','С Новым годом!')],zoom=(1.0,1.08),cy=.4),
 S('183713',8.2,9.5,[(8.2,9.5,'Рақмет!','Спасибо!')],zoom=(1.0,1.05)),
]

class Edit:
    def __init__(self,segs): self.segs=segs
    def overlay(self,c,cap,age):
        c=c.convert('RGBA'); c.alpha_composite(V.shade); dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=(240,200,90),width=4)
        dr.text((540,125),'«ЖҰМАХАН»',font=font('Black',62),fill='white',anchor='mm')
        dr.text((540,195),'СУПЕРМАРКЕТІ',font=font('SemiBold',38),fill=(255,230,170),anchor='mm')
        if cap: V.captions(dr,cap[2],cap[3],(1-min(age/.2,1))**3*40)
        return c.convert('RGB')
    def frames(self):
        total=0
        for k,s in enumerate(self.segs):
            n=round((s['b']-s['a'])*FPS)
            p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(s['a']),'-i',SRC.format(s['clip']),'-vf',
                f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness=0.02:saturation=1.12',
                '-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
            last=None
            for i in range(n):
                raw=p.stdout.read(W*H*3)
                if len(raw)==W*H*3: last=Image.frombytes('RGB',(W,H),raw)
                t=s['a']+i/FPS
                z0,z1=s['zoom']; z=z0+(z1-z0)*i/n
                if s['vol']<1 and i<6: z+=.08*(1-i/6)**2   # толчок на склейке
                bw,bh=W/z,H/z; x=(W-bw)/2; y=(H-bh)*s['cy']
                c=last.resize((W,H),Image.BICUBIC,box=(x,y,x+bw,y+bh))
                if i<3 and s['vol']<1 and k: c=Image.blend(c,Image.new('RGB',(W,H),'white'),.4*(1-i/3))
                cap=next((q for q in s['caps'] if q[0]<=t<q[1]),None)
                yield self.overlay(c,cap,t-cap[0] if cap else 0)
            p.stdout.close(); p.wait()
    def audio(self,path,music_path):
        parts=[]; gains=[]
        for s in self.segs:
            n=round((s['b']-s['a'])*FPS)*SR//FPS
            raw=subprocess.run(['ffmpeg','-v','error','-ss',str(s['a']),'-i',SRC.format(s['clip']),'-t',str(n/SR),
                '-vn','-ac','1','-ar',str(SR),'-af','highpass=f=90,afftdn=nf=-28','-f','f32le','-'],capture_output=True,check=True).stdout
            x=np.zeros(n); r=np.frombuffer(raw,np.float32)[:n]; x[:len(r)]=r
            speech=s['vol']==1
            rms=np.sqrt(np.mean(x**2))+1e-6
            x*=min(.13/rms,8) if speech else min(.13/rms,3)*s['vol']
            f=min(int(.03*SR),n//2); ramp=np.linspace(0,1,f); x[:f]*=ramp; x[-f:]*=ramp[::-1]
            parts.append(x); gains.append(np.full(n,.09 if speech else .55))
        a=np.concatenate(parts); g=np.concatenate(gains)
        k=int(.15*SR); c=np.cumsum(np.concatenate([np.full(k//2,g[0]),g,np.full(k-k//2,g[-1])]))
        g=(c[k:]-c[:-k])/k
        # музыка: колокольчики Jingle Bells из скилла (народная мелодия)
        V.dur=len(a)/SR; V.B=V.beat=B; V.theme='newyear'; V.voices=[]; V.durs=[V.dur]; V.starts=np.array([0,V.dur])
        V.audio(music_path)
        with wave.open(music_path) as w: m=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        mm=np.zeros(len(a)); mm[:min(len(a),len(m))]=m[:len(a)]
        if self.drums:   # бодрый бит на нарезке
            t=np.arange(int(.2*SR))/SR
            kick=np.sin(2*np.pi*(52*t+2*(1-np.exp(-t*30))))*np.exp(-t*15)
            at=0
            for s,p in zip(self.segs,parts):
                if s['vol']<1:
                    for j in range(int(len(p)/SR/B)):
                        i=at+int(j*B*SR); e=min(len(a),i+len(kick)); mm[i:e]+=.5*kick[:e-i]
                at+=len(p)
        mix=a+mm*g
        mix=np.tanh(mix*1.2)/1.2
        with wave.open(path,'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32000).astype(np.int16).tobytes())
        return len(a)/SR

V=Video.__new__(Video)
sh=np.zeros((H,W,4),np.uint8); sh[...,:3]=(4,22,12); y=np.arange(H)
sh[...,3]=(np.clip((y-1340)/380,0,1)*215+np.clip((330-y)/330,0,1)*150)[:,None].astype(np.uint8)
V.shade=Image.fromarray(sh)

def build(name,segs,drums):
    e=Edit(segs); e.drums=drums
    work=ROOT+'/work/zhumahan-dedmoroz'; os.makedirs(work,exist_ok=True)
    if 'sheet' in sys.argv:
        pick=[]; want=set(); at=0
        for s in segs:
            n=round((s['b']-s['a'])*FPS); want.add(at+n//2); at+=n
        for i,f in enumerate(e.frames()):
            if i in want: pick.append(f.resize((270,480)))
        g=Image.new('RGB',(270*8,480*((len(pick)+7)//8)))
        for i,f in enumerate(pick): g.paste(f,(i%8*270,i//8*480))
        g.save(f'{work}/{name}.jpg'); print(name,at/FPS); return
    dur=e.audio(f'{work}/{name}.wav',f'{work}/{name}-music.wav')
    out=f'{ROOT}/output/zhumahan/{name}.mp4'
    rate=int(min(4000,14.2*8*1024/dur-160))
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-i',f'{work}/{name}.wav','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-preset','medium','-crf','24',
        '-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',
        '-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in e.frames(): p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg не смог собрать видео')
    print(f'{out}: {dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')

build('ayaz-ata-2027',MAIN,True)
build('tilek-1',MAN,False)
build('tilek-2',WOMAN,False)
