"""South gate, Taishan clock, gymnasium and library. Distances in metres, Z up."""
from math import atan2, cos, hypot, pi, sin

from shapely.affinity import affine_transform
from shapely.geometry import Polygon, box as rectangle
from shapely.geometry.polygon import orient


def _parts(g):
    if g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    return [x for x in g.geoms if x.geom_type == 'Polygon' and x.area > .02]


def _layer(m, shape, z0, z1, color):
    for p in _parts(shape):
        m.prism(orient(p), z0, z1, color)


def _rim(m, shape, z0, z1, color, overhang):
    _layer(m, shape.buffer(overhang, join_style=2, mitre_limit=2), z0, z1, color)


def _edges(p):
    coords = list(orient(p).exterior.coords)
    for (x,y),(u,v) in zip(coords, coords[1:]):
        length = hypot(u-x, v-y)
        if length < .01:
            continue
        angle = atan2(v-y, u-x)
        a, b = (u-x) / length, (v-y) / length
        def at(s, z, out=0., x=x, y=y, a=a, b=b):
            return x+a*s+b*out, y+b*s-a*out, z
        yield length, angle, at


def _panel(m, at, x0, x1, z0, z1, out, color):
    m.face([at(x0,z0,out), at(x1,z0,out), at(x1,z1,out), at(x0,z1,out)], color)


def _post(m, at, angle, s, z, width, depth, height, offset, color):
    m.box(*at(s,z,offset), width, depth, height, color, angle)


def _gym(m, points, kind):
    """Pleated aluminium over a recessed glazed base. Keep each OSM roof outline."""
    main = kind == '1492101744'
    swimming = kind == '1492101743'
    h = 23.7 if main else 15.2 if swimming else 14.8
    arcade = 6.2 if main else 4.5
    g = Polygon(points).simplify(.35, preserve_topology=True)
    _rim(m,g,0,.52,'#d4c5ad',1.1)
    _layer(m,g,.52,arcade,'#597783')
    _rim(m,g,arcade-.23,arcade+.28,'#fbf0d9',1.0)
    _layer(m,g,arcade+.28,h-.87,'#bd9965')
    _rim(m,g,h-.87,h-.40,'#f8ebcf',.99)
    _rim(m,g,h-.40,h-.18,'#b39468',.65)
    _layer(m,g,h-.18,h,'#e8e4d9')

    # Diamond folds with three tones of warm, perforated metal over the dark glass.
    tones = ('#cda164','#dfb979','#efd095','#f8e1ae','#f9e9c5','#fff2d6')
    rows = 3 if main else 2
    pitch = (h-.87-arcade-.28)/rows
    for length, angle, at in _edges(g):
        count = max(1,round(length/4.7))
        w = length / count
        for j in range(count):
            x0, x1, xc = j*w, (j+1)*w, (j+.5)*w
            _panel(m,at,x0+.11,x1-.11,.55,arcade-.23,.025,
                   ('#6b8a93','#7897a0','#648491','#708e96')[j%4])
            _panel(m,at,xc-.05,xc+.05,.55,arcade-.23,.044,'#b8cdce')
            _post(m,at,angle,x0,.49,.24,.32,arcade-.7,.15,'#ede4d0')
            if j%2 == 0 and length > 7:
                _post(m,at,angle,x0,.46,.48,.55,arcade-.47,.59,'#f7efe0')
            for k in range(rows):
                z0 = arcade+.28+k*pitch
                z1, zc = z0+pitch, z0+pitch*.5
                v0, v1 = at(x0,z0,.045), at(x1,z0,.045)
                v2, v3 = at(x1,z1,.045), at(x0,z1,.045)
                a, b = at(xc,z0,.63), at(x1,zc,.045)
                c, d = at(xc,z1,.63), at(x0,zc,.045)
                e = at(xc, zc, .89)
                tone = int(1.5 + 1.22*sin(2*pi*xc/35.+k*.91))
                # Give the two halves different luminosity, to read even when unlit.
                for tri,idx in [((v0,a,d),2),((a,v1,b),3),((b,v2,c),3),((d,c,v3),2),
                                ((a,b,e),1),((b,c,e),2),((c,d,e),1),((d,a,e),0)]:
                    m.face(list(tri),tones[tone+idx])
                if k == 0:
                    m.face([v0, v1, a], '#c39a60')
                if k == rows-1:
                    m.face([v3,c,v2], '#eee8d9')
        _panel(m,at,0,length,arcade-1.58,arcade-1.46,.07,'#d9e4df')
        if length > 34:
            _post(m,at,angle,length*.5,3.36,min(19,length*.3),2.2,.35,1.02,'#e5d1ac')
            _post(m,at,angle,length*.5,3.71,min(19,length*.3),2.25,.11,1.02,'#fcf3e6')
            for j in range(-2,3):
                _post(m,at,angle,length*.5+j*1.75,.53,1.65,.14,2.82,.22,'#375565')
                _panel(m,at,length*.5+j*1.75-.71,length*.5+j*1.75+.71,.7,3.19,.31,'#7b9ba3')

    # Standing seams clipped to the irregular building, skylights and raised trim.
    minx,miny,maxx,maxy = g.bounds
    field = g.buffer(-2.1,join_style=2)
    _layer(m,field,h,h+.05,'#c9cfcb')
    for n in range(1, int((maxx-minx)/3)):
        x = minx+3*n
        strip = field.intersection(rectangle(x-.055,miny,x+.055,maxy))
        _layer(m,strip,h+.05,h+.12,'#f7f1e5')
    for f in (.28,.72):
        y = miny+(maxy-miny)*f
        windows = field.buffer(-4,join_style=2).intersection(rectangle(minx,y-1.12,maxx,y+1.12))
        for well in _parts(windows):
            _layer(m,well,h+.05,h+.30,'#f8ecdb')
            inside = well.buffer(-.26,join_style=2)
            _layer(m,inside,h+.30,h+.34,'#7f9eaa')
            for j in range(int((maxx-minx)/5)):
                x = minx+5*j
                bar = inside.intersection(rectangle(x-.11,y-1,x+.11,y+1))
                _layer(m,bar,h+.34,h+.39,'#e8e4d9')


