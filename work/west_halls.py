"""Three Wushan canteens, built in local metres and transformed to the OSM plan.
Front elevations and roof terraces interpreted from SCAU campus photo features:
https://www.sohu.com/a/414725897_761718
https://www.sohu.com/a/332322695_750868
https://www.thepaper.cn/newsDetail_forward_19891968
Non-visible elevations, roof plant, depths and all floor levels are estimates.
"""
from math import sin,cos,pi,hypot,atan2,ceil
from shapely.geometry import Polygon,LineString,Point
from shapely.geometry.polygon import orient
import shapely as sh

BONE='#f6eedc'
TILE='#ebe8dd'
FROST='#d5ddd9'
MORTAR='#b9b49f'
PLINTH='#918875'
ALUM='#a1adb0'
RAIL='#58676d'
GLASS=['#577581','#486470','#527382','#5a808c','#73929c']
MIRROR=['#60909e','#78a1ab','#90b7bf','#86abb6','#9abfc7']
DARK='#344c55'
BRICK='#bc705a'
PEACH='#d78d74'
STEEL='#54727a'
DULLED='#80918e'
GOLD='#f4c154'
LEAF='#4e8355'
WOOD='#b38156'
SLATE='#65777c'
FIRE='#c9432f'
CYAN='#468eb9'

def close(q):
    return zip(q,q[1:]+q[:1])

def arc(x,y,r,a=0,b=2*pi,n=20):
    return [(x+r*cos(a+(b-a)*i/n),y+r*sin(a+(b-a)*i/n)) for i in range(n+1)]

class Plane:
    """Local storefront coordinates. Positive y recedes from the observer."""
    def __init__(self,m,x,y,a):
        self.m=m; self.a=a; self.c=cos(a);self.s=sin(a)
        self.x=x;self.y=y
    def at(self,x,y,z):
        return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c,z)
    def plane(self,x,y,a=0):
        return Plane(self.m,*self.at(x,y,0)[:2],self.a+a)
    def edge(self,p,r):
        return self.plane(*p,atan2(r[1]-p[1],r[0]-p[0])),hypot(p[0]-r[0],p[1]-r[1])
    def box(self,x,y,z,w,d,h,col,a=0):
        self.m.box(*self.at(x,y,z),w,d,h,col,self.a+a)
    def face(self,pts,col):
        self.m.face([self.at(*p) for p in pts],col)
    def panel(self,x,y,z,w,h,col):
        self.face([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],col)
    def prism(self,q,z,h,col):
        self.m.prism(Polygon([self.at(x,y,0)[:2] for x,y in q]),z,z+h,col)
    def cyl(self,x,y,z,r,h,col,n=12):
        self.prism(arc(x,y,r,n=n)[:-1],z,h,col)
    def railbar(self,a,b,w,col):
        # Oriented rectangular strut with square end caps.
        u,v,z=a;x,y,h=b
        ang=atan2(y-v,x-u)
        r=.5*w
        da=r*sin(ang);db=-r*cos(ang)
        A=[(u+da,v+db,z-r),(x+da,y+db,h-r),(x-da,y-db,h-r),(u-da,v-db,z-r)]
        B=[(a,b,c+w) for a,b,c in A]
        self.face(A[::-1],col);self.face(B,col)
        for j in range(4):self.face([A[j-1],A[j],B[j],B[j-1]],col)
    def rails(self,w,z,y=0,slope=0,h=1.08):
        n=max(1,ceil(w/1.91))
        for i in range(n+1):
            x=i*w/n
            self.box(x,y,z+x*slope,.062,.062,h,RAIL)
        for v in [.28,.53,.78,1]:
            self.railbar((0,y,z+v*h),(w,y,z+v*h+slope*w),.077 if v==1 else .036,RAIL)
    def stair(self,w,count,run,z,rise,hand=True,col=MORTAR):
        for j in range(count):
            self.box(w*.5,(j+.5)*run/count,z-.18,w,run/count+.002,.18+rise*(j+1)/count,col)
            self.box(w*.5,j*run/count,z+rise*(j+1)/count-.064,w,.076,.064,TILE)
        if hand:
            for i in (0,w):self.plane(i,0,pi/2).rails(run,z+rise/count,slope=rise/run)
    def glass(self,w,z,h,n,k=2,y=-.03,off=0,pal=GLASS,frm=FROST,t=.055):
        self.panel(-.01,y,z,w+.02,h,frm)
        for i in range(n):
            for j in range(k):
                self.panel(i*w/n+t*.5,y-.02,z+j*h/k+t*.5,w/n-t,h/k-t,pal[(i*2+j+off)%len(pal)])
    def screen(self,w,z,h,y):
        self.panel(0,y,z,w,h,RAIL)
        for j in range(ceil(h/.23)):
            self.panel(.01,y-.03,z+j*.23,w-.02,.046,ALUM)

