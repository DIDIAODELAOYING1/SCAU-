"""Hongze Lake, 2024 reconstruction of the former lecture institute gate.
Dimensions 19.7 m x 8.1 m per https://scau.edu.cn/2025/0220/c18772a399727/page.htm
Proportions after the university photo and four views by Guangzhou Daily:
https://huacheng.gz-cmc.com/pages/2024/11/03/SF128635873a5b2539824d443bb668fa.html
Secondary dimensions, garden platform and carved details interpreted from images.
"""
from math import sin,cos,pi,tau,hypot
from functools import lru_cache
import numpy as np
from shapely import get_parts,union_all
from shapely.geometry import Polygon,box,LineString
from shapely.geometry.polygon import orient
from PIL import ImageFont
from mapbox_earcut import triangulate_float64
from east_halls import Frame

SITE=dict(key='nonglin',name='农林讲习所门楼',kind='校园地标',x=-688.,y=-320.5,
    description='洪泽湖畔，与红满堂前的孙中山铜像相望。2024 年复建，宽 19.7 米、高 8.1 米。水刷石与水磨石门楼上的题字从右向左读。',view_m=33,azimuth=174)
WHITE='#f3eee4'
STONE='#e5dfd6'
CAP='#c8c3bb'
CUT='#aea59b'
BRASS='#916e3d'
GOLD='#c59d57'
INK='#373633'

def slab(f,geom,y0,y1,color):
    """Extrude a vertical XZ relief with arbitrary interior openings."""
    for shape in get_parts(geom):
        if shape.area<1e-6:continue
        shape=orient(shape)
        loops=[list(r.coords)[:-1] for r in (shape.exterior,*shape.interiors)]
        points=sum(loops,[])
        idx=triangulate_float64(np.asarray(points),np.cumsum(list(map(len,loops)),dtype='uint32'))
        for a,b,c in idx.reshape(-1,3):
            tri=[points[a],points[b],points[c]]
            f.face([(x,y0,z) for x,z in tri],color)
            f.face([(x,y1,z) for x,z in tri[::-1]],color)
        for ring in loops:
            for j,(x,z) in enumerate(ring):
                a,b=ring[j-1]
                f.face([(a,y0,b),(a,y1,b),(x,y1,z),(x,y0,z)],color)

def trim(f,path,y,w,d,col):
    slab(f,LineString(path).buffer(w/2,join_style='mitre',cap_style='flat',mitre_limit=2.5),y-d/2,y+d/2,col)

def ellipse(x,z,rx,rz,n=24):
    return [(x+rx*cos(i*tau/n),z+rz*sin(i*tau/n)) for i in range(n+1)]

@lru_cache(None)
def character(ch):
    for file in ('simkai.ttf','STKAITI.TTF','msyh.ttc','NotoSerifCJK-Regular.ttc','NotoSansCJK-Regular.ttc'):
        try:font=ImageFont.truetype(file,142);break
        except OSError:continue
    else:raise RuntimeError('Please install a Chinese font for the gate inscription.')
    mask=font.getmask(ch,'L')
    w,h=mask.size
    pieces=[]
    for j,row in enumerate(np.asarray(mask).reshape(h,w)>106):
        for a,b in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
            pieces.append(box(a,h-j-1,b,h-j))
    from shapely.affinity import scale,translate
    g=union_all(pieces).buffer(.7,quad_segs=1).simplify(1.02)
    a,b,c,d=g.bounds
    s=.755/max(c-a,d-b)
    return scale(translate(g,-(a+c)/2,-(b+d)/2),s,s,origin=(0,0))

def inscription(f):
    from shapely.affinity import rotate,translate
    # Both photographs show the historic characters reading right to left.
    for i,ch in enumerate('所習講林農'):
        x=(i-2)*.765
        shape=translate(rotate(character(ch),-x*.29,origin=(0,0),use_radians=True),x,4.69-.143*x*x)
        slab(f,shape,-.379,-.305,INK)
    trim(f,[(x,5.20-.12*x*x) for x in np.linspace(-2.1,2.1,19)],-.343,.065,.08,WHITE)
    # A floral plaster medallion, clouds and a pair of serpentine reliefs.
    for x,z,r in [(0,6.51,.177),(0,6.51,.086),(0,5.71,.092)]:
        trim(f,ellipse(x,z,r,r),-.354,.055,.08,WHITE)
    for i in range(12):
        a=tau*i/12
        trim(f,ellipse(.259*cos(a),6.51+.259*sin(a),.062,.061,8),-.355,.044,.08,WHITE)
    for s in [-1,1]:
        pts=[(s*(.24+t*1.75),5.69+.14*sin(t*3*pi)-.8*t*t) for t in np.linspace(0,1,30)]
        trim(f,pts,-.356,.105,.095,WHITE)
        for x,z in [(.64,6.48),(1.36,6.42),(.72,5.61),(1.48,5.31)]:
            spiral=[(s*(x+(.195-.018*t)*cos(t)),z+.69*(.195-.018*t)*sin(t)) for t in np.linspace(0,8,21)]
            trim(f,spiral,-.367,.044,.069,WHITE)

