"""Chashan south entrance. Five bays, paired rows of stone piers.
https://commons.wikimedia.org/wiki/File:华南农业大学_新建南校门牌楼_-_panoramio.jpg
https://www.thepaper.cn/newsDetail_forward_15325348
https://www.sohu.com/a/913334332_121124287
Dimensions are estimated by the proportions of a frontal photograph.
"""
from math import sin,cos,pi,tau,hypot
from pathlib import Path
from random import Random
from functools import lru_cache
import numpy as np
from shapely.geometry import Polygon, box
from shapely import union_all,get_parts
from PIL import ImageFont
from mapbox_earcut import triangulate_float64

STONE='#e1d5bf'
LIGHT='#fbf0dc'
TRIM='#efe5d2'
MORTAR='#b6a893'
RELIEF='#cbbb9f'
ASH='#9c927e'
JADE='#2a5a36'
ROOF='#1a422e'
GLAZE='#46744c'
GOLD='#ffbe39'
ETCH='#975413'

@lru_cache(None)
def letters():
    """Vectorize locally installed Chinese script type without embedding a font file."""
    for file in ('STXINGKA.TTF','simkai.ttf','msyh.ttc','NotoSerifCJK-Regular.ttc','NotoSansCJK-Regular.ttc'):
        try:
            font=ImageFont.truetype(file,170)
            break
        except OSError:continue
    else:raise RuntimeError('Please install a Chinese font (e.g. NotoSansCJK-Regular.ttc).')
    result=[]
    for ch in '华南农业大学':
        mask=font.getmask(ch,mode='L')
        w,h=mask.size
        rows=np.asarray(mask).reshape(h,w)>96
        spans=[]
        for j,row in enumerate(rows):
            for a,b in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
                spans.append(box(a,h-j-1,b,h-j))
        joined=union_all(spans).buffer(1.1,quad_segs=2).simplify(1.35)
        u,v,X,Y=joined.bounds
        s=min(.68/(X-u),.81/(Y-v))
        glyph=[]
        for part in get_parts(joined):
            if part.area<.8:continue
            rings=[[(s*(x-(X+u)/2),s*(y-(Y+v)/2)) for x,y in ring.coords[:-1]]
                      for ring in (part.exterior,*part.interiors)]
            co=np.array(sum(rings,[]))
            ids=triangulate_float64(co,np.cumsum(list(map(len,rings)),dtype=np.uint32)).reshape(-1,3)
            glyph.append((co[ids].tolist(),rings))
        result.append(glyph)
    return result

