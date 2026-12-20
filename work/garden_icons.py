"""Three site-specific garden landmarks. Coordinates use the campus's local metre grid.

https://scau.edu.cn/2025/0220/c18772a399726/page.htm
https://scau.edu.cn/2025/0225/c18780a399829/page.htm
https://scau.edu.cn/2025/0225/c18780a399835/page.htm
https://m.thepaper.cn/baijiahao_20288063

The fountain centre comes from way 371362290. The other two positions are
interpretations of the school descriptions and nearby unnamed OSM features.
The pavilion is placed just west of the stairhead at node 7981964898.
The plaza is in 竹铭草海 near node 8001716412.
"""
from math import atan2, cos, dist, hypot, pi, sin, sqrt, tau
from random import Random


SITES = (
    dict(key='linfeng', name='林风亭', x=101.90, y=-562.27, kind='校园景观',
         description='树木园正门西侧山坡上的凉亭，由林学与风景园林学院校友于 2018 年捐建。图中位置和檐饰按周边台阶与校方介绍示意。',
         view_m=32, azimuth=26),
    dict(key='solarterms', name='二十四节气广场', x=-811.27, y=-70.03, kind='校园景观',
         description='2019 年建于竹铭草海。小径绕中央樟树盘旋，外围的 24 块黄蜡石对应一年中的二十四节气。位置及尺度为示意。',
         view_m=52, azimuth=9),
    dict(key='lionfountain', name='狮头喷水池', x=-994.48, y=-151.93, kind='校园景观',
         description='1935 年建于 4 号楼后，池径约 6 米。八座圆筒承托三层莲花喷嘴，2019 年修复。狮首和水流按形态简化。',
         view_m=23, azimuth=14),
)


def clearings():
    return [(s['x'], s['y'], r) for s, r in zip(SITES, (12, 18, 9))]


def _ring(x, y, z, r, n, start=0.):
    return [(x + r*cos(start+i*tau/n), y + r*sin(start+i*tau/n), z) for i in range(n)]


def _connect(m, base, top, c):
    for i in range(len(base)):
        m.face([base[i-1], base[i], top[i], top[i-1]], c)


def _column(m, x, y, z, h, r, c, n=10, top=None, start=0.):
    a = _ring(x, y, z, r, n, start)
    b = _ring(x, y, z+h, r if top is None else top, n, start)
    _connect(m, a, b, c)
    m.face(a[::-1], c)
    m.face(b, c)


def _beam(m, a, b, r, color, r2=None, sides=6):
    """Tapered limb or moulding with a circular cross-section."""
    vx, vy, vz = (d / dist(a, b) for d in (b[0]-a[0], b[1]-a[1], b[2]-a[2]))
    L = hypot(vx, vy)
    xx, xy = (-vy/L, vx/L) if L > 1e-7 else (1., 0.)
    u = (xx, xy, 0.)
    v = (-xy*vz, xx*vz, vx*xy-vy*xx)
    def points(q, radius):
        return [tuple(q[k] + radius*(cos(t)*u[k]+sin(t)*v[k]) for k in range(3))
                for t in (j*tau/sides for j in range(sides))]
    p = points(a, r)
    q = points(b, r if r2 is None else r2)
    _connect(m, p, q, color)
    m.face(p[::-1], color)
    m.face(q, color)


def _facets(m, x, y, z, rx, ry, rz, c, n=7, skew=0., turn=0.):
    rings=[]
    for j,(dz,r) in enumerate(((-.73,.55),(-.18,1),(.51,.80),(.9,.39))):
        q=[]
        for i in range(n):
            a=tau*(i+.27*(j%2))/n
            f=1+.08*sin(i*6.9+j*4.6)
            dx=rx*(r*f*cos(a)+skew*dz)
            dy=ry*r*f*sin(a)
            q.append((x+dx*cos(turn)-dy*sin(turn),y+dx*sin(turn)+dy*cos(turn),
                      z+rz*(dz+.063*sin(i*5+j*3))))
        if rings:
            _connect(m,rings[-1],q,c)
        rings.append(q)
    m.face(rings[0][::-1],c)
    m.face(rings[-1],c)


