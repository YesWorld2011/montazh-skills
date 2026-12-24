# Ролик про соусы и приправы: русский язык, мужской голос. Цены — с ценников на фото
import os,sys,shutil,subprocess
from PIL import ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,os.path.join(ROOT,'.claude/skills/zhumahan'))
import render as R
R.VOICE='gJEfHTTiifXEDmO687lC'   # Prince Nur, мужской
I='input/zhumahan-2/20261224_'
def p(t,price=None):
    d={'file':f'{I}{t}.jpg','mode':'card'}
    if price: d.update(price=price,source='ценник')
    return d
def S(big,small,voice,shots): return {'kz':big,'ru':small,'voice':voice,'shots':shots}
s={'name':'sousy-ru','music':'bright','scenes':[
 S('Соусы и приправы!','Для новогоднего стола','[excited] Соусы и приправы для новогоднего стола!',[p('160955','1 450'),p('161147','680')]),
 S('Соевые соусы и уксус','«Синкан», Amoy и уксус','Соевые соусы и уксус.',[p('161017','900'),p('161031','760'),p('161025','460')]),
 S('Aroy-D','Сладкий чили и рыбный соус','Сладкий чили и рыбный соус Арой Ди.',[p('161007','2 750'),p('160955','1 450'),p('160817','2 550')]),
 S('Поострее!','Аджика, горчица, лазджан','[excited] А кто любит поострее: аджика, горчица и лазджан!',[p('161147','680'),p('161133','650'),p('161128','680')]),
 S('К мясу и самсе','Томатная паста и соусы','Томатная паста, соус для самсы и соусы к мясу.',[p('160844','580'),p('161108','820'),{'file':'input/zhumahan-2/cor_160934.jpg','mode':'card'}]),
 S('Для салатов','Крем-соус Carandini','А для салатов — итальянский крем-соус.',[p('160943','3 050')]),
 S('Ждём вас!','Супермаркет «Жумахан»','[warmly] Ждём вас в супермаркете «Жумахан»!',[p('160955')])]}
class Ru(R.Video):
    def frame(self,t):
        c=super().frame(t); d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(196,22,40),outline=(240,200,90),width=4)
        d.text((540,125),'СУПЕРМАРКЕТ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        d.text((540,190),'«ЖУМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-sousy-ru'); os.makedirs(work,exist_ok=True)
video=Ru(s,work,with_voice=True)
if video.dur>30: sys.exit(f'Длиннее 30 с: {video.dur:.1f}')
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/sousy-ru.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
