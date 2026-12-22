from pathlib import Path
import json,struct,gzip,math,pickle,time,random,os
from math import sin,cos,atan2,pi,hypot,sqrt
import numpy as np, mapbox_earcut as ear, shapely as sh
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Transformer
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image, ImageDraw, ImageFilter
import courts, athletics
import nonglin, trial_farm, study12, study36, study45, academic_sites, faculty
import icons_scau, icons_extra, district, viaduct, garden_icons
import food_icons, admin_detail, east_halls, west_halls, forecourt, arena, gate_detail
from scau_sites import FEATURES
from functools import lru_cache
base=Path(__file__).resolve().parent; out=base.parent/'outputs'; start=time.time()
random.seed(1127); rng=np.random.default_rng(769)
def log(*s): print(round(time.time()-start,2),*s,flush=True)
G=pickle.load(open(base/'gis.pickle','rb')); B=G['buildings'];camp=unary_union([p for p,d in G['boundary']])
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    return [p for a in getattr(g,'geoms',[]) for p in polys(a)]
def parts(poly):
    for p in polys(poly):
        if p.area<0.001:continue
        v=[list(r.coords)[:-1] for r in [p.exterior,*p.interiors]]
        if not p.interiors and len(v[0])==3:
            yield v[0] if p.exterior.is_ccw else v[0][::-1];continue
        if not p.interiors and len(v[0])==4 and p.equals(p.convex_hull):
            w=v[0] if p.exterior.is_ccw else v[0][::-1]
            yield w[:3];yield [w[2],w[3],w[0]];continue
        co=sum(v,[]);idx=ear.triangulate_float64(np.array(co),np.cumsum([len(item) for item in v],dtype='uint32'))
        for a,b,c in idx.reshape(-1,3):yield [co[a],co[b],co[c]]
groups=[];chunks=[]
@lru_cache(None)
def rgb(c): return tuple(bytes.fromhex(c.lstrip('#')))+(255,)
class Mesh:
    def __init__(self,x=0,y=0,z=0):
        self.v=[];self.c=[];self.off=(x,y,z)
    def face(self,vertices,color):
        for j in range(2,len(vertices)):
            self.v.extend((vertices[0],vertices[j-1],vertices[j]));self.c.append(rgb(color))
    def box(self,x,y,z,dx,dy,dz,color,angle=0):
        a=cos(angle)*dx*.5;b=sin(angle)*dx*.5;c=-sin(angle)*dy*.5;d=cos(angle)*dy*.5
        q=[(x-a-c,y-b-d),(x+a-c,y+b-d),(x+a+c,y+b+d),(x-a+c,y-b+d)]
        self.loop(q,z,z+dz,color)
    def loop(self,q,z0,z1,color):
        b=[(*p,z0) for p in q];t=[(*p,z1) for p in q]
        self.face(t,color);self.face(b[::-1],color)
        for j in range(len(q)):self.face([b[j-1],b[j],t[j],t[j-1]],color)
    def prism(self,g,z0,z1,color):
        for gg in polys(g):
            p=orient(gg)
            for t in parts(p):
                self.face([(*v,z1) for v in t],color)
                self.face([(*v,z0) for v in t[::-1]],color)
            for r in [p.exterior,*p.interiors]:
                q=list(r.coords)
                for a,b in zip(q,q[1:]):self.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],color)
    def emit(self,layer,name,**fields):
        if not self.c: return
        a=np.array(self.v,dtype='f4').reshape(-1,3,3);a+=self.off
        col=np.array(self.c,dtype='uint8')
        mask=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>.00001
        a=a[mask].round(3);c=col[mask];assert np.isfinite(a).all()
        meta=dict(layer=layer,name=name,n=len(a),z=round(float(self.off[2]),2),zmax=round(float(a[:,:,2].max()),2),**fields)
        groups.append(meta);chunks.append(a.tobytes()+c.tobytes());self.v.clear();self.c.clear()
        return meta
# Sample a smoothed terrain. Flatten the water and athletics grounds in the display surface.
gs=16;x0=-2176;y0=-1344
xs=np.arange(x0,2176+gs,gs);ys=np.arange(y0,1344+gs,gs);xx,yy=np.meshgrid(xs,ys)
tf=Transformer.from_crs(32649,4326,always_xy=True)
lon,lat=tf.transform(xx+740899,yy+2563289)
raw=np.frombuffer(gzip.open(base/'reference/N23E113.hgt.gz').read(),'>i2').reshape(3601,3601)
zz=gaussian_filter(map_coordinates(raw.astype('f4'),[(24-lat)*3600,(lon-113)*3600],order=1),2.05)
zz-=23
def adjust(g,margin,amount=1,target=None):
    a,b,c,d=g.bounds
    s=(xx>a-margin-1)&(xx<c+margin+1)&(yy>b-margin-1)&(yy<d+margin+1)
    if not s.any():return
    dist=sh.distance(g,sh.points(xx[s],yy[s]));k=(1-np.clip((dist-8)/(margin-8),0,1))*amount
    target=np.mean(zz[s][dist<=max(10,dist.min())]) if target is None else target
    zz[s]=zz[s]*(1-k)+target*k
for g,d in B:
    if g.area>100:adjust(g,27,.65)
for g,d in B:
    if d['osm_id'] in ('614119172','614119155','205489317','205503560','614119184','360701428','317102401','360207032'):adjust(g,34,1)
adjust(box(-68,-711,322,-592),41)
for g,d in G['landscape']:
    if d['kind']=='track':adjust(g,47)
for g,d in G['water']:adjust(g,38)
for x,y in [(-124,-653),(-677,-595),(675,-675)]:adjust(Point(x,y).buffer(24),32)
viaduct.grade(xx,yy,zz,G)
for g,d in B:
    if d['osm_id'] in FEATURES:adjust(g,36,1)
