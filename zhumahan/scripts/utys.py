# Моушн-ролик 9:16: напоминание о розыгрыше 15 января. Из корня репозитория:
# python3 zhumahan/scripts/utys.py [sheet]
import sys,os,json,base64,subprocess,urllib.request,math
sys.path.insert(0,'.claude/skills/zhumahan')
import render
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1080,1920,30,44100
GOLD,YEL,DARK,GREEN,WHITE=(255,212,90),(255,212,10),(6,44,22),(20,128,62),(255,255,255)
WORK='work/zhumahan-utys'; os.makedirs(WORK,exist_ok=True)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
# (что озвучить, начало фразы в тексте)
LINES=['[calm] Құрметті сатып алушылар!',
 'Еске саламыз, ұтыс ойынының шарттары алдын ала жарияланған болатын.',
 'Шарт бойынша чектерді қабылдау он бесінші қаңтарға дейін жалғасады.',
 'Ұтыс ойыны чектерді қабылдау аяқталғаннан кейін, яғни он бесінші қаңтар күні өткізіледі.',
 'Сондықтан аздап сабыр сақтап, бізбен бірге болыңыздар!',
 '«Жұмахан» супермаркетін таңдағандарыңызға рақмет! Барлық қатысушыларға сәттілік тілейміз!']
TEXT='\n\n'.join(LINES)
if not os.path.exists(f'{WORK}/tts.json'):
    r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{render.VOICE}/with-timestamps?output_format=mp3_44100_128',
        json.dumps({'text':TEXT,'model_id':'eleven_v4'}).encode(),{'Content-Type':'application/json'})
    open(f'{WORK}/tts.json','wb').write(urllib.request.urlopen(r,timeout=300).read())
j=json.load(open(f'{WORK}/tts.json'))
open(f'{WORK}/voice.mp3','wb').write(base64.b64decode(j['audio_base64']))
al=j['alignment']; joined=''.join(al['characters']); LEAD=.4
starts,pos=[],0
for l in LINES:
    key=l.replace('[calm] ','')
    pos=joined.index(key[:8],pos); starts.append(al['character_start_times_seconds'][pos]); pos+=8
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{WORK}/voice.mp3','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
voice=np.frombuffer(raw,np.int16).astype(float)/32768
S=[0]+[s+LEAD-.2 for s in starts[1:]]
DUR=LEAD+len(voice)/SR+2.0
S.append(DUR)

y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot(x-540,y-800)/1150,0,1)[...,None]
BG=Image.fromarray((np.array((26,146,72))*(1-d)+np.array((4,50,27))*d).astype(np.uint8)).convert('RGBA')
FL=np.random.default_rng(5).random((90,3))

def back(x): x=min(max(x,0),1); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def layer(w,h): l=Image.new('RGBA',(w,h),(0,0,0,0)); return l,ImageDraw.Draw(l)
def put(c,l,cx,cy,z=1,alpha=1,rot=0):
    if z<=.03 or alpha<=0: return
    if z!=1: l=l.resize((max(1,int(l.width*z)),max(1,int(l.height*z))),Image.BICUBIC)
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda v:int(v*alpha)))
    c.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def words(c,t,cy,text,weight,size,fill,at,mw=980,stroke=4):
    while F(weight,size).getlength(text)>mw: size-=2
    e=ease((t-at)/.45)
    if e<=0: return
    l,D=layer(1080,int(size*1.7))
    D.text((540,size*.85),text,font=F(weight,size),fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=(3,40,20))
    put(c,l,540,cy+(1-e)*50,alpha=e)
def pill(w,h,fill,text,weight,size,col,outline=WHITE):
    l,D=layer(w,h); D.rounded_rectangle((0,0,w-1,h-1),h//2 if h<150 else 70,fill=fill,outline=outline,width=7)
    while F(weight,size).getlength(text)>w-70: size-=2
    D.text((w/2,h/2),text,font=F(weight,size),fill=col,anchor='mm'); return l

def gift(lift=0):
    l,D=layer(600,720)
    D.ellipse((60,650,540,715),fill=(0,0,0,70))
    D.rounded_rectangle((80,370,520,680),30,fill=YEL,outline=WHITE,width=7)
    D.rectangle((265,377,335,673),fill=WHITE)
    if lift>20:
        D.ellipse((100,345,500,400),fill=(120,90,10))
    top=260-lift
    for s in (-1,1):
        D.ellipse((300+s*5-(130 if s<0 else 0),top-105,300+s*5+(130 if s>0 else 0),top+15),outline=WHITE,width=30)
    D.rounded_rectangle((50,top,550,top+120),30,fill=GOLD,outline=WHITE,width=7)
    D.rectangle((265,top+7,335,top+113),fill=WHITE)
    D.ellipse((265,top-35,335,top+30),fill=WHITE)
    return l
def heart(s,col=GOLD):
    l,D=layer(200,190)
    pts=[]
    for i in range(80):
        a=i/80*2*math.pi
        pts.append((100+16*math.sin(a)**3*6,85-(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))*6))
    D.polygon(pts,fill=col,outline=WHITE,width=5)
    return l.resize((s,int(s*.95)),Image.LANCZOS)
