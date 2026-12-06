import json,subprocess,re,sys
S=[("hook",16),("armero",10),("ceniza",12),("cura",14),("manos",8),("papa",15),("periodico",5),("erupcion",10),("tormenta",18),("como",9),("glaciar",21),("lahar",21),("crece",5),("rugido",15),("corre",14),("amanecer",6),("cifras",10),("mapa",15),("end",14)]
# 'tormenta' internal split at "Se va la luz" handled by shot-local t; we also export sub-boundaries
v=sys.argv[1]
out=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",v,"-af","silencedetect=noise=-38dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout)
sil=[(a,b) for a,b in zip(st,en)]
speech0=sil[0][1] if sil and sil[0][0]<0.05 else 0.0
speechEnd=sil[-1][0] if sil and abs(sil[-1][1]-dur)<0.05 else dur
cands=[(a,b) for a,b in sil if a>speech0+0.3 and b<speechEnd-0.3]
tot=sum(w for _,w in S); cum=[];c=0
for _,w in S[:-1]: c+=w; cum.append(speech0+(speechEnd-speech0)*c/tot)
# DP: pick len(cum) silences in order, maximizing length bonus minus distance
import math
n,m=len(cum),len(cands); INF=1e18
dp=[[INF]*(m+1) for _ in range(n+1)]; bk=[[0]*(m+1) for _ in range(n+1)]
for j in range(m+1): dp[0][j]=0
for i in range(1,n+1):
    for j in range(i,m+1):
        a,b=cands[j-1]; mid=(a+b)/2
        cost=(mid-cum[i-1])**2 - 1.5*min(b-a,0.8)
        best=min(range(i-1,j),key=lambda k:dp[i-1][k]); 
        dp[i][j]=dp[i-1][best]+cost; bk[i][j]=best
j=min(range(n,m+1),key=lambda k:dp[n][k]); picks=[]
for i in range(n,0,-1): picks.append(cands[j-1]); j=bk[i][j]
picks=picks[::-1]
bounds=[0]+[round(((a+b)/2)*30) for a,b in picks]+[round(dur*30)]
shots=[{"id":S[i][0],"a":bounds[i],"b":bounds[i+1],"speech":[round((picks[i-1][1] if i else speech0)*30), round((picks[i][0] if i<n else speechEnd)*30)]} for i in range(len(S))]
json.dump(shots,open("work/shots.json","w"),indent=0)
for s,c in zip(shots,[0]+cum): print(s["id"],s["a"]/30,s["b"]/30,"exp",round(c,2))
print("silences",len(sil),"dur",dur)
