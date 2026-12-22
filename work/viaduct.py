"""Section-driven transport models. The vertical profiles are for display only."""
import numpy as np
import random,math
from math import sin,cos,atan2,pi,hypot
from shapely.geometry import LineString,Point
import shapely as sh

def grade(xx,yy,zz,G):
    # Carve the expressway trough between the two ridges. Transition back at both ends.
    x,y=xx,yy
    def over(geom,r1,r2,ref):
        lo,bot,hi,top=geom.bounds
        mask=(xx>lo-r2)&(xx<hi+r2)&(yy>bot-r2)&(yy<top+r2)
        k=np.clip((r2-sh.distance(geom,sh.points(xx[mask],yy[mask])))/(r2-r1),0,1)
        k=k*k*(3-2*k)
        zz[mask]=(1-k)*zz[mask]+k*ref(xx[mask],yy[mask])
    # The OSM bridge / layer tags determine the order of the crossings, not their heights.
    for g,d in G['transport']:
        if d['name']=='华南快速' and g.bounds[1]<-200 or d['name']=='华南东侧路' and g.bounds[1]<-440:
            over(g,13.5,50,lambda x,y:np.interp(y,[-1100,-880,-735,-590,-450,-290,-180],[6,5,4,5.4,8,9.5,7]))
    over(LineString([(335,-747),(386,-625),(449,-476),(535,-278)]),28,60,lambda x,y:np.interp(y,[-765,-590,-448,-301],[3.8,5.4,8,9.8]))
    over(LineString([(411,-707),(467,-595),(519,-464)]),31,59,lambda x,y:np.interp(y,[-735,-590,-440],[4,5.4,8]))
    # Upper deck of Huijing North Road ties into the ground at both ends.
    for x,y,h in [(252,-730,16.2),(585,-733,17.5),(321,-590,17.8),(565,-583,23)]:
        over(Point(x,y),22,46,lambda x,y:h)
    over(LineString([(484,-706),(545,-721),(586,-731)]),19,45,lambda x,y:17.5)
    over(LineString([(552,-200),(571,246)]),24,59,lambda x,y:np.interp(y,[-200,-105,0,145,250],[6,1,-3,-3,3]))
    over(LineString([(575,456),(600,632)]),27,53,lambda x,y:np.interp(y,[456,528,606,708],[5,-6.5,-6.6,-7.8]))
    # Remove spurious DEM lumps from the deck approaches without flattening the whole campus.
    for x,y,h in [(305,-588,17.8),(575,-582,23)]:
        over(Point(x,y),16,41,lambda x,y:h)

def ease(u):
    u=max(0,min(u,1));return u*u*(3.-2*u)
def bridge_level(s):
    # Taishan's sports apron is lower than the estimated east approach in v1.
    # Descend continuously to the final road + 0.394 m render separation.
    return 18.20+6.8*ease(s/91)+.98*math.sin(s/244*pi)-10.087*ease((s-98)/146)
def route_z(x,y,height):
    u=x-321
    if 0<u<244.4 and abs(y-(-589.8+.028*u))<10.4:return bridge_level(u)+.72
    return height(x,y)+1
def basis(g,s):
    a=g.interpolate(max(0,s-1.5));b=g.interpolate(min(g.length,s+1.5));p=g.interpolate(s)
    t=atan2(b.y-a.y,b.x-a.x)
    return p.x,p.y,cos(t),sin(t)
def vehicle(m,xyzt,color,bus=False):
    x,y,z,t,grad=xyzt
    a,b=cos(t),sin(t)
    def part(u,v,k,l,w,h,c):
        P=lambda i,j,d:(x+a*i-b*j,y+b*i+a*j,z+d+i*grad)
        q=[(u-l/2,v-w/2),(u+l/2,v-w/2),(u+l/2,v+w/2),(u-l/2,v+w/2)]
        lo=[P(i,j,k) for i,j in q];up=[P(i,j,k+h) for i,j in q]
        m.face(up,c);m.face(lo[::-1],c)
        for j in range(4):m.face([lo[j-1],lo[j],up[j],up[j-1]],c)
    if bus:
        part(0,0,.13,8.9,2.26,1.02,color)
        part(0,0,1.14,8.7,2.22,1.31,'#415e67');part(0,0,2.44,8.8,2.22,.18,'#ede6d2')
        for u in [-2.7,-.9,.9,2.7]:part(u,0,1.14,.12,2.26,1.32,color)
    else:
        part(0,0,.14,4.15,1.8,.72,color)
        part(-.26,0,.85,2.36,1.64,.6,'#44606a')
        part(-.32,0,1.43,2.03,1.62,.08,color)
        part(-2.09,0,.57,.08,1.57,.145,'#bb5241')
    for k in [-1,1]:
        part(k*(2.74 if bus else 1.32),0,.035,.61,2.3 if bus else 1.87,.43,'#344548')

