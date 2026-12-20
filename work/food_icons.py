"""Two dining landmarks from OSM footprints. Local UTM metres, X east, Y north.

One-storey hall with a three-part hipped roof and six herb displays
https://scau.edu.cn/2025/1216/c1300a424798/page.htm
Three occupied dining levels at Xiyuan
https://www.scau.edu.cn/2026/0101/c17646a426088/page.htm
Architectural detail and garden layout are illustrative.
"""
from math import atan2, sin, cos, hypot, pi
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

CREAM = '#f6e5c4'
STONE = '#dbc9ac'
BRICK = '#b85c40'
INK = '#36585d'
JADE = '#247361'
TEAL = '#378576'
GOLD = '#d6aa56'


def _dairy(m, points):
    g = Polygon(points)
    q = list(g.minimum_rotated_rectangle.exterior.coords)
    a,b = max(zip(q,q[1:]),key=lambda e:hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    if a[0]>b[0]: a,b=b,a
    angle=atan2(b[1]-a[1],b[0]-a[0])
    c,s=cos(angle),sin(angle)
    cx,cy=g.centroid.coords[0]
    def point(x,y,z):
        return (cx+x*c-y*s,cy+y*c+x*s,z)
    def block(x,y,z,dx,dy,dz,col):
        m.box(*point(x,y,z),dx,dy,dz,col,angle)
    # The listed footprint is 508.6 sq. m. The OSM outline follows the eaves.
    m.prism(g,0,.23,STONE)
    block(0,0,.23,48.6,11.05,.43,'#a88a70')
    block(0,0,.66,48,10.6,4.23,BRICK)
    block(0,0,4.64,48.6,11.25,.32,'#8c4531')
    block(0,0,4.94,50.4,12.0,.15,CREAM)
    block(0,0,5.09,50.8,12.4,.21,'#683e2b')
    for side in (-1,1):
        for j in range(-6,7):
            door=j==0
            x=j*3.69
            y=side*5.3
            lo=.68 if door else 1.32
            width=3.14 if door else 2.12
            # Recessed coloured glass with dark mullions and a stone sill.
            block(x,y+side*.045,lo-.09,width+.24,.1,4.31-lo,CREAM)
            block(x,y+side*.114,lo,width,.06,4.09-lo,INK)
            for k in range(3):
                u=x+(k-1)*width/3
                block(u,y+side*.153,lo+.05,width/3-.07,.04,3.52-lo,'#658e8b' if k==1 else '#517c80')
                block(u,y+side*.153,3.67,width/3-.07,.04,.31,(GOLD,TEAL,'#dc9268')[k])
            if not door:
                block(x,y+side*.17,1.08,2.54,.44,.16,STONE)
            for dx in (-1.5,1.5):
                block(x+dx,y+side*.22,4.42,.28,.6,.53,'#854634')
        for j in range(14):
            x=(j-6.5)*3.69
            block(x,side*5.36,.58,.4,.5,3.95,'#a54f39')
            block(x,side*5.4,4.38,.53,.62,.23,CREAM)
        # Side windows and low entrance risers.
        for j in (-1,0,1):
            block(side*24.04,j*3.32,1.25,.16,2.03,2.88,CREAM)
            block(side*24.14,j*3.32,1.35,.08,1.85,2.66,INK)
            block(side*24.19,j*3.32,1.35,.09,.073,2.66,STONE)
        for j in range(4):
            block(0,side*(6.07+.37*j),-.16,5.4,.4,.83-.15*j,STONE)
        for x in (-2.05,2.05):
            block(x,side*6.01,.52,.34,.34,3.79,CREAM)
            block(x,side*6.01,.47,.52,.52,.55,STONE)
        block(0,side*6.02,4.26,5.25,1.78,.21,TEAL)
        block(0,side*6.93,4.22,5.36,.17,.11,GOLD)
    def roof(mid,w,depth,z,top):
        # Bowed slopes with a slight kick at each corner.
        ridge=w-depth*.8
        block(mid,0,z-.19,2*w-.10,depth*2-.1,.19,'#5d4930')
        ends=[point(mid-ridge,0,top),point(mid+ridge,0,top)]
        for side in (-1,1):
            prev=None
            for u in (0,.38,.71,1.):
                half=w+(ridge-w)*u
                row=[point(mid+half*i,side*depth*(1-u),z+(top-z)*(.45*u+.55*u*u)+.32*(1-u)**4*abs(i)**8) for i in (-1,-.8,0,.8,1)]
                if prev:
                    for k in range(4):
                        v=[prev[k],prev[k+1],row[k+1],row[k]]
                        m.face(v if side<0 else v[::-1],JADE)
                else:
                    for k in range(4):
                        v=[prevpt[:2]+(z-.18,) for prevpt in row[k:k+2]]+[row[k+1],row[k]]
                        m.face(v if side<0 else v[::-1],TEAL)
                prev=row
            # The hip edges share the same bowed profile as the long faces.
            tip=ends[int(side>0)]
            prev=None
            for u in (0,.38,.71,1.):
                half=w+(ridge-w)*u
                row=[point(mid+side*half,k*depth*(1-u),z+(top-z)*(.45*u+.55*u*u)+.32*(1-u)**4*abs(k)**8) for k in (-1,0,1)]
                for k in range(2):
                    if prev is None:
                        verts=[v[:2]+(z-.18,) for v in row[k:k+2]]+[row[k+1],row[k]]
                    elif u==1:
                        verts=[prev[k],prev[k+1],tip]
                    else:
                        verts=[prev[k],prev[k+1],row[k+1],row[k]]
                    m.face(verts if side>0 else verts[::-1],TEAL)
                if prev:
                    for k in (0,2):
                        a,b=prev[k],row[k]
                        def cap(p,sign):
                            return (p[0]+sign*c*.073,p[1]+sign*s*.073,p[2]+.067)
                        m.face([cap(a,-1),cap(a,1),cap(b,1),cap(b,-1)],'#9ca05c')
                prev=row
            block(mid+side*ridge,0,top-.04,.28,.28,.33,GOLD)
        block(mid,0,top-.08,ridge*2+.24,.28,.24,'#295d50')
        block(mid,0,top+.16,ridge*2+.28,.21,.06,'#a7ae68')
    for i in (-1,1):roof(16.05*i,9.88,6.50,5.26,8.17)
    block(0,0,5.24,15.96,12.4,.61,BRICK)
    block(0,0,5.77,16.41,12.69,.18,CREAM)
    roof(0,8.67,6.90,5.88,8.71)


def _xiyuan(m,points):
    g=orient(Polygon(points))
    m.prism(g,0,.4,'#a48a6d')
    m.prism(g,.4,11.57,'#d39b70')
    for z in (3.77,7.64,11.51):
        m.prism(g.buffer(.52,join_style=2),z,z+.34,CREAM)
    m.prism(g.buffer(-.48,join_style=2),11.85,12.,'#b4b0a2')
    q=list(g.exterior.coords)
    for p,r in zip(q,q[1:]):
        dx,dy=r[0]-p[0],r[1]-p[1]
        length=hypot(dx,dy)
        if length<3.:continue
        theta=atan2(dy,dx)
        ux,uy=dx/length,dy/length
        def pt(k,v,z):
            return (p[0]+ux*k+uy*v,p[1]+uy*k-ux*v,z)
        def panel(k,w,off,base,h,col):
            m.face([pt(k,off,base),pt(k+w,off,base),pt(k+w,off,base+h),pt(k,off,base+h)],col)
        # West and service elevations are more opaque. Open full-height glazing
        # on the three public levels faces the lakeside walk.
        solid=(uy<-.4 or ux<-.7)
        count=max(1,round(length/4.6));step=length/count
        for j in range(3):
            floor=.35+j*3.87
            sill=.8 if solid else .12
            for k in range(count):
                a=k*step+(.45 if solid else .13)
                w=step-(.90 if solid else .26)
                panel(a,w,.04,floor+sill,3.10-sill,('#546f79','#739799','#597a82')[(k+j)%3])
                panel(a+w/2-.035,.07,.064,floor+sill,3.10-sill,CREAM)
                panel(a,w,.066,floor+2.63,.07,CREAM)
            if not solid:panel(.12,length-.24,.05,floor+3.14,.19,'#954d38')
        for k in range(count):
            m.box(*pt(k*step+.09,.12,.2),.21,.32,11.35,'#efe4cf' if not solid else BRICK,theta)
        if not solid and length>10:
            m.box(*pt(length/2,1.12,3.50),length-.18,2.23,.22,'#e7daca',theta)
            m.box(*pt(length/2,2.18,3.50),length,.15,.3,'#ae6c44',theta)
            for k in range(count):
                m.box(*pt(k*step+.37,1.84,0),.16,.16,3.5,STONE,theta)
    # Rooftop plant and north-light strips are schematic.
    for j in range(4):
        x=-1189+8*j
        m.box(x,329,12,3,47,.17,CREAM,.074)
        m.box(x,329,12.17,2.48,46.43,.09,'#809e9b',.074)
        for k in range(-5,6):
            m.box(x-.31*k,329+4.13*k,12.26,2.58,.1,.04,CREAM,.074)
    for x,y in ((-1145,318),(-1153,332),(-1194,362)):
        m.box(x,y,12,6,4,1.01,'#bcac92',.074)
        m.box(x,y,13.01,6.3,4.35,.18,CREAM,.074)


def build(m,id,points):
    if id=='317102401':_xiyuan(m,points)
    elif id=='360207032':_dairy(m,points)
    else:return False
    return True


def clearings():
    return [(x,-463,7.3) for x in (-615,-608,-601,-588,-581,-574)]+[
        (-1185,283,7),(-1176,284,7),(-1145,284,6),(-1137,285,6)]


def scenery(Mesh,height,G):
    beds=Mesh()
    # Keep sight lines to the entrance and the central north-south footpath.
    for x in (-615,-608,-601,-588,-581,-574):
        y=-466.47+.026*(x+594)
        z=height(x,y)
        beds.box(x,y,z-.23,6.37,3.46,.61,BRICK,.026)
        beds.box(x,y,z+.38,6,3.1,.055,'#7a7244',.026)
        for i in range(10):
            for j in range(3):
                u=x-2.64+i*.59
                v=y-.95+j*.95+.026*(u-x)
                beds.box(u,v,z+.42,.59,.93,.21+.073*((i+j)%3),('#8aa14f','#709346','#5e8549')[(i+2*j)%3],.026)
                if (i+j)%2:
                    beds.box(u,v,z+.67,.38,.38,.13,('#feb962','#ed9aad','#e6e0c5','#c690b3')[int(x+i+j)%4],.13)
        beds.box(x+2.42,y+1.57,z+.25,.07,.075,.72,'#73523d')
        beds.box(x+2.42,y+1.57,z+.95,.57,.092,.30,CREAM)
    for x in (-608.28,-581.2):
        y=-462.37+.026*(x+594)
        z=height(x,y)
        beds.box(x,y,z-.15,20.4,2.69,.48,'#927248',.026)
        beds.box(x,y,z+.33,20.1,2.49,.05,'#748d63',.026)
        for j in range(40):
            u=x-9.74+j*.50
            v=y+(u-x)*.026
            h=.36+.018*(j%5)
            beds.box(u,v,z+.38,.31,2.26,h,('#d2bd5b','#b8ae45','#9fa33d')[j%3],.026)
            beds.box(u,v,z+.38+h,.23,2.12,.065,'#dfc764',.026)
    # Brick wall with silhouettes of former glass milk bottles in shallow relief.
    x,y=-577.90,-458.53
    z=height(x,y)
    beds.box(x,y,z-.17,7.26,.29,1.75,BRICK,.026)
    beds.box(x,y,z+1.58,7.42,.37,.12,CREAM,.026)
    for i in range(8):
        u=x-2.9+i*.84
        v=y+(u-x)*.026-.15
        beds.box(u,v,z+.57,.34,.09,.50,CREAM,.026)
        beds.box(u,v,z+1.07,.22,.09,.18,CREAM,.026)
        beds.box(u,v,z+1.25,.25,.10,.07,TEAL,.026)
    tables=Mesh()
    for x,y in [(-1189,281),(-1184,281),(-1179,282),(-1189,286),(-1184,286),(-1179,287),(-1144,283),(-1139,284)]:
        z=height(x,y)+.16
        tables.box(x,y,z-.49,4.90,4.8,.78,'#c9aa80')
        tables.box(x,y,z+.29,.16,.16,.68,INK)
        tables.box(x,y,z+.97,1.48,1.48,.10,CREAM)
        for side in (-1,1):
            tables.box(x+side,y,z+.29,.12,.94,.44,INK)
            tables.box(x+side,y,z+.73,.38,1.41,.10,'#a86c42')
        tables.box(x,y,z+1.07,.064,.064,1.88,INK)
        for i in range(8):
            a,b=pi*i/4,pi*(i+1)/4
            tables.face([(x+1.67*cos(a),y+1.67*sin(a),z+2.5),(x+1.67*cos(b),y+1.67*sin(b),z+2.5),(x,y,z+2.96)],CREAM if i%2 else JADE)
    return [(beds,'酸奶文化馆 · 航天稻田与六气本草花境'),(tables,'西园 · 露台与遮阳伞')]
