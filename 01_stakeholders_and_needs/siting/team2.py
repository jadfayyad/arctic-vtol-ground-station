import json
from route import onland, g, S, reach, dens
D=json.load(open('lanes.json')); L=D['lane']
P=[(p[0],p[1]) for p in L][::3]+[(L[-1][0],L[-1][1])]
P[17]=(81.01,75.35); P[18]=(82.19,75.65)
del P[20:22]
i=P.index(next(p for p in P if abs(p[0]-128.29)<.01))
P=P[:i+1]+[(132,75.2),(135.5,74.95),(138.5,74.6),(140.5,74.45)]+P[i+1:]
W=dens(P,8)
bad=[(round(a,2),round(b,2)) for a,b in W if onland(a,b)]; print('land',bad)
out=[min(g.inv(lo,la,S[n][1],S[n][0])[2] for n in reach)/1e3>348 for lo,la in W]
seg=[];tot=0;cur=0;start=None
for k in range(len(W)-1):
    d=g.inv(*W[k],*W[k+1])[2]/1e3; tot+=d
    if out[k] and out[k+1]:
        cur+=d; start=start or W[k]
    elif cur: seg.append((round(cur),start,W[k])); cur=0; start=None
if cur: seg.append((round(cur),start,W[-1]))
print('total',round(tot),seg,'in reach %',round(100*(1-sum(s[0] for s in seg)/tot)))
json.dump({'pts':W,'out':out},open('lane2.json','w'))
import numpy as np
from scipy.ndimage import uniform_filter1d
A=np.array(W); lo=np.degrees(np.unwrap(np.radians(A[:,0])))
lo=uniform_filter1d(lo,15,mode='nearest'); la=uniform_filter1d(A[:,1],15,mode='nearest')
W2=[(((x+180)%360)-180,y) for x,y in zip(lo,la)]
W2=[w if not onland(*w) else tuple(o) for w,o in zip(W2,W)]
print('smoothed land',[p for p in W2 if onland(*p)][:5])
out2=[min(g.inv(a,b,S[n][1],S[n][0])[2] for n in reach)/1e3>348 for a,b in W2]
json.dump({'pts':W2,'out':out2},open('lane2.json','w'))
