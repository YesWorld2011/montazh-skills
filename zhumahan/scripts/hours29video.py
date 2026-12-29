# Моушн-ролик 9:16 о продлении 29–30.12 с озвучкой. Из корня репозитория:
# python3 zhumahan/scripts/hours29video.py [sheet]   (нужна input/zhumahan-29/poster.jpg)
import sys,os,json,base64,subprocess,urllib.request,math
sys.path.insert(0,'.claude/skills/zhumahan')
import render
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1080,1920,30,44100
GOLD,YEL,DARK=(255,212,90),(255,212,10),(6,44,22)
WORK='work/zhumahan-29'; os.makedirs(WORK,exist_ok=True)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
LINES=['[calm] Құрметті тұрғындар! Көпшіліктің өтініші бойынша,',
 'жиырма тоғызыншы және отызыншы желтоқсанда жұмыс уақыты ұзартылды.',
 'Таңғы сағат сегізден кешкі онға дейін жұмыс істейміз.',
 'Жаңа жылдық дастарқаныңызға керектінің бәрін асықпай сатып алыңыздар.',
 'Сіздерді «Жұмахан» супермаркетінде күтеміз!']
TEXT='\n\n'.join(LINES)
if not os.path.exists(f'{WORK}/tts.json'):
    r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{render.VOICE}/with-timestamps?output_format=mp3_44100_128',
        json.dumps({'text':TEXT,'model_id':'eleven_v4'}).encode(),{'Content-Type':'application/json'})
    open(f'{WORK}/tts.json','wb').write(urllib.request.urlopen(r,timeout=300).read())
j=json.load(open(f'{WORK}/tts.json'))
open(f'{WORK}/voice.mp3','wb').write(base64.b64decode(j['audio_base64']))
al=j['alignment']; joined=''.join(al['characters']); LEAD=.5
starts,pos=[],0
for l in LINES:
    key=l.replace('[calm] ','')
    pos=joined.index(key[:8],pos); starts.append(al['character_start_times_seconds'][pos]); pos+=8
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{WORK}/voice.mp3','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
voice=np.frombuffer(raw,np.int16).astype(float)/32768
S=[0]+[s+LEAD-.2 for s in starts[1:]]
DUR=LEAD+len(voice)/SR+1.8
S.append(DUR)

def snowman():
    f=f'{WORK}/snow.png'
    if not os.path.exists(f):
        from rembg import remove
        a=Image.open('input/zhumahan-29/poster.jpg').convert('RGB').crop((0,200,478,1095))
        cut=remove(a)
        hsv=np.array(a.convert('HSV')).astype(int);h,s=hsv[...,0],hsv[...,1]
        red=((h<9)|(h>232))&(s>120)&(np.arange(a.height)[:,None]<460)
        hsv[...,0]=np.where(red,95,h);hsv[...,2]=np.where(red,hsv[...,2]*.8,hsv[...,2])
        g=Image.fromarray(hsv.astype(np.uint8),'HSV').convert('RGB').convert('RGBA');g.putalpha(cut.getchannel('A'))
        g.crop(g.getbbox()).save(f)
    return Image.open(f).convert('RGBA')
SNOW=snowman()
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-800)/1150,0,1)[...,None]
BG=Image.fromarray((np.array((26,146,72))*(1-d)+np.array((4,50,27))*d).astype(np.uint8)).convert('RGBA')
FL=np.random.default_rng(5).random((110,3))

def back(x): x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def layer(w,h): l=Image.new('RGBA',(w,h),(0,0,0,0)); return l,ImageDraw.Draw(l)
def put(c,l,cx,cy,z=1,alpha=1,rot=0):
    if z<=.03 or alpha<=0: return
    if z!=1: l=l.resize((max(1,int(l.width*z)),max(1,int(l.height*z))),Image.BICUBIC)
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda v:int(v*alpha)))
    c.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def words(c,t,cy,text,weight,size,fill,at,mw=1000,stroke=4):
    while F(weight,size).getlength(text)>mw: size-=2
    e=ease((t-at)/.45)
    if e<=0: return
    l,D=layer(1080,int(size*1.7))
    D.text((540,size*.85),text,font=F(weight,size),fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=(3,40,20))
    put(c,l,540,cy+(1-e)*50,alpha=e)