def _library(m, points):
    """Split the connected library footprint at the wings flanking the reading rooms."""
    g = Polygon(points)
    # The south return of the eastern block is the origin of the building grid.
    # Use the southernmost corner so either ring orientation and start index work.
    x,y = min(points, key=lambda p:p[1])
    other = max(points, key=lambda p:p[0])
    angle = atan2(other[1]-y,other[0]-x)
    a,b = cos(angle),sin(angle)
    def local(s,t,z=0):
        return (x+a*s-b*t,y+b*s+a*t,z)
    def detail(s,t,z,dx,dy,dz,c):
        m.box(*local(s,t,z),dx,dy,dz,c,angle)
    def world(poly):
        return affine_transform(poly,[a,-b,b,a,x,y])
    plan = affine_transform(g,[a,b,-b,a,-a*x-b*y,b*x-a*y])
    north = plan.intersection(rectangle(-150,109.7,90,180))
    west = plan.intersection(rectangle(-150,0,-46.72,109.7))
    main = plan.difference(north.union(west))
    _rim(m,g,0,.6,'#c8b39d',.5)
    # The information building and the five-storey archive have separate OSM ways.
    heights = (17.35,16.12,16.67)
    for section,ft,h in zip((main,west,north),(4,4,4),heights):
        for part in _parts(section):
            block = world(part)
            _layer(m,block,.6,h-.45,'#d8be9f')
            _rim(m,block,h-.45,h,'#fff4de',.76)
            _layer(m,block,h,h+.12,'#ddceb8')
            _layer(m,block.buffer(-.72,join_style=2),h+.12,h+.18,'#c2b9a9')
            storey = (h-1.05)/ft
            for length, theta, at in _edges(block):
                if length < 2.5:
                    continue
                sx,sy,_ = at(length/2,0)
                u,v = (sx-x)*a+(sy-y)*b,-(sx-x)*b+(sy-y)*a
                if abs(v-109.7)<.15 or abs(u+46.72)<.16:
                    continue
                if abs(v-57.5)<.3 and -47 < u < -12:
                    continue
                count = max(1,round(length/4.25))
                width = length/count
                for k in range(ft):
                    bottom = .6+k*storey
                    _panel(m,at,.1,length-.1,bottom+.34,bottom+.54,.08,'#f8eeda')
                    for j in range(count):
                        c = (j+.5)*width
                        _panel(m,at,c-.40*width,c+.40*width,bottom+.78,bottom+storey-.58,.05,
                               ('#62828b','#52717b','#75919a','#638994')[(j+2*k)%4])
                        _panel(m,at,c-.045,c+.045,bottom+.78,bottom+storey-.58,.08,'#e8dcca')
                        if width>2:
                            _post(m,at,theta,c,bottom+.69,width*.846,.30,.102,.165,'#d2c2ac')
                            _post(m,at,theta,c,bottom+storey-1.24,width*.802,.072,.058,.11,'#446068')
                for j in range(count+1):
                    s = max(.12, min(length-.12,j*width))
                    if length>13 and j%3 == 0:
                        _post(m,at,theta,s,.6,.54,.36,h-1.05,.14,'#a4533a')
                    else:
                        _panel(m,at,s-.18,s+.18,.61,h-.47,.11,'#b56a4c')

    # A broad stepped forecourt, a recessed glazed wall and the tiled brick piers.
    center, front = -29.54,57.51
    for i in range(14):
        detail(center,front-10.15+i*.45,0,29.4,.465,(i+1)*.168,'#e6d7c2')
    detail(center,front-1.98,0,29.4,4,2.35,'#efdfc9')
    for side in (-1,1):
        for i in range(7):
            detail(center+side*14.44,front-9.92+.90*i,0,.58,.92,.81+i*.336,'#bb815f')
    def facade(s,z,out):
        return local(s,front-out,z)
    for j in range(6):
        s = center+(j-2.5)*5.44
        _panel(m,facade,s-2.44,s+2.44,2.35,16.63,.17,'#5c828b')
        for k in range(1,6):
            d = s-2.44+k*4.88/6
            _panel(m,facade,d-.06,d+.06,5.8,16.62,.22,'#e9e6d7')
        for k in range(12):
            z = 5.8+k*.89
            _panel(m,facade,s-2.45,s+2.45,z,z+.125,.25,'#ebe5d8')
        for k in range(3):
            d = s+(k-1)*1.53
            _panel(m,facade,d-.71,d+.71,2.38,5.37,.26,'#385966')
            _panel(m,facade,d-.62,d+.62,2.53,5.26,.29,'#7a9aa1')
    for j in range(7):
        s = center+(j-3)*5.44
        detail(s,front-.54,2.29,.83,1.2,14.55,'#b35b3c')
        detail(s,front-1.17,2.46,.49,.09,14.25,'#c77b55')
    detail(center,front-2.20,5.45,29,4.6,.47,'#f5e7d4')
    detail(center,front-4.54,5.50,23,.14,.36,'#873f34')
    detail(center,front-1.35,16.82,34.44,3.1,.55,'#f6edde')
    # Skylight over the central hall and small roof service enclosures.
    detail(-29,79,17.50,23,13,.38,'#f7e9d7')
    for i in range(7):
        detail(-29+(i-3)*3.08,79,17.88,2.84,11.8,.12,'#7998a0')
    for u,v,h in ((7,19,17.53),(32,46,17.53),(-60,84,16.30),(-72,119,16.85)):
        detail(u,v,h,8,4.5,.85,'#ad9e8e')
        detail(u,v,h+.85,8.35,4.8,.19,'#f9efdd')
        for s in (-2,2):
            detail(u+s,v,h+1.04,2.6,2.4,.18,'#728083')


