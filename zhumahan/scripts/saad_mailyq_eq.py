import subprocess,numpy as np
BANDS=[(120,300,200,3),(300,600,430,2),(600,1500,1000,0),(1500,3000,2200,-6),(3000,5000,3900,-9),(5000,9000,6800,-13)]
for i in (1,2,3):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'iso{i}.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,np.float32); n=2048
    fr=np.array([x[j:j+n] for j in range(0,len(x)-n,n)]); e=(fr**2).mean(1); fr=fr[e>np.percentile(e,40)]
    P=(np.abs(np.fft.rfft(fr*np.hanning(n),axis=1))**2).mean(0); fq=np.fft.rfftfreq(n,1/44100)
    db=[10*np.log10(P[(fq>=a)&(fq<b)].mean()+1e-12) for a,b,_,_ in BANDS]
    g=[float(np.clip((t-(d-db[2]))*(.45 if i==3 else .8),-8,8)) for d,(_,_,_,t) in zip(db,BANDS)]
    ent=';'.join([f'entry(0,{g[0]:.1f})']+[f'entry({c},{v:.1f})' for (_,_,c,_),v in zip(BANDS,g)]+[f'entry(12000,{g[-1]*.5:.1f})'])
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'iso{i}.mp3','-af',
        f"highpass=f=95,firequalizer=gain_entry='{ent}',deesser,acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=2,loudnorm=I=-16:TP=-2",
        '-ar','44100','-ac','1',f'eq{i}.wav'],check=True)
    print(i,[round(v) for v in g])