def receipt():
    l,D=layer(230,330)
    pts=[(0,0),(229,0),(229,310)]+[(229-i*23,329 if i%2 else 305) for i in range(1,10)]+[(0,310)]
    D.polygon(pts,fill=WHITE)
    D.text((115,45),'ЧЕК',font=F('Black',50),fill=DARK,anchor='mm')
    for i,w in enumerate((180,140,165,120,155)):
        D.rounded_rectangle((25,90+i*34,25+w,102+i*34),6,fill=(150,170,158))
    D.rounded_rectangle((25,265,205,285),8,fill=GREEN)
    return l
def check(d,x,y,p):
    if p<=0: return
    d.ellipse((x-38,y-38,x+38,y+38),fill=GREEN)
    a,b,c=(x-19,y+2),(x-5,y+17),(x+21,y-14)
    q=min(p*2,1); d.line((a,(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q)),fill=WHITE,width=11)
    if p>.5:
        q=min(p*2-1,1); d.line((b,(b[0]+(c[0]-b[0])*q,b[1]+(c[1]-b[1])*q)),fill=WHITE,width=11)
def paper(lt):
    l,D=layer(700,640); D.rounded_rectangle((0,0,699,639),50,fill=WHITE,outline=GOLD,width=9)
    D.text((350,90),'ҰТЫС ОЙЫНЫНЫҢ',font=F('Black',50),fill=DARK,anchor='mm')
    D.text((350,155),'ШАРТТАРЫ',font=F('Black',66),fill=GREEN,anchor='mm')
    for i,w in enumerate((430,360,400)):
        y=270+i*130
        D.rounded_rectangle((180,y-16,180+w,y+16),16,fill=(196,212,202))
        check(D,100,y,(lt-.9-.5*i)/.4)
    return l
def cal(num='15'):
    l,D=layer(520,540); D.rounded_rectangle((0,0,519,539),60,fill=WHITE,outline=GOLD,width=10)
    D.rounded_rectangle((10,10,509,140),52,fill=GREEN)
    D.text((260,77),'ҚАҢТАР',font=F('Black',76),fill=WHITE,anchor='mm')
    D.text((260,345),num,font=F('Black',320),fill=DARK,anchor='mm'); return l
def confetti(c,lt):
    r=np.random.default_rng(9).random((90,5)); D=ImageDraw.Draw(c)
    for a,b,e,f,g in r:
        an=a*2*math.pi; v=250+b*650
        px=540+math.cos(an)*v*ease(lt/1.1); py=800+math.sin(an)*v*ease(lt/1.1)+260*lt*lt*(.4+e)
        if py>H: continue
        col=(YEL,WHITE,GOLD,(120,230,150))[int(f*4)]
        w=10+12*g; h=w*abs(math.cos(lt*7+a*9))+3
        D.rectangle((px-w,py-h,px+w,py+h),fill=col)

