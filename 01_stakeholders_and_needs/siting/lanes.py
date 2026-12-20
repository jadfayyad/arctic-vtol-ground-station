import json, numpy as np
from PIL import Image
from scipy import ndimage
cx0,cx1=-254.36867244,10.15195112; cy0,cy1=2697.61177968,-32.81383707
inv=lambda x,y:(((x-cx0)/cx1+180)%360-180,(y-cy0)/cy1)
a=np.array(Image.open('/mnt/project-files/deck/assets/map_allreach.png').convert('RGB')).astype(int)
m=lambda c,t=60:(np.abs(a-np.array(c)).sum(2)<t)
blue,red,pur=m((42,120,214)),m((214,39,40)),m((123,79,201))
for M in (blue,red): M[138:193,915:1276]=False   # red label text
pur[220:270,990:1292]=False                      # purple label text
thick=ndimage.binary_opening(blue|red,structure=np.ones((4,4)))
redt=ndimage.binary_opening(red,structure=np.ones((4,4)))
lane=[]
for x in range(336,1683,4):
    ys=np.where(thick[:,x])[0]
    if len(ys)==0: continue
    g=np.split(ys,np.where(np.diff(ys)>3)[0]+1)
    y=float(min(g,key=len).mean()) if len(g)>1 else float(ys.mean())
    if len(g)>1: y=float(max(g,key=len).mean())
    isred=bool(redt[max(0,int(y)-4):int(y)+5,x-2:x+3].any())
    lane.append((*inv(x,y),isred))
purp=[]
for x in range(880,1320,4):
    ys=np.where(pur[:,x])[0]
    if len(ys): purp.append(inv(x,float(np.median(ys))))
json.dump({'lane':lane,'purple':purp},open('lanes.json','w'))
r=[i for i,p in enumerate(lane) if p[2]]
print(len(lane),len(purp)); print('red idx',r[:3],r[-3:])
segs=np.split(np.array(r),np.where(np.diff(r)>1)[0]+1); print([(s[0],s[-1],lane[s[0]][:2],lane[s[-1]][:2]) for s in segs])
print(lane[0],lane[-1],purp[0],purp[-1])