# Hand-drawn centrelines for the raised brass name characters.
STROKES={
'西':[
 [(0,8.9),(10,8.9)],[(1,0),(1,6.55),(9,6.55),(9,0)],[(1,.55),(9,.55)],
 [(3.8,8.9),(3.8,5.4),(3.32,3.51),(2.06,2.26)],[(6.1,8.9),(6.1,3.82),(6.36,3.15),(8,3.15)]],
'园':[
 [(.65,.1),(.65,9.35),(9.35,9.35),(9.35,.1)],[(.65,.58),(9.35,.58)],[(3,7.55),(7,7.55)],
 [(2.35,5.69),(7.65,5.69)],[(4.1,5.65),(3.82,3.47),(2.32,2.08)],[(5.8,5.6),(5.8,2.53),(6.1,2.18),(7.5,2.18),(7.86,3.06)]],
'芷':[
 [(.5,8.36),(9.5,8.36)],[(3.1,9.7),(3.1,7.12)],[(7,9.7),(7,7.12)],
 [(5.6,6.39),(5.6,.55)],[(5.6,4.42),(8.98,4.42)],[(2.13,4.87),(2.13,.55)],[(.4,.55),(9.6,.55)]],
'绿':[
 [(2.18,9.5),(.43,6.26),(2.29,6.5)],[(3.16,7.91),(.25,3.36),(3.28,4.03)],[(.4,1.08),(3.06,2.09)],
 [(4.05,8.96),(8.62,8.96),(8.22,5.34)],[(4.47,7.27),(8.27,7.27)],[(3.42,5.34),(9.79,5.34)],
 [(6.53,5.22),(6.53,.37),(5.2,.37)],[(4.04,4.16),(5.12,3.02)],[(3.5,.76),(6.26,2.56)],
 [(9.19,4.55),(7.45,3.04)],[(6.64,4.3),(7.44,2.55),(9.82,.77)]],
'榕':[
 [(.1,6.85),(3.01,6.85)],[(1.65,9.64),(1.65,.22)],[(1.57,6.2),(.17,3.05)],[(1.74,5.36),(2.93,4.03)],
 [(5.94,9.67),(6.41,8.76)],[(3.59,7.31),(3.59,8.5),(9.42,8.5),(9.42,7.24)],
 [(5.36,7.33),(3.57,5.93)],[(7.24,7.23),(9.35,5.99)],[(3.21,3.6),(5.28,4.96),(6.39,6.19),(7.66,4.85),(9.89,3.48)],
 [(4.31,.09),(4.31,3.47),(8.54,3.47),(8.54,.09)],[(4.38,.56),(8.42,.56)]]
}

def letter(f,s,size,y,z,sp=None):
    sp=sp or size*1.38
    for ix,ch in enumerate(s):
        c=(ix-(len(s)-1)*.5)*sp
        body=sh.union_all([LineString(path).buffer(.46 if ch in '园西芷' else .34,quad_segs=2,join_style=2) for path in STROKES[ch]])
        def pt(x,v,dy):return (c+(x-5)*size/10,y+dy,z+v*size/10)
        for p in sh.get_parts(body):
            for t in sh.get_parts(sh.constrained_delaunay_triangles(p)):
                q=list(orient(t).exterior.coords)[:-1]
                f.face([pt(x,v,-.08) for x,v in q],GOLD)
                f.face([pt(x,v,.03) for x,v in q[::-1]],'#977439')
            for ring in [p.exterior,*p.interiors]:
                pts=list(ring.coords)
                for a,b in zip(pts,pts[1:]):
                    f.face([pt(*a,.03),pt(*b,.03),pt(*b,-.08),pt(*a,-.08)],'#946931')