def frame(t):
    k=max(i for i in range(6) if S[i]<=t+1e-6); lt=t-S[k]; n=S[k+1]-S[k]
    c=BG.copy(); D=ImageDraw.Draw(c)
    for fx,fy,fz in FL:
        px=(fx*W+30*math.sin(t+fz*9))%W; py=(fy*H+t*(40+90*fz))%H; r=2+5*fz
        D.ellipse((px-r,py-r,px+r,py+r),fill=(255,226,140))
    D.rounded_rectangle((22,22,W-22,H-22),44,outline=GOLD,width=5)
    put(c,pill(780,130,GREEN,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',50,WHITE,GOLD),540,165)
    bob=10*math.sin(t*3)
    if k==0:
        # первый кадр — обложка: заголовок и подарок сразу на месте
        words(c,t+1,360,'ҰТЫС ОЙЫНЫ','Black',128,GOLD,0)
        words(c,t+1,480,'15 қаңтар · розыгрыш','Bold',56,WHITE,0)
        put(c,gift(),540,950+bob,z=1.15,rot=3*math.sin(t*4))
        words(c,t,1470,'Құрметті','Black',96,WHITE,.3)
        words(c,t,1585,'сатып алушылар!','Black',96,WHITE,.5)
        words(c,t,1710,'Уважаемые покупатели!','SemiBold',48,GOLD,.8)
        for i,(hx,hy) in enumerate(((150,700),(930,780))):
            put(c,heart(150),hx,hy+14*math.sin(t*3+i*2),z=back((t-.7-.3*i)/.5))
    elif k==1:
        words(c,lt,360,'Еске саламыз!','Black',110,GOLD,0)
        put(c,paper(lt),540,850+bob*.5,z=back((lt-.2)/.55),rot=-2)
        words(c,lt,1330,'Шарттары алдын ала','Black',80,WHITE,.8)
        words(c,lt,1430,'жарияланған болатын','Black',80,WHITE,1.1)
        words(c,lt,1590,'Напоминаем: условия розыгрыша','SemiBold',46,GOLD,1.4)
        words(c,lt,1655,'были объявлены заранее','SemiBold',46,GOLD,1.55)
    elif k==2:
        words(c,lt,370,'Чектерді қабылдау','Black',92,WHITE,0)
        g=gift(150); put(c,g,540,1020,z=.95)
        rc=receipt()
        for i in range(6):
            p=(lt-.3-.55*i)/1.0
            if 0<p<1:
                sx=(130,950,250,860,170,910)[i]
                put(c,rc,sx+(540-sx)*p,520+520*p*p,z=1-.6*p,rot=(25 if sx<540 else -25)*(1-p)+8*math.sin(t*8))
        put(c,pill(900,200,YEL,'15 қаңтарға дейін','Black',100,DARK),540,1490,z=back((lt-1.4)/.45))
        words(c,lt,1660,'Приём чеков продолжается','SemiBold',50,WHITE,1.8)
        words(c,lt,1730,'до 15 января','Black',60,GOLD,2.0)
    elif k==3:
        if lt>n*.6: confetti(c,lt-n*.6)
        words(c,lt,330,'Ұтыс ойыны','Black',112,GOLD,0)
        hit=n*.6
        put(c,cal(),540,720+bob,z=back((lt-.2)/.55)*(1+.12*math.sin(math.pi*min(max((lt-hit)/.5,0),1))))
        words(c,lt,1120,'чектерді қабылдау','Black',78,WHITE,.8)
        words(c,lt,1215,'аяқталғаннан кейін','Black',78,WHITE,1.1)
        put(c,pill(860,190,YEL,'15 қаңтар күні','Black',100,DARK),540,1420,z=back((lt-hit)/.45))
        words(c,lt,1610,'Розыгрыш — 15 января,','SemiBold',50,WHITE,hit+.3)
        words(c,lt,1680,'после окончания приёма чеков','SemiBold',50,WHITE,hit+.45)
    elif k==4:
        words(c,lt,370,'Аздап сабыр','Black',120,GOLD,0)
        words(c,lt,505,'сақтап,','Black',120,GOLD,.2)
        put(c,gift(8*abs(math.sin(lt*7))),540,950,z=back((lt-.1)/.55)*1.1,rot=6*math.sin(lt*7)*(.4+.6*abs(math.sin(lt*1.6))))
        words(c,lt,1440,'Бізбен бірге','Black',96,WHITE,1.2)
        words(c,lt,1555,'болыңыздар!','Black',96,WHITE,1.4)
        words(c,lt,1700,'Немного терпения — будьте с нами!','SemiBold',46,GOLD,1.7)
    else:
        if lt>n*.5: confetti(c,lt-n*.5)
        words(c,lt,350,'Таңдағандарыңызға','Black',92,WHITE,.4)
        words(c,lt,475,'рақмет!','Black',140,GOLD,.6)
        words(c,lt,585,'Спасибо, что выбираете нас!','SemiBold',46,WHITE,.9)
        op=ease((lt-n*.5)/.5)
        put(c,gift(int(150*op)),540,980+bob,z=back(lt/.55))
        if lt>n*.5:
            for i in range(5):
                p=ease((lt-n*.5-.1*i)/1.0)
                put(c,heart(120+10*(i%2),(GOLD,WHITE,YEL)[i%3]),540+(-400,-250,0,250,400)[i]*p,
                    (850,720,690,720,850)[i]+80*(1-p)+10*math.sin(t*3+i),z=p)
        words(c,lt,1440,'Барлық қатысушыларға','Black',76,WHITE,n*.5)
        put(c,pill(920,200,YEL,'СӘТТІЛІК!','Black',130,DARK),540,1600,z=back((lt-n*.5-.3)/.45)*(1+.025*math.sin(t*5)))
        words(c,lt,1775,'Желаем удачи всем участникам!','SemiBold',46,GOLD,n*.5+.6)
    return c.convert('RGB')

if sys.argv[1:]==['sheet']:
    g=Image.new('RGB',(1620,1920))
    for k in range(6): g.paste(frame(S[k]+(S[k+1]-S[k])*.85).resize((540,960)),((k%3)*540,(k//3)*960))
    g.save(f'{WORK}/sheet.jpg'); print(DUR,S); sys.exit()
class A: pass
a=A(); a.dur=DUR; a.theme='newyear'; a.beat=60/render.BPM['newyear']; a.voices=[voice]; a.durs=[DUR]
a.starts=np.array([LEAD-.12]); render.Video.audio(a,f'{WORK}/mix.wav')
out='output/zhumahan/utys-15-qantar.mp4'
rate=int(min(3500,14*8*1024/DUR-160))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WORK}/mix.wav',
  '-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','libx264','-pix_fmt','yuv420p','-crf','24','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k',
  '-c:a','aac','-b:a','128k','-t',str(DUR),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close()
if p.wait(): sys.exit('ffmpeg error')
print(out,round(DUR,1),os.path.getsize(out)/1e6)