def zijing(Mesh,height):
    m=Mesh();g=LineString([(321.08,-589.81),(565.15,-582.99)])
    # Central motor lanes, cycle tracks, pedestrian galleries and lightweight trellises.
    def P(s,r,z):
        return (321.08+s-r*.02794,-589.81+.02794*s+r,bridge_level(s)+z)
    def band(a,b,r,r2,z,z2,c):
        lo=[P(a,r,z),P(b,r,z),P(b,r2,z),P(a,r2,z)]
        top=[P(a,r,z2),P(b,r,z2),P(b,r2,z2),P(a,r2,z2)]
        m.face(lo[::-1],c);m.face(top,c)
        for j in range(4):m.face([lo[j-1],lo[j],top[j],top[j-1]],c)
    def strip(a,b,r,r2,z,c):m.face([P(a,r,z),P(b,r,z),P(b,r2,z),P(a,r2,z)],c)
    seed=random.Random(7316)
    for a in range(0,244,4):
        b=a+4
        band(a,b,-9.57,9.57,-.96,-.05,'#d5c6ae')
        band(a,b,-7.28,7.28,-2,-.95,'#b4b09d')
        strip(a,b,-4.1,4.1,0,'#737e7c')
        for off in [-.18,.18]:strip(a,b,off-.062,off+.062,.035,'#fae5a7')
        for side in (-1,1):
            rk=side*9.42
            band(a,b,rk-.22,rk+.22,-1.01,.21,'#f9efd9')
            strip(a,b,side*4.08,side*7.38,.055,'#ae6755')
            strip(a,b,side*7.36,side*9.27,.06,'#e8dac2')
            strip(a,b,side*3.87,side*4,.028,'#fff6de')
            band(a,b,side*4.1-.13,side*4.1+.13,.025,.22,'#eee3ce')
            band(a,b,rk-.072,rk+.072,1.31,1.46,'#57716b')
            band(a,b,rk-.036,rk+.036,.67,.76,'#697d73')
            for h in [a,a+2]:m.box(*P(h,rk,.17),.12,.135,1.21,'#49675e')
            if 36<=a<208:
                for r in [4.34,9.14]:
                    m.box(*P(a,side*r,.08),.17,.17,3.76,'#376b60')
                    band(a,b,side*r-.12,side*r+.12,3.43,3.69,'#437766')
                m.box(*P(a,side*6.74,3.58),.2,4.96,.24,'#e9e1c8',.02794)
                for j in range(4):
                    r=4.17+j*1.28
                    m.face([P(s,side*v,3.77+.62*sin((v-4.17)/5.12*pi)) for s,v in [(a,r),(b,r),(b,r+1.28),(a,r+1.28)]],['#608b76','#9ab791','#acc49c','#67957b'][j])
                for s in [a+.2,a+1.45,a+3.03]:
                    r=seed.uniform(8.85,9.48)*side
                    m.box(*P(s,r,3.56),seed.uniform(1,1.81),seed.uniform(.5,1),seed.uniform(.38,.87),seed.choice(['#59894f','#8aa653','#49825a','#a0b456']),.03)
                    if seed.random()<.47:m.box(*P(s,r+.25*side,3.5),.72,.55,.35,seed.choice(['#eda6a5','#c87589','#d9929a']),.03)
    for side in (-1,1):
        for r in [4.34,9.14]:m.box(*P(208,side*r,.08),.17,.17,3.76,'#376b60')
        for s in range(21,237,26):
            m.box(*P(s,side*4.14,.05),.15,.15,6.42,'#45645e')
            m.box(*P(s,side*3.56,6.35),.3,1.34,.16,'#fff1c9',.028)
    # Keep pier shafts out of the main traffic lanes, with longer spans across the carriageways.
    for s in [18,43,117,194,222]:
        m.box(*P(s,0,-3.35),2.95,16.2,1.4,'#d3ccbb',.028)
        for r in [-5,5]:
            x,y,z=P(s,r,-3.28);low=height(x,y)-1.2
            if z>low:
                m.box(x,y,low,2.3,2.6,z-low,'#c9c4b6',.028)
                m.box(x,y,z-1.4,2.53,3.65,1.46,'#dfd9c7',.028)
    for s in [0,244]:
        x,y,z=P(s,0,-3.6)
        m.box(x,y,z,1.8,19.12,3.55,'#cac2ac',.028)
    # Campus shuttle and a few bikes on the segregated lanes.
    for s,r,c,bus in [(57,-2.10,'#eaca71',True),(138,2,'#edf3ee',False),(197,-2,'#507685',False)]:
        sg=1 if r<0 else -1
        vehicle(m,(*P(s,r,.03),.028+(pi if sg<0 else 0),sg*(bridge_level(s+1)-bridge_level(s-1))*.5),c,bus)
    for s,r in [(63,6.4),(85,5.4),(105,-5.65),(123,-6.7),(187,5.9)]:
        for a in [s-.54,s+.54]:
            for j in range(9):
                t0=j*2*pi/9;t1=t0+2*pi/9
                m.face([P(a+rad*cos(t),r,.41+rad*sin(t)) for rad,t in [(.34,t0),(.34,t1),(.275,t1),(.275,t0)]],'#284348')
        m.box(*P(s,r,.47),1.11,.16,.18,'#f7b54c')
        m.box(*P(s-.1,r,.62),.17,.17,.4,'#324848');m.box(*P(s+.52,r,.41),.1,.1,.72,'#354449')
    m.emit('viaduct','紫荆桥 · 双侧自行车棚',x=444,y=-586.4,key='zijing',kind='跨线桥')