def roofplant(f,x,y,z,n=2):
    for j in range(n):
        X=x+2.88*j
        f.box(X,y,z,2.31,3.75,.24,PLINTH)
        f.box(X,y,z+.24,2.16,3.6,1.05,FROST)
        for i in (-.82,.82):
            f.cyl(X,y+i,z+1.285,.68,.05,RAIL,12)
            f.cyl(X,y+i,z+1.335,.21,.05,ALUM,8)
            for k in range(3):f.box(X,y+i,z+1.334,1.3,.062,.021,ALUM,k*pi/3)
        for side in (-1,1):f.plane(X+side*1.09,y-1.45*side,side*pi/2).screen(2.9,z+.4,.73,-.012)

def umbrella(f,x,y,z,col=BRICK):
    f.box(x,y,z,.084,.084,2.64,RAIL)
    f.box(x,y,z+.77,1.54,1.32,.09,WOOD)
    for i in (-1,1):
        f.box(x+i*.99,y,z,.12,.92,.45,RAIL)
        f.box(x+i*.99,y,z+.43,.39,1.43,.12,WOOD)
    for i in range(10):
        a=i*pi*.2;b=a+pi*.2
        f.face([(x+1.7*cos(a),y+1.7*sin(a),z+2.27),(x+1.7*cos(b),y+1.7*sin(b),z+2.27),(x,y,z+2.67)],col if i%2 else BONE)