def _hip(m, x, z, width, depth, rise):
    """Shallow scooped eaves with turned corners and a glazed ridge."""
    w,d = width/2,depth/2
    ridge = w - .78*d
    def xyz(u,t,side):
        flare = .21*rise*abs(u)**6*(1-t)**2
        return x+u*(w+(ridge-w)*t), side*d*(1-t), z+rise*(.5*t+.5*t*t)+flare
    for side in (-1,1):
        n = max(8, round(width/.48))
        for i in range(n):
            u0,u1 = 2*i/n-1,2*(i+1)/n-1
            for k in range(3):
                t0,t1 = k/3,(k+1)/3
                quad = [xyz(u0,t0,side),xyz(u1,t0,side),xyz(u1,t1,side),xyz(u0,t1,side)]
                m.face(quad if side<0 else quad[::-1],('#1c7862','#287e66','#2f866c')[i%3])
            v0,v1 = xyz(u0,0,side),xyz(u1,0,side)
            low0,low1 = (v0[0],v0[1],v0[2]-.15),(v1[0],v1[1],v1[2]-.15)
            fascia = [low0,low1,v1,v0]
            m.face(fascia if side<0 else fascia[::-1],'#dba65a')
            m.face([low0,(v0[0],0,z-.24),(v1[0],0,z-.24),low1] if side<0 else
                   [low1,(v1[0],0,z-.24),(v0[0],0,z-.24),low0],'#8d7351')
        # Side slopes taper into the same ridge. The edge follows both corner curves.
        for k in range(3):
            t0,t1 = k/3,(k+1)/3
            slab = [xyz(side,t0,-1),xyz(side,t0,1),xyz(side,t1,1)]
            if k<2:
                slab.append(xyz(side,t1,-1))
            m.face(slab if side>0 else slab[::-1],'#266e5a')
        u,v = xyz(side,0,-1),xyz(side,0,1)
        sidewall = [(u[0],u[1],u[2]-.15),(v[0],v[1],v[2]-.15),v,u]
        m.face(sidewall if side>0 else sidewall[::-1],'#dba65a')
    m.box(x,0,z+rise-.02,2*ridge+.47,.27,.16,'#1d5948')
    for side in (-1,1):
        m.box(x+side*ridge,0,z+rise+.12,.22,.24,.32,'#bd9150')


