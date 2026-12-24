# Ролик про куриную продукцию: русский язык, мужской голос. Цены — с ценников на фото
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
s={'name':'kurica-ru','music':'bright','scenes':[
 S('Курица «Ardager»!','Куриная продукция','[excited] Курица «Ардагер» в нашем супермаркете!',[p('170506'),p('170459')]),
 S('Голень и крылья','Ardager','Голень и крылья.',[p('170428','1 815'),p('170449','1 815')]),
 S('Грудка и бедро','Ardager','Грудка и бедро.',[p('170432','1 750'),p('170459','1 585')]),
 S('Рагу и суповой набор','Для вкусного бульона','[excited] Рагу и суповой набор для вкусного бульона!',[p('170436','1 350'),p('170446','660')]),
 S('Печень и желудки','Ardager','Куриная печень и желудки.',[p('170443','700'),p('170440','730')]),
 S('Ждём вас!','Супермаркет «Жумахан»','[warmly] Ждём вас в супермаркете «Жумахан»!',[p('170506')])]}
class Ru(R.Video):
    def frame(self,t):
        c=super().frame(t); d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(196,22,40),outline=(240,200,90),width=4)
        d.text((540,125),'СУПЕРМАРКЕТ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        d.text((540,190),'«ЖУМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-kurica-ru'); os.makedirs(work,exist_ok=True)
video=Ru(s,work,with_voice=True)
if video.dur>30: sys.exit(f'Длиннее 30 с: {video.dur:.1f}')
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/kurica-ru.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
