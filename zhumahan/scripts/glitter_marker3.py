"""Как glitter_marker2, но вместо анимации — настоящее видео рисования.
Сначала: upscale.py ... input/marker/draw-hd.mp4. Запуск из корня:
python3 zhumahan/scripts/glitter_marker3.py"""
import os,sys,glob,subprocess
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from glitter_marker2 import Ad2,R,rainbow,clamp

class Ad3(Ad2):
    def frame(self,t):
        k=max(i for i in range(len(self.durs)) if self.starts[i]<=t+1e-6)
        if k not in (3,4): return super().frame(t)
        p=clamp((t-self.starts[3])/(self.durs[3]+self.durs[4]))
        c=Image.open(self.clip[min(int(p*len(self.clip)),len(self.clip)-1)]).convert('RGBA')
        lt=t-self.starts[k]
        c.alpha_composite(self.shade)
        if k==3 and lt<.18: c=Image.blend(c,Image.new('RGBA',c.size,'white'),(1-lt/.18)*.5)
        d=R.ImageDraw.Draw(c)
        d.rounded_rectangle((250,70,830,240),60,fill=(20,128,62),outline=(240,200,90),width=4)
        d.text((540,125),'«ЖҰМАХАН»',font=R.font('Black',62),fill='white',anchor='mm')
        d.text((540,195),'СУПЕРМАРКЕТІ',font=R.font('SemiBold',38),fill=(255,230,170),anchor='mm')
        sc=self.s['scenes'][k]
        self.captions(d,sc['kz'],sc['ru'],(1-clamp(lt/.3))**3*40)
        return c.convert('RGB')

def main():
    s=R.load(os.path.join(R.ROOT,'zhumahan/specs/glitter-marker-3.json'))
    err,_=R.check(s)
    if err: sys.exit('\n'.join(err))
    work=os.path.join(R.ROOT,'work/zhumahan-glitter-marker-3'); os.makedirs(work+'/fr',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(R.ROOT,'input/marker/draw-hd.mp4'),'-q:v','2',work+'/fr/%04d.jpg'],check=True)
    v=Ad3(s,work,True); v.words12=[rainbow('24',300),rainbow('12',300)]; v.clip=sorted(glob.glob(work+'/fr/*.jpg'))
    if v.dur>30: sys.exit(f'{v.dur} с — длиннее 30')
    v.audio(f'{work}/mix.wav')
    o=os.path.join(R.ROOT,'output/zhumahan/glitter-marker-3.mp4')
    R.encode(v,o,['-i',f'{work}/mix.wav'],['-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-crf','22','-maxrate','5000k','-bufsize','10000k','-c:a','aac','-b:a','128k'])
    print(o,f'{v.dur:.1f} с, {os.path.getsize(o)/1e6:.1f} МБ')
if __name__=="__main__": main()
