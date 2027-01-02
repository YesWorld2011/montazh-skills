#!/usr/bin/env python3
"""Моушен-реклама оливкового масла. Банки берутся из work/zhumahan-zeitun-mai/*.png (вырезаны из фото).
  python3 zhumahan/scripts/zeitun_mai.py [sheet]"""
import os,sys,math
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
sys.path.insert(0,R+'/.claude/skills/zhumahan')
from render import *
import render
render.VOICE='gJEfHTTiifXEDmO687lC'   # Prince Nur, мужской, русский
WORK=R+'/work/zhumahan-zeitun-mai'
ALL="pantheon aranta stella fioreli olimp-limited olimp-craft iferonii olimp-black".split()
POM="fioreli iferonii olimp-craft olimp-limited stella".split()
PRICED="pantheon fioreli aranta iferonii olimp-black".split()
GOLD=(240,200,90); Y=(255,212,10)
sc=lambda kz,ru,voice,price=None:{'kz':kz,'ru':ru,'voice':voice,'shots':[{'file':'zhumahan/scripts/zeitun_mai.py','price':price,'source':'ценник'}]}
S={'name':'zeitun-mai-5','music':'calm','scenes':[
 sc('Қайсысын аласыз?','Какое выбрать?','Оливковое масло в жестяных банках. Какое выбрать?'),
 sc('Қуыруға және грильге','Pomace — из жмыха оливок: для жарки и гриля','Масло с надписью «Помас» подходит для жарки, гриля и шашлыка.'),
 sc('Салатқа','Extra Virgin на этикетке — для салатов','А с надписью «Экстра вирджин» берут для салатов.'),
 sc('Қаңылтыр банкада, 1 литр','Жестяная банка, 1 литр','Объём один литр. Цена 2680 тенге.','2680')]}
ease=lambda x:1-(1-min(max(x,0),1))**3
def back(x):
    x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2