def pill(w,h,fill,text,weight,size,col,outline=(255,255,255)):
    l,D=layer(w,h); D.rounded_rectangle((0,0,w-1,h-1),h//2 if h<150 else 70,fill=fill,outline=outline,width=7)
    while F(weight,size).getlength(text)>w-70: size-=2
    D.text((w/2,h/2),text,font=F(weight,size),fill=col,anchor='mm'); return l
def day(n):
    l,D=layer(400,430); D.rounded_rectangle((0,0,399,429),50,fill='white',outline=GOLD,width=8)
    D.rounded_rectangle((8,8,391,110),42,fill=(20,128,62))
    D.text((200,60),'ЖЕЛТОҚСАН',font=F('Black',46),fill='white',anchor='mm')
    D.text((200,270),str(n),font=F('Black',240),fill=DARK,anchor='mm'); return l
def clock(hour):
    l,D=layer(420,420); D.ellipse((4,4,415,415),fill='white',outline=GOLD,width=14)
    for i in range(12):
        a=i*math.pi/6
        D.line((210+160*math.sin(a),210-160*math.cos(a),210+184*math.sin(a),210-184*math.cos(a)),fill=DARK,width=9)
    for ang,ln,w,col in ((hour%12/12,105,18,DARK),(hour%1,155,11,(20,128,62))):
        a=ang*2*math.pi; D.line((210,210,210+ln*math.sin(a),210-ln*math.cos(a)),fill=col,width=w)
    D.ellipse((192,192,228,228),fill=YEL); return l
def man(c,t,cx,bottom,h,at):
    e=back((t-at)/.6)
    if t<at: return
    g=SNOW.resize((int(SNOW.width*h/SNOW.height),h),Image.LANCZOS)
    put(c,g,cx-(1-e)*800,bottom-h/2+7*math.sin(t*2.2),rot=1.4*math.sin(t*1.6))

def frame(t):
    k=max(i for i in range(5) if S[i]<=t+1e-6); lt=t-S[k]
    c=BG.copy(); D=ImageDraw.Draw(c)
    for fx,fy,fz in FL:
        px=(fx*W+30*math.sin(t+fz*9))%W; py=(fy*H+t*(50+110*fz))%H; r=3+5*fz
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,250,240))
    D.rounded_rectangle((22,22,W-22,H-22),44,outline=GOLD,width=5)
    put(c,pill(780,130,(20,128,62),'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',50,'white',GOLD),540,165,z=back(t/.5) if t<.5 else 1)
    if k==0:
        words(c,lt,370,'Құрметті тұрғындар!','Black',80,'white',.2)
        words(c,lt,520,'Көпшіліктің','Black',108,GOLD,1.4)
        words(c,lt,650,'өтініші бойынша!','Black',108,GOLD,1.65)
        words(c,lt,775,'По многочисленным просьбам','SemiBold',46,'white',2.0)
        man(c,lt,540,1830,930,.15)
    elif k==1:
        for i,n in enumerate((29,30)):
            z=back((lt-.15-.45*i)/.5)
            put(c,day(n),310+460*i,590+8*math.sin(t*2+i*2),z=z,rot=(3 if i==0 else -3))
        words(c,lt,960,'жұмыс уақыты','Black',96,'white',1.4)
        words(c,lt,1085,'ұзартылды!','Black',130,GOLD,1.7)
        words(c,lt,1220,'29 и 30 декабря работаем дольше','SemiBold',46,'white',2.0)
        man(c,lt,540,1840,560,.3)
    elif k==2:
        p=ease((lt-.5)/max(S[3]-S[2]-1.4,1)); hour=8+14*p
        put(c,clock(hour),540,500,z=back(lt/.55))
        now=f'{int(hour):02d}:{int(hour%1*60)//5*5:02d}' if p<1 else '22:00'
        put(c,pill(620,210,(255,255,255),'08:00','Black',140,DARK,GOLD),540,880,z=back((lt-.2)/.45))
        words(c,lt,1040,'бастап','Bold',56,'white',.5)
        put(c,pill(980,330,YEL,now,'Black',250,DARK),540,1260,z=back((lt-.6)/.45)*(1+(.03*math.sin(t*6) if p>=1 else 0)))
        words(c,lt,1490,'дейін жұмыс істейміз','Black',72,GOLD,1.2)
        words(c,lt,1630,'Работаем с 08:00 до 22:00','SemiBold',50,'white',1.5)
    elif k==3:
        words(c,lt,360,'Жаңа жылдық','Black',98,GOLD,.1)
        words(c,lt,480,'дастарқаныңызға','Black',98,GOLD,.3)
        words(c,lt,610,'керектінің бәрін','Black',80,'white',1.2)
        words(c,lt,720,'асықпай сатып алыңыздар!','Black',68,'white',2.0)
        words(c,lt,830,'Успевайте купить всё к праздничному столу','SemiBold',44,'white',2.4)
        man(c,lt,540,1840,940,.1)
    else:
        words(c,lt,390,'Сіздерді күтеміз!','Black',106,GOLD,.1)
        words(c,lt,500,'Ждём вас!','Bold',58,'white',.4)
        put(c,pill(760,140,(255,255,255),'29–30 желтоқсан','Black',70,DARK,GOLD),540,660,z=back((lt-.5)/.45))
        put(c,pill(980,250,YEL,'08:00 – 22:00','Black',150,DARK),540,890,z=back((lt-.75)/.45))
        man(c,lt,540,1840,760,.2)
    return c.convert('RGB')

if sys.argv[1:]==['sheet']:
    g=Image.new('RGB',(1800,640))
    for k in range(5): g.paste(frame(S[k]+(S[k+1]-S[k])*.85).resize((360,640)),(k*360,0))
    g.save(f'{WORK}/sheet.jpg'); print(DUR,S); sys.exit()
class A: pass
a=A(); a.dur=DUR; a.theme='newyear'; a.beat=60/render.BPM['newyear']; a.voices=[voice]; a.starts=np.array([LEAD-.12]); a.durs=[DUR]
render.Video.audio(a,f'{WORK}/mix.wav')
out='output/zhumahan/uzartyldy-29-30.mp4'
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WORK}/mix.wav',
  '-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-pix_fmt','yuv420p','-crf','24','-maxrate','3500k','-bufsize','7000k',
  '-c:a','aac','-b:a','128k','-t',str(DUR),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close()
if p.wait(): sys.exit('ffmpeg error')
print(out,round(DUR,1),os.path.getsize(out)/1e6)
