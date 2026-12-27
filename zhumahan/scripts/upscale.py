"""Повышение чёткости клипа нейросетью Real-ESRGAN (compact), на процессоре.
python3 zhumahan/scripts/upscale.py вход.mp4 модель.pth выход.mp4"""
import sys,subprocess
import numpy as np, torch
from torch import nn
src,weights,dst=sys.argv[1:]
body=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
for _ in range(32): body+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
body.append(nn.Conv2d(64,48,3,1,1))
class Net(nn.Module):
    def __init__(self):
        super().__init__(); self.body=nn.ModuleList(body); self.up=nn.PixelShuffle(4)
    def forward(self,x):
        y=x
        for m in self.body: y=m(y)
        return self.up(y)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
net=Net(); sd=torch.load(weights,map_location='cpu',weights_only=True); net.load_state_dict(sd['params']); net.eval()
w,h=464,832; OW,OH=1080,1936
inp=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'fps=30,scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w*4}x{h*4}','-r','30','-i','-',
    '-vf',f'scale={OW}:{OH}:flags=lanczos,crop=1080:1920,unsharp=5:5:0.4','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
n=0
with torch.inference_mode():
    while True:
        b=inp.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        x=torch.from_numpy(np.frombuffer(b,np.uint8).reshape(h,w,3).copy()).permute(2,0,1)[None].float()/255
        y=(net(x)[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()
        o.stdin.write(y.tobytes()); n+=1
        if n%30==0: print(n,flush=True)
o.stdin.close(); sys.exit(o.wait())
