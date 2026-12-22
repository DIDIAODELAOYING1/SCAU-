"""Additional campus details. Metres, UTM 49N minus the upstream false origin."""
from math import sin,cos,tau,pi
from random import Random
from shapely.geometry import Point
import shapely as sh
from twin_bronze import sculpture

def aquatic(m,G,height):
    # Keep flowers near the surveyed shoreline, off road and bridge buffers.
    water=next(g for g,d in G['water'] if d['osm_id']=='205382436')
    rng=Random(20260225)
    roads=sh.union_all([g.buffer(d['width_m']/2+.5) for g,d in G['roads'] if g.distance(water)<10])
    def pad(x,y,z,r,a):
        col=rng.choice(('#41652f','#597943','#4a7139','#749152','#678354'))
        for k in range(7):
            b=a+k*tau/8;c=a+(k+1)*tau/8
            m.face([(x,y,z),(x+r*cos(b),y+r*sin(b),z+.023),(x+r*cos(c),y+r*sin(c),z+.023)],col)
    for j in range(32):
        q=water.exterior.interpolate((j+.5)*water.length/32)
        for i in range(28):
            x=q.x+rng.uniform(-5,5);y=q.y+rng.uniform(-5,5)
            v=Point(x,y)
            if not water.covers(v) or roads.distance(v)<.32:continue
            h=height(x,y)+.277
            if water.exterior.distance(v)<1.04:
                for k in range(9):
                    a=k*tau/9;u=.426*rng.random();L=.36+rng.random()*.62
                    def P(t,s=0):
                        r=u*t*t
                        return x+r*cos(a)-s*sin(a),y+r*sin(a)+s*cos(a),h-.091+t*L
                    c=rng.choice(('#527339','#627c43','#758749','#93a35b'))
                    m.face([P(0,-.021),P(0,.021),P(.6,.033),P(.6,-.033)],c)
                    m.face([P(.6,-.033),P(.6,.033),P(1)],c)
            else:
                pad(x,y,h,rng.uniform(.15,.315),rng.random()*tau)
                if rng.random()<.155:
                    col=rng.choice(('#d95c7f','#fff1df','#cf7094'))
                    for k in range(8):
                        a=k*pi/4
                        m.face([(x,y,h),(x+.072*cos(a-.35),y+.072*sin(a-.35),h+.072),
                                (x+.123*cos(a),y+.123*sin(a),h+.164),
                                (x+.072*cos(a+.35),y+.072*sin(a+.35),h+.072)],col)

def _street(m,G,height):
    # Public road geometry determines orientation. Actual locations of markings,
    # bins and storm drains were not surveyed.
    for g,d in G['roads']:
        if d['osm_id'] not in ('614119182','857432473','859118661'):continue
        step=3.35
        for j in range(int(g.length/step)):
            a=g.interpolate(j*step);b=g.interpolate((j+1)*step)
            p=(a.x+b.x)/2;q=(a.y+b.y)/2
            if any(Point(p,q).distance(Point(x,y))<7 for x,y in
                   [(-588,-394),(-540,-404),(-692,-429),(-485,-416),(-486,-345)]):continue
            u=(b.x-a.x)/step;v=(b.y-a.y)/step
            for side in (-1,1):
                r=side*(d['width_m']*.5+.32)
                def P(s,t,h):
                    x=p+u*s-v*(r+t);y=q+v*s+u*(r+t)
                    return x,y,height(x,y)+h
                dx=step*.497
                m.face([P(-dx,-.11,.48),P(dx,-.11,.48),P(dx,.11,.48),P(-dx,.11,.48)],'#c1b9a9')
                for t in [-.11,.11]:
                    z=[P(-dx,t,.292),P(dx,t,.292),P(dx,t,.48),P(-dx,t,.48)]
                    m.face(z if t<0 else z[::-1],'#928e83')
                if j%6==2:
                    r=side*(d['width_m']*.5-.377)
                    m.face([P(-.45,-.21,.414),P(.45,-.21,.414),P(.45,.21,.414),P(-.45,.21,.414)],'#384446')
                    for k in range(-5,6):
                        s=.077*k
                        m.face([P(s,-.2,.426),P(s+.038,-.2,.426),P(s+.038,.2,.426),P(s,.2,.426)],'#797f77')
        if d['osm_id']=='614119182':
            for dx in (-8,8):
                for j in range(7):
                    x=-486+dx+j*.75-2.25;y=-416.11-(x+485)*.147
                    def Q(s,t):
                        a=x+s+.149*t;b=y+t-.149*s
                        return a,b,height(a,b)+.468
                    m.face([Q(-.225,-3.55),Q(.225,-3.55),Q(.225,3.55),Q(-.225,3.55)],'#ede8d8')

def build(Mesh,height,G):
    g,d=next((g,d) for g,d in G['landmarks'] if d['key']=='bull')
    x,y=g.x,g.y
    m=Mesh(x,y,height(x,y)+.04)
    sculpture(m)
    m.emit('icons',d['name'],x=x,y=y,key='bull',kind=d['kind'])
    m=Mesh()
    aquatic(m,G,height)
    m.emit('garden','洪泽湖 · 睡莲与岸生草丛')
    m=Mesh()
    _street(m,G,height)
    m.emit('road','鄱阳路与粤汉路 · 路缘、排水与过街示意')