def highway(G,Mesh,height,surface,union,extent):
    deck=Mesh();support=Mesh();paint=Mesh();cars=Mesh();under=Mesh();rv=random.Random(42)
    ways=G['transport']; eps=.51
    roadset=ways+G['roads']+G['streets']
    laneIndex=sh.STRtree([g.buffer(d['width_m']*.5,quad_segs=2) for g,d in roadset])
    def no_lane(x,y,z,own):
        p=Point(x,y)
        for j in laneIndex.query(p.buffer(1.82),predicate='intersects'):
            other,data=roadset[j]
            if own is other:continue
            if j>=len(ways) or not data['bridge']:return False
            if baseZ(other,data,other.project(p))<z+2.4:return False
        return True
    def baseZ(g,d,s):
        x,y,_,_=basis(g,s);u=g.length-s;i=d['osm_id'];lev=d['layer']
        z=height(x,y)+.52
        if not d['bridge']:return z
        def join_ground(elevation):return z+(elevation-z)*ease(min(s,u)/22)
        if i in ('123630316','442159759'):
            return 16.86+.0041*(x-257)+2.1*sin(pi*s/g.length)
        elif i=='205488201':
            return join_ground(6.02+12.65*ease(s/130)-.52*ease((s-191)/100))
        elif i=='123630274':return 16.65-4.4*ease(s/127)-6.8*ease((s-168)/145)
        elif i in ('123630289','256587002'):
            return join_ground(6.65+4.9*ease((y+192)/118)-8*ease((y-130)/124))
        elif i in ('123630271','123630299'):
            return z+(5.52+1.5*ease((y-463)/58)-4.3*ease((y-573)/190)-z)*ease((y-461)/22)
        elif i in ('442162171','442162173'):
            return z+9.6*min(ease(s/77),ease(u/77))
        elif i in ('442163183','442163184'):
            return z+10.4*ease((y-454)/68)
        elif i=='196816734':
            return 15.7+3.55*ease(s/120)-(19.25-height(*g.coords[-1])-.52)*ease((s-224)/(g.length-224))
        elif i=='123630276':
            return 15.7-2.8*ease((s-75)/(g.length-75))
        elif i=='645864182':
            return 12.9+(height(*g.coords[-1])+.52-12.9)*ease(s/g.length)
        elif i=='1557640946':
            a=height(*g.coords[0])+.52
            return a+(15.7-a)*ease(s/g.length)
        elif i=='205491392':return z+10.65*min(ease(s/65),ease(u/62))
        elif i=='205488214':return z+5.5*min(ease(s/65),ease(u/65))
        return z+max(1,lev)*7.1*min(ease(s/min(76,g.length*.38)),ease(u/min(76,g.length*.38)))
    footprints=[]
    for g,d in ways:
        if d['kind']=='zijing':continue
        w=d['width_m']*.5
        if not d['bridge']:footprints.append(g.buffer(w,quad_segs=3))
    pave=union(footprints).intersection(extent)
    surface(under,pave.buffer(.55,quad_segs=2).intersection(extent),.47,'#ded5bd')
    surface(under,pave,.52,'#6c7b80')
    under.emit('viaduct','华南快速及环城高速 · 地面段与辅道')
    for g,d in ways:
        if d['kind']=='zijing':continue
        L=g.length;w=d['width_m']*.5
        n=round(d['lanes']);vi=d['bridge'];main=d['kind']=='motorway'
        def point(s,b,h=0):
            x,y,c,u=basis(g,s)
            X=x-u*b;Y=y+c*b
            if not vi:return (X,Y,height(X,Y)+eps+.015+h)
            cent=baseZ(g,d,s);near=min(s,L-s)
            diff=(height(X,Y)-height(x,y))*(1-ease(near/20))
            return X,Y,max(cent+diff,height(X,Y)+.475)+h
        ticks=np.linspace(0,L,max(2,math.ceil(L/4)+1));last=None
        for s in ticks:
            x,y,c,u=basis(g,s)
            z=baseZ(g,d,s)
            def P(r,h=0):
                X=x-u*r;Y=y+c*r
                if not vi:return (X,Y,height(X,Y)+.526+h)
                f=1-ease(min(s,L-s)/20)
                return (X,Y,max(z+f*(height(X,Y)-height(x,y)),height(X,Y)+.48)+h)
            q=[]
            def pair(r1,h1,r2,h2,col,obj):
                q.append((P(r1,h1),P(r2,h2),col,obj))
            if vi:
                pair(-w,0,w,0,'#6c7b80',deck);pair(w,-1.28,-w,-1.28,'#a4a7a0',deck)
                for side in [-1,1]:
                    r=side*w
                    pair(r,-1.28,r,.69,'#e1d9c5',deck)
                    pair(r,.69,r-side*.32,.69,'#fff3d5',deck)
                    pair(r-side*.32,.69,r-side*.32,.0,'#c4c3b9',deck)
            if vi or main:
                for side in [-1,1]:
                    r=side*(w-.54)
                    pair(r-.10,.07,r+.10,.07,'#f7edcf' if side<0 else '#e9bc64',paint)
            if last:
                for a,b in zip(last,q):a[3].face([a[0],b[0],b[1],a[1]],a[2])
            last=q
        if vi:
            # End caps, transverse crossheads and columns.
            for s in [0,L]:deck.face([point(s,-w),point(s,w),point(s,w,-1.28),point(s,-w,-1.28)],'#c3bfae')
            for s in np.arange(14,L-9,29):
                x,y,z=point(s,0);t=atan2(*basis(g,s)[2:][::-1]);low=height(x,y)-.68
                if z-low<3.6 or not no_lane(x,y,z,g):continue
                support.box(x,y,low,1.88,min(3,w*.8),z-low-1.6,'#c9c6b9',t)
                support.box(x,y,z-2.3,2.2,1.44*w,1.22,'#e2dcca',t)
        for j in range(1,n):
            r=w*(2*j/n-1)
            for s in np.arange(1.5,L-3.75,10.6):
                paint.face([point(v,R,.088) for v,R in [(s,r-.117),(s+3.55,r-.117),(s+3.55,r+.117),(s,r+.117)]],'#fff6d8')
        if n>0 and d['highway']!='cycleway':
            for s in np.arange(rv.uniform(10,33),L-5,rv.uniform(36,54) if main else 77):
                lane=rv.randint(0,n-1)
                r=w*((lane+.5)*2/n-1)
                x,y,z=point(s,r,.066);t=atan2(*basis(g,s)[2:][::-1])
                slope=(point(s+1,r)[2]-point(s-1,r)[2])/2
                vehicle(cars,(x,y,z,t,slope),rv.choice(['#e6e6dd','#fff4db','#426275','#e1d5bd','#c76143','#537d80','#edeedc']),main and rv.random()<.085)
    deck.emit('viaduct','华南快速 · 高架桥面及互通匝道')
    support.emit('viaduct','高架桥墩与盖梁')
    paint.emit('viaduct','快速路标线')
    cars.emit('viaduct','快速路车辆 · 比例示意')
    zijing(Mesh,height)
