"""Два набора фломастеров и анимация «как чертят». Запуск из корня:
python3 zhumahan/scripts/glitter_marker2.py [sheet]"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sys.path.insert(0,os.path.dirname(__file__))
from glitter_marker import R,W,H,COL,clamp,out,back,star,rainbow,Ad

def dense(pts,step=6):
    p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    s=np.arange(0,d[-1],step)
    return [(float(a),float(b)) for a,b in zip(np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]))]
def heart(cx,cy,r):
    return dense([(cx+r*np.sin(a)**3,cy-r*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/16) for a in np.linspace(0,6.29,120)])
def star5(cx,cy,r):
    return dense([(cx+r*np.sin(i*4*np.pi/5),cy-r*np.cos(i*4*np.pi/5)) for i in range(6)])
def wave(y,a,x0=130,x1=950):
    return dense([(x,y+a*np.sin((x-x0)/70)) for x in np.linspace(x0,x1,120)])
def flower(cx,cy,r):
    return dense([(cx+r*abs(np.sin(a*2.5))*np.cos(a)+0,cy+r*abs(np.sin(a*2.5))*np.sin(a)) for a in np.linspace(0,6.29,220)])
def loops(y):
    return dense([(150+t*34+55*np.sin(t*1.25),y-70*np.cos(t*1.25)) for t in np.linspace(0,22,220)])

class Ad2(Ad):
    def __init__(self,*a):
        super().__init__(*a)
        self.small=Image.open(os.path.join(R.ROOT,'input/marker/marker12-cut.png')).convert('RGBA')
        rng=np.random.default_rng(9)
        self.tex={}
        for i in (0,1,2,3,6,8,9,10):
            base=np.array(COL[i],float)
            n=rng.random((H//4,W//4))
            t=base*(.75+.45*rng.random((H//4,W//4,1)))
            t[n>.9]=base*.3+180; t[n>.975]=255
            self.tex[i]=Image.fromarray(np.clip(t,0,255).astype(np.uint8)).resize((W,H),Image.NEAREST)
        self.draws={3:[(heart(330,660,200),0),(star5(760,660,200),6),(wave(990,70),9),(loops(1190),10)],
                    4:[(flower(540,760,300),9),(wave(1130,45),6),(heart(250,1260,90),0),(star5(830,1260,100),8)]}

    def pen(self,c,x,y,col):
        im=Image.new('RGBA',(130,520),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.polygon([(65,0),(48,48),(82,48)],fill=COL[col])
        d.polygon([(48,45),(82,45),(100,110),(30,110)],fill=(60,60,66))
        d.rounded_rectangle((18,105,112,505),24,fill=(22,22,26),outline=(105,105,115),width=4)
        d.rectangle((18,150,112,265),fill=COL[col])
        d.line((38,285,38,480),fill=(90,90,100),width=10)
        for k in range(5): star(d,45+(k*37)%55,305+k*40,11,COL[(k*5)%12])
        a=np.radians(35); r=im.rotate(-35,expand=True,resample=Image.BICUBIC)
        tx=r.width/2+260*np.sin(a); ty=r.height/2-260*np.cos(a)
        s=Image.new('RGBA',r.size,(0,0,0,0)); s.paste((0,0,0,70),(0,0),r.split()[3])
        c.paste(s,(int(x-tx+26),int(y-ty+22)),s); c.paste(r,(int(x-tx),int(y-ty)),r)

    def drawing(self,c,k,t,lt):
        d=ImageDraw.Draw(c); paper=(250,248,242) if k==3 else (24,24,30)
        d.rounded_rectangle((60,330,1020,1450),36,fill=paper,outline=(240,200,90),width=6)
        items=self.draws[k]; total=sum(len(p) for p,_ in items)
        done=int(total*clamp((lt+.15)/(self.durs[k]*.85))); tip=None
        for pts,col in items:
            n=min(done,len(pts)); done-=n
            if n<2: continue
            m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m)
            md.line(pts[:n],fill=255,width=34,joint='curve')
            for x,y in (pts[0],pts[n-1]): md.ellipse((x-17,y-17,x+17,y+17),fill=255)
            c.paste(self.tex[col],(0,0),m)
            for i in range(5,n,11):
                tw=np.sin(t*7+i*1.7)
                if tw>.6: star(d,pts[i][0]+(i%5-2)*5,pts[i][1]+(i%3-1)*7,26*tw,(255,255,255) if k==4 else (255,215,90))
            if n<len(pts) and done==0: tip=(pts[n-1],col)
        d.text((540,385),'анимация · цвет может отличаться',font=R.font('SemiBold',30),fill=(130,130,130),anchor='mm')
        if tip: self.pen(c,tip[0][0],tip[0][1],tip[1])

    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        sc=self.s['scenes'][k]; lt=t-self.starts[k]
        c=self.bg.copy(); d=ImageDraw.Draw(c); bob=12*np.sin(t*2.4)
        if k not in (3,4):
            a,b=[(0,6),(3,8),(9,2),0,0,(6,11)][k]
            self.stroke(d,(lt+.1)/.9,520,COL[a],k*1.7); self.stroke(d,(lt-.1)/.9,1300,COL[b],k*2.9+2)
        for x,y,z,q in self.sp:
            tw=max(0,np.sin(t*(3+4*q)+z*20)); star(d,x*W,(y*H+t*30*(1+z))%H,4+22*z*tw,COL[int(q*11.9)])
        if k in (0,5):
            e1=back((lt+.2)/.55); e2=back((lt-.05)/.55)
            self.put(c,self.prod,W/2-30-(1-e1)*900,610+bob,800,-5,True)
            self.put(c,self.small,W/2+40+(1-e2)*900,1150-bob,780,4,True)
        elif k in (1,2):
            e=back((lt+.05)/.5)
            self.put(c,self.words12[k-1],W/2,450,self.words12[k-1].width*max(e,.05),0,True)
            im=self.prod if k==1 else self.small
            self.put(c,im,W/2+(1-out(lt/.45))*900,1020+bob,960,2*np.sin(t*2),True)
        else: self.drawing(c,k,t,lt)
        if lt<.18 and k: c=Image.blend(c,Image.new('RGBA',(W,H),'white'),(1-lt/.18)*.5)
        d=ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=(240,200,90),width=4)
        d.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        d.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(d,sc['kz'],sc['ru'],(1-clamp(lt/.3))**3*40)
        return c.convert('RGB')

def main():
    s=R.load(os.path.join(R.ROOT,'zhumahan/specs/glitter-marker-2.json'))
    err,_=R.check(s)
    if err: sys.exit('\n'.join(err))
    work=os.path.join(R.ROOT,'work/zhumahan-glitter-marker-2'); os.makedirs(work,exist_ok=True)
    sheet='sheet' in sys.argv
    v=Ad2(s,work,not sheet); v.words12=[rainbow('24',300),rainbow('12',300)]
    if sheet:
        g=Image.new('RGB',(360*len(v.durs),640))
        for k in range(len(v.durs)): g.paste(v.frame(float(v.starts[k]+v.durs[k]*(.6 if k in (3,4) else .8))).resize((360,640)),(k*360,0))
        g.save(f'{work}/sheet.jpg'); return
    if v.dur>30: sys.exit(f'{v.dur} с — длиннее 30')
    v.audio(f'{work}/mix.wav')
    o=os.path.join(R.ROOT,'output/zhumahan/glitter-marker-2.mp4')
    R.encode(v,o,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(o,f'{v.dur:.1f} с, {os.path.getsize(o)/1e6:.1f} МБ')
if __name__=="__main__": main()