def lvrong(f):
    # Tangent of the corner entry lies between the west and oblique north facade.
    a,b=(-9.04,28.94),(-16.21,24.13)
    u,v=(-4,25.8),(-18.7,18.74)
    wing=[(-18.7,-24.7),(20.1,-24.7),(20.1,16.4),u,v]
    tower=[u,a,b,v,(-12,13),(-.7,20.1)]
    f.prism(wing,-.45,.98,PLINTH)
    f.prism(wing,.53,16.62,BRICK)
    f.prism(tower,-.25,.78,PLINTH)
    f.prism(tower,4.51,14.7,BRICK)
    # Slender stone surrounds and low green slate cornice on top of red tilework.
    for poly,z in [(wing,17.15),(tower,19.21)]:
        g=Polygon(poly)
        for offset,top,h,tone in [(.35,z-.22,.24,BONE),(.89,z,.19,TILE),(.9,z+.19,.15,'#568277'),(.66,z+.34,.08,'#60867e')]:
            f.prism(list(g.buffer(offset,join_style=2).exterior.coords)[:-1],top,h,tone)
        for p,r in close(poly):
            e,L=f.edge(p,r)
            e.box(L/2,-.74,z+.32,L+.56,.32,.13,DARK)
            for j in range(round(L/.5)):
                e.box(j*.5+.2,-.76,z+.37,.12,.39,.1,'#6e9182')
    # Main wall bays. Dark ventilation grilles alternate with the casements.
    for k,(p,r) in enumerate(close(wing)):
        e,L=f.edge(p,r)
        if k==3:
            e.glass(L,.55,3.5,8,2,-.1,frm=RAIL)
            e.panel(0,-.15,3.52,L,.74,'#964238')
            continue
        qty=round(L/5.15); w=L/qty
        for z in [4.38,8.62,12.86,16.98]:
            e.box(L/2,-.1,z,L+.42,.55,.33,TILE)
            e.panel(0,-.39,z-.09,L,.09,MORTAR)
        for j in range(qty):
            X=j*w
            e.plane(X+.2,0).glass(w-.4,.76,3.1,4,3,-.04,j,GLASS,ALUM,.074)
            e.plane(X+.14,0).screen(w-.28,4.01,.29,-.04)
            for level in range(3):
                z=4.78+4.19*level
                wide=(j%2==0 or k in (0,1))
                slab=e.plane(X+.25,0)
                width=w-.5 if wide else w-1.33
                slab.glass(width,z,3.12,4,2,-.044,j+level,GLASS,DARK,.075)
                slab.box(width/2,-.105,z+2.29,width,.096,.084,ALUM)
                if not wide:slab.plane(width+.18,0).screen(.68,z,3.5,-.075)
                if (j+2*level)%4 and k in [2,4]:
                    side=1 if (level+j)%2 else -1
                    pivot=.02 if side==1 else width-.02
                    leaf=slab.plane(pivot,-.1,side*(-.85))
                    leaf.box(side*width/8,0,z+.24,width/4,.073,1.92,DARK)
                    leaf.panel(min(.04,-width/4+.05) if side<0 else .04,-.054,z+.31,width/4-.08,1.78,'#58868f')
                if level==0:
                    slab.box(width/2,-.11,z+3.18,width,.19,.46,'#dfc7a2')
                    for m in range(4):slab.panel(width*(m+.1)/4,-.224,z+3.3,width*.20,.18,'#c4a886')
            e.box(X+.018,-.07,4.68,.37,.29,12.29,'#b26553')
    # Beyond these piers the recessed shopping arcade remains visible.
    for pt in [a,b,u,v]:f.box(*pt,.51,.83,.83,4.15,BRICK)
    for p,r in [(u,a),(a,b),(b,v)]:
        e,L=f.edge(p,r)
        e.box(L/2,-.78,4.48,L+.83,1.82,.126,'#a9c4c0')
        e.box(L/2,-1.66,4.43,L+.85,.115,.17,RAIL)
        for j in range(9):
            e.box(j*L/8,-.84,4.34,.074,1.72,.15,RAIL)
        e.box(L/2,-.055,17.22,L+.28,.17,.15,BONE)
        e.plane(.84,0).glass(L-1.68,17.57,1.05,3,1,-.042,frm=DARK)
        if p!=a:
            for j in range(3):
                for i in range(3):
                    e.plane((i+.5)*L/3-.44,0).glass(.88,5.06+j*4.13,2.99,1,2,-.04,i+j,GLASS,DARK)
    gate,L=f.edge(a,b)
    gate.plane(0,-2.03).stair(L,4,2.08,0,.53,False)
    gate=gate.plane(L/2,0)
    for x in (-3.1,0,3.1):
        gate.box(x,-1.12,4.55,.078,.09,.82,RAIL)
    letter(gate,'绿榕园',1.06,-1.2,4.7,3.10)
    # Eight horizontal mullions and three spokes in the half-round arch.
    radius=2.65; lower=4.73; spring=14.23
    gate.plane(-radius,0).glass(2*radius,lower,spring-lower,4,8,-.045,2,MIRROR,DARK,.064)
    rim=arc(0,spring,radius,0,pi,24)
    for j,(p,r) in enumerate(zip(rim,rim[1:])):
        gate.face([(0,-.052,spring),(p[0],-.052,p[1]),(r[0],-.052,r[1])],MIRROR[3 if j<12 else 4])
        for rr in (1,.5):
            def q(x,z,off):return (x*off,-.087,spring+(z-spring)*off)
            gate.face([q(*p,rr),q(*r,rr),q(*r,rr-.027),q(*p,rr-.027)],DARK)
        if j in (6,12,18):
            gate.face([(0,-.087,spring),(*[p[0]-.034,-.087,p[1]],),(p[0]+.034,-.087,p[1])],DARK)
    gate.panel(-radius,-.089,spring-.024,radius*2,.074,DARK)
    for side in (-1,1):
        for j in range(8):
            a=pi*j/4;b=pi*(j+1)/4
            gate.face([(side*2.49,-.078,16.6),(side*2.49+.21*cos(a),-.078,16.6+.21*sin(a)),(side*2.49+.21*cos(b),-.078,16.6+.21*sin(b))],RAIL)
    roofplant(f,3,-12,17.57,4)
    f.box(13,6,17.57,7,8,2.12,PEACH)
    f.box(13,6,19.69,7.5,8.5,.3,TILE)

