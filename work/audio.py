import json,numpy as np,wave,sys
SR=48000
shots=json.load(open("work/shots.json")); D={s["id"]:s for s in shots}
N=int(shots[-1]["b"]/30*SR)+SR//2
rng=np.random.default_rng(7)
def sec(f): return f/30
def env(n,a=0.01,r=0.2):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR)
    if na: e[:na]=np.linspace(0,1,na)
    if nr: e[-nr:]*=np.linspace(1,0,nr)
    return e
def lp(x,c):  # one-pole lowpass
    a=np.exp(-2*np.pi*c/SR); y=np.zeros_like(x); s=0.0
    # vectorized via lfilter-like cumulative approach
    from scipy.signal import lfilter
    return lfilter([1-a],[1,-a],x)
def hp(x,c): return x-lp(x,c)
def put(buf,x,t):
    i=int(t*SR); j=min(len(buf),i+len(x))
    if i<len(buf) and j>i: buf[i:j]+=x[:j-i]
def noise(d): return rng.standard_normal(int(d*SR))
# ---------- SFX ----------
sfx=np.zeros(N)
def static(t0,t1,g=0.25):
    n=noise(t1-t0); x=hp(n,1500)*0.5+lp(n,800)*0.3; x*=1+0.6*np.sin(np.arange(len(x))/SR*2*np.pi*3.3)
    put(sfx,x*g*env(len(x),0.3,0.5),t0)
def rainf(t0,t1,g=0.35):
    n=noise(t1-t0); x=hp(lp(n,6000),400); x+=(rng.random(len(x))<0.002)*rng.standard_normal(len(x))*3
    put(sfx,x*g*env(len(x),0.6,0.8),t0)
def thunder(t,g=1.0,d=3.5):
    n=noise(d); x=lp(n,180)*4+lp(n,900)*0.6; e=np.exp(-np.linspace(0,5,len(x)))*(1-np.exp(-np.linspace(0,60,len(x))))
    put(sfx,x*e*g,t)
def rumble(t0,t1,g=0.9,grow=True):
    n=noise(t1-t0); x=lp(n,90)*6; tt=np.linspace(0,1,len(x)); e=(tt if grow else np.ones_like(tt))*env(len(x),0.5,0.8)
    put(sfx,x*e*g,t0)
def whoosh(t,g=0.35,d=0.6):
    n=noise(d); tt=np.linspace(0,1,len(n)); x=hp(lp(n,3000),300)*np.sin(np.pi*tt)**2; put(sfx,x*g,t)
def click(t,g=0.8):
    x=np.zeros(int(0.08*SR)); x[:200]=np.hanning(400)[:200]*rng.standard_normal(200); put(sfx,x*g,t)
def bell(t,f=440,g=0.25,d=2.5):
    tt=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f*k*tt)*np.exp(-tt*(1.5+k))/k for k in (1,2.76,5.4)); put(sfx,x*g,t)
def wind(t0,t1,g=0.12):
    n=noise(t1-t0); x=lp(n,500); x*=1+0.5*np.sin(np.arange(len(x))/SR*2*np.pi*0.2); put(sfx,x*g*env(len(x),1,1),t0)
def birds(t0,t1,g=0.12):
    t=t0
    while t<t1:
        d=0.12; tt=np.arange(int(d*SR))/SR; f=3000+1200*np.sin(tt*60); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(tt)); put(sfx,x*g,t); t+=0.35+rng.random()*0.9
def paper(t,g=0.3):
    n=noise(0.5); x=hp(n,2000)*(rng.random(len(n))<0.2); put(sfx,x*g*env(len(x),0.02,0.2),t)
def megaphone(t0,t1,g=0.12):  # far muffled crowd-ish voice
    n=noise(t1-t0); x=lp(hp(n,300),1200)*(0.5+0.5*np.sin(np.arange(len(n))/SR*2*np.pi*4)); put(sfx,x*g*env(len(x),0.2,0.3),t0)
