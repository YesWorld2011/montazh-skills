#!/usr/bin/env python3
"""Ролик об открытии «Витаминки» с маршрутом от супермаркета.
  python3 zhumahan/scripts/vitaminka.py sheet|render
Нужны input/vitaminka/banner.jpg, f1..f3.jpg и put.mp4."""
import os,sys,glob,subprocess
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../../.claude/skills/zhumahan'))
import render as R

W,H=R.W,R.H
GREEN,GOLD,YELLOW=(20,128,62),(240,200,90),(255,212,10)
T0,HOLD=.4,1.9      # с какого кадра начинаем и сколько стоим на супермаркете

def ease(x):
    x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2

def label(c,cx,cy,big,small,p,fill,ink):
    z=ease(p)
    if z<=.05: return
    f,g=R.font('Black',70),R.font('SemiBold',40)
    d=ImageDraw.Draw(c)
    w=int(max(d.textlength(big,font=f),d.textlength(small,font=g)))+90
    b=Image.new('RGBA',(w,190),(0,0,0,0)); bd=ImageDraw.Draw(b)
    bd.rounded_rectangle((0,0,w-1,189),48,fill=fill,outline='white',width=6)
    bd.text((w/2,70),big,font=f,fill=ink,anchor='mm'); bd.text((w/2,142),small,font=g,fill=ink,anchor='mm')
    b=b.resize((max(1,int(w*z)),max(1,int(190*z))),Image.BICUBIC)
    c.alpha_composite(b,(int(min(max(cx-b.width/2,20),W-20-b.width)),int(cy-b.height/2)))

def arrow(d,x,y,s,fill):
    d.polygon([(x,y-s),(x+s*.8,y),(x,y+s),(x-s*.8,y)] if False else
              [(x-s*.55,y-s*.4),(x+s*.55,y-s*.4),(x,y+s*.5)],fill=fill,outline='white')

class Video(R.Video):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        d=f'{self.work}/route'; os.makedirs(d,exist_ok=True)
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(T0),'-i',os.path.join(R.ROOT,'input/vitaminka/put.mp4'),
            '-vf',f'fps={R.FPS},scale={W}:{H}','-q:v','2',f'{d}/%04d.jpg'],check=True)
        self.route=sorted(glob.glob(f'{d}/*.jpg'))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        sc=self.s['scenes'][k]
        if not sc.get('route'): return super().frame(t)
        lt=t-self.starts[k]; move=len(self.route)/R.FPS
        i=min(max(int((lt-HOLD)*R.FPS),0),len(self.route)-1)
        c=Image.open(self.route[i]).convert('RGBA'); c.alpha_composite(self.shade)
        o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
        bob=18*np.sin(lt*7)
        if lt<HOLD:
            label(c,420,165,'«ЖҰМАХАН»','СУПЕРМАРКЕТІ',lt/.35,GREEN,'white')
            arrow(d,400,300+bob*.5,75,YELLOW)
        elif lt<HOLD+move:
            label(c,540,190,'СОЛҒА','поверните налево',(lt-HOLD)/.25,YELLOW,(30,10,20))
            for n in range(3):   # бегущие стрелки влево
                x=800-n*250-((lt*420)%250); y=1000
                d.line([(x+110,y-140),(x,y),(x+110,y+140)],fill=(255,212,10,235),width=55,joint='curve')
        else:
            q=lt-HOLD-move
            grow=int((1-ease(q/.35))*160); pulse=int(8+6*np.sin(q*8))
            x0,y0,x1,y1=190-grow,330-grow,885+grow,1590+grow
            d.rounded_rectangle((x0,y0,x1,y1),40,outline=(255,212,10),width=14+pulse)
            label(c,540,150,'«ВИТАМИНКА»','осында! · вот здесь!',(q-.15)/.35,GREEN,'white')
            if q>.4: arrow(d,540,300+bob,70,YELLOW)
        c.alpha_composite(o)
        self.captions(ImageDraw.Draw(c),sc['kz'],sc['ru'],(1-min(lt/.3,1))**3*40)
        return c.convert('RGB')

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'render'
    R.Video=Video
    if mode=='sheet':
        s=R.load(os.path.join(R.ROOT,'zhumahan/specs/vitaminka-marshrut.json'))
        work=os.path.join(R.ROOT,'work/zhumahan-vitaminka-marshrut'); os.makedirs(work,exist_ok=True)
        v=Video(s,work,False); v.durs=[2.5,6.0,2.5,4.0]; v.starts=np.cumsum([0]+v.durs); v.dur=float(v.starts[-1])
        g=Image.new('RGB',(1800,640))
        for n,t in enumerate([1.5,3.8,5.0,6.0,7.8]): g.paste(v.frame(t).resize((360,640)),(n*360,0))
        g.save(f'{work}/sheet.jpg'); print(f'{work}/sheet.jpg')
    else:
        sys.argv=['render','zhumahan/specs/vitaminka-marshrut.json']; R.main()