def _inscription(m):
    """Original geometric strokes of 华南农业大学 across the south-facing plaque."""
    glyphs = [
        [[5,0,3,3,0,6],[3,3,3,8],[15,1,11,3,6,4],[8,0,8,6,9,7,14,7,15,5],
         [0,11,16,11],[8,8,8,16]],
        [[1,2,15,2],[8,0,7,5],[1,5,1,16],[1,5,15,5,15,15,14,16,12,16],
         [5,6.5,6.5,9],[11,6.5,9.5,9],[4,9,12,9],[4,12,12,12],[8,9,8,15]],
        [[1,6,2,3,15,3,14,6],[8,0,7,5,4,9,0,12],[5,8,5,16,9,14],
         [14,7,10,10],[8,6,10,11,16,16]],
        [[6,0,6,15],[10,0,10,15],[1,4,4,10],[15,4,12,10],[0,15,16,15]],
        [[0,5,16,5],[8,0,8,5,6,10,3,14,0,16],[8,5,11,11,16,16]],
        [[3,.5,5,3],[7,0,8.5,2.8],[14,.5,11,4],[1,7,1,4,15,4,15,7],
         [4,7,12,7,8,10,8,15,7,16,5,15.5],[0,11,16,11]],
    ]
    for i,lines in enumerate(glyphs):
        for digits in lines:
            pts = [(1.46*(i-2.5)+(digits[j]-8)*.070,9.43+(8-digits[j+1])*.066)
                   for j in range(0,len(digits),2)]
            for (x,z),(u,v) in zip(pts,pts[1:]):
                dx,dz = u-x,v-z
                f = .047/hypot(dx,dz)
                a,b = -dz*f,dx*f
                x,z,u,v = x-b*.72,z+a*.72,u+b*.72,v-a*.72
                m.face([(x-a,-.936,z-b),(u-a,-.936,v-b),(u+a,-.936,v+b),(x+a,-.936,z+b)],'#ffdf8c')


