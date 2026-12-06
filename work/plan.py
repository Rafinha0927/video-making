import json,sys
S=[("hook",16),("armero",10),("ceniza",12),("cura",14),("manos",8),("papa",15),("periodico",5),("erupcion",10),("tormenta",18),("como",9),("glaciar",21),("lahar",21),("crece",5),("rugido",15),("corre",14),("amanecer",6),("cifras",10),("mapa",15),("end",14)]
dur=float(sys.argv[1]) if len(sys.argv)>1 else 84.4
tot=sum(w for _,w in S); f=0; out=[]
N=round(dur*30)
for i,(k,w) in enumerate(S):
    b=N if i==len(S)-1 else f+round(w/tot*N)
    out.append({"id":k,"a":f,"b":b}); f=b
json.dump(out,open("work/shots.json","w"),indent=0); print(out[-1])
