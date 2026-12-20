"""South terrace. Dimensions inferred from the OSM plaza and the campus photographs."""
from math import sin,cos,pi,atan2,hypot
from shapely.geometry import Polygon
from random import Random

def axis(y):
    return -486.61-(345+y)*.01194

def paving(m,height):
    def p(x,y,h=.252):
        return (axis(y)+x,y,height(axis(y)+x,y)+h)
    def slab(x1,y1,x2,y2,h,c):
        m.face([p(x1,y1,h),p(x2,y1,h),p(x2,y2,h),p(x1,y2,h)],c)
    rng=Random(217)
    for j in range(25):
        y=-348-j*2.36
        for i in range(12):
            x=(i-6)*1.93
            slab(x+.014,y-2.33,x+1.91,y,.229,rng.choice(['#e0d3bc','#e3d8c7','#ded2c2','#e4d5c6']))
        for side in [-1,1]:
            for a,b,col in [(10.8,11.2,'#978e84'),(11.2,11.75,'#ede3d1'),(9.54,9.72,'#ae9884')]:
                slab(a*side,y-2.36,b*side,y,.283,col)
        if j%5==2:slab(-11.2,y-1.5,11.2,y-1.16,.278,'#b29f90')
    x,y,z=p(0,-370,.28)
    for w,d,h,H,col in [(6,4,-.32,.60,'#d6c4ab'),(5.5,3.48,.28,.21,'#fcf1dc'),(4.8,2.87,.49,.22,'#beab98'),(3.82,2.15,.71,.76,'#a96049'),(3.9,2.22,1.47,.14,'#f0dac2'),(1,1,1.61,.52,'#847f76')]:
        m.box(x,y,z+h,w,d,H,col,.01194)
    m.box(x,y,z+1.85,.18,.18,15.7,'#c7bba1')
    m.box(x,y,z+17.55,.26,.26,.26,'#e6b24e')
    def flag(u,v):
        return (x+u*3.3,y-.38*sin(u*7.3)-.3*u-.14*v,z+17.33-2.2*v-.27*u+.12*sin(6.5*u))
    for i in range(16):
        u=i/16
        m.face([flag(u,0),flag(u,1),flag(u+1/16,1),flag(u+1/16,0)],'#de302c')
    for u,v,r,theta in [(.165,.25,.15,pi/2),(.333,.1,.05,3.73),(.40,.20,.05,3.28),(.40,.35,.05,2.86),(.333,.45,.05,2.47)]:
        def star(k):
            t=theta+pi*k/5; hu=u+cos(t)*r*(.38 if k%2 else 1)*2/3
            a,b,c=flag(hu,v-sin(t)*r*(.38 if k%2 else 1))
            return a,b-.025,c
        a,b,c=flag(u,v)
        for k in range(10):m.face([(a,b-.025,c),star(k),star(k+1)],'#ffd65d')
    for side in (-1,1):
        for j in range(9):
            y=-352.8-6.2*j
            x,_,z=p(side*13.85,y)
            m.box(x,y,z-.22,3.6,5.95,.32,'#acb966',.012)
            if j in (1,4,7):
                for a in (-1.33,1.33):
                    m.box(x-1.62*side,y+a,z,.33,.17,.57,'#595f53',.012)
                for a in (-.22,0,.22):m.box(x-1.62*side+a,y,z+.56,.19,3.1,.10,'#946343',.012)
    m.emit('garden','行政楼南广场 · 花径、旗台与石材铺装')