def build(m):
    F=m.face; b=m.box; rng=Random(89)
    def tile(x,z,w,tier):
        # Five separate ridges, curved profile and projecting rows of glazed tiles.
        H=1.28-.137*tier
        D=2.87
        W=w/2+.11
        def prof(x0,t):
            return z+H*(.54*t+.46*t*t)+.11*(abs(x0)/W)**8*(1-t)
        def p(x0,t,offset=0):
            return x+x0,-D*(1-t),prof(x0,t)+offset
        columns=round(w/.244)
        pitch=(W*2-.14)/columns
        for s in [-1,1]:
            def point(u,t,k=0):
                x0,y0,z0=p(u,t,k)
                return x+s*(x0-x),s*y0,z0
            for j in range(columns):
                a=-W+.07+j*pitch
                r=a+pitch
                for k in range(4):
                    u=k/4;v=(k+1)/4
                    F([point(a,u),point(r,u),point(r,v),point(a,v)],ROOF)
                    F([point(a,v,-.125),point(r,v,-.125),point(r,u,-.125),point(a,u,-.125)],MORTAR)
                    for l,h1,l2,h2,col in [(-.07,.004,0,.061,GLAZE),(0,.061,.07,.004,JADE)]:
                        F([point(a+l,u,h1),point(a+l2,u,h2),point(a+l2,v,h2),point(a+l,v,h1)],col)
                F([point(a,0,-.12),point(r,0,-.12),point(r,0),point(a,0)],JADE)
                x0,y0,z0=point(a,0)
                for k in range(7):
                    ang=tau*k/7;ang1=ang+tau/7
                    F([(x0,y0-.008*s,z0), (x0+s*.078*cos(ang),y0-.008*s,z0+.078*sin(ang)),
                       (x0+s*.078*cos(ang1),y0-.008*s,z0+.078*sin(ang1))],GLAZE)
                if j%2==0:b(x0,s*2.49,z0-.206,.17,.6,.116,RELIEF)
            for edge in [-1,1]:
                for k in range(4):
                    t=k/4;u=t+.25
                    rim=[point(edge*(W-.16),t,.033),point(edge*(W-.16),u,.033),
                         point(edge*(W-.16),u,.218),point(edge*(W-.16),t,.218)]
                    F(rim if edge==1 else rim[::-1],GLAZE)
                    rim=[point(edge*(W-.16),t,.211),point(edge*W,t,.211),point(edge*W,u,.211),point(edge*(W-.16),u,.211)]
                    F(rim if edge==1 else rim[::-1],JADE)
                    rim=[point(edge*W,t,-.124),point(edge*W,u,-.124),point(edge*W,u,.212),point(edge*W,t,.212)]
                    F(rim if edge==1 else rim[::-1],ROOF)
        b(x,0,z+H-.06,2*W,.29,.215,JADE)
        b(x,0,z+H+.15,2*W+.05,.39,.073,GLAZE)
    def lathe(x,y,z,profile,n,color,wave=0):
        last=None
        for r,d in profile:
            ring=[]
            for j in range(n):
                a=tau*j/n
                R=r*(1+wave*sin(6*a-4*d))
                ring.append((x+R*cos(a),y+R*sin(a),z+d))
            if last:
                for j in range(n):
                    face=[last[j-1],last[j],ring[j]]
                    if r:face.append(ring[j-1])
                    F(face,color)
            last=ring
    def flat(y,coords,c):
        shape=Polygon(coords)
        if not shape.is_valid:shape=shape.buffer(0)
        for g in get_parts(shape):
            if g.area<1e-6:continue
            points=np.array(g.exterior.coords[:-1])
            for triangle in triangulate_float64(points,np.array([len(points)],dtype=np.uint32)).reshape(-1,3):
                shape3=[(x,y,z) for x,z in points[triangle]]
                F(shape3 if y<0 else shape3[::-1],c)
    def disk(x,y,z,r,c,n=14):
        for j in range(n):
            t=tau*j/n;u=tau*(j+1)/n
            a=[(x,y,z),(x+r*cos(t),y,z+r*sin(t)),(x+r*cos(u),y,z+r*sin(u))]
            F(a if y<0 else a[::-1],c)
    def scroll(x,y,z,w,s):
        # Raised cloud scrolls on the spandrels.
        for j in range(16):
            a=j*pi/6;t=a+pi/6
            def P(v,dd):
                r=(.17+.066*v+dd)*w
                return (x+s*r*cos(v),y,z+r*sin(v)*.71)
            q=[P(a,-.066),P(a,.066),P(t,.066),P(t,-.066)]
            F(q if s*y<0 else q[::-1],MORTAR)
    def label(y,side):
        for j,glyph in enumerate(letters()):
            def pt(u,v,h=0):
                return side*((j-2.5)*.97+u),y-side*h,9.19+v
            for tris,rings in glyph:
                for tri in tris:
                    F([pt(a,b,.068) for a,b in tri],GOLD)
                for ring in rings:
                    for t,P in enumerate(ring):
                        Q=ring[t-1]
                        F([pt(*P),pt(*Q),pt(*Q,.068),pt(*P,.068)],ETCH)
    # Centre and two outer pairs. Front and rear are mirrored.
    centres=(4.16,9.66,13.87)
    for s in [-1,1]:
        for j,x0 in enumerate(centres):
            x=s*x0
            W=1.28-.085*j
            top=[12.17,10.37,9.22][j]
            for side in [-1,1]:
                y=side*1.82
                b(x,y,-.25,W+.43,W+.47,.66,MORTAR)
                b(x,y,.39,W+.31,W+.31,.58,STONE)
                b(x,y,.965,W+.42,W+.42,.158,TRIM)
                b(x,y,1.12,W+.49,W+.49,.074,MORTAR)
                b(x,y,1.19,W+.51,W+.51,.14,LIGHT)
                # Individual stone courses with hairline horizontal joints.
                # Small relief border, stepped arrises and carved recessed panel.
                face=y+side*(W*.5+.007)
                for lateral in [-1,1]:
                    b(x+lateral*(W*.5-.084),face,1.38,.041,.025,top-1.47,RELIEF)
                    b(x+lateral*(W*.5-.118),face,1.39,.021,.023,top-1.52,LIGHT)
                for zz in [1.45,top-1.29]:
                    b(x,face,zz,W-.195,.025,.051,RELIEF)
                for z0,R in [(.407,.21),(.872,.21),(1.225,.25)]:
                    b(x,y,z0,W+R*2,W+R*2,.034,ASH)
                n=round((top-1.28)/1.78)
                for k in range(n):
                    d=(top-1.28)/n
                    b(x,y,1.28+d*k,W,W,d-.004,STONE if k%3 else TRIM)
                b(x,y,top-.05,W+.13,W+.13,.14,LIGHT)
                b(x,y,top+.085,W+.08,W+.08,.52,TRIM)
                for k in range(8):
                    p=W*(k-3.5)/8
                    for t in [-1,1]:
                        b(x+p,y+t*(W*.5+.044),top+.111,.068,.094,.418,STONE)
                        b(x+t*(W*.5+.044),y+p,top+.111,.094,.068,.418,STONE)
                b(x,y,top+.61,W+.072,W+.072,.09,LIGHT)
                b(x,y,top+.695,W-.04,W-.04,.13,STONE)
                b(x,y,top+.823,W-.19,W-.19,.145,LIGHT)
                # Fluted lotus buds.
                lathe(x,y,top+.95,[(r*(1-.117*j),v*(1-.13*j)) for r,v in
                    [(.358,0),(.514,.23),(.545,.46),(.45,.74),(.25,1.02),(.135,1.25),(0,1.37)]],24,TRIM,.104)
                if not j:
                    disk(x,y+side*(W*.5+.02),top-.84,.224,MORTAR)
                    disk(x,y+side*(W*.5+.04),top-.84,.168,TRIM)
                # Stone wings and relief lines.
                v=y+side*.26
                wing=[(x+s*(W*.5+t),top-h) for t,h in [(0,.53),(.63,.35),(1.07,.10),(1.2,-.06),(1.24,.14),(.97,.64),(.63,1.02),(.28,1.31),(.28,1.73),(-.05,1.73)]]
                for r in [-1,1]:
                    flat(y+r*.26,wing,STONE)
                    scroll(x+s*(W*.5+.37),y+r*.266,top-.68,.44,s)
                if Polygon(wing).exterior.is_ccw:wing.reverse()
                for q,p in enumerate(wing):
                    a=wing[q-1]
                    F([(a[0],y-.26,a[1]),(p[0],y-.26,p[1]),(p[0],y+.26,p[1]),(a[0],y+.26,a[1])],LIGHT)
                # Drum and scroll buttresses.
                u=y+side*(W*.5+.35)
                b(x,u,-.1,.51,1.05,.52,RELIEF)
                b(x,u,.42,.56,1.09,.17,LIGHT)
                b(x,u,.58,.48,.98,.11,MORTAR)
                for k in range(7):
                    d=1.08-.11*k
                    b(x,u+side*(d-1.07)*.44,.69+.29*k,.33,d,.29,STONE)
                for t in [-1,1]:
                    for dd,r,c in [(.181,.49,LIGHT),(.193,.404,RELIEF),(.205,.346,LIGHT)]:
                        pts=[(x+t*dd,u+cos(k*tau/16)*r,1.2+sin(k*tau/16)*r) for k in range(16)]
                        F(pts if t>0 else pts[::-1],c)
                b(x,u-.35*side,2.68,.44,.38,.18,TRIM)
            b(x,0,top-2.45,W*.74,3.6,.48,STONE)
            b(x,0,top-1.49,W*.72,3.6,.41,TRIM)
    for x,w,lo,eave,j in [(0,7.1,7.26,10.99,0),(-6.91,4.35,6.43,9.7,1),(6.91,4.35,6.43,9.7,1),(-11.765,3.17,5.76,8.46,2),(11.765,3.17,5.76,8.46,2)]:
        tile(x,eave,w,j)
        for side in [-1,1]:
            y=side*1.82
            b(x,y,lo,w+.24,.90,.66,STONE)
            b(x,y,lo+.63,w+.26,.98,.09,LIGHT)
            b(x,y,eave-.66,w+.24,1.03,.41,STONE)
            b(x,y,eave-.29,w+.24,1.17,.15,TRIM)
            if not j:
                b(x,y,lo+.72,w+.18,.84,.64,TRIM)
                b(x,y,lo+1.36,w+.18,.72,1.20,STONE)
                b(x,y,lo+2.56,w+.18,.84,.65,TRIM)
                label(y+side*.368,-side)
            else:
                mid=(lo+eave)/2
                b(x,y,mid-.21,w+.26,.82,.45,STONE)
                for k in range(3):
                    b(x+(k-1)*w*.32,y,lo+.62,w*.138,.69,mid-lo-.68,TRIM)
                for k in [-1,1]:
                    b(x+k*w*.31,y,mid+.22,.62,.91,eave-mid-.76,TRIM)
            for k in [-1,1]:
                width=1.93-.36*j
                def pt(u,z):return x+k*(w*.5-u*width),lo+.66-z*(1.10-.17*j)
                path=[pt(a,c) for a,c in [(0,0),(1,0),(.90,.31),(.75,.35),(.66,.58),(.5,.61),(.4,.79),(.28,.81),(.23,.98),(0,.98)]]
                for s in [-1,1]:
                    flat(y+s*.48,path,TRIM)
                    u,z=pt(.28,.42)
                    scroll(u,y+s*.485,z,.59-.1*j,k)
                    u,z=pt(.62,.21)
                    scroll(u,y+s*.485,z,.247,-k)
                if Polygon(path).exterior.is_ccw:path.reverse()
                for n,p in enumerate(path):
                    a=path[n-1]
                    F([(a[0],y-.48,a[1]),(p[0],y-.48,p[1]),(p[0],y+.48,p[1]),(a[0],y+.48,a[1])],RELIEF)
    # Foreground flower urns on the pedestrian edges, clear motor lanes.
    b(0,0,-.18,31.78,12.33,.32,'#788182')
    for s in [-1,1]:
        b(.14*s,0,.144,.094,12.28,.022,'#ebbf5f')
        b(8.65*s,0,.145,.111,12.28,.025,'#fcf4df')
        for side in [-1,1]:
            for j,x in enumerate([9.91,11.66,13.41,15.15]):
                y=side*4.77
                lathe(x*s,y,.134,[(.4,0),(.25,.12),(.19,.37),(.58,.49),(.655,.67),(.68,.73),(.57,.79),(0,.79)],12,TRIM)
                for k in range(9):
                    a=k*tau/9
                    col=rng.choice(('#bc2745','#ec345d','#ec5e6d') if j%2 else ('#c94476','#ed60a6','#d5396c'))
                    lathe(x*s+.343*sin(a),y+.343*cos(a),.88,[(.126,0),(.17,.12),(0,.22+rng.random()*.08)],5,col)
                lathe(x*s,y,.93,[(.32,0),(.30,.16),(0,.34)],9,'#f35379' if j%2 else '#ef6497')
    return True
