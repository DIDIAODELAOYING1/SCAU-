"""Keep identifiers and terrain in the base scene. Stream detailed façades as local scripts so file:// works."""
from pathlib import Path
import gzip,json,pickle,base64,struct
import numpy as np
P=Path(__file__).resolve().parent
dest=P.parent/'tiles';dest.mkdir(exist_ok=True)
def dump(a):return json.dumps(a,separators=(',',':'),ensure_ascii=False)
def pack(a):
 j=dump(a).encode();j+=b' '*(-len(j)%4)
 return struct.pack('<I',len(j))+j
def b64(b):return base64.b64encode(gzip.compress(b,6,mtime=0)).decode()
with open(P/'scene.bin','rb') as f:
 meta=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
 base=[];tiles={}
 for i,g in enumerate(meta['groups']):
  n=g['n'];data=f.read(40*n)
  if g['layer']=='trees':g['n']=0;continue
  if g['layer'] in ('icons','buildings') and n>=120:
   x,y=g['x'],g['y']
   tile=str(int((x+2048)//256))+'_'+str(int((y+1280)//256))
   pos=np.frombuffer(data,'<f4',n*9).reshape(n,3,3)
   rgb=np.frombuffer(data,'u1',n*4,36*n).reshape(n,4)
   area=np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)
   # Preserve thin silhouettes at small landmarks.
   keep=area>(.052 if g['layer']=='icons' or g.get('extent',90)<36 else .68)
   if keep.sum()<12:keep[:]=True
   if keep.sum()<n*.96:
    tiledata=tiles.setdefault(tile,[])
    tiledata.append((i,n,data))
    g.update(tile=tile,n=int(keep.sum()),fine=n)
    data=pos[keep].tobytes()+rgb[keep].tobytes()
  base.append(data)
 for tile,parts in tiles.items():
  payload=pack([[i,n] for i,n,_ in parts])+b''.join(data for i,n,data in parts)
  (dest/(tile+'.js')).write_text("window.scauTile('"+tile+"','"+b64(payload)+"');",encoding='ascii')
G=pickle.load(open(P/'gis.pickle','rb'))
ter=np.load(P/'terrain.npy')
def xy(ring):return [[round(x,2),round(y,2)] for x,y in ring.coords]
meta['walkBridges']=[xy(r.buffer(d['width_m']*.48,quad_segs=4).exterior)
                     for r,d in G['roads'] if d['bridge'] and any(r.intersects(w) for w,_ in G['water'])]
meta.update(terrain=np.rint(ter*100).astype(int).tolist(),planting=json.loads((P/'trees.json').read_text()),
            footprints=[[d['sid'],[[[round(x,2),round(y,2)] for x,y in r.coords] for r in [g.exterior,*g.interiors]]] for g,d in G['buildings'] if not d.get('review') and d['osm_id']!='360054041'],
            water=[[[round(x,2),round(y,2)] for x,y in g.exterior.coords] for g,d in G['water'] if g.geom_type=='Polygon'],
            roads=[[[round(x,1),round(y,1)] for x,y in g.simplify(2).coords] for g,d in G['roads'] if d['width_m']>4.8 and g.geom_type=='LineString'])
(P/'base64.txt').write_text(b64(pack(meta)+b''.join(base)),encoding='ascii')
print(len(tiles),'tiles',sum(g['n'] for g in meta['groups']),'base tris',sum(g.get('fine',g['n']) for g in meta['groups']),'full without vegetation')
