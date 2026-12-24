# Ролик «наши сотрудники»: имена на экране, казахская озвучка. Клипы cor_* — осветлённые копии исходных.
import os,sys
from PIL import ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import render as R
def v(t,start=0.3): return {'file':f'input/zhumahan-2/cor_{t}.mp4','start':start}
def S(kz,ru,voice,shots,name=None): return {'kz':kz,'ru':ru,'voice':voice,'shots':shots,'who':name}
s={'name':'komanda-kz-vse','music':'bright','scenes':[
 S('Біздің сөрелерді кім толтырады?','Кто наполняет наши полки?','[excited] Біздің сөрелерді кім толтырады?',[v('104419'),v('110155',4.0)]),
 S('Печенье әрқашан балғын!','Гульнур выкладывает печенье','[excited] Гүлнұр печеньені сөреге тізіп жатыр. Бізде әрқашан балғын!',[v('104342',0.5),v('104358',1.5),v('104432',1.5)],'ГҮЛНҰР'),
 S('Кәмпиттің түр-түрі!','Анар раскладывает конфеты','[excited] Ана́р кәмпиттерді реттеп жатыр. Түр-түрі бар!',[v('104905',2.5),v('104807',0.3),v('104856',0.8)],'АНАР'),
 S('Сөрелер толы!','Маржан расставляет консервы','[excited] Ал Маржан консервілерді ұқыппен тізіп жатыр.',[v('110155',2.0),v('110140',0.2),v('110317',2.5)],'МАРЖАН'),
 S('Жаңа жылдық сыйлықтар!','Евгения укладывает подарки','[excited] Евгения жаңа жылдық сыйлықтарды тізіп жатыр.',[v('113404',0.2),v('113504',0.3),v('113533',0.8)],'ЕВГЕНИЯ'),
 S('Тұрмыстық химия да ретте!','Кымбат апай расставляет химию','[excited] Қымбат апай тұрмыстық химияны реттеп жатыр.',[v('114709',0.3),v('114728',0.2),v('114804',0.4)],'ҚЫМБАТ АПАЙ'),
 S('Аяз ата да дайын!','Алтынай устанавливает Деда Мороза','[excited] Алтынай болса Аяз атамен арпаласып жатыр.',[v('103345',0.2),{'file':'input/zhumahan-2/20261224_103525.jpg'}],'АЛТЫНАЙ'),
 S('Сіздерді «Жұмахан» супермаркетінде күтеміз!','Ждём вас в супермаркете «Жумахан»!','[warmly] Құрметті тұтынушылар, сіздерді «Жұмахан» супермаркетінде күтеміз!',[v('105317',0.3),v('104419',1.5)])]}
class Team(R.Video):
    def frame(self,t):
        c=super().frame(t)
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        who=self.s['scenes'][k]['who']
        if who:
            d=ImageDraw.Draw(c); f=R.font('Black',58); w=int(f.getlength(who))+90
            e=1-(1-min((t-self.starts[k])/.35,1))**3
            x=int(-w+(w+50)*e)
            d.rounded_rectangle((x,1360,x+w,1456),48,fill=(255,212,10),outline='white',width=4)
            d.text((x+w/2,1408),who,font=f,fill=(30,10,20),anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-komanda-kz-vse'); os.makedirs(work,exist_ok=True)
video=Team(s,work,with_voice=True)
if video.dur>40: sys.exit(f'Длиннее 30 с: {video.dur:.1f} {video.durs}')
video.shade.putalpha(video.shade.getchannel('A').point(lambda a:int(a*.55)))   # меньше затемнения
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/komanda-kz-vse-4.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