def _linfeng(m, dz):
    ivory,base,gold,red,blue,green = '#f3dfb8','#ad9c81','#dbab52','#a43c31','#276265','#387463'
    start = pi / 6
    # The six-sided plinth is stepped into the hillside. Entry faces the mapped stairway.
    floor = max(dz(x,y) for x,y,_ in _ring(0,0,0,3.65,6,start))+.18
    _column(m,0,0,-1.45,floor+1.32,3.57,base,6,start=start)
    _column(m,0,0,floor-.16,.16,3.66,ivory,6,start=start)
    _column(m,0,0,floor,.02,3.47,'#d5c4a5',6,start=start)
    for i in range(6):
        x=3.28+.283*i
        z=floor-(i+1)*(floor-dz(4.85,0)-.13)/6
        m.box(x,0,dz(x,0)-.5,.31,2.2,z-dz(x,0)+.5,base)
        m.box(x,0,z-.05,.324,2.24,.07,ivory)
    for i in range(6):
        t=start+i*tau/6
        x,y=2.66*cos(t),2.66*sin(t)
        _column(m,x,y,floor,.35,.27,base,8,top=.23)
        _column(m,x,y,floor+.35,.09,.24,ivory,8)
        _column(m,x,y,floor+.44,3.09,.166,red,10,top=.144)
        for h,r,col in ((.46,.18,gold),(3.12,.162,gold),(3.23,.19,blue),(3.35,.22,ivory)):
            _column(m,x,y,floor+h,.08,r,col,8)
        for h,l,col in ((3.40,.53,red),(3.54,.77,blue),(3.67,1.01,gold)):
            m.box(x,y,floor+h,l,.32,.14,col,t)
            m.box(x,y,floor+h,.32,l,.14,col,t)
        phi=t+pi/6
        def bar(r,w,b,d,h,c):
            m.box(r*cos(phi), r*sin(phi),floor+b,w,d,h,c,phi+pi/2)
        bar(2.30,2.68,3.21,.21,.33,blue)
        bar(2.30,2.64,3.14,.27,.09,red)
        bar(2.30,2.70,3.52,.255,.08,gold)
        for k in range(-2,3):
            u=k*.39
            m.box(2.414*cos(phi)-u*sin(phi),2.414*sin(phi)+u*cos(phi),floor+3.31,.143,.05,.12,ivory,phi+pi/2)
        if i!=5:
            bar(2.27,2.48,.37,.36,.14,'#a96545')
            bar(2.39,2.46,.97,.12,.105,red)
            for j in range(-2,3):
                u=.43*j
                m.box(2.39*cos(phi)-u*sin(phi),2.39*sin(phi)+u*cos(phi),floor+.065,.08,.08,.93,red,phi)
        else:
            bar(2.426,1.23,3.02,.08,.48,'#1b4a46')
            for h in (3.03,3.475):
                bar(2.47,1.23,h,.023,.03,gold)
    # Distinct ridges and gently lifted corners. A lacquered soffit is visible from below.
    profile=[(4.13,3.79,.48),(3.67,3.865,.27),(3.05,3.99,.14),(2.23,4.24,.07),
             (1.26,4.75,.03),(.52,5.33,0.),(.10,5.87,0.)]
    for sector in range(6):
        t=start+sector*tau/6
        def point(j,u,offset=0.):
            r,z,bend=profile[j]
            return (r*((1-u)*cos(t)+u*cos(t+pi/3)),r*((1-u)*sin(t)+u*sin(t+pi/3)),
                    floor+z+offset+bend*(2*u-1)**4)
        for j in range(len(profile)-1):
            for k in range(10):
                a,b=k/10,(k+1)/10
                m.face((point(j,a),point(j,b),point(j+1,b),point(j+1,a)),
                       '#347963' if k%2 else '#316e5e')
                m.face((point(j+1,a,-.145),point(j+1,b,-.145),point(j,b,-.145),point(j,a,-.145)),red)
                if j==0:
                    m.face((point(0,a,-.145),point(0,b,-.145),point(0,b),point(0,a)),green)
                    _beam(m,point(0,a,-.14),point(0,b,-.14),.036,gold,sides=5)
            _beam(m,point(j,0,.03),point(j+1,0,.03),.085,gold,sides=6)
        _beam(m,point(0,0,.01),(4.30*cos(t),4.30*sin(t),floor+4.58),.10,gold,.033)
        _beam(m,point(0,0,-.09),point(0,0,-.48),.018,base,sides=4)
        _column(m,4.13*cos(t),4.13*sin(t),floor+3.65,.19,.11,gold,6,top=.048)
    _column(m,0,0,floor+5.72,.24,.25,green,10,top=.17)
    _facets(m,0,0,floor+6.04,.168,.168,.18,gold)
    _column(m,0,0,floor+6.14,.32,.071,gold,7,top=.012)