class Oil(Video):
    def setup(self):
        self.cans={n:Image.open(f'{WORK}/{n}.png').convert('RGBA') for n in ALL}
        g=np.linalg.norm(np.stack(np.meshgrid((np.arange(W)-540)/900,(np.arange(H)-860)/1100)),axis=0)
        g=np.clip(g,0,1)[...,None]
        self.bg=Image.fromarray((np.array((30,140,72))*(1-g)+np.array((4,40,22))*g).astype(np.uint8)).convert('RGBA')
        self.rays=Image.new('RGBA',(2400,2400),(0,0,0,0)); d=ImageDraw.Draw(self.rays)
        for a in range(0,360,30): d.pieslice((0,0,2399,2399),a,a+11,fill=(255,230,150,20))
        self.scaled={}
    def can(self,c,n,cx,cy,h,ang=0,a=1.0):
        h=int(h)
        if h<20: return
        k=(n,h//4*4)
        if k not in self.scaled:
            im=self.cans[n]; self.scaled[k]=im.resize((max(1,int(im.width*k[1]/im.height)),k[1]),Image.LANCZOS)
        im=self.scaled[k]
        if ang: im=im.rotate(ang,expand=True,resample=Image.BICUBIC)
        x,y=int(cx-im.width/2),int(cy-im.height/2)
        sh=Image.new('RGBA',(im.width+80,im.height+80),(0,0,0,0))
        sh.paste((0,20,8,130),(40,40),im.getchannel('A'))
        sh=sh.resize((sh.width//8,sh.height//8)).filter(ImageFilter.GaussianBlur(3)).resize(sh.size)
        for layer,px,py in ((sh,x-22,y-8),(im,x,y)):
            c.paste(layer,(px,py),layer)
    def pill(self,c,text,cx,cy,size,z=1.0,fill=Y,col=(20,40,20)):
        if z<.05: return
        f=font('Black',size); w=int(f.getlength(text))+90; h=int(size*1.6)
        b=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(b)
        d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=fill,outline='white',width=6)
        d.text((w/2,h/2),text,font=f,fill=col,anchor='mm')
        b=b.resize((max(1,int(w*z)),max(1,int(h*z))),Image.BICUBIC).rotate(-4,expand=True,resample=Image.BICUBIC)
        c.alpha_composite(b,(int(cx-b.width/2),int(cy-b.height/2)))
    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        lt=t-self.starts[k]; d=self.durs[k]; s=self.s['scenes'][k]
        c=self.bg.copy()
        r=self.rays.rotate(t*9,resample=Image.BILINEAR); c.alpha_composite(r,(0,0),(660,340,1740,2260))
        dr=ImageDraw.Draw(c)
        if k==0:
            # восемь банок вылетают из центра; первый кадр уже заполнен (обложка)
            for i,n in enumerate(ALL):
                col,row=i%4,i//4
                e=back((lt+.28-i*.04)/.45)
                x=540+((150+col*260)-540)*e; y=940+((690+row*500+(col%2)*40)-940)*e
                self.can(c,n,x,y+8*math.sin(t*3+i),430*(.4+.6*e),(-5 if col%2 else 5)*e)
            self.pill(c,'ЗӘЙТҮН МАЙЫ',540,350,88,.85+.15*back((lt+.2)/.4))
        elif k==1:
            per=d/len(POM); j=min(int(lt/per),len(POM)-1); jt=lt-j*per
            e=ease(jt/.28)
            if j: self.can(c,POM[j-1],540-1000*e,945,940,14*e)
            self.can(c,POM[j],540+(1-e)*900 if j else 540,945+(1-ease(lt/.35))*900+7*math.sin(t*4),930*(1+.05*jt/per),-10*(1-e))
            self.pill(c,'POMACE',540,330,92,back(lt/.35))
            for i in range(len(POM)):
                dr.ellipse((540-100+i*50-10,1455,540-100+i*50+10,1475),fill=Y if i==j else (255,255,255,110))
        elif k==2:
            for i,(n,x) in enumerate((('pantheon',285),('aranta',795))):
                e=back((lt-i*.12)/.5)
                self.can(c,n,x+(1-e)*(-700 if i==0 else 700),920+10*math.sin(t*3+i*2),790,(5 if i==0 else -5))
            self.pill(c,'EXTRA VIRGIN',540,370,82,back((lt-.2)/.35))
        else:
            pos=((215,640,470,8),(865,640,470,-8),(205,1060,470,-6),(875,1060,470,6),(540,830,740,0))
            for i,(n,(x,y,h,a)) in enumerate(zip(('pantheon','aranta','fioreli','iferonii','olimp-black'),pos)):
                e=back((lt-i*.08)/.45)
                self.can(c,n,x,y+(1-e)*1300+6*math.sin(t*3+i),h,a)
            pulse=1+.035*max(0,math.sin((t/self.beat)*2*math.pi))
            self.pill(c,'2680 ₸',540,1360,140,back((lt-.35)/.4)*pulse)
        dr=ImageDraw.Draw(c)
        dr.rounded_rectangle((250,60,830,230),60,fill=(20,128,62),outline=GOLD,width=4)
        dr.text((540,115),'«ЖҰМАХАН»',font=font('Black',62),fill='white',anchor='mm')
        dr.text((540,185),'СУПЕРМАРКЕТІ',font=font('SemiBold',38),fill=(255,230,170),anchor='mm')
        self.captions(dr,s['kz'],s['ru'],(1-ease(lt/.3))*60)
        if lt<.14 and k: c=Image.blend(c,Image.new('RGBA',(W,H),'white'),(1-lt/.14)*.2)
        return c.convert('RGB')

def main():
    sheet='sheet' in sys.argv
    err,warn=check(S)
    for x in warn+err: print(x)
    if err: sys.exit(1)
    v=Oil(S,WORK,with_voice=not sheet); v.setup()
    if sheet:
        g=Image.new('RGB',(1440,640))
        for k in range(4): g.paste(v.frame(float(v.starts[k]+v.durs[k]*.8)).resize((360,640)),(k*360,0))
        g.save(WORK+'/sheet.jpg'); return
    print('durs',v.durs)
    v.audio(WORK+'/mix.wav')
    out=R+'/output/zhumahan/zeitun-mai-5.mp4'
    encode(v,out,['-i',WORK+'/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','23','-maxrate','3500k','-bufsize','7000k','-c:a','aac','-b:a','128k'])
    print(out,v.dur,os.path.getsize(out)/1e6)
main()
