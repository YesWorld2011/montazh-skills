# Ролик про овощной отдел: русский язык, мужской голос.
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
def v(t,start=0.3): return {'file':f'input/zhumahan-2/cor_{t}.mp4','start':start}
def c(n): return {'file':f'input/zhumahan-2/{n}.jpg','mode':'card'}
s={'name':'ovoshchi-ru','music':'bright','scenes':[
 S('В овощном всё свежее!','Супермаркет «Жумахан»','[excited] В нашем овощном всё свежее!',[v('162115'),c('cor_veg_0')]),
 S('Свежие овощи','Брокколи, цветная капуста, помидоры, перец','Брокколи, цветная капуста, помидоры и перец.',[c('cor_veg_1'),c('cor_veg_2'),c('cor_veg_3')]),
 S('Всё для кухни','Картофель, лук, морковь, чеснок','Картофель, лук, морковь и чеснок.',[c('cor_veg_4'),v('162237',0.0),c('cor_veg_5')]),
 S('Фрукты на любой вкус!','Мандарины, гранаты, клубника и не только','[excited] А фрукты — на любой вкус!',[v('162204'),c('20261224_083528'),c('20261224_083356')]),
 S('Ждём вас!','Супермаркет «Жумахан»','[warmly] Ждём вас в супермаркете «Жумахан»!',[v('162204',2.0)])]}
class Ru(R.Video):
    def frame(self,t):
        c=super().frame(t); d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(196,22,40),outline=(240,200,90),width=4)
        d.text((540,125),'СУПЕРМАРКЕТ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        d.text((540,190),'«ЖУМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        return c
work=os.path.join(ROOT,'work/zhumahan-ovoshchi-ru'); os.makedirs(work,exist_ok=True)
video=Ru(s,work,with_voice=True)
if video.dur>30: sys.exit(f'Длиннее 30 с: {video.dur:.1f}')
video.audio(work+'/mix.wav')
out=os.path.join(ROOT,'output/zhumahan/ovoshchi-ru.mp4')
rate=int(min(3500,14*8*1024/video.dur-160))
R.encode(video,out,['-i',work+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-c:a','aac','-b:a','128k'])
print(f'{video.dur:.1f} с, {os.path.getsize(out)/1e6:.1f} МБ')