def _plaza(m,dz):
    rnd=Random(24)
    ochre=('#e5b262','#d49a51','#cea35e','#e3be79')
    pale='#e3cda9'
    # The winding path follows the actual terrain surface. The grade rises inwards.
    for i in range(192):
        def pathpt(u,w,h):
            a=pi + u*1.94*tau
            r=12.1-u*8.5+w
            x,y=r*cos(a),r*sin(a)
            return x,y,dz(x,y)+h+.21*u
        t,v=i/192,(i+1)/192
        for w,ww,h,c in ((-1.15,-.99,.307,'#ba9263'),(-.99,.99,.285,pale if i%8 else '#d8bd94'),(.99,1.15,.307,'#ba9263')):
            m.face([pathpt(t,w,h),pathpt(t,ww,h),pathpt(v,ww,h),pathpt(v,w,h)],c)
        for w,sign in ((-1.15,-1),(1.15,1)):
            f=[pathpt(t,w,.307),pathpt(v,w,.307),pathpt(v,w,-.15),pathpt(t,w,-.15)]
            m.face(f if sign==-1 else f[::-1],'#bc976f')
    for i in range(24):
        a=tau*(i+.5)/24+pi
        r=rnd.uniform(13.55,14.1)
        x,y=r*cos(a),r*sin(a)
        h=rnd.uniform(.77,1.34)
        z=dz(x,y)
        _facets(m,x,y,z+.22,.48,rnd.uniform(.66,1.03),h,rnd.choice(ochre),7,rnd.uniform(-.17,.17),a)
        # Small dark seal set into the face, no invented text.
        m.box(x-.418*cos(a),y-.418*sin(a),z+.18,.176,.048,.34,'#a45f36',a+pi/2)
    for i in range(32):
        def strip(a,r,h):
            x,y=r*cos(a),r*sin(a)
            return x,y,dz(x,y)+h
        a,b=tau*i/32,tau*(i+1)/32
        m.face([strip(a,2.37,.46),strip(b,2.37,.46),strip(b,1.84,.46),strip(a,1.84,.46)],pale)
        m.face([strip(a,2.37,.00),strip(b,2.37,.00),strip(b,2.37,.46),strip(a,2.37,.46)],'#aa865f')
        m.face([strip(a,1.84,.46),strip(b,1.84,.46),strip(b,1.84,.12),strip(a,1.84,.12)],'#ad885e')
    # Broad, layered camphor crown with spreading branches and a visible root flare.
    bark='#805c40'
    _beam(m,(0,0,-.22),(.14,.18,2.35),.68,bark,.40,9)
    _beam(m,(.14,.18,2.35),(-.24,.03,5.54),.42,bark,.27,8)
    for i in range(7):
        a=i*tau/7
        _beam(m,(.04,0,1.16),(1.67*cos(a),1.67*sin(a),.06),.26,bark,.075)
        u=a+rnd.uniform(-.25,.25)
        r=rnd.uniform(2.75,3.83)
        h=rnd.uniform(6.74,8.4)
        x,y=r*cos(u),r*sin(u)
        _beam(m,(.09,.06,rnd.uniform(2.8,3.7)),(x*.74,y*.74,h-1.75),.25,bark,.135)
        _beam(m,(x*.74,y*.74,h-1.75),(x,y,h),.145,bark,.055)
        _facets(m,x,y,h,3.28,2.81,2.95,rnd.choice(('#458562','#528d56','#6b9b58')),9,.12,u)
    _facets(m,0,0,9.14,4.15,4.02,3.35,'#639858',11)


