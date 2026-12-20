import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import cartopy.crs as ccrs
from shapely.geometry import shape, box
from shapely.ops import unary_union
from pyproj import Geod
import matplotlib.patheffects as pe
from st import S,H
for f in fm.findSystemFonts('/usr/share/fonts/opentype/inter'): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
g=Geod(ellps='WGS84'); D=json.load(open('lanes.json'))
NAVY='#1F3A5F'; GREEN='#1BAF7A'; ORANGE='#EB6834'; BLUE='#2A78D6'; RED='#D62728'; PURP='#7B4FC9'
LAND='#E9E6DD'; SEA='#F4F8FB'; COAST='#8A8778'
proj=ccrs.NorthPolarStereo(central_longitude=118,true_scale_latitude=72)
pc=ccrs.PlateCarree(); geo=ccrs.Geodetic()
W,Hh=1887,775; s=2
fig=plt.figure(figsize=(W/100,Hh/100),dpi=100*s)
ax=fig.add_axes([0,0,1,1],projection=proj)
# extent: fit stations + lane with margins, at slide aspect
pts=[proj.transform_point(lo,la,pc) for la,lo,_ in S.values()]+[proj.transform_point(p[0],p[1],pc) for p in json.load(open('lane2.json'))['pts']]
pts=np.array(pts); x0,x1=pts[:,0].min(),pts[:,0].max(); y0,y1=pts[:,1].min(),pts[:,1].max()
X0,X1=x0-120e3,x1+90e3; Y1=y1+110e3          # room above Chelyuskin label
span=(X1-X0)*Hh/W; Y0=Y1-span                 # bottom follows aspect
print('y bottom room km',(y0-Y0)/1e3)
ax.set_extent([X0,X1,Y0,Y1],crs=proj); ax.set_facecolor(SEA)
ax.spines['geo'].set_visible(False)
clip=box(20,55,200,88)
def load(fn):
    gs=[]
    for f in json.load(open(fn))['features']:
        G=shape(f['geometry'])
        for sh in (0,360):
            from shapely import affinity
            G2=affinity.translate(G,xoff=sh)
            if G2.intersects(clip): gs.append(G2.intersection(clip))
    return gs
land=load('ne/ne_10m_land.geojson')+load('ne/ne_10m_minor_islands.geojson')
ax.add_geometries(land,pc,facecolor=LAND,edgecolor=COAST,linewidth=0.6,zorder=1)
gl=ax.gridlines(crs=pc,xlocs=range(-180,181,10),ylocs=range(60,90,5),color='#C9D6E2',linewidth=0.6,zorder=0.5)
# reach circles
reach=['Amderma','Sabetta','Dikson','Cape Sterlegova','Cape Chelyuskin','Ust-Olenyok','Chokurdakh','Andryushkino','Chersky','Pevek','Cape Schmidt']
for n in reach:
    la,lo,_=S[n]; az=np.linspace(0,360,181)
    lo2,la2,_=g.fwd(np.full_like(az,lo),np.full_like(az,la),az,np.full_like(az,348e3))
    ax.plot(lo2,la2,transform=geo,color=GREEN,lw=1.3,alpha=.85,zorder=2)
# lane (team route on real coastline), red = >348 km from every reach station
from route import dens, onland
LN=json.load(open('lane2.json')); P=np.array(LN['pts']); out=np.array(LN['out'])
lo_u=np.degrees(np.unwrap(np.radians(P[:,0])))
ax.plot(lo_u,P[:,1],transform=geo,color=BLUE,lw=3.4,solid_capstyle='round',zorder=3)
idx=np.where(out)[0]; segs=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
for sg in segs:
    ax.plot(lo_u[sg],P[sg,1],transform=geo,color=RED,lw=5.5,solid_capstyle='round',zorder=3.5)
SP=[tuple(p) for p in D['purple']]+[(154.69,72.05)]
SP=dens(SP,4); assert not any(onland(*p) for p in SP)
SP=np.array(SP)
ax.plot(SP[:,0],SP[:,1],transform=geo,color=PURP,lw=2.6,ls=(0,(4,2.5)),zorder=3.2)
# hops
halo=[pe.withStroke(linewidth=3.5,foreground='white')]
for a,b,k in H:
    (la1,lo1,_),(la2,lo2,_)=S[a],S[b]
    ax.plot([lo1,lo2],[la1,la2],transform=geo,color=NAVY,lw=1.8,ls=(0,(4,2.5)),zorder=4)
    p1=proj.transform_point(lo1,la1,pc); p2=proj.transform_point(lo2,la2,pc)
    ax.text((p1[0]+p2[0])/2,(p1[1]+p2[1])/2,str(k),transform=proj,fontsize=11,color=NAVY,ha='center',va='center',zorder=6,
            bbox=dict(boxstyle='round,pad=0.12',fc='white',ec='none',alpha=.9))