def zhiyuan(f):
    # A glazed stair tower ties the two perpendicular elevations together.
    body=[(-25.12,-22.1),(6.3,-22.1),(6.3,-33.9),(43.85,-33.9),(43.85,16.25),(-25.12,16.25)]
    f.prism(body,-.24,.62,PLINTH)
    f.prism(body,.38,9.17,TILE)
    top=[(-25.12,2),(-17.3,2),(-17.3,-22.1),(6.3,-22.1),(6.3,-33.9),(43.85,-33.9),(43.85,16.25),(-25.12,16.25)]
    f.prism(top,9.55,4.35,TILE)
    for ring,z in [(body,9.45),(top,13.87)]:
        f.prism(list(Polygon(ring).buffer(.21,join_style=2).exterior.coords)[:-1],z,.22,FROST)
    f.prism(top,14.09,.16,'#c9c7b8')
    for k,(p,q) in enumerate(close(body)):
        ed,L=f.edge(p,q)
        service=k in (3,4)
        n=round(L/(5.15 if service else 4.25));w=L/n
        for j in range(n):
            x=w*j
            for level in range(3):
                if level==2 and k==5 and p[1]-x-w<2:continue
                if k==5 and -5<=p[1]-x<=6:continue
                width=w-(1.05 if service else .48)
                z=.39+4.57*level
                entry=(k in [0,1] and not level and abs(x-L/2)<8)
                e=ed.plane(x+(w-width)/2,0)
                sill=.07 if entry else .98 if service else .59
                e.glass(width,z+sill,3.85-sill,3,3,-.052,j+level,GLASS,ALUM,.066)
                for r in (0,1,2):
                    if entry or service or (j+level+r)%3==0:continue
                    # Tilted-out lower awning lights.
                    i=r*width/3+.07;b=i+width/3-.14;zc=z+1.68
                    e.face([(i,-.47,zc-.74),(b,-.47,zc-.74),(b,-.1,zc),(i,-.1,zc)],'#78939e')
                    e.box((i+b)/2,-.46,zc-.79,b-i,.08,.083,ALUM)
                if not service:ed.box(x+.03,-.09,z,.15,.21,4.55,FROST)
        if k!=5:
            ed.box(L/2,-.08,14.17,L,.27,.28,MORTAR)
    # Vertical south-side name tablet, stepped third floor dining balcony.
    f.box(-24.99,1.7,.09,.76,5.94,14.51,BONE)
    tablet=f.plane(-25.41,1.7,-pi/2)
    letter(tablet,'芷',1.65,0,8.22)
    letter(tablet,'园',1.65,0,5.37)
    west=f.plane(-25.19,-1.26,-pi/2)
    west.box(10.26,-.73,4.08,20.52,1.67,.24,ALUM)
    west.rails(19.66,9.71)
    for j in range(6):
        west.box(j*4,0,9.62,.23,.23,4.5,ALUM)
        west.box(j*4,3.93,14,.16,8.02,.17,DULLED)
    for y in (.05,2,4,6,7.92):
        west.box(10,y,13.93,20,.19,.27,STEEL)
    for j in range(3):
        umbrella(f,-21.36,-5-j*5.9,9.67,'#699282')
    # Side face visible behind the terrace.
    f.plane(-17.33,1.75,-pi/2).glass(23.4,9.91,3.61,15,2,-.05)
    f.box(-21.7,-25.3,.1,7.0,7.8,18.95,DARK)
    for x,y,t,l in [(-25.22,-21.4,-pi/2,7.82),(-25.22,-29.22,0,7.04),(-18.18,-29.22,pi/2,7.82),(-18.18,-21.38,pi,7.04)]:
        f.plane(x,y,t).glass(l,.36,18.64,5,14,-.035,1,MIRROR,DARK,.066)
    f.box(-17.4,-26.49,.41,6.85,5.61,16.84,CYAN)
    for j in range(15):
        f.box(-20.59+j*.46,-29.48,.49,.082,.41,16.32,'#79b6d3')
    f.box(-21.7,-25.3,19.02,7.1,7.96,.2,ALUM)
    # Broad public stair, landing, upper flight and white picture frame.
    f.plane(-18.74,-35.04).stair(31.2,7,2.65,0,1.12,False,col=PLINTH)
    f.box(-2.41,-27.21,.03,32.86,10.29,1.09,MORTAR)
    f.plane(-13.43,-32.37).stair(6.41,21,9.14,1.11,3.83)
    f.box(-4.02,-22.72,3.87,19.06,1.36,1.07,BONE)
    f.plane(-7.02,-23.45).rails(12.81,4.94)
    f.box(6,-31.31,1.12,1.58,5.72,9.22,BONE)
    f.box(13.1,-31.31,9.77,15.81,5.72,2.12,BONE)
    f.box(13.76,-33.98,1.16,12.22,.17,8.1,DARK)
    f.plane(7.71,-34.11).glass(12.12,1.17,7.93,8,6,-.06,1,MIRROR,ALUM,.1)
    # Freestanding louvered canopy with white concrete columns.
    for j in range(6):
        x=-13.37+j*6.51
        f.cyl(x,-31.03,1,.43,14.49,TILE,16)
        f.box(x,-27.64,15.32,.4,12.3,.59,TILE)
    for y in (-33.84,-21.47):
        f.box(2.91,y,15.31,33.07,.38,.64,BONE)
        f.box(2.91,y,15.92,33.29,.41,.14,STEEL)
    for j in range(65):
        f.box(-13.1+j*.5,-27.64,15.72,.14,12.36,.16,ALUM)
    for i,y in enumerate((-8,7)):
        roofplant(f,-6,y,14.25,4-i)
    f.box(32,7,14.25,8,12,2.07,BONE)
    f.box(32,7,16.32,8.6,12.57,.24,MORTAR)
    for x in (-21,21):
        f.box(x,-32.1,.01,5.67,3.99,1.47,TILE)
        f.box(x,-32.1,1.48,5.43,3.74,.5,LEAF)


    # East porch meets the south-east corner of the mapped footprint.
    f.box(-6.1,-36.6,-.38,37,3.55,.49,PLINTH)
    f.plane(-8.95,-22.28).glass(9.8,1.13,2.57,8,2,-.02,0,MIRROR,ALUM,.06)
    for j in range(10):
        f.box(-22.6+j*3.55,-36.7,.12,.065,3.41,.016,STEEL)