def _gate(m):
    stone,light,carving = '#d5c4aa','#f1e3cb','#af9371'
    for side in (-1,1):
        for xx,ht in [(10.58,10.57),(14.91,6.84)]:
            x = xx*side
            for z,dx,dy,dz,color in [(0,2,3.22,.30,carving),(.30,1.83,2.98,.26,light),
                                     (.56,1.53,2.56,.91,stone),(1.47,1.77,2.77,.24,light),
                                     (1.71,1.15,1.40,ht-1.71,stone),(5.17,1.45,1.67,.25,light),
                                     (ht-.35,1.73,2.03,.38,light)]:
                m.box(x,0,z,dx,dy,dz,color)
            for face in (-1,1):
                m.box(x,face*.71,1.75,.79,.08,3.36,light)
                for n in range(4):
                    m.box(x,face*1.01,ht-.84+n*.14,.51+n*.28,.73+n*.13,.15,carving if n%2 else light)
        x=side*12.75
        m.box(x,0,4.91,4.4,1.1,.56,light)
        m.box(x,0,5.47,4.36,.87,.98,stone)
        m.box(x,0,6.45,4.46,1.53,.25,light)
        for j in range(-2,3):
            m.box(x+j*.65,0,5.56,.27,1.05,.76,carving)
        _hip(m,side*13.33,6.89,5.98,3.28,1.10)
    for z,w,d,h,col in [(6.16,21.3,1.36,.38,light),(6.54,21.1,1.02,.91,stone),
                        (7.45,22.1,1.77,.27,light),(7.72,22.5,2.32,.26,carving),
                        (8.12,21.1,1.42,2.35,stone),(10.42,22.35,2.40,.34,light)]:
        m.box(0,0,z,w,d,h,col)
    for j in range(-10,11):
        m.box(j*.93,0,6.63,.56,1.09,.71,light)
        m.box(j*1.0,0,7.72,.34,2.9,.42,stone)
        m.box(j*1.0,0,10.32,.47,2.83,.25,carving)
        if 5 <= abs(j) <= 9:
            m.box(j*1.0,0,9.06,.60,1.51,.75,light)
    _hip(m,0,8.17,23.09,4.41,.68)
    _hip(m,0,10.95,24.65,5.08,1.67)
    m.box(0,-.78,8.62,9.79,.22,1.62,'#b68a4e')
    m.box(0,-.902,8.77,9.47,.05,1.32,'#28574c')
    _inscription(m)


def _clock(m):
    concrete,trim,shadow = '#e9e2d4','#c4b9a5','#55666b'
    p = Polygon([(-2.65,-1.53),(2.65,-1.53),(0,3.06)])
    _rim(m,p,0,.29,trim,1.0)
    _rim(m,p,.29,.75,concrete,.58)
    _rim(m,p,.75,1.16,trim,.24)
    _layer(m,p,1.16,18.55,concrete)
    _layer(m,p,18.55,18.78,shadow)
    roof=[(-2.65,-1.53,28),(2.65,-1.53,28),(0,3.06,21.53)]
    m.face(roof,trim)
    for j in range(3):
        u,v = roof[j],roof[(j+1)%3]
        m.face([(u[0],u[1],18.78),(v[0],v[1],18.78),v,u],concrete)
    for length,angle,at in _edges(p):
        for j in (-1,1):
            s=length/2+j*1.91
            _post(m,at,angle,s,1.11,.16,.09,17.36,.028,trim)
        for k in range(8):
            _panel(m,at,length*.5-.34,length*.5+.34,2.2+k*1.97,3.62+k*1.97,.019,'#869194')
        # Only the high, vertical face takes the circular dial.
        if abs(angle)>.3:
            continue
        def dial(t,r,out):
            return at(length/2+r*cos(t),24.72+r*sin(t),out)
        n=48
        for i in range(n):
            a,b=2*pi*i/n,2*pi*(i+1)/n
            m.face([dial(a,2.16,0),dial(b,2.16,0),dial(b,2.16,.26),dial(a,2.16,.26)],trim)
            m.face([dial(a,2.16,.26),dial(b,2.16,.26),dial(b,1.9,.26),dial(a,1.9,.26)],shadow)
            m.face([dial(a,1.9,.26),dial(b,1.9,.26),dial(0,0,.26)],'#fef8dd')
        for j in range(12):
            t = 2*pi*j/12
            w = .044 if j%3==0 else .032
            m.face([dial(t-w,1.46,.29),dial(t-w,1.78,.29),dial(t+w,1.78,.29),dial(t+w,1.46,.29)],shadow)
        for t,r in [(pi/6,1.52),(5*pi/6,1.13)]:
            m.face([dial(t+pi,.24,.32),dial(t-pi/2,.105,.32),dial(t,r,.32),dial(t+pi/2,.105,.32)],'#223942')
        _panel(m,at,length/2-.13,length/2+.13,24.59,24.85,.36,'#b25c44')


def build(m, id, points):
    """Build one recognised object. Local gate and clock origins are at their bases."""
    if id == 'southgate':
        _gate(m)
    elif id == 'clock':
        _clock(m)
    elif id in ('1492101743','1492101744','1492101745'):
        _gym(m,points,id)
    elif id == '614119184':
        _library(m,points)
    else:
        return False
    return True