def arch(f,r,spring,rise,top,depth):
    line=[(r*x,spring+rise*(1-x*x)) for x in np.linspace(-1,1,25)]
    slab(f,Polygon([*line,(r,top),(-r,top)]),-depth,depth,STONE)
    for side in [-1,1]:
        for dz,w,y,c in [(.071,.13,.048,WHITE),(.178,.055,.023,CAP)]:
            trim(f,[(x,z+dz) for x,z in line],side*(depth+y),w,2*y+.012,c)
        if r>2:
            z=spring+rise
            slab(f,Polygon([(-.16,z-.045),(.16,z-.045),(.26,z+.308),(-.26,z+.308)]),
                 side*(depth+.13)-.11,side*(depth+.13)+.11,WHITE)

def screen(f,x,z,w):
    # Patterned bronze grille with three concentric stepped square frames.
    for i in range(3):
        a=w/2-.039-.166*i;c=.18+.076*i
        points=[]
        for j in range(4):
            t=j*pi/2
            for u,v in [(a,a-c),(a-c,a-c),(a-c,a)]:
                points.append((x+u*cos(t)-v*sin(t),z+u*sin(t)+v*cos(t)))
        trim(f,points+[points[0]],0,.043,.062,BRASS)
    for j in range(4):
        angle=pi*j/2
        for a in [-.62,-.31,0,.31,.62]:
            u=w/2-.091
            f.block(x+u*cos(angle)-a*sin(angle),0,z+u*sin(angle)+a*cos(angle)-(.108 if j%2 else .024),.048 if j%2 else .216,.07,.216 if j%2 else .048,GOLD)
    for r in [.23,.52]:
        trim(f,ellipse(x,z,r,r,32),0,.052,.086,GOLD)
    for j in range(8):
        a=j*pi/4
        trim(f,ellipse(x+.36*cos(a),z+.36*sin(a),.118,.118,12),0,.036,.055,BRASS)

def finial(f,x,z):
    f.block(x,0,z,.86,.88,.115,WHITE)
    f.block(x,0,z+.115,.66,.67,.13,CAP)
    f.block(x,0,z+.245,.83,.83,.075,WHITE)
    for j in range(4):
        a=j*pi/2
        f.face([(x+u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z+h)
                for u,v,h in [(-.355,-.355,.32),(.355,-.355,.32),(.13,-.13,.54),(-.13,-.13,.54)]],STONE)
    f.post(x,0,z+.54,.125,.19,WHITE)
    f.post(x,0,z+.73,.078,.065,CAP)

