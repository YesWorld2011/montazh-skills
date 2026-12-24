# Ролик «наши сотрудники»: имена на экране, русская озвучка. Клипы cor_* — осветлённые копии исходных.
import os,sys
from PIL import ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import render as R
def v(t,start=0.3): return {'file':f'input/zhumahan-2/cor_{t}.mp4','start':start}
def S(kz,ru,voice,shots,name=None): return {'kz':kz,'ru':ru,'voice':voice,'shots':shots,'who':name}
R.VOICE='gJEfHTTiifXEDmO687lC'   # Prince Nur, русский
s={'name':'komanda-ru','music':'bright','scenes':[
 S('Кто наполняет наши полки?','Знакомьтесь: наша команда','[excited] Кто наполняет наши полки?',[v('104419'),v('104905',1.0),v('110155',4.0)]),
 S('Печенье всегда свежее!','Гульнур выкладывает печенье','[excited] Это Гульнур. Благодаря ей печенье на полке всегда свежее!',[v('104342',0.5),v('104358',1.5),v('104432',1.5)],'ГУЛЬНУР'),
 S('Конфеты на любой вкус!','Анар раскладывает конфеты','[excited] А конфеты выкладывает Ана́р. Выбирайте на любой вкус!',[v('104905',2.5),v('104807',0.3),v('104856',0.8),v('105317',1.0)],'АНАР'),
 S('Полки всегда полные!','Маржан расставляет консервы','[excited] А Маржан следит, чтобы консервы всегда были на месте.',[v('110155',2.0),v('110140',0.2),v('110317',2.5)],'МАРЖАН'),
 S('Новогодние подарки для вас!','Евгения укладывает подарки','[excited] А Евгения укладывает для вас новогодние подарки!',[v('113404',0.2),v('113504',0.3),v('113533',0.8)],'ЕВГЕНИЯ'),
 S('Ждём вас!','Супермаркет «Жумахан»','[warmly] Дорогие покупатели, ждём вас в супермаркете «Жумахан»!',[v('104419',1.5),v('105317',0.3)])]}
class Team(R.Video):
    def frame(self,t):
        c=super().frame(t)
        top=ImageDraw.Draw(c); top.rounded_rectangle((250,70,830,240),60,fill=(196,22,40),outline=(240,200,90),width=4)
        top.text((540,125),'СУПЕРМАРКЕТ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        top.text((540,190),'«ЖУМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        who=self.s['scenes'][k]['who']
        if who:
            d=ImageDraw.Draw(c); f=R.font('Black',58); w=int(f.getlength(who))+90
            e=1-(1-min((t-self.starts[k])/.35,1))**3
            x=int(-w+(w+50)*e)
            d.rounded_rectangle((x,1360,x+w,1456),48,fill=(255,212,10),outline='white',width=4)
            d.text((x+w/2,1408),who,font=f,fill=(30,10,20),anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-komanda-ru'); os.makedirs(work,exist_ok=True)
video=Team(s,work,with_voice=True)
if video.dur>30: sys.exit(f'Длиннее 30 с: {video.dur:.1f} {video.durs}')
video.shade.putalpha(video.shade.getchannel('A').point(lambda a:int(a*.55)))   # меньше затемнения
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/komanda-vse.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