adjust(box(-548,-346,-423,-298),26,1)
adjust(box(-67,-700,318,-604),38,1)
adjust(box(-140,-664,-109,-639),22,1)
for g,d in B:
    if d['osm_id'] in academic_sites.DATA:adjust(g,31,1)
adjust(box(638,-751,825,-591),35,1)
adjust(box(676,155,781,370),32,1)
adjust(box(-271,-529,-179,-424),30,1)
adjust(box(-703,-326,-673,-308),24,1,7.14)
farm_outlines=[g for layer in ('landscape','outerland') for g,d in G[layer] if d['osm_id'] in trial_farm.FIELDS]
for g,d in G['landscape']:
    if d['osm_id']=='400487940':adjust(g,33,1)
court_sites=courts.layout(G)
for g in athletics.flat_areas(G):adjust(g.buffer(6),26,1)
courts.grade(G,adjust,xx,yy,zz)
def grid_height(x,y):
    u=(x-x0)/gs;v=(y-y0)/gs;i=int(u);j=int(v);u-=i;v-=j
    if u+v<1:return float(zz[j,i]*(1-u-v)+zz[j,i+1]*u+zz[j+1,i]*v)
    return float(zz[j+1,i+1]*(u+v-1)+zz[j,i+1]*(1-v)+zz[j+1,i]*(1-u))