def build(m):
    # The forecourt faces north towards Hongmantang. Local negative Y faces that way.
    f=Frame(m,0,0,pi)
    B=f.block
    base=.63
    B(0,-1.83,-.66,19.7,7.56,base+.58,STONE)
    B(0,-1.83,base-.08,19.7,7.56,.08,'#ead8c4')
    for j in range(5):
        B(0,-5.76-.34*j,-.6,18.78,.36,base+.598-.123*j,'#c69e83')
        B(0,-5.90-.34*j,base-.05-.123*j,18.8,.062,.05,'#e7cfb7')
    # Lakeside stone balustrade beyond the arch.
    for z,h,w in [(base,.25,.35),(base+.66,.125,.224),(base+.81,.085,.254)]:
        B(0,1.76,z,19.43,w,h,WHITE)
    for i in range(-10,11):
        B(.96*i,1.76,base,.18,.19,1.04,STONE)
        B(.96*i,1.76,base+1.04,.217,.22,.067,WHITE)
        B(.96*i,1.76,base+1.107,.153,.154,.064,STONE)
        if i<10:B(.96*i+.48,1.76,base+.25,.083,.126,.41,WHITE)
    # All remaining elevations are relative to the top of the podium.
    first=len(m.v)
    arch(f,2.045,2.57,.89,5.86,.31)
    for s in (-1,1):
        x=s*2.438
        B(x,0,0,.806,.955,6.08,STONE)
        for z,w,h,c in [(0,1.112,.29,CAP),(.29,1.02,.122,WHITE),(.412,.909,.183,STONE),
                        (.595,1.009,.097,CAP),(.692,.94,.084,WHITE),(.776,.855,1.65,STONE),
                        (2.426,.943,.08,CAP),(2.506,.993,.064,WHITE),(2.57,.938,.08,STONE),
                        (5.78,.869,.13,CAP),(5.91,.996,.133,STONE),(6.043,1.11,.121,WHITE)]:
            B(x,0,z,w,w+.16,h,c)
        B(x,0,6.164,.605,.69,.74,STONE)
        peak=[(x+a,z) for a,z in [(-.42,6.971),(-.32,6.947),(0,7.182),(.32,6.947),(.42,6.971)]]
        slab(f,Polygon([*peak,(x+.313,6.87),(x-.313,6.87)]),-.355,.355,WHITE)
        trim(f,peak,0,.12,.931,CAP)
        B(x,0,7.21,.021,.021,.260,CUT)
        # Square window panels and brass lattice.
        xx=4.19*s
        window=box(2.82,0,5.71,3.64).difference(box(3.16,1.105,5.22,3.165))
        from shapely.affinity import scale
        slab(f,scale(window,s,1,origin=(0,0)),-.26,.26,STONE)
        for z in (1.06,3.16):B(xx,0,z,2.2,.61,.076,WHITE)
        for a in (3.13,5.25):B(s*a,0,1.085,.076,.609,2.11,WHITE)
        screen(f,xx,2.135,2.06)
        for z,h,d,c in [(3.64,.11,.683,CAP),(3.75,.153,.743,STONE),(3.903,.123,.844,WHITE)]:
            B(s*4.27,0,z,2.93,d,h,c)
        # Stepped ogee parapet above the grilles.
        line=[(s*u,v) for u,v in [(2.78,5.47),(3.07,5.44),(3.27,5.33),(3.39,5.18),
             (3.45,4.99),(3.79,4.97),(4.014,4.876),(4.149,4.71),(4.231,4.37),
             (4.341,4.207),(4.55,4.11),(5.61,4.11)]]
        slab(f,Polygon([*line,(s*5.61,3.966),(s*2.78,3.966)]),-.22,.22,STONE)
        trim(f,line,0,.103,.57,WHITE)
        B(s*5.674,0,0,.6,.756,4.04,STONE)
        finial(f,s*5.674,4.04)
        # Two right-angled flanks have arched openings and a pierced frieze.
        g=f.frame(s*5.674,-2.55,-pi/2)
        arch(g,1.385,1.96,.92,3.201,.241)
        for t in (-1,1):
            g.block(t*1.97,0,0,1.17,.475,3.20,STONE)
            g.block(t*1.48,0,0,.19,.638,2.03,WHITE)
            g.block(t*1.49,0,0,.285,.691,.234,STONE)
            g.block(t*2.046,0,3.2,1.012,.5,.576,STONE)
        g.block(0,0,3.149,5.12,.671,.134,WHITE)
        g.block(0,0,3.713,5.12,.59,.199,STONE)
        g.block(0,0,3.912,5.33,.764,.135,WHITE)
        for k in range(-2,3):
            u=.602*k
            trim(g,[(u-.302,3.462),(u,3.72),(u+.302,3.462),(u,3.207),(u-.302,3.462)],0,.052,.08,BRASS)
        B(s*5.674,-5.113,0,.69,.61,4.05,STONE)
        # Perforated low fences run outwards beside the stairs.
        B(s*7.715,-5.10,0,3.69,.406,.96,STONE)
        B(s*7.715,-5.10,.96,3.69,.474,.103,WHITE)
        B(s*7.715,-5.10,1.73,3.69,.506,.143,WHITE)
        for k in range(6):
            u=6.175+.619*k
            trim(f,[(s*u,1.052),(s*(u+.314),1.395),(s*u,1.74),(s*(u-.314),1.395),(s*u,1.052)],-5.1,.056,.084,BRASS)
        B(s*9.42,-5.1,0,.58,.633,1.817,STONE)
        finial(f.frame(0,-5.1),s*9.42,1.817)
    # Central pediment, sculpted cornice and scrolls.
    B(0,0,5.81,4.32,.787,.164,CAP)
    B(0,0,5.974,4.32,.991,.117,WHITE)
    edge=[(0,7.38),(.749,6.789),(.934,6.838),(1.135,6.709),(1.264,6.843),
          (1.457,6.881),(1.626,6.768),(1.842,6.393),(2.335,6.393)]
    line=[(-x,z) for x,z in edge[:0:-1]]+edge
    slab(f,Polygon([*line,(2.335,6.074),(-2.335,6.074)]),-.311,.311,STONE)
    trim(f,line,0,.134,.75,WHITE)
    inscription(f)
    inscription(f.frame(0,0,pi))
    m.v[first:]=[(x,y,z+base) for x,y,z in m.v[first:]]