def _fountain(m,dz):
    ash,edge,stone,water,jet='#958876','#e4d6b6','#c7b69d','#55a69f','#baede4'
    _column(m,0,0,-.61,.81,3.14,ash,40)
    _column(m,0,0,.20,.16,3.02,stone,40)
    _column(m,0,0,.36,.095,3.055,edge,40)
    _column(m,0,0,.455,.024,2.77,water,40)
    _column(m,0,0,.478,1.00,.72,ash,16,top=.59)
    for i in range(8):
        a=tau*i/8
        x,y=.935*cos(a),.935*sin(a)
        h=1.19+(i%2)*.19
        _column(m,x,y,.45,h-.45,.328,stone,10,top=.31)
        _column(m,x,y,h-.09,.11,.352,edge,10)
        _column(m,x,y,.465,.092,.371,ash,10)
        def head(r,u,z,dx,dy,dz0,c):
            _facets(m,r*cos(a)-u*sin(a),r*sin(a)+u*cos(a),h+z,dx,dy,dz0,c,6,0.,a)
        head(1.245,0,-.318,.132,.216,.242,ash)
        head(1.325,0,-.311,.146,.164,.181,edge)
        for t in (-1,1):
            head(1.32,t*.145,-.178,.042,.063,.064,stone)
            head(1.456,t*.061,-.284,.018,.022,.02,'#5f5449')
        head(1.465,0,-.365,.061,.093,.064,stone)
        head(1.502,0,-.329,.036,.038,.022,ash)
        # An unanimated parabolic stream from each nozzle.
        def p(t):
            r=1.48+.85*t
            return r*cos(a),r*sin(a),(h-.407)*(1-t*t)+.465*t*t+.13*t*(1-t)
        for j in range(6):
            _beam(m,p(j/6),p((j+1)/6),.022,jet,sides=4)
        _column(m,2.327*cos(a),2.327*sin(a),.476,.014,.114,jet,8)
    for j,(z,r) in enumerate(((1.35,1.09),(1.93,.801),(2.41,.487))):
        _column(m,0,0,z-.08,.52,.286,stone,12,top=.21)
        for k in range(12):
            t=(k+j*.5)*tau/12
            def petal(a,radius,h):return radius*cos(a),radius*sin(a),z+h
            lo=petal(t,.168,0.)
            a,b=petal(t-pi/12,.78*r,.2),petal(t+pi/12,.78*r,.2)
            hi=petal(t,r,.34)
            m.face([lo,a,hi,b],edge if k%2 else stone)
            m.face([a,petal(t,.12,.13),hi],stone)
            m.face([hi,petal(t,.12,.13),b],stone)
        _column(m,0,0,z+.244,.035,r*.81,water,24)
    _column(m,0,0,2.88,.18,.123,edge,8,top=.065)
    _column(m,0,0,3.06,.21,.029,jet,6,top=.018)


def build(Mesh, height, G):
    icons=[]
    for site,fn in zip(SITES,(_linfeng,_plaza,_fountain)):
        x,y=site['x'],site['y']
        z=height(x,y)+.19
        mesh=Mesh(x,y,z)
        fn(mesh,lambda dx,dy:height(x+dx,y+dy)-z)
        icons.append((mesh,dict(site)))
    return icons
