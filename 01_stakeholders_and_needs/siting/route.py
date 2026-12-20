import json, numpy as np
from shapely.geometry import shape, LineString, Point, box
from shapely.prepared import prep
from shapely import affinity
from pyproj import Geod
from st import S
g=Geod(ellps='WGS84')
LANE=[(58.6,70.45),(61,70.9),(64,71.6),(67.5,72.6),(70.5,73.9),(74,74.6),(78,75.1),(83,75.7),(88,76.3),(93,76.9),(98,77.5),(101.5,77.85),
(104.3,77.97),(106.5,77.85),(109,77.4),(113,76.9),(118,76.6),(124,76.55),(130,76.7),(136,76.85),(141,76.9),(146,76.6),(151,75.7),
(155,74.6),(159,73.5),(163,72.4),(167,71.4),(171,70.7),(175,70.35),(178.5,70.25),(-178.5,69.95),(-176,69.3),(-174,68.5),(-172,67.7),(-170.6,67.0),(-169.6,66.3)]
SMALL=[(109,77.4),(113,76.2),(117,75.1),(122,74.3),(128,73.8),(134,73.5),(139,73.25),(141.8,73.1),(144.5,72.8),(148,72.5),(152,72.6),(156,73.1),(159,73.5)]
def dens(W,n=40):
    out=[]
    for (a,b),(c,d) in zip(W[:-1],W[1:]):
        pts=g.npts(a,b,c,d,n); out+= [(a,b)]+pts
    out.append(W[-1]); return out
land=[]
for fn in ['ne/ne_10m_land.geojson','ne/ne_10m_minor_islands.geojson']:
    for f in json.load(open(fn))['features']:
        G=shape(f['geometry'])
        for sh in (0,360):
            G2=affinity.translate(G,xoff=sh)
            if G2.intersects(box(50,60,200,85)): land.append(prep(G2.intersection(box(50,60,200,85)).buffer(0)))
def onland(lo,la): return any(L.contains(Point(lo%360,la)) for L in land)
reach=['Amderma','Sabetta','Dikson','Cape Sterlegova','Cape Chelyuskin','Ust-Olenyok','Chokurdakh','Andryushkino','Chersky','Pevek','Cape Schmidt']
if __name__=="__main__":
     for name,W in [('lane',LANE),('small',SMALL)]:
        P=dens(W); bad=[(round(lo,1),round(la,2)) for lo,la in P if onland(lo,la)]
        print(name,'on land:',bad[:40])
        out=[]
        for lo,la in P:
            dmin=min(g.inv(lo,la,S[n][1],S[n][0])[2] for n in reach)/1e3; out.append(dmin>348)
        seg=[];tot=0;cur=0
        for i in range(len(P)-1):
            d=g.inv(*P[i],*P[i+1])[2]/1e3; tot+=d
            if out[i] and out[i+1]: cur+=d
            elif cur: seg.append((round(cur),P[i])); cur=0
        if cur: seg.append((round(cur),P[-1]))
        inreach=tot-sum(s[0] for s in seg)
        print(name,'total km',round(tot),'out-of-reach segs',seg,'in reach %',round(100*inreach/tot))
        json.dump({'pts':P,'out':out},open(f'{name}.json','w'))