def xiyuan(f):
    # Cylindrical low wing follows the rounded lakeside end of the mapped plan.
    cx,cy=15.64,-14.62
    flank=[(-33,-37.1),(-6.5,-37.1),(11,-34),(28,3.8),(36,6.2),(2.93,42.3),(-1.4,42.3),(-1.4,45.84),(-7.7,45.84),(-7.7,50.27),(-24.2,50.27),(-24.2,54.4),(-33,54.4)]
    roof=[(-32.91,-36.9),(-27.19,-36.9),(-27.19,-16.6),(-8.34,-16.6),(-1.48,-5.5),(16,-1.8),(32,9.87),(2.93,42.3),(-1.4,42.3),(-1.4,45.84),(-7.7,45.84),(-7.7,50.27),(-24.2,50.27),(-24.2,54.4),(-32.91,54.4)]
    f.prism(flank,-.37,9.57,PEACH)
    f.prism(roof,9.2,4.68,'#d49479')
    f.prism(roof,13.88,.41,TILE)
    f.prism(list(Polygon(roof).buffer(-.4,join_style=2).exterior.coords)[:-1],14.29,.1,'#bbb7a5')
    for z in (4.24,8.79):
        f.prism(list(Polygon(flank).buffer(.26,join_style=2).exterior.coords)[:-1],z,.38,TILE)
    for z,g in [(.37,flank),(4.82,flank),(9.38,roof)]:
        for k,(p,r) in enumerate(close(g)):
            e,L=f.edge(p,r)
            if L<3.6:continue
            near=(z>9 and 1<=k<=5)
            n=max(1,round(L/5.24));w=L/n
            for j in range(n):
                if z<9 and (1<=k<=3):continue
                if k==0 and z<9:continue
                X=w*j
                gap=.12 if near else 1.17
                sill=.06 if near else .91
                e.plane(X+gap/2,0).glass(w-gap,z+sill,3.48-sill,3,2,-.044,j,GLASS,RAIL)
                if not near:
                    e.box(X+w/2,-.13,z+3.54,w-.79,.33,.14,TILE)
                    e.box(X+w/2,-.11,z+.76,w-.92,.33,.15,BONE)
                else:
                    e.box(X+w/2,-.83,z+3.81,w,1.81,.21,BONE)
            e.box(L/2,-.053,z+3.95,L,.18,.29,TILE)
    # Green canopy projects from the upper storey over the west outdoor gallery.
    f.box(-17.16,-26.78,9.19,20.08,20.48,.23,WOOD)
    for j in range(4):
        x=-26.73+6.58*j
        f.cyl(x,-36.83,0,.35,14.43,TILE)
        f.box(x,-25.71,14.25,.24,22.92,.32,'#296856')
    for j in range(8):
        y=-37.15+j*3.26
        f.box(-16.82,y,14.21,20.04,.18,.32,'#296856')
        if j<7:
            for k in range(6):
                f.box(-25.12+3.33*k,y+1.63,14.36,3.19,3.09,.083,['#648f7e','#508b74','#5a8577'][(j+k)%3])
    for k in range(9):
        f.box(-26.81+2.51*k,-25.6,14.32,.11,23.29,.22,'#305f55')
    for j in range(2):
        f.plane(-32.62,-37.12).glass(25.58,.55+4.5*j,3.5,15,3,-.034,j,GLASS,ALUM,.076)
    f.plane(-26.96,-37.12).rails(20,9.47)
    for x in [-23,-17,-11]:
        for y in [-32,-25,-20]:
            f.box(x,y,9.42,.14,.14,.74,STEEL)
            f.box(x,y,10.16,2.04,1.09,.115,WOOD)
            for side in [-1,1]:f.box(x,y+side*.89,9.42,1.92,.42,.46,MORTAR)
    base=arc(cx,cy,26.71,n=72)[:-1]
    f.prism(base,-.24,9.47,DARK)
    for z,h,r,c in [(-.2,.74,27.25,PLINTH),(3.92,.52,27.95,BONE),(4.44,.29,27.96,PEACH),(4.73,.32,28.0,TILE),
                    (8.18,.45,28.39,BONE),(8.63,1.15,28.21,TILE),(9.78,.47,28.22,PEACH),(10.25,.15,28.26,BONE)]:
        if z<5:f.prism(arc(cx,cy,r,n=72)[:-1],z,h,c)
        else:
            outside=arc(cx,cy,r,-2.31,.82,44)
            inside=arc(cx,cy,r-1.42,-2.31,.82,44)[::-1]
            f.prism(outside+inside,z,h,c)
    for j,(p,q) in enumerate(close(base)):
        if 9<=j<47:continue
        e,L=f.edge(p,q)
        e.glass(L,.53,3.38,2,3,-.055,j,GLASS,ALUM,.046)
        e.glass(L,5.05,3.17,2,3,-.055,3+j,GLASS,TILE,.06)
        if j%2==0:e.box(.05,-.1,.42,.154,.22,7.89,ALUM)
    # The lake is one level below the curved upper entrance. An external
    # stair ascends from the lakeside and meets a narrow elevated apron.
    p=arc(cx,cy,30.21,-.96,.53,25)+arc(cx,cy,26.39,-.96,.53,25)[::-1]
    f.prism(p,4.67,.35,MORTAR)
    for a,b in zip(p[:25],p[1:26]):
        e,L=f.edge(a,b)
        e.rails(L,5.02)
    for j in range(5):
        a=-.93+j*.35
        f.cyl(cx+29.01*cos(a),cy+29.01*sin(a),-.18,.33,4.94,PLINTH)
    entry=f.plane(cx,cy,pi/2-.59)
    entry.box(0,-26.3,4.97,8.7,1.72,3.74,TILE)
    entry.plane(-4.13,-27.26).glass(8.26,5.08,2.9,6,1,-.043,1,GLASS,BONE,.129)
    entry.box(0,-27.44,7.72,8.35,.24,.75,'#e8b739')
    for x in (-3.46,-2.34,-1.17,0,1.17,2.34,3.46):entry.panel(x-.27,-27.58,7.87,.53,.47,FIRE)
    for x in (-2.78,2.78):entry.cyl(x,-27.78,7.91,.28,.37,FIRE)
    letter(entry,'西园',1.18,-28.25,8.59,4.42)
    stair=f.plane(cx,cy,pi/2-.96).plane(-13.5,-30.6,-pi/2)
    # Local tangential ascent runs from the lakeside to the upper apron.
    stair.stair(4.94,30,13.56,0,5.02,col=MORTAR)
    # Radial pergola over terrace and the arc of the second-floor sign.
    rows=arc(cx,cy,28.4,-1.89,.65,30)
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        e,L=f.edge(a,b)
        e.box(L/2,0,12.8,L+.06,.48,.33,BONE)
        e.box(L/2,4.28,12.8,L+.06,.32,.33,TILE)
        e.box(.0,2.12,12.8,.46,4.49,.29,TILE)
        if k%4==0:
            x,y=a
            f.cyl(x,y,4.95,.266,7.92,'#d99079')
            for z in (5.3,6.04,7.71,8.1):f.cyl(x,y,z,.32,.09,TILE)
    # Outdoor third-level tables and lightweight ring shade, photographed at night.
    x,y=15.4,-21.6
    ring=arc(x,y,8.7,n=22)
    for j,(a,b) in enumerate(zip(ring,ring[1:])):
        if j in (4,5):continue
        c,d=[(x+(i-x)*.62,y+(k-y)*.62) for i,k in (a,b)]
        f.prism([a,b,d,c],12.14,.11,WOOD)
        f.box(*a,9.22,.081,.081,2.96,RAIL)
        f.box(*c,9.22,.081,.081,2.96,RAIL)
        if not j%2:
            i,k=(a[0]+c[0])*.5,(a[1]+c[1])*.5
            f.cyl(i,k,9.23,.072,.74,RAIL,6)
            f.cyl(i,k,9.97,.67,.09,'#a87147',8)
            for t in (0,pi):
                f.box(i+cos(t),k,9.23,.41,.46,.4,STEEL)
    f.cyl(x,y,9.23,.16,2.56,WOOD)
    for t in range(5):
        f.cyl(x+cos(t*1.28)*1.25,y+sin(t*1.28)*1.25,11.26+t*.16,1.18,1.16,['#5f9059','#78a366'][t%2],8)
    for x,y in [(2,-24),(1,-16),(30,-18),(27,-8)]:umbrella(f,x,y,9.23,'#397962')
    roofplant(f,-23,25,14.39,5)
    f.box(-21,13,14.39,9.11,6.85,1.47,PEACH)
    f.box(-21,13,15.86,9.52,7.26,.21,TILE)

HALLS={'317102401':(.07135,xiyuan),'317102400':(.026,lvrong),'205495147':(.0166,zhiyuan)}
def build(m,i,points):
    if str(i) not in HALLS:return False
    angle,make=HALLS[str(i)]
    g=Polygon(points)
    if str(i)=='205495147':
        # The pointed entrance sits along the eastern frontage, near Zijing Road.
        p=Plane(m,g.centroid.x,g.centroid.y,angle)
        make(p.plane(-8.79,-9.35,pi/2))
    else:make(Plane(m,g.centroid.x,g.centroid.y,angle))
    return True
