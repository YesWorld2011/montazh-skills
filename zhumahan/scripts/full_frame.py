"""Картинка 9:16 в стиле кадра ролика: python3 zhumahan/scripts/full_frame.py zhumahan/specs/<имя>.json"""
import os,sys
sys.path.insert(0,'.claude/skills/zhumahan')
import render as r
s=r.load(sys.argv[1]); err,_=r.check(s)
if err: sys.exit('\n'.join(err))
work=os.path.join(r.ROOT,'work','zhumahan-'+s['name']); os.makedirs(work,exist_ok=True)
v=r.Video(s,work,with_voice=False)
out=f"output/zhumahan/{s['name']}-full.jpg"
v.frame(float(v.starts[1])-.05).save(out,quality=92); print(out)
