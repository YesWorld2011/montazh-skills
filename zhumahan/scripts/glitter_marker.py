"""Моушн-реклама фломастеров с блёстками. Запуск из корня:
python3 zhumahan/scripts/glitter_marker.py [sheet]"""
import os,sys,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../../.claude/skills/zhumahan'))
import render as R
W,H=R.W,R.H
COL=[(232,62,90),(84,84,214),(146,86,214),(250,104,62),(150,86,74),(240,240,240),(44,170,240),(40,150,150),
     (250,210,60),(250,140,190),(70,210,110),(255,160,40)]
clamp=lambda x:min(max(x,0),1)
def out(x): return 1-(1-clamp(x))**3
def back(x): x=clamp(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def star(d,x,y,r,col):
    q=r*.18
    d.polygon([(x,y-r),(x+q,y-q),(x+r,y),(x+q,y+q),(x,y+r),(x-q,y+q),(x-r,y),(x-q,y-q)],fill=col)
def rainbow(text,size):
    f=R.font('Black',size); w=int(f.getlength(text))+40; h=int(size*1.35)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((w/2,h/2),text,font=f,fill=255,anchor='mm')
    xs=np.linspace(0,len(COL)-1,w); idx=[0,3,8,10,6,1,9]
    pts=np.array([COL[i] for i in idx],float); p=np.linspace(0,1,w)
    line=np.stack([np.interp(p,np.linspace(0,1,len(idx)),pts[:,c]) for c in range(3)],1)
    g=Image.fromarray(np.tile(line[None],(h,1,1)).astype(np.uint8)).convert('RGBA'); g.putalpha(m)
    edge=Image.new('RGBA',(w,h),(255,255,255,0)); edge.putalpha(m.filter(ImageFilter.MaxFilter(11)))
    edge.alpha_composite(g); return edge

class Ad(R.Video):
    def __init__(self,*a):
        super().__init__(*a)
        self.prod=Image.open(os.path.join(R.ROOT,'input/marker/marker-cut.png')).convert('RGBA')
        pw,ph=self.prod.size
        self.label=self.prod.crop((int(pw*.12),int(ph*.28),int(pw*.77),int(ph*.82)))
        y,x=np.mgrid[0:H,0:W]; r=np.clip(np.hypot(x-W/2,y-900)/1100,0,1)[...,None]
        self.bg=Image.fromarray((np.array((24,128,68))*(1-r)+np.array((4,34,20))*r).astype(np.uint8)).convert('RGBA')
        self.sp=np.random.default_rng(5).random((90,4))
        self.words=[rainbow('Glitter',190),rainbow('marker',190),rainbow('24',520)]

    def put(self,c,im,cx,cy,width,angle=0,shadow=False):
        if width<8: return
        a=im.resize((int(width),int(im.height*width/im.width)),Image.BICUBIC)
        if angle: a=a.rotate(angle,expand=True,resample=Image.BICUBIC)
        x,y=int(cx-a.width/2),int(cy-a.height/2)
        if shadow:
            s=Image.new('RGBA',(a.width+120,a.height+120),(0,0,0,0))
            s.paste((0,0,0,150),(60,60),a.split()[3]); s=s.filter(ImageFilter.GaussianBlur(26))
            c.paste(s,(x-60,y-20),s)
        c.paste(a,(x,y),a)

    def stroke(self,d,p,y0,col,phase,width=46):
        n=int(60*out(p))
        pts=[(-60+i*20,y0+110*np.sin(i/9+phase)) for i in range(n)]
        if len(pts)>1:
            d.line(pts,fill=col,width=width,joint='curve')
            x,y=pts[-1]
            if p<1: star(d,x,y,60,(255,255,255))

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        sc=self.s['scenes'][k]; lt=t-self.starts[k]
        c=self.bg.copy(); d=ImageDraw.Draw(c)
        a,b=[(0,6),(3,8),(9,2),(8,10),(6,11)][k]
        self.stroke(d,(lt+.1)/.9,520,COL[a],k*1.7)
        self.stroke(d,(lt-.1)/.9,1220,COL[b],k*2.9+2)
        for x,y,z,q in self.sp:   # мерцающие блёстки
            tw=max(0,np.sin(t*(3+4*q)+z*20))
            star(d,x*W,(y*H+t*30*(1+z))%H,4+22*z*tw,COL[int(q*11.9)])
        bob=14*np.sin(t*2.4)
        if k==0:
            e=back((lt+.2)/.7)
            self.put(c,self.prod,W/2,900+bob+(1-e)*500,1000*(.55+.45*e),(1-e)*-18+1.5*np.sin(t*1.7),True)
        elif k==1:
            self.put(c,self.label,W/2,1090+bob,920*(.9+.12*out(lt/self.durs[k])),-3,True)
            for n,(im,y) in enumerate(zip(self.words[:2],(420,610))):
                e=out((lt-.12*n)/.4)
                self.put(c,im,W/2+(1-e)*(900 if n else -900),y,im.width,4,True)
        elif k==2:
            e=back(lt/.45)
            self.put(c,self.words[2],W/2,560,self.words[2].width*max(e,.05),0,True)
            for i in range(24):
                g=back((lt-.15-i*.045)/.25)
                if g<=0: continue
                x=150+(i%8)*111; y=930+(i//8)*135+10*np.sin(t*5+i); r=46*g
                col=COL[i%12] if i<12 else tuple(int(v*.6+100) for v in COL[i%12])
                d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=(255,255,255),width=5)
                star(d,x+r*.3,y-r*.3,r*.4,(255,255,255))
        elif k==3:
            e=out(lt/.45)
            self.put(c,self.prod,W/2+(1-e)*900,900+bob,1020,6*np.sin(lt*3.2)*max(0,1-lt/3),True)
        else:
            e=back(lt/.5)
            self.put(c,self.prod,W/2,960+bob,900*(.7+.3*e),2*np.sin(t*2),True)
            for i in range(28):   # салют из блёсток
                ang=i/28*6.283; r=out(lt/.9)*(520+120*(i%3))
                if lt<1.3: star(d,W/2+r*np.cos(ang),960+r*np.sin(ang),40*(1-lt/1.3),COL[i%12])
        # блик по кадру на стыках
        if lt<.18 and k: c=Image.blend(c,Image.new('RGBA',(W,H),'white'),(1-lt/.18)*.5)
        d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=(240,200,90),width=4)
        d.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        d.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(d,sc['kz'],sc['ru'],(1-clamp(lt/.3))**3*40)
        return c.convert('RGB')

def main():
    s=R.load(os.path.join(R.ROOT,'zhumahan/specs/glitter-marker.json'))
    err,_=R.check(s)
    if err: sys.exit('\n'.join(err))
    work=os.path.join(R.ROOT,'work/zhumahan-glitter-marker'); os.makedirs(work,exist_ok=True)
    sheet='sheet' in sys.argv
    v=Ad(s,work,not sheet)
    if sheet:
        g=Image.new('RGB',(360*len(v.durs),640))
        for k in range(len(v.durs)): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.75)).resize((360,640)),(k*360,0))
        g.save(f'{work}/sheet.jpg'); return
    v.audio(f'{work}/mix.wav')
    o=os.path.join(R.ROOT,'output/zhumahan/glitter-marker.mp4')
    R.encode(v,o,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(o,f'{v.dur:.1f} с, {os.path.getsize(o)/1e6:.1f} МБ')
if __name__=="__main__": main()