# markers + labels
sty={'hub':dict(marker='D',s=170,c=NAVY,ec='white',lw=1.2),'lane':dict(marker='o',s=120,c=GREEN,ec=NAVY,lw=1.4),
     'supply':dict(marker='o',s=120,c=ORANGE,ec=NAVY,lw=1.4),'relay':dict(marker='o',s=95,c='white',ec=NAVY,lw=2.2)}
off={'Amderma':(0,-22,'center','top'),'Sabetta':(0,-20,'center','top'),'Dikson':(14,-4,'left','top'),'Dudinka':(14,-6,'left','top'),
'Cape Sterlegova':(-12,10,'right','bottom'),'Cape Chelyuskin':(0,14,'center','bottom'),'Syndassko':(-12,8,'right','bottom'),
'Khatanga':(0,-16,'center','top'),'Ust-Olenyok':(0,14,'center','bottom'),'Tiksi':(10,-14,'left','top'),'Kazachye':(0,-16,'center','top'),
'Chokurdakh':(0,14,'center','bottom'),'Andryushkino':(0,-16,'center','top'),'Chersky':(12,-4,'left','top'),'Pevek':(0,16,'center','bottom'),
'Cape Schmidt':(0,-16,'center','top')}
for n,(la,lo,k) in S.items():
    ax.scatter([lo],[la],transform=pc,zorder=7,**sty[k])
    dx,dy,ha,va=off[n]
    ax.annotate(n,(lo,la),xycoords=pc._as_mpl_transform(ax),xytext=(dx,dy),textcoords='offset points',ha=ha,va=va,
        fontsize=15 if k=='hub' else 14,fontweight='bold' if k=='hub' else 'normal',color='#1a1a1a',zorder=8,path_effects=halo)
# callouts
def lab(lo,la,t,c,**kw):
    ax.text(lo,la,t,transform=pc,color=c,fontsize=16,fontweight='bold',ha='center',va='center',zorder=8,path_effects=[pe.withStroke(linewidth=4,foreground='white')],**kw)
lab(131,78.2,'Not reachable from land\n(Laptev Sea gap)',RED,linespacing=1.15)
ax.text(0.623,0.40,'Dmitry Laptev Strait route\n(small ships only)',transform=ax.transAxes,color=PURP,fontsize=16,fontweight='bold',ha='right',va='center',zorder=8,linespacing=1.15,path_effects=[pe.withStroke(linewidth=4,foreground='white')])
# scale bar at 72N
bx,by=X0+(X1-X0)*0.80,Y0+(Y1-Y0)*0.11
ax.plot([bx,bx+500e3],[by,by],transform=proj,color='#111',lw=4,zorder=8,solid_capstyle='butt')
ax.text(bx+250e3,by+25e3,'500 km',transform=proj,ha='center',va='bottom',fontsize=14,zorder=8)
ax.text(X1-15e3,Y0+12e3,'Map: Natural Earth 1:10m · polar stereographic',transform=proj,ha='right',va='bottom',fontsize=11,color='#6b7280',zorder=8)
from matplotlib.lines import Line2D
H_=[Line2D([],[],marker='D',ls='',ms=11,mfc=NAVY,mec='white',label='Hub: crew, spare aircraft, supply'),
    Line2D([],[],marker='o',ls='',ms=11,mfc=ORANGE,mec=NAVY,label='Supply station: hospital and stores'),
    Line2D([],[],marker='o',ls='',ms=11,mfc=GREEN,mec=NAVY,label='Lane station: pre-stocked kit'),
    Line2D([],[],marker='o',ls='',ms=10,mfc='white',mec=NAVY,mew=2,label='Relay point: refuel only'),
    Line2D([],[],color=NAVY,ls=(0,(4,2.5)),lw=1.8,label='Relay hop (km), all ≤ 512 km one-way at 10 m/s wind'),
    Line2D([],[],color=GREEN,lw=1.5,label='348 km out-and-back reach of stations that touch the lane'),
    Line2D([],[],color=BLUE,lw=3.4,label='NSR deep-water lane; red: out of reach'),
    Line2D([],[],color=PURP,lw=2.6,ls=(0,(4,2.5)),label='Small-ship route via Dmitry Laptev Strait')]
lg=ax.legend(handles=H_,loc='lower left',ncol=2,fontsize=13,frameon=True,framealpha=.95,edgecolor='#C8C8C8',
    bbox_to_anchor=(0.008,0.015),columnspacing=1.6,handlelength=2.4,borderpad=0.7)
lg.set_zorder(9)
fig.savefig('map_real.png',dpi=100*s,facecolor=SEA)
