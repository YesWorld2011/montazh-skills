#!/usr/bin/env python3
"""Короткий ролик: вся озвучка одним дублем (звучит связнее), сцены делят её время."""
import os,sys,json,importlib.util
import numpy as np
from PIL import ImageFile
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sp=importlib.util.spec_from_file_location('r',f'{ROOT}/.claude/skills/zhumahan/render.py'); r=importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
base=r.load(f'{ROOT}/zhumahan/specs/soki-susyndar.json')
sh=[x for sc in base['scenes'] for x in sc['shots']]
# 0 обзор, 1 алма, 3 анар, 4 нектар, 6 DaDa, 9 Сады Придонья, 11 Кухмастер
def sc(kz,ru,*ids): return {'kz':kz,'ru':ru,'shots':[sh[i] for i in ids]}
s={'name':'soki-qysqa','music':'newyear','promo':False,'scenes':[
 sc('Шырындар мен сусындар','Соки и напитки',0),
 sc('Алма, шие, анар','Яблочный, вишнёвый, гранатовый',1,3),
 sc('Түр-түрі бар','Большой выбор',4,6,9,11),
 sc('Келіп, таңдап алыңыз!','Приходите и выбирайте!',0)]}
text='«Жұмахан» супермаркетінде шырынның неше түрі бар: алма, шие, анар. Жаңа жыл дастарханыңызға келіп, таңдап алыңыз.'
err,warn=r.check(s)
if err: sys.exit('\n'.join(err))
work=f'{ROOT}/work/zhumahan-soki-qysqa'; os.makedirs(work,exist_ok=True)
v=r.Video(s,work,False)
a=v.tts(text); L=len(a)/r.SR
print('озвучка',round(L,1),'с')
total=max(10,np.ceil((L+.6)*4)/4)
w=np.array([1.6,2.4,4.6,2.4]); v.durs=list(w/w.sum()*total); v.starts=np.cumsum([0]+v.durs); v.dur=float(total)
v.voices=[a,None,None,None]
v.audio(f'{work}/mix.wav')
out=f'{ROOT}/output/zhumahan/soki-qysqa.mp4'
r.encode(v,out,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','24','-c:a','aac','-b:a','128k'])
print(total,'с',os.path.getsize(out)/1e6,'МБ')
