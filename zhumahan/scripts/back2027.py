# Первый пост после Нового года, 4:5. Запуск из корня: python3 zhumahan/scripts/back2027.py
import glob, numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageEnhance
exec(open('zhumahan/scripts/greeting.py').read().split('rng=')[0].split('# Нов')[-1].split('\n',1)[1])
D.rounded_rectangle((18,18,W-18,H-18),36,outline=GOLD,width=5)
def text(cy,t,weight,size,fill,mw=980):
    while F(weight,size).getlength(t)>mw: size-=2
    D.text((540,cy),t,font=F(weight,size),fill=fill,anchor='mm',stroke_width=3,stroke_fill=(3,40,20))
fs=sorted(glob.glob('input/zhumahan-2/*.jpg'))
import subprocess
subprocess.run(['ffmpeg','-v','error','-y','-ss','2','-i','input/zhumahan-2/20261223_155020.mp4','-frames:v','1','-q:v','2','/tmp/grill.jpg'],check=True)
# гриль: кадр 2-й секунды из input/zhumahan-2/20261223_155020.mp4
def photo(i,box,cx=.5,cy=.5):
    w,h=box[2]-box[0],box[3]-box[1]
    a=ImageOps.exif_transpose(Image.open(fs[i] if isinstance(i,int) else i)).convert('RGB')
    a=ImageEnhance.Brightness(ImageOps.fit(a,(w,h),Image.LANCZOS,centering=(cx,cy))).enhance(1.08)
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),28,fill=255)
    D.rounded_rectangle((box[0]-5,box[1]-5,box[2]+5,box[3]+5),32,fill=GOLD)
    c.paste(a,box[:2],m)
text(80,'«ЖҰМАХАН» СУПЕРМАРКЕТІ','Black',48,'white')
photo('/tmp/grill.jpg',(45,135,1035,725),cy=.55)
photo(100,(45,745,365,1015),cy=.2)
photo(337,(380,745,700,1015))
photo(117,(715,745,1035,1015))
text(1090,'Біз жұмыстамыз!','Black',96,GOLD)
text(1165,'Сіздерді қуана күтеміз!','SemiBold',40,'white')
text(1236,'Мы работаем!','Black',48,'white')
text(1290,'Ждём вас за покупками','SemiBold',34,(255,230,200))
c.save('output/zhumahan/zhumys-2027.jpg',quality=92)