S=lambda k:sec(D[k]["a"]); E=lambda k:sec(D[k]["b"])
static(S("hook"),E("hook"),0.18); static(S("end"),E("end"),0.2)
wind(S("armero"),E("papa"),0.1); bell(S("armero")+0.3,392,0.18); bell(S("armero")+1.0,392*1.19,0.14)
megaphone(S("cura")+0.5,E("cura"),0.1)
paper(S("periodico")+0.1); paper(S("mapa")+0.2)
for k in ("armero","como","rugido","amanecer","mapa","erupcion","end","manos","papa","cura","ceniza","periodico","tormenta","glaciar","lahar","crece","corre","cifras"): whoosh(S(k)-0.25,0.25)
rumble(S("erupcion"),E("erupcion"),0.9); thunder(S("erupcion")+0.2,0.8)
tor=D["tormenta"]; tl=lambda x:sec(tor["a"]+(tor["b"]-tor["a"])*x)
rainf(S("tormenta"),E("tormenta"),0.3); thunder(tl(0.2),0.7); thunder(tl(0.5),1.0); click(tl(0.55),0.9)
rumble(S("glaciar")+1,E("crece"),0.5); 
rainf(S("rugido"),E("corre"),0.3); rumble(S("rugido")+0.8,E("corre"),1.0); thunder(S("corre")+0.5,0.6)
birds(S("amanecer"),E("cifras"),0.06); wind(S("amanecer"),E("mapa"),0.08)
# ---------- MUSIC ----------
mus=np.zeros(N); t=np.arange(N)/SR
def pad(t0,t1,freqs,g=0.12):
    tt=np.arange(int((t1-t0)*SR))/SR; x=np.zeros(len(tt))
    for f in freqs:
        for d in (-0.15,0.15): x+=2*((tt*f*(1+d/100))%1)-1
    x=lp(x,700)/len(freqs); put(mus,x*g*env(len(x),1.2,1.5),t0)
def pluck(t0,f,g=0.18,d=1.6):
    tt=np.arange(int(d*SR))/SR; x=(np.sin(2*np.pi*f*tt)+0.4*np.sin(4*np.pi*f*tt)+0.15*np.sin(6*np.pi*f*tt))*np.exp(-tt*3); put(mus,x*g,t0)
def heart(t0,t1,bpm=70,g=0.5):
    tt=np.arange(int(0.25*SR))/SR; k=np.sin(2*np.pi*55*tt*np.exp(-tt*8))*np.exp(-tt*14)
    b=t0
    while b<t1: put(mus,k*g,b); put(mus,k*g*0.6,b+0.28); b+=60/bpm
Dm=[146.8,174.6,220.0]; Bb=[116.5,146.8,174.6]; Gm=[98.0,116.5,146.8]; A=[110.0,138.6,164.8]
prog=[Dm,Bb,Gm,A]
# day: soft pad + plucked motif
t0=S("hook"); i=0
while t0<E("periodico"):
    pad(t0,t0+4.2,prog[i%4],0.10); 
    for k,n in enumerate([0,2,1,2]): pluck(t0+k*1.0,prog[i%4][n]*2,0.10)
    t0+=4; i+=1
# night: low drone + heartbeat, rising
pad(S("erupcion"),E("tormenta"),[73.4,110.0],0.16); heart(S("erupcion"),E("tormenta"),66,0.45)
# explanation: lighter pad
t0=S("como"); i=0
while t0<E("crece"):
    pad(t0,t0+4.2,prog[i%4],0.09)
    for k in range(8): pluck(t0+k*0.5,prog[i%4][k%3]*2,0.07,0.8)
    t0+=4; i+=1
pad(S("rugido"),E("corre"),[73.4,77.8,110.0],0.18); heart(S("rugido"),E("corre"),96,0.55)
# dawn: music drops, then solo piano
for k,(n) in enumerate([293.7,349.2,440,392,349.2,293.7,261.6,293.7]): pluck(S("amanecer")+1.0+k*1.1,n,0.16,2.5)
pad(S("cifras"),E("mapa"),Dm,0.08)
pad(S("end"),E("end"),[73.4,110.0],0.1)
def wr(fn,x):
    x=np.clip(x,-1,1); w=wave.open(fn,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
wr("work/sfx.wav",sfx/ max(1e-9,np.abs(sfx).max())*0.9); wr("work/music.wav",mus/max(1e-9,np.abs(mus).max())*0.9)
print("ok",N/SR)