# A common triangulation for all surfaces avoids gaps between different layers.
A=np.column_stack([xx[:-1,:-1].ravel(),yy[:-1,:-1].ravel()])
tiles=sh.polygons(np.concatenate([A[:,None,:]+[[0,0],[gs,0],[0,gs]],A[:,None,:]+[[gs,gs],[0,gs],[gs,0]]]))
tindex=sh.STRtree(tiles)
def vertices(g):
    # Include all vertices of every contacting triangle. A center-only test
    # can miss a narrow pool or the bank opposite an oblique bridge.
    xy=sh.get_coordinates(tiles[tindex.query(g,predicate='intersects')])
    if not len(xy):return set()
    return set((((xy[:,1]-y0)//gs)*zz.shape[1]+(xy[:,0]-x0)//gs).astype(int))
protected=vertices(sh.union_all([g for g,d in G['courts']]))
patches=[]
def height(x,y):
    z=grid_height(x,y)
    for x1,y1,shore,h in patches:
        if abs(x-x1)<=gs+.001 and abs(y-y1)<=gs+.001:
            # The water contact and the court are on opposite sides of the
            # same vertex. Split and grade the narrow bank locally.
            w=max(0,min(1,(shore.distance(Point(x,y))-.4)/6))
            return h+(z-h)*w
    return z
def grade_final():
    initial=zz.copy()
    # Share a datum where two pools or lake lobes depend on a common vertex.
    pools=[]
    for lake_poly,props in G['water']:
        mask=vertices(lake_poly.buffer(.36))
        center=set(np.flatnonzero(sh.contains_xy(lake_poly,xx,yy)))
        if props['osm_id']=='205382436':
            mask.update(np.flatnonzero(sh.contains_xy(lake_poly.buffer(gs*1.44),xx,yy)))
            mask.update(vertices(Point(-614,-388).buffer(3.5)))
        ids=[props['osm_id']]
        for old in pools[:]:
            if not mask.isdisjoint(old[0]):
                pools.remove(old)
                mask.update(old[0]);center.update(old[1]);ids.extend(old[2])
        pools.append((mask,center,ids))
    for mask,center,ids in pools:
        fixed=mask&protected
        local='205382430' in ids or '205382436' in ids
        values=initial.flat[sorted((fixed if not local else set()) or center or mask)]
        z=float(np.median(values))
        zz.flat[sorted(mask-protected)]=z
        if local:
            water=sh.union_all([g for g,d in G['water'] if d['osm_id'] in ids])
            for k in sorted(fixed):
                patches.append((int(xx.flat[k]),int(yy.flat[k]),water,z))
        log('water',ids,'surface',z+.25,'protected nodes',len(fixed))
    for s in (0,244):
        x,y=321.08+s,-589.81+.02794*s
        target=viaduct.bridge_level(s)-.394
        # Pin both strips of road and the 19.14 m abutment, but avoid lifting
        # the neighbouring basketball courts. West and east terrain remain separate.
        line=LineString([(x+.27,y-9.65),(x-.27,y+9.65)])
        mask=vertices(line.buffer(1.2))
        zz.flat[sorted(mask-protected)]=target
        if s==244:
            # Avoid terrain protruding into the descending bridge.
            cut=(xx>=512)&(xx<=608)&(yy>=-608)&(yy<=-576)
            zz[cut]=np.minimum(zz[cut],target)
        log('bridge approach',s,'datum',target)
    assert np.max(np.abs(zz.flat[sorted(protected)]-initial.flat[sorted(protected)]))<.001
grade_final()
np.save(base/'terrain.npy',zz.astype('f4'))
# Preserve the original 16 m grid away from the two short shoreline conflicts.
# Split the local terrain triangles at the edge of the flat bank and its ramp.
for cx,cy,water,z in patches:
    affected=tindex.query(Point(cx,cy),predicate='intersects')
    local=list(tiles[affected])
    for pad in (.4,3.4,6.4):
        boundary=water.buffer(pad,quad_segs=2)
        local=[p for g in local for piece in (g.intersection(boundary),g.difference(boundary)) for p in polys(piece) if p.area>1.e-6]
    extra=[sh.Polygon(t) for g in local for t in parts(g)]
    tiles=np.concatenate([np.delete(tiles,affected),extra])
    tindex=sh.STRtree(tiles)
(base/'shore_patches.json').write_text(json.dumps([[x,y,z,sh.to_geojson(w)] for x,y,w,z in patches]))
def surface(m,g,z,c):
    for gp in polys(g):
        if gp.area<.002:continue
        ids=tindex.query(gp,predicate='intersects')
        if not len(ids):continue
        tg=tiles[ids];inside=sh.contains(gp,tg)
        if inside.any():
            ts=sh.get_coordinates(tg[inside]).reshape(-1,4,2)[:,:3].reshape(-1,2)
            elev=zz[((ts[:,1]-y0)/gs).astype(int),((ts[:,0]-x0)/gs).astype(int)]
            for cx,cy,_,_ in patches:
                s=(abs(ts[:,0]-cx)<=gs+.001)&(abs(ts[:,1]-cy)<=gs+.001)
                elev[s]=[height(*q) for q in ts[s]]
            m.v.extend(np.column_stack([ts,elev+z]).tolist());m.c.extend([rgb(c)]*(len(ts)//3))
        for piece in sh.intersection(tg[~inside],gp):
            for t in parts(piece):m.face([(x,y,height(x,y)+z) for x,y in t],c)
def union(items):
    ar=list(items)
    if not ar:return Polygon()
    return sh.union_all(ar,grid_size=.025).buffer(0)
roads=G['roads']
basepoly=district.footprint(camp)
log('terrain range',zz.min(),zz.max(),basepoly.bounds)
m=Mesh()
surface(m,basepoly,0,'#e0dfd2')
for k,level,c in [('grass',.011,'#ced6bc'),('wood',.016,'#bfcfb9'),('pitch',.019,'#acbfae'),('lake',.023,'#8cbcc1')]:
    surface(m,union(g for g,d in G['outerland'] if d['kind']==k),level,c)
surface(m,camp,.029,'#cedcae')
surface(m,camp.buffer(1.8,quad_segs=2).difference(camp),.048,'#87a98c')
for p in polys(basepoly):
    p=orient(p)
    for t in parts(p):m.face([(*q,-42) for q in t[::-1]],'#325c55')
    for r in [p.exterior,*p.interiors]:
        q=list(sh.segmentize(r,5).coords)
        for a,b in zip(q,q[1:]):
            za,zb=height(*a),height(*b)
            for z1,z2,z3,z4,col in [(-42,-42,-32,-32,'#27584e'),(-32,-32,-30,-30,'#bc9758'),(-30,-30,za-2,zb-2,'#ddd5b9'),(za-2,zb-2,za,zb,'#aebb8c')]:
                m.face([(*a,z1),(*b,z2),(*b,z4),(*a,z3)],col)
# Walnut-green pedestal and a continuous brass edge, all under the map face.
for w,d,z,h,c in [(4042,2442,-70,11,'#164c42'),(4034,2434,-59,3,'#c59853'),(4024,2424,-56,10,'#315e52'),(4000,2400,-46,4,'#b59462')]:
    m.box(0,0,z,w,d,h,c)
m.emit('ground','校区地形与沙盘底座')
log('base')
city=Mesh()
citylanes=union(g.buffer(d['width_m']*.5,quad_segs=2) for g,d in G['streets']).intersection(basepoly)
surface(city,citylanes.buffer(.86,quad_segs=2).intersection(basepoly),.27,'#f3f1e5')
surface(city,citylanes,.288,'#b4bab5')
city.emit('street','周边街巷')
palette=['#e1dfd7','#d2d5d1','#e8e5db','#dcded6','#d6dad5']
for j,(g,d) in enumerate(G['neighborhood']):
    g=orient(g.simplify(.49))
    elevations=[height(*p) for p in g.exterior.coords]
    z=sum(elevations)/len(elevations);h=d['height_m']
    city.prism(g,min(elevations)-.72,max(z+h,max(elevations)+1.5),palette[j%len(palette)])
    if (j+1)%90==0 or j+1==len(G['neighborhood']):city.emit('city','校外建筑 · %02d'%(j//90+1))
log('city')
viaduct.highway(G,Mesh,height,surface,union,basepoly)
log('bridges')
def zones(k):return [p for p,d in G['landscape'] if d['kind']==k]
green=Mesh()
# Model the landscaped islands between carriageways without covering the campus or its streets.
fastbelt=union(g.buffer(d['width_m']*.5+22,quad_segs=3) for g,d in G['transport'] if d['kind'] in ('motorway','ramp'))
fastbelt=fastbelt.intersection(basepoly).difference(union([camp.buffer(.6),*[g.buffer(2.7) for g,d in G['neighborhood']]]))
surface(green,fastbelt,.058,'#bbca9f')
surface(green,fastbelt.buffer(-9,quad_segs=2),.07,'#a9bf92')
for k,col,lvl in [('wood','#91b487',.058),('grass','#b9d68a',.095),('farmland','#c4d28b',.11),('plaza','#e7d9bd',.13)]:
    surface(green,union(zones(k)),lvl,col)
# model forecourts and paths to make a distinction between scenery and surveyed surfaces
pads=[p.buffer(2.5,join_style=2,mitre_limit=2) for p,d in B if d['osm_id']!='360054041']
pads.extend([box(-68,-701,306,-600),box(-522,-358,-455,-330),box(-700,-271,-652,-213),box(-929,-161,-901,-132)])
pads.extend([box(1193,519,1229,536),box(1225,521,1251,551)])
surface(green,union(pads).intersection(basepoly),.156,'#e6ddc4')
green.emit('garden','草地、庭院与林下地被')
log('garden')
farm=Mesh()
trial_farm.build(farm,G,height,surface)
farm.emit('garden','启林北试验田与北侧农田',key='qilinfield',x=1044.,y=569.)
log('farm')
lake=Mesh()
water=union(g for g,d in G['water'])
for g,d in G['water']:
    pool=d['kind']=='pool'
    for offset,level,color in [(1.95,.181,'#ece3c5'),(.35,.215,'#619b8d'),(0,.25,'#68bdc2' if pool else '#70bab7'),(-3,.25,'#62b5c0' if pool else '#52a7a5'),(-9,.25,'#4f9fa0')]:
        band=g.buffer(offset,quad_segs=2)
        if offset in (0,-3):
            band=band.difference(g.buffer(-3 if offset==0 else -9,quad_segs=2))
        surface(lake,band,level,color)
    if not pool:
        for _ in range(20):
            a,b,c,d0=g.bounds;x=random.uniform(a,c);y=random.uniform(b,d0)
            if g.contains(Point(x,y)) and g.boundary.distance(Point(x,y))>5:
                random.uniform(2.1,6.5) # Keep downstream RNG stable without geometric ripples.
lake.emit('water','湖面、浅滩与泳池')
log('water')
def roadshape(g,d):return g.buffer(d['width_m']*.5,quad_segs=2,join_style=1)
wide=union(roadshape(g,d) for g,d in roads if d['width_m']>=5).intersection(basepoly)
narrow=union(roadshape(g,d) for g,d in roads if d['width_m']<5).intersection(basepoly)
street=Mesh()
surface(street,wide.buffer(1,quad_segs=2).intersection(basepoly),.325,'#efe6d2')
surface(street,narrow,.351,'#faf1d9')
surface(street,wide,.394,'#b9b7a9')
surface(street,box(-137,-666,-111,-647),.408,'#a6a69a')
for g,d in roads:
    if d['width_m']>=7.5:
        for u in range(2,int(g.length)-2,9):
            a=g.interpolate(u);b=g.interpolate(u+3.6)
            v=atan2(b.y-a.y,b.x-a.x);dx=-sin(v)*.13;dy=cos(v)*.13
            street.face([(x,y,height(x,y)+.465) for x,y in [(a.x-dx,a.y-dy),(b.x-dx,b.y-dy),(b.x+dx,b.y+dy),(a.x+dx,a.y+dy)]],'#fff5cc')
    if d['bridge'] and g.intersects(water):
        for side in [-1,1]:
            q=list(g.offset_curve(side*d['width_m']*.49).segmentize(3).coords)
            for a,b in zip(q,q[1:]):
                x,y=map(lambda x:sum(x)/2,zip(a,b));z=height(x,y)
                street.box(x,y,z+.4,.23,.23,1.2,'#a17753');street.box(x,y,z+1.5,hypot(b[0]-a[0],b[1]-a[1])+.15,.18,.21,'#9c7953',atan2(b[1]-a[1],b[0]-a[0]))
street.emit('road','主道、步道与桥梁')
# Roadside luminaires and pools of warm light for the evening display.
glow=Image.new('L',(2700,1650),0);glowdraw=ImageDraw.Draw(glow)
lamps=Mesh();lampnum=0
for g,d in roads:
    if d['width_m']<6 or d['bridge'] or g.length<32:continue
    for t in np.arange(14,g.length-6,38):
        p=g.interpolate(t);q=g.interpolate(t+2);phi=atan2(q.y-p.y,q.x-p.x)
        dx,dy=sin(phi),-cos(phi);u=d['width_m']*.5+.47
        x,y=p.x+dx*u,p.y+dy*u
        if water.distance(Point(x,y))<1 or not camp.covers(Point(x,y)):continue
        if (-143<x<-104 and -672<y<-632) or (-176<x<-111 and 494<y<537) or (-707<x<-672 and -313<y<-272):continue
        if (135<x<172 and 94<y<130) or (42<x<83 and 236<y<273):continue
        z=height(x,y)
        lamps.box(x,y,z,.17,.17,5.45,'#50625b')
        lamps.box(x,y,z+5.34,.87,.87,.33,'#ffde8a')
        lamps.box(x,y,z+5.67,1.04,1.04,.13,'#36504b')
        a,b=(x+2160)*.625,(1320-y)*.625
        glowdraw.ellipse((a-5,b-5,a+5,b+5),fill=250);lampnum+=1
for x,y in [(-124,-656),(-132,-656),(-115,-656),(-492,-343),(-480,-343),(-924,-147),(-683,-257),(-668,-257)]:
    a,b=(x+2160)*.625,(1320-y)*.625
    glowdraw.ellipse((a-8,b-8,a+8,b+8),fill=255)
glow.filter(ImageFilter.GaussianBlur(3.5)).save(base/'glow.png')
lamps.emit('road','校园路灯 · 示意')
log('lamps',lampnum)
log('roads')
def axes(g):
    r=g.minimum_rotated_rectangle
    x,y=r.centroid.coords[0];a,b,c,*_=r.exterior.coords
    w,h=math.dist(a,b),math.dist(b,c)
    if h>w:a,b=b,c;w,h=h,w
    t=atan2(b[1]-a[1],b[0]-a[0])
    return x,y,w,h,t
sport=Mesh()
fields=zones('pitch')
surface(sport,union(g for g in fields if g.area>12000),.176,'#90ba8e')
sport.emit('sports','运动场外围铺地')
athletics.draw(Mesh,G,height)
sport=Mesh()
log('courts',courts.build(sport,G,surface,height))
sport.emit('sports','校园球场 · 篮球、网球、排球、匹克球与羽毛球')
log('sports')
def build_common(m,g,d):
    g=orient(g.simplify(.27));k=d['kind'];h=d['height_m'];lev=d['levels'];a=g.area
    num=d['osm_id']
    dorm=k=='学生公寓';school=k=='教学科研';res=k=='住宅'
    wall=random.choice(['#f1dec2','#f5e5ca','#dfb493','#efdcc3']) if dorm else random.choice(['#ecdfc9','#f4e7d1','#f1dbc0','#f8ead8']) if not school else random.choice(['#e2ad87','#d58c68','#efd0ab','#dc956e','#ebc9ab'])
    trim='#f8ecd8';dark='#6e8b8e';glass=random.choice(['#5a7a80','#64868d','#587a81','#748c91'])
    if num=='1492101746':
        m.prism(g,0,3.5,'#b9a07c');m.prism(g,3.5,3.75,'#e8dcc0')
        deck=box(59,-670.5,108,-612)
        m.prism(deck,3.4,3.8,'#e3d8ba')
        for xx0 in range(4):
            for yy0 in range(5):
                x,y=64.8+xx0*12.45,-663.9+yy0*11.56
                h=10.2+.48*((xx0+yy0)%3)
                m.box(x,y,3.8,.35,.35,h-4.7,'#967044')
                for k in range(8):
                    a,b=k*pi/4,(k+1)*pi/4
                    def Q(t,r,z):return (x+r*cos(t),y+r*sin(t),z)
                    m.face([Q(a,.24,h-1.57),Q(a,5.25,h),Q(b,5.25,h),Q(b,.24,h-1.57)],'#f6e8bd' if k%2 else '#ddbe87')
                    m.face([Q(a,5.25,h),Q(a,5.25,h+.18),Q(b,5.25,h+.18),Q(b,5.25,h)],'#fff2d9')
        return
    eaves=g.buffer(.39,join_style=2,mitre_limit=2)
    m.prism(g,0,h-.36,wall)
    roof=random.choice(['#e4d5bd','#eee5d2','#e2d4c1','#dbd4c7','#ebdfc9'])
    if a<115:roof=random.choice(['#cc946f','#65a59b','#d9d4bd'])
    for p in polys(eaves):m.prism(p,h-.36,h,roof)
    x,y,w,b,ang=axes(g)
    if a<65:return
    # Large roofs have a recessed inner plane and set-back utility volumes.
    if a>450:
        for inner in polys(g.buffer(-.7,join_style=2)):
            for tr in parts(inner):m.face([(*p,h+.04) for p in tr],'#c8c4b4' if school else '#d0cbbd')
        pt=g.representative_point();x1,y1=pt.coords[0]
        if g.boundary.distance(pt)>2.6:
            m.box(x1,y1,h,5.4,3.65,1.55,'#c8baa2',ang)
            m.box(x1,y1,h+1.55,5.7,3.9,.28,trim,ang)
    major=school or dorm or a>750
    for r in [g.exterior,*g.interiors]:
        q=list(r.coords)
        for (x0a,y0a),(x1,y1) in zip(q,q[1:]):
            L=hypot(x1-x0a,y1-y0a)
            if L<3:continue
            ax=(x1-x0a)/L;ay=(y1-y0a)/L
            def P(s,z,u):return (x0a+ax*s+ay*u,y0a+ay*s-ax*u,z)
            def panel(lo,hi,low,top,off,col):
                m.face([P(lo,low,off),P(hi,low,off),P(hi,top,off),P(lo,top,off)],col)
            panel(0,L,.01,.65,.03,'#b8ab94')
            n=max(1,round(L/(3.9 if major else 4.5)));pitch=L/n;unit=(h-.45)/lev
            if L>5.4:
                for j in range(lev):
                    bottom=unit*j+unit*.29;top=unit*(j+.785)
                    panel(.42,L-.42,bottom,top,.08,glass)
                    if major and L>8:panel(.12,L-.12,bottom-.2,bottom+.04,.13,trim)
                for j in range(1,n):
                    u=j*pitch;wid=.18 if school and j%3 else pitch*.14
                    panel(u-wid,u+wid,.67,h-.4,.155,wall if not school or j%3 else trim)
            elif L>3:
                for j in range(lev):
                    panel(L*.3,L*.7,j*unit+.99,(j+.75)*unit,.07,dark)
            if L>17 and (major or res):
                panel(L*.5-1.35,L*.5+1.35,.16,2.9,.22,'#475f60')
                m.box(*P(L*.5,2.89,.76),4.85,1.65,.25,trim,atan2(ay,ax))
            if dorm and L>18:
                for j in range(1,lev):panel(.05,L-.05,j*unit-.1,j*unit+.48,.28,'#f5e6cf')
    if (res or dorm) and w*b<1.16*a and b>7 and a>210 and random.random()<.4:
        cr,ss=cos(ang),sin(ang)
        q=[(x+i*cr-j*ss,y+i*ss+j*cr,h+.06) for i,j in [(-w/2,-b/2),(w/2,-b/2),(w/2,b/2),(-w/2,b/2)]]
        r1,r2=[(x+i*cr,y+i*ss,h+min(b*.18,2.4)) for i in [-w/2+b*.38,w/2-b*.38]]
        col=random.choice(['#b77657','#c48661','#60918a','#60918a','#c47b55'])
        for ff in [[q[0],q[1],r2,r1],[q[1],q[2],r2],[q[2],q[3],r1,r2],[q[3],q[0],r1]]:m.face(ff,col)
def pavilion(m,h):
    r=h*.43
    for j in range(6):
        a=pi*j/3;b=a+pi/3
        m.box(r*.78*cos(a),r*.78*sin(a),0,.29,.29,h*.68,'#fbecd6')
        pt=lambda u,f,z:(r*f*cos(u),r*f*sin(u),z*h)
        m.face([pt(a,1.18,.7),pt(b,1.18,.7),pt(b,.62,.78),pt(a,.62,.78)],'#336f67')
        m.face([pt(a,.62,.78),pt(b,.62,.78),(0,0,h)],'#387c72')
    m.box(0,0,h-.2,.3,.3,.51,'#bd994e')
def center(g):return [round(u,2) for u in g.centroid.coords[0]]
for j,(g,d) in enumerate(B):
    if d.get('review'):continue
    i=d['osm_id'];x,y=center(g)
    samples=[height(*p) for p in g.exterior.coords]+[height(x,y)]
    z=max(samples)+.2
    if i=='360054041':z=min(samples)-6.2
    m=Mesh(0,0,z)
    if i in ('1492101743','1492101744','1492101745','1492101746'):
        z=height(152,-642)+.2;m.off=(0,0,z)
    if i!='360054041' and (z-min(samples)>.315 or g.area>200):m.prism(g,min(samples)-z-.3,.055,'#b0a692')
    if i=='360054041':
        m.off=(-650.35,-611.39,height(-650.35,-611.39)+.26)
        m.box(0,0,0,5,8,2.65,'#72918a');m.box(0,0,2.65,5.7,8.75,.4,'#46746d')
        m.box(0,-4.05,0,4,.12,2.4,'#27484e');m.box(0,-4.1,2.4,4.95,.15,.3,'#eda148')
        d['underground']=True;x,y=-650.35,-611.39;d['name']='五山站 · A 口示意'
    elif i in ['693481413','693341430']:
        m.off=(x,y,z);m.c.clear();m.v.clear();pavilion(m,5)
    elif i=='205495150':athletics.main_stand(m,G)
    elif i in academic_sites.DATA:
        assert any(fn(m,i,g) for fn in (study12.build,study36.build,study45.build,faculty.build)),(i,d['name'])
    elif not (any(fn(m,i,list(g.exterior.coords)) for fn in [admin_detail.build,west_halls.build,east_halls.build,arena.build]) or icons_scau.build(m,i,list(g.exterior.coords)) or icons_extra.build(m,i,list(g.exterior.coords)) or food_icons.build(m,i,list(g.exterior.coords))):build_common(m,g,d)
    m.emit('buildings',**d,x=x,y=y,extent=round(max(g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1]),1))
log('buildings',len(groups),sum(g['n'] for g in groups))
marks=[]
forecourt.paving(Mesh(),height)
import twin_sites
twin_sites.build(Mesh,height,G)
newicons=dict((site['key'],m) for m,site in garden_icons.build(Mesh,height,G))
for m,nm in food_icons.scenery(Mesh,height,G):m.emit('garden',nm)
for g,d in G['landmarks']:
    i=d['key'];x,y=g.coords[0];z=height(x,y)+.43
    loc=dict(d,x=round(x,2),y=round(y,2),z=round(z,2))
    if i in newicons:
        m=newicons[i]
        extra=m.emit('icons',d['name'],x=x,y=y,key=i,kind=d['kind'])
        loc.update(z=m.off[2],zmax=extra['zmax'])
    if i=='zijing':loc.update(z=25.8,zmax=30.1)
    if i=='s4':loc.update(z=10.8,zmax=13.)
    if i in ['southgate','westgate','clock','bell','nonglin']:
        m=Mesh(x,y,z)
        if i=='nonglin':nonglin.build(m)
        elif i=='clock':study45.clock(m)
        elif i=='bell':pavilion(m,7)
        elif i=='westgate':
            for u in [-12,-8,8,12]:
                m.box(u,0,0,1.45,2,3.15,'#b9644c');m.box(u,0,3.15,1.75,2.25,.29,'#efe3c6')
            for u in [-10,10]:
                m.box(u,0,0,4,1.4,2.5,'#d5926b');m.box(u,0,2.5,4.4,1.8,.23,'#ebe6d2');m.box(u,0,2.75,4.6,1.9,.21,'#327269')
            m.box(0,0,0,2.6,3,2.6,'#7d9691');m.box(0,0,2.6,3.7,4.7,.27,'#2e685d')
        elif i=='southgate':gate_detail.build(m)
        else:icons_extra.build(m,i,[])
        meta=m.emit('icons',d['name'],x=x,y=y,key=i,kind=d['kind']);loc['zmax']=meta['zmax']
    marks.append(loc)
log('icons')
from scipy.spatial import ConvexHull
def crown(seed):
    ran=random.Random(seed)
    pts=[(0,0,-.85),(ran.uniform(-.25,.25),ran.uniform(-.25,.25),1)]
    for j,(z,r,n) in enumerate([(-.49,.78,5),(.06,1.,6),(.63,.7,4)]):
        for a in range(n):
            t=(a+j*.4)*2*pi/n
            pts.append((r*cos(t)*ran.uniform(.87,1.18),r*sin(t)*ran.uniform(.85,1.16),z+ran.uniform(-.14,.14)))
    p=np.array(pts);hull=ConvexHull(p);f=[]
    for t in hull.simplices:
        a,b,c=p[t]
        if np.dot(np.cross(b-a,c-b),a)<0:t=t[::-1]
        f.append(tuple(t))
    return pts,f
crowns=[crown(i) for i in range(6)]
# keep a continuous pedestrian right-of-way and the main entrances clear
reserve=union([box(135,94,172,130),box(42,236,83,273),*[g.buffer(3.35) for g,_ in court_sites],*[g.buffer(3.2) for g in athletics.flat_areas(G)],box(-143,-661,-104,-642),box(-692,-600,-657,-585),box(-499,-410,-474,-345),box(-550,-348,-423,-287),box(-941,-166,-890,-128),box(-68,-710,304,-597),box(-707,-273,-649,-218),Point(-1012,-208).buffer(5),Point(675,-675).buffer(6)])
clears=garden_icons.clearings()+food_icons.clearings()+[(-143,524,14),(957,281,11),(1211,529,10),(-367,-221,12),(777,-562,11),(-1132,300,12)]
clears.append((-614,-388,6))
networkMask=union([g.buffer(d['width_m']*.5+3,quad_segs=2) for g,d in G['transport']])
lock=union([water.buffer(2.4),wide.buffer(2.5),narrow.buffer(1.9),reserve,networkMask,citylanes.buffer(2),*[Point(x,y).buffer(r) for x,y,r in clears],*[g.buffer(2.8,quad_segs=2) for g,d in B],*zones('pitch'),*zones('track')])
available=camp.buffer(-2).difference(lock)
woods=union(zones('wood')); lawns=union(zones('grass'));orch=union(zones('farmland'))
for a in [available,woods,lawns,orch]:sh.prepare(a)
trees=[];grid={}
def plant(x,y,typ=0,space=7):
    if not sh.contains_xy(available,x,y):return
    i,j=int(x//10),int(y//10)
    for a in range(i-1,i+2):
        for b in range(j-1,j+2):
            for u,v in grid.get((a,b),[]):
                if (x-u)**2+(y-v)**2<space**2:return
    grid.setdefault((i,j),[]).append((x,y));trees.append((x,y,typ))
for side in [-1,1]:
    for n in range(9):
        y=-352.8-n*6.2
        x=forecourt.axis(y)+side*13.85
        trees.append((x,y,2))
        grid.setdefault((int(x//10),int(y//10)),[]).append((x,y))
for y in range(-466,-349,8):
    for x in range(-596,-372,7):
        if abs(x+485)<18 or (-541<x<-508 and -445<y<-376):continue
        plant(x+(y%3)*.9,y,1,6.2)
for x in range(-96,826,7):
    if 318<x<565:continue
    mid=(-593.2+.011*x) if x<321 else (-583.4+.019*(x-565))
    for side in [-1,1]:plant(x,mid+side*12.8,1,6)
for g,d in roads:
    if d['osm_id'] not in ['854849162','854396419','854849158']:continue
    for side in [-1,1]:
        l=g.offset_curve(side*(d['width_m']*.5+3.01))
        for dist in np.arange(1,l.length,6.1):
            p=l.interpolate(dist)
            plant(p.x,p.y,5,4.6)
for g,d in roads:
    if d['width_m']<5.2 or g.length<25:continue
    typ=1 if random.random()<.12 else 0
    for side in [-1,1]:
        line=g.offset_curve((d['width_m']/2+4.1)*side)
        for l in np.arange(3,line.length,12.5):
            p=line.interpolate(l)
            plant(p.x,p.y,typ,8)
for x in range(-1550,1560,10):
    for y in range(-850,760,11):
        if sh.contains_xy(orch,x,y):plant(x,y,4)
for x,y in rng.uniform([-1510,-839],[1557,757],(46000,2)):
    if not sh.contains_xy(available,x,y):continue
    if sh.contains_xy(woods,x,y):plant(x,y,3,6.7)
    elif sh.contains_xy(orch,x,y):continue
    elif sh.contains_xy(lawns,x,y):
        if random.random()<.069:plant(x,y,1 if random.random()<.6 else 0,8)
    elif random.random()<.60:plant(x,y,random.choices([0,1,2,3],weights=[76,6,3,15])[0],8.1)
print('plant types',[(i,sum(t[2]==i for t in trees)) for i in range(6)])
# Soften the highway verges with small trees, leaving space above and below every bridge.
banks=networkMask.buffer(19).difference(union([networkMask,citylanes.buffer(3),lock,box(303,-603,582,-573),*[p.buffer(3) for p,d in G['neighborhood']]+[p.buffer(3) for p,d in B]])).intersection(basepoly.buffer(-5)).difference(camp)
sh.prepare(banks)
for x,y in rng.uniform([214,-900],[715,702],(4400,2)):
    if sh.contains_xy(banks,x,y) and not any((u-x)**2+(v-y)**2<55 for u,v,typ in trees[-500:]):trees.append((x,y,4))
# Desaturated massing trees around blocks; keep roads and footprints clear.
outside=basepoly.buffer(-6).difference(union([camp.buffer(12),networkMask,citylanes.buffer(3.6),*[g.buffer(3.2,quad_segs=1) for g,d in G['neighborhood']],*[p.buffer(4) for p,d in G['outerland'] if d['kind'] in ('lake','pitch')]]))
urbanwood=union(p for p,d in G['outerland'] if d['kind']=='wood')
sh.prepare(outside);sh.prepare(urbanwood)
for x,y in rng.uniform([-1994,-1194],[1994,1194],(8400,2)):
    if not sh.contains_xy(outside,x,y):continue
    if sh.contains_xy(urbanwood,x,y) or rng.random()<.37:trees.append((x,y,6))
# Keep the arrival paths and dining hall signs visible, and maintain sight lines on the south axis.
assert len(farm_outlines)==5
screen=sh.union_all([g.buffer(3.6) for g in farm_outlines]+[
    box(-708,-330,-664,-259),box(-839,23,-809,58),box(-1176,-29,-1144,14),box(953,208,1002,247),box(-993,-13,-955,0),box(-714,-311,-682,-285),box(-1030,319,-977,353),box(756,-577,827,-532),
    box(948,218,1003,249),box(-183,514,-112,539),box(641,-701,805,-642),
    box(679,165,763,367),Polygon([(-275,-477),(-212,-543),(-194,-523),(-254,-458)])])
sh.prepare(screen)
trees=[(x,y,t) for x,y,t in trees if not (sh.contains_xy(screen,x,y) or
    (1193<x<1257 and 514<y<554) or (941<x<974 and 277<y<307)
    or (753<x<813 and -580<y<-554) or (-1165<x<-1113 and 270<y<320)
    or (-378<x<-348 and -230<y<-201) or (-124<x<-99 and -670<y<-639))]
assert not any(sh.contains_xy(screen,x,y) for x,y,t in trees)
# The OSM footprint has a recess here. The actual raised forecourt extends
# under the bridge to the inner doors. Keep the same tree palette elsewhere.
for idx,(x,y,typ) in enumerate(trees):
    if 147<x<166 and 58<y<100:
        candidates=[(u,v) for v in range(98,116,2) for u in range(174,220,2)
                    if sh.contains_xy(available,u,v) and not sh.contains_xy(screen,u,v)
                    and all((u-r)**2+(v-s)**2>64 for r,s,_ in trees)]
        if not candidates:raise ValueError('No clear lawn for the displaced courtyard tree')
        u,v=min(candidates,key=lambda pt:math.dist((x,y),pt))
        trees[idx]=(u,v,typ)
        log('relocated courtyard tree',x,y,u,v)
log('trees',len(trees))
ao=Image.new('L',(5400,3300),255);draw=ImageDraw.Draw(ao)
def pix(x,y):return ((x+2160)*1.25,(1320-y)*1.25)
for g,d in B:
    if d.get('underground') or d.get('review'):continue
    draw.polygon([pix(*p) for p in g.exterior.coords],fill=74)
    for loop in g.interiors:draw.polygon([pix(*p) for p in loop.coords],fill=255)
for g,d in G['water']:draw.line([pix(*p) for p in max(polys(g),key=lambda p:p.area).exterior.coords],fill=152,width=4)
pal=['#438564','#77a365','#58976a','#70a771','#428162','#86ac62','#659758','#90b873','#59916c','#99b95d']
canopy=Mesh()
planting=[]
foot_index=sh.STRtree([p for p,d in B])
foot_dist=foot_index.query_nearest(sh.points(np.array(trees)[:,:2]),return_distance=True,all_matches=False)
clearance=dict(zip(foot_dist[0][0],foot_dist[1]))
for idx,(x,y,typ) in enumerate(trees):
    z=height(x,y)+.1;h=random.uniform(7.2,13.7) if typ==0 else random.uniform(6.3,9.7) if typ in [1,2] else random.uniform(10.4,17.2) if typ==3 else random.uniform(4.5,6.9)
    r=h*random.uniform(.31,.515) if typ!=4 else h*.45
    col=random.choice(pal)
    if typ==1:col=random.choice(['#eea5ae','#e58996','#ed93b6','#f8b8b2','#f4bdc1','#f9dad4','#fcd1d4'])
    elif typ==2:col=random.choice(['#ecb346','#f5c950','#eeb94e'])
    elif typ==3:col=random.choice(pal[:6])
    elif typ==4:col=random.choice(['#6e9b50','#86a755','#668f48'])
    elif typ==6:h*=1.55;r=h*.42;col=random.choice(['#9bb696','#a7bc9f','#aabd91','#96b097'])
    elif typ==5:
        h=random.uniform(10.5,14.3);r=random.uniform(3.2,4.2);col=random.choice(['#356f59','#28614a','#449066','#52855a'])
    tr=h*.024
    ang=random.random()*pi*2
    r=min(r,max(.6,(clearance[idx]-.24)*.74))
    planting.append([round(float(v),3) for v in (x,y,z,h,r)]+[typ,round(ang,4),col])
    pts,fc=random.choice(crowns)
    cb,sa=cos(ang),sin(ang)
    c=[(x+(u*cb-v*sa)*r,y+(u*sa+v*cb)*r,z+h*(.65+.35*w)) for u,v,w in pts]
    for f in fc:canopy.face([c[j] for j in f],col)
    if typ in [1,2] and (x>-600 and x<-360 or abs(y+588)<24):
        for u in ((ang+.4,ang+2.31,ang+4.5) if typ==2 else (ang+.4,ang+3.35)):
            puff=[(x+cos(u)*r*.66+sx*r*.63,y+sin(u)*r*.66+sy*r*.63,z+h*(.69+.22*sz)) for sx,sy,sz in pts]
            for f in fc:canopy.face([puff[j] for j in f],col)
    for j in range(3):
        a=ang+2*pi*j/3;b=a+2*pi/3
        canopy.face([(x+tr*cos(t),y+tr*sin(t),Z) for t,Z in [(a,z-.65),(b,z-.65),(b,z+h*.55),(a,z+h*.55)]],'#8c6c4c')
    px,py=pix(x,y);r*=1.06
    draw.ellipse((px-r,py-r,px+r,py+r),fill=163)
    if (idx+1)%550==0 or idx==len(trees)-1:canopy.emit('trees','乔木群 %02d'%(idx//550+1))
ao=Image.blend(ao.filter(ImageFilter.GaussianBlur(3.1)),ao.filter(ImageFilter.GaussianBlur(9.6)),.41)
ao.save(base/'shade.png')
(base/'trees.json').write_text(json.dumps(planting,separators=(',',':')))
shadow=Image.new('L',(2700,1650),0)
for p in polys(basepoly):
    ImageDraw.Draw(shadow).polygon([(u/2,v/2) for u,v in map(lambda xy:pix(*xy),p.exterior.coords)],fill=255)
Image.blend(shadow.filter(ImageFilter.GaussianBlur(11)),shadow.filter(ImageFilter.GaussianBlur(26)),.50).save(base/'plinth.png')
paths=json.loads((base/'paths.json').read_text())
edges=[[x,y,round(viaduct.route_z(x,y,height),2),u,v,round(viaduct.route_z(u,v,height),2)] for x,y,u,v in paths]
court_points=[]
for g,d in court_sites:
    x,y,l,w,angle=axes(g)
    court_points.append(dict(name=d['name'],kind=courts.TITLES[d['sport']],key=d['court_id'],sport=d['sport'],zone=d['zone'],group=d['group_id'],x=round(x,2),y=round(y,2),z=round(height(x,y)+.6,2),view_m=round(l*1.8),azimuth=round((angle*180/pi+118)%180-90),pitch=41,
        description=' '.join([d['review'],('沙盘中的场号按地图数据排列，现场编号可能不同。')]).strip(),source=d['source']))
meta=dict(groups=groups,marks=marks,courts=court_points,trees=len(trees),cityCount=len(G['neighborhood']),paths=edges,outline=[list(p.simplify(6).exterior.coords) for p in polys(camp)])
data=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf8')
data+=b' '*((-len(data))%4)
blob=struct.pack('<I',len(data))+data+b''.join(chunks)
(base/'scene.bin').write_bytes(blob);(base/'scene.gz').write_bytes(gzip.compress(blob,compresslevel=6))
(base/'summary.json').write_text(json.dumps({k:v for k,v in meta.items() if k in ['groups','marks','trees','cityCount','courts']},ensure_ascii=False,indent=1),encoding='utf8')
log('done triangles',sum(g['n'] for g in groups),len(blob),len(groups))
