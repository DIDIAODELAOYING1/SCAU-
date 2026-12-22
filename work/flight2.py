"""Build a 54 s camera table for the web and the H.264 renderer.
Check against all static triangles and conservative canopy volumes."""
import numpy as np,json,struct
from pathlib import Path
from scipy.interpolate import PchipInterpolator,CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from flight_cam import K
P=Path(__file__).resolve().parent
# Original opening pull-in and the administration orbit are useful anchors.
keys=np.array([*K[:7],
[7.12,-124,-651,11.4,36,2,5],
[8.2,-123.8,-636,9.6,17,0,0],
[8.86,-124,-620,10.2,19,0,-1],
[9.72,-128,-587,13,28,1,3],
[10.73,-208,-479,19,139,27,29],
[11.85,-387,-412,22,287,25,29],
[13.1,-478,-361,22,227,13,22],
[14.75,-487,-323,30,167,1,13],
[16.1,-488,-317,31,174,-15,18],
[17.75,-588,-329,19,264,-28,31],
[19.15,-719,-318,13,218,-23,37],
[20.6,-678,-246,15,113,-34,35],
[21.9,-677,-238,17,72,-47,27],
[22.72,-672,-235,17,98,-56,29],
[24.1,-588,-168,20,252,-75,36],
[25.8,-483,-89,25,315,-97,38],
[27.28,-427,-45,18,541,-108,44],
[29.21,-217,-460,28,196,-127,29],
[30.52,-181,-474,28,227,-112,31],
[32.1,124,-556,25,317,-91,24],
[33.68,382,-587,29,142,-88,15],
[35.34,512,-584,28,114,-87,11],
[36.74,653,-600,27,208,-69,21],
[38.2,846,-637,29,251,-42,24],
[39.55,968,-601,34,354,-21,33],
[41.56,1030,-5,29,562,1,41],
[42.81,1068,408,8,387,12,32],
[44.4,1050,560,1,217,25,26],
[45.87,1047,578,1,245,39,28],
[47.5,954,550,7,592,34,39],
[49.6,366,253,10,2560,15,45],
[51.73,0,-150,6,4570,4,50],
[54,-14,-180,6,4750,1,51],
[56,-14,-180,6,4800,0,52]],float)
t=np.arange(-1.85,55.851,.01)
ctrl=keys[:,1:].copy();ctrl[:,3]=np.log(ctrl[:,3])
table=PchipInterpolator(keys[:,0],ctrl)(t)
table[:,4]=CubicSpline(keys[:,0],ctrl[:,4])(t)
v=gaussian_filter1d(table,21,axis=0)
v=v[185:5586:5][:,[0,1,2,4,5,3]];v[:,5]=np.exp(v[:,5]);v=v.round(5)
assert len(v)==1081
def eye(q):
 x,y,z,a,p,w=q.T
 d=w*(1.13+.72*np.clip((w-260)/2000,0,1))
 a=np.deg2rad(a);p=np.deg2rad(p)
 return np.c_[x+d*np.cos(p)*np.sin(a),y-d*np.cos(p)*np.cos(a),z+d*np.sin(p)]
def interp(q):
 times=np.arange(54*120+1)/120
 return eye(np.array([np.interp(times,np.arange(1081)/20,col) for col in q.T]).T)
# 2 m broad-phase cells over all LOD0 triangles, then 3D AABB including safety margin.
with open(P/'scene.bin','rb') as f:
 groups=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))['groups']
 low=[];high=[];ids=[]
 for i,g in enumerate(groups):
  n=g['n'];data=f.read(40*n)
  if g['layer']=='trees':continue
  xyz=np.frombuffer(data,'f4',9*n).reshape(-1,3,3)
  low.append(xyz.min(axis=1));high.append(xyz.max(axis=1));ids.extend([i]*n)
 lo,hi=np.vstack(low),np.vstack(high)
trees=json.loads((P/'trees.json').read_text());xy=np.array([r[:5] for r in trees])
def audit(q):
 cam=interp(q);close=np.where(cam[:,2]<max(hi[:,2])+4)[0]
 ht=cKDTree(xy[:,:2]);collisions=[]
 for j in close:
  x,y,z=cam[j]
  for k in ht.query_ball_point([x,y],14):
   X,Y,Z,H,R=xy[k]
   if np.hypot(x-X,y-Y)<R*1.45+.55 and Z-1<z<Z+H*1.2+.6:collisions.append((j,'tree',k))
 xmin,ymin,zmin=cam[close].min(axis=0)-1;xmax,ymax,zmax=cam[close].max(axis=0)+1
 index=np.where(((lo<[xmax,ymax,zmax])&(hi>[xmin,ymin,zmin])).all(axis=1))[0]
 A=lo[index];B=hi[index]
 # Recursively reject spans by the swept camera bounds to keep large sites inexpensive.
 def check(span,pool):
  if not len(span) or not len(pool):return
  a,b=cam[span].min(axis=0)-.52,cam[span].max(axis=0)+.52
  pool=pool[np.all((A[pool]<=b)&(B[pool]>=a),axis=1)]
  if len(span)==1:
   if len(pool):collisions.append((int(span[0]),groups[ids[index[pool[0]]]]['name'],len(pool)))
  else:
   m=len(span)//2;check(span[:m],pool);check(span[m:],pool)
 check(close,np.arange(len(index)))
 return collisions,cam
hits,pos=audit(v)
print('hits',len(hits),[(round(k/120,3),g,ctr) for k,g,ctr in hits[::max(1,len(hits)//20)]])
print('gate',pos[1020])
(P.parent/'qa/flight.json').write_text(json.dumps(dict(seconds=54,samples=len(pos),Hz=120,tableHz=20,staticTriangles=len(lo),trees=len(xy),margin_m=.52,hitCount=len(hits),sampleHits=[[int(k),str(g),int(c)] for k,g,c in hits[:50]],minimumEyeZ_m=float(pos[:,2].min()),gateEye=pos[1020].tolist()),indent=2,ensure_ascii=False),encoding='utf8')
assert not hits
(P/'path2.json').write_text(json.dumps(v.tolist(),separators=(',',':')))

