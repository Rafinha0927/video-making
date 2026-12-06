import numpy as np,wave,subprocess,sys
SR=48000
def rd(fn):
    raw=subprocess.run(["ffmpeg","-v","error","-i",fn,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout; return np.frombuffer(raw,np.float32).astype(np.float64)
v,m,s=rd(sys.argv[1]),rd(sys.argv[2]),rd(sys.argv[3]); N=max(len(v),len(m),len(s))
pad=lambda x:np.pad(x,(0,N-len(x)))
v,m,s=pad(v),pad(m),pad(s)
def grms(x):
    b=x[:len(x)//4800*4800].reshape(-1,4800); r=np.sqrt((b**2).mean(1)); thr=r.max()*0.1; return np.sqrt((r[r>thr]**2).mean())
gv=grms(v); m*=0.5*gv/grms(m); s*=0.5*gv/grms(s)
cap=0.7*np.abs(v).max()
if np.abs(s).max()>cap: s=np.tanh(s/cap)*cap
mix=v+m+s; pk=np.abs(mix).max(); mix*=0.89/pk if pk>0.89 else 1
print("music vs voice dB",round(20*np.log10(grms(m)/gv),2),"sfx vs voice dB",round(20*np.log10(grms(s)/gv),2))
w=wave.open("work/mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
