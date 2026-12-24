# Ролик про ёлки: русский язык, мужской голос. Цены — с таблички 20261224_103558.jpg
import os,sys,shutil,subprocess
from PIL import ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import render as R
R.VOICE='gJEfHTTiifXEDmO687lC'   # Prince Nur, мужской
I='input/zhumahan-2/20261224_'
def v(t,start=0.3): return {'file':f'{I}{t}.mp4','start':start}
def p(t,mode='full'): return {'file':f'{I}{t}.jpg','mode':mode}
def S(big,small,voice,shots): return {'kz':big,'ru':small,'voice':voice,'shots':shots}
s={'name':'yolki-ru','music':'newyear','scenes':[
 S('Новый год уже близко!','Дед Мороз уже у нас','[excited] Новый год уже близко!',[v('103345'),p('103525')]),
 S('Продаём новогодние ёлки!','В супермаркете «Жумахан»','[excited] В супермаркете «Жумахан» продаются новогодние ёлки!',[v('103402'),p('103450')]),
 S('Пышные и нарядные','С шишками и красными ягодами','Пышные, с шишками и красными ягодами.',[v('103430')]),
 S('1,5 м — 15 000 ₸','1,2 м с гирляндой — 15 000 ₸','Полтора метра — пятнадцать тысяч тенге. Метр двадцать с гирляндой — тоже пятнадцать.',[p('103446'),p('103508')]),
 S('1,8 м — 16 000 ₸','Самая высокая','Метр восемьдесят — шестнадцать тысяч.',[p('103558','card')]),
 S('Ждём вас!','Супермаркет «Жумахан»','[warmly] Выбирайте свою ёлку! Ждём вас в супермаркете «Жумахан»!',[v('103402',2.0)])]}
class Ru(R.Video):
    def frame(self,t):
        c=super().frame(t); d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(196,22,40),outline=(240,200,90),width=4)
        d.text((540,125),'СУПЕРМАРКЕТ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        d.text((540,190),'«ЖУМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-yolki-ru'); os.makedirs(work,exist_ok=True)
video=Ru(s,work,with_voice=True)
if video.dur>30: sys.exit(f'Длиннее 30 с: {video.dur:.1f}')
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/yolki-ru.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
