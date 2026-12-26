# Размытие бутылки для ролика anar-tapsyrys (результат в work/anar/; 091659 — просто обрезка первых 2,5 с)
import os; os.makedirs("work/anar", exist_ok=True)
import cv2,numpy as np,subprocess,sys
# клип: (время опорного кадра, рамка бутылки x0,y0,x1,y1, начало, конец)
J={'091635':(5.0,(140,720,330,1100),3.0,6.3),'091650':(1.0,(0,740,250,1130),0,3.5),
   '091722':(1.0,(180,570,360,930),0,2.6),'091811':(2.0,(0,670,130,950),1.5,4.7)}
sift=cv2.SIFT_create(4000)
for n,(tr,(x0,y0,x1,y1),a,b) in J.items():
    cap=cv2.VideoCapture(f'input/korzina2/20261226_{n}.mp4'); fps=cap.get(5); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(f)
    ref=cv2.cvtColor(fr[int(tr*fps)],6); H,W=ref.shape
    # ориентиры — всё вокруг бутылки (корзина с товарами)
    m=np.zeros((H,W),np.uint8); m[max(0,y0-250):y1+350,max(0,x0-100):x1+600]=255
    k0,d0=sift.detectAndCompute(ref,m)
    quad=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]).reshape(-1,1,2)
    out=fr[int(a*fps):int(b*fps)]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',f'work/anar/{n}.mp4'],stdin=subprocess.PIPE)
    last=quad; bad=0
    for f in out:
        k,d=sift.detectAndCompute(cv2.cvtColor(f,6),None)
        g=[u for u,v in cv2.BFMatcher().knnMatch(d0,d,2) if u.distance<.72*v.distance]
        M=None
        if len(g)>=12:
            M,inl=cv2.estimateAffinePartial2D(np.float32([k0[u.queryIdx].pt for u in g]),np.float32([k[u.trainIdx].pt for u in g]),ransacReprojThreshold=8)
        if M is not None and inl.sum()>=10: last=cv2.transform(quad,M)
        else: bad+=1
        bx,by,bw,bh=cv2.boundingRect(last)
        mask=np.zeros((H,W),np.float32)
        cv2.ellipse(mask,(bx+bw//2,by+bh//2),(int(bw*.68),int(bh*.6)),0,0,360,1,-1)
        mask=cv2.GaussianBlur(mask,(0,0),9)[...,None]
        small=cv2.resize(cv2.resize(f,(W//40,H//40),interpolation=cv2.INTER_AREA),(W,H))
        blur=cv2.GaussianBlur(small,(0,0),18)
        p.stdin.write((f*(1-mask)+blur*mask).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print(n,len(out),'без привязки:',bad)
