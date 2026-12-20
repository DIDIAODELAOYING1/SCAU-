"""Teaching fields and agricultural land north of Qilin, local UTM metres.

Boundaries are the five OSM farmland ways listed below. The teaching plots,
tunnel houses and equipment are an illustrative layout, not a crop survey.
https://nxy.scau.edu.cn/2016/1209/c14476a299832/page.htm
https://syxl.scau.edu.cn/2025/0113/c18159a401113/page.htm
https://www.scau.edu.cn/2022/0419/c1300a312715/page.htm
https://gzwxb.gov.cn/context/contextId/205964
"""
from math import sin, cos, pi, radians, ceil, tau
from random import Random
from shapely.geometry import LineString, box, Point
from shapely.affinity import affine_transform
import shapely as sh
from east_halls import Frame

SITE=dict(key='qilinfield',name='启林北试验田',kind='农田',x=1044.,y=569.,
    description='稻香园西侧的农田。启林北农场承担教学实习与科研。田界取自 OpenStreetMap，棚架、田垄、作物分区、水渠与农机位置为示意。',
    view_m=185,azimuth=20,pitch=34)
FIELDS={'400487940':19.60,'400487938':11.55,'931675672':17.60,'931675673':17.60,'372102582':-11.60}
# Earth between plants, shaded slope, sunny leaves and finer flowering tips.
CROPS=[
    ('#98ad58','#738e3e','#a7c64d','#d6db64'),
    ('#72985a','#4f8248','#85af60','#bfcd79'),
    ('#bbc16c','#92a24a','#c5d65e','#ebdf7a'),
    ('#c0ac67','#b39340','#ddbe55','#f2d375'),
    ('#82964f','#578049','#82a952','#b5cb68'),
    ('#9ca36b','#618453','#89b572','#d2dc9a'),
    ('#bba37c','#936c4d','#b5916e','#d2a67a'),
    ('#a7a35f','#929035','#dcc145','#f8d66c'),
]
METAL='#7a8c87'
WHITE='#f5f3dc'
BLUE='#5e878c'
ROAD='#ddc9a5'


def greenhouse(f,z,w=7.6,l=16.0,skin=True):
    """Quonset plastic tunnel with ridge, hoops, ventilated ends and slide doors."""
    b=f.block
    b(0,0,z-.62,w+.18,l+.16,.72,'#b7ae97')
    h=1.68
    for s in (-1,1):
        b(s*w*.5,0,z+.03,.13,l,.28,METAL)
        b(s*w*.5,0,z+h-.085,.145,l,.14,WHITE)
        if skin:b(s*w*.5,0,z+.27,.068,l,h-.29,'#97bcc0')
        for y in [-l/2+j*l/8 for j in range(9)]:
            b(s*w*.5,y,z+.17,.105,.112,h-.12,WHITE)
    for x in (-2.52,-.86,.86,2.52):
        b(x,0,z+.16,1.12,l-.32,.33,'#728952')
        for s in (-1,1):b(x+s*.5,0,z+.49,.08,l-.32,.063,'#b8cbc1')
    # Each hoop and panel follows the same barrel cross-section.
    for j in range(10):
        def section(t,d):
            a=pi*t/10
            return (.5*w+d)*cos(a),z+h+(2.02+d)*sin(a)
        x0,z0=section(j,0);x1,z1=section(j+1,0)
        if skin:
            f.face([(x0,-l/2,z0),(x0,l/2,z0),(x1,l/2,z1),(x1,-l/2,z1)],
                   ['#cde1dc','#dbeae2','#e5efe6','#dce9de','#e9f1e8'][j%5])
        X0,Z0=section(j,.05);X1,Z1=section(j+1,.05)
        for k in range(9):
            y=(k/8-.5)*l
            f.face([(X0,y-.06,Z0),(X0,y+.06,Z0),(X1,y+.06,Z1),(X1,y-.06,Z1)],WHITE if skin else METAL)
        if skin:
            for s in (-1,1):
                tri=[(0,s*l/2,z+h),(x0,s*l/2,z0),(x1,s*l/2,z1)]
                f.face(tri if s<0 else tri[::-1],'#b5d0ce')
    b(0,0,z+h+2.025,.10,l+.12,.12,METAL)
    for s in (-1,1):
        y=s*l/2
        b(0,y,z+h-.08,w,.11,.11,WHITE)
        if skin:
            for side in (-1,1):
                b(side*(w/4+.4),y,z+.1,w/2-.81,.07,h-.1,'#b4d0c9')
                b(side*.8,y,z+.08,.10,.13,h+.36,WHITE)
                b(side*.358,y+s*.076,z+.1,.681,.081,h+.22,BLUE)
            b(0,y,z+h+.40,1.68,.16,.08,WHITE)
            b(0,y+s*.114,z+h*.48,1.67,.09,.085,WHITE)


def tractor(f,z):
    b=f.block
    tire='#333c38'
    red='#c6482c'
    b(0,0,z+.44,1.47,2.79,.42,tire)
    b(0,-.96,z+.80,1.27,1.42,.58,red)
    b(0,-1.70,z+.92,.84,.06,.32,'#5c635b')
    b(0,.44,z+.82,1.55,1.46,.33,red)
    b(0,.44,z+1.12,1.405,1.26,1.025,'#46666f')
    b(0,.44,z+2.14,1.77,1.61,.15,WHITE)
    b(.34,-.87,z+1.38,.11,.11,.74,tire)
    b(.34,-.87,z+2.11,.187,.17,.075,tire)
    b(0,1.96,z+.25,2.36,.68,.29,'#a33521')
    b(0,1.36,z+.51,.412,.92,.23,tire)
    for s in (-1,1):
        for y in (-.19,1.08):b(s*.696,y,z+1.11,.091,.097,1.059,red)
        b(s*.5,-1.69,z+1.124,.188,.094,.131,'#ffd98b')
        b(s*.935,.74,z+1.29,.519,1.38,.14,red)
        for y,r in [(.72,.622),(-1.024,.399)]:
            for radius,width,offset,c in [(r,.405,.878,tire),(.58*r,.059,1.086,'#f4c252'),(.23*r,.073,1.126,'#754d37')]:
                rings=[]
                for x in [-width/2,width/2]:
                    rings.append([(s*offset+x,y+radius*cos(tau*i/14),z+r+radius*sin(tau*i/14)) for i in range(14)])
                f.face(rings[0][::-1],c);f.face(rings[1],c)
                for i in range(14):
                    f.face([rings[0][i-1],rings[0][i],rings[1][i],rings[1][i-1]],c)


def marker(f,z,index):
    b=f.block
    # White field cards with dark green heading and coloured cultivar band.
    for x in (-.38,.38):b(x,0,z-.2,.074,.065,1.30,METAL)
    b(0,0,z+.61,1.04,.079,.565,WHITE)
    b(0,-.047,z+1.023,1.04,.035,.15,'#1a614f')
    b(-.35,-.051,z+.708,.19,.038,.221,CROPS[index][2])
    for j in range(3):b(.083,-.048,z+.729+j*.087,.537-.075*j,.03,.036,METAL)


def build(m,G,height,surface):
    rng=Random(8840)
    # Geometric clipping leaves a buffer clear of the street surface, adjacent
    # footprints and any inconsistent overlaps in the two map sources.
    sites={str(d['osm_id']):g for k in ('landscape','outerland') for g,d in G.get(k,[])
           if str(d.get('osm_id')) in FIELDS}
    if not sites:return
    all_fields=sh.union_all(list(sites.values()))
    near=all_fields.buffer(20)
    sh.prepare(near)
    obstacles=[]
    for key in ('roads','streets','transport','buildings','neighborhood','water'):
        for g,d in G.get(key,[]):
            if not near.intersects(g):continue
            dist=d.get('width_m',0)*.5+1.9 if key in ('roads','streets','transport') else 1.92
            obstacles.append(g.buffer(dist,quad_segs=2))
    forbidden=sh.union_all(obstacles)
    for key,angle in FIELDS.items():
        if key not in sites:continue
        shape=sites[key]
        primary=key=='400487940'
        farm=shape.buffer(-.75,join_style='mitre').difference(forbidden)
        if farm.is_empty:continue
        x0,y0=shape.centroid.coords[0]
        a=radians(angle);c=cos(a);s=sin(a)
        f=Frame(m,x0,y0,a)
        local=affine_transform(farm,[c,s,-s,c,-c*x0-s*y0,s*x0-c*y0])
        def world(p):return affine_transform(p,[c,-s,s,c,x0,y0])
        def H(x,y):return height(x0+x*c-y*s,y0+x*s+y*c)
        def paint(p,h,col):
            if not p.is_empty and p.area>.01:surface(m,world(p),h,col)
        paint(local,.153,'#b6b87e')
        interior=local.buffer(-1.42,join_style='mitre')
        paint(interior,.178,ROAD)
        # Continuous irrigation channels along the outer edge and between plots.
        ring=local.buffer(-.38,join_style='mitre').difference(local.buffer(-1.09,join_style='mitre'))
        paint(ring,.187,'#639ba1')
        dx,dy=(22.7,17.75) if primary else (30.2,34.0)
        xa,ya,xb,yb=interior.bounds
        nx=round((xb-xa)/dx);ny=round((yb-ya)/dy)
        dx=(xb-xa)/nx;dy=(yb-ya)/ny
        for i in range(1,nx):
            x=xa+dx*i
            ditch=box(x-.97,ya,x-.173,yb).intersection(interior)
            paint(ditch,.218,'#75abb0')
            for j in range(1,ny,2):
                y=ya+dy*j
                paint(box(x-1.05,y-.59,x-.09,y+.59).intersection(interior),.249,'#c8b49b')
        inset=interior.buffer(-.55,join_style='mitre')
        for j in range(ny):
            for i in range(nx):
                left=xa+dx*i+1.25;right=xa+dx*(i+1)-.65
                low=ya+dy*j+.79;high=ya+dy*(j+1)-.79
                if primary and i==nx//2:left+=2.08
                if primary and j==ny//2:low+=1.09
                cell=box(left,low,right,high)
                p=cell.intersection(inset)
                if p.area<13:continue
                if primary and j==ny-1 and i in (0,1) and inset.covers(cell.buffer(-.65)):
                    paint(p,.224,'#c4ba9b')
                    for k in (-1,1):
                        X=(left+right)/2+4.69*k;Y=(low+high)/2
                        greenhouse(f.frame(X,Y),H(X,Y)+.216,7.68,high-low-1.28,i==0 or k<0)
                    continue
                # Small trial parcels vary in colour and spacing. Sloped fields
                # use terrain-following ridges sampled along their length.
                crop=([1,0,3,3,5,4,2,4,1,6,1,0,7,7,0,5,4,1,3,7,2,2,0,4][4*j+i]
                      if primary and nx==4 and ny==6 else rng.choice([0,1,2,2,3,4,4,5,6,7]))
                soil,dark,light,tip=CROPS[crop]
                paint(p,.206,soil)
                if primary and p.covers(Point(left+1.36,low+.53)):
                    marker(f.frame(left+1.36,low+.53),H(left+1.36,low+.53)+.207,crop)
                vertical=(i//2+j//2)%2==0
                lo,hi=(left,right) if vertical else (low,high)
                u,v=(low,high) if vertical else (left,right)
                spacing=.84 if primary else 1.685
                count=max(1,round((hi-lo-.45)/spacing))
                spacing=(hi-lo-.45)/count
                clipped=p.buffer(-spacing*.448,join_style='mitre')
                for row in range(count):
                    offset=lo+.225+(row+.5)*spacing
                    axis=LineString([(offset,u),(offset,v)] if vertical else [(u,offset),(v,offset)])
                    for line in sh.get_parts(axis.intersection(clipped)):
                        if line.length<1.25 or line.geom_type!='LineString':continue
                        (x1,y1),(x2,y2)=line.coords[0],line.coords[-1]
                        n=ceil(line.length/(2.6 if primary else 5.4))
                        prev=None
                        ridge=.19 if crop==6 else rng.uniform(.365,.556)
                        for k in range(n+1):
                            X=x1+(x2-x1)*k/n;Y=y1+(y2-y1)*k/n
                            z=H(X,Y)+.204
                            w=spacing*.395
                            U,V=(w,0) if vertical else (0,-w)
                            section=[(X-U,Y-V,H(X-U,Y-V)+.192),
                                     (X,Y,z+ridge*rng.uniform(.88,1.075)),
                                     (X+U,Y+V,H(X+U,Y+V)+.192)]
                            if prev:
                                f.face([prev[0],prev[1],section[1],section[0]],dark)
                                f.face([prev[1],prev[2],section[2],section[1]],light if rng.random()>.10 else tip)
                            else:f.face(section,dark)
                            prev=section
                            if primary and crop!=6 and k>0 and k<n:
                                h=z+ridge
                                for sign in (-1,1):
                                    # Folded leaf pairs break up the long rows at close range.
                                    q=[(X-.103,Y-.072,h-.125),(X+.112,Y+.064,h-.126),
                                       (X+sign*.203,Y-sign*.193,h+rng.uniform(.115,.306))]
                                    f.face(q,tip);f.face(q[::-1],light)
                        f.face(prev[::-1],dark)
        if primary:
            X=xa+(nx//2)*dx+1.66
            Y=ya+dy*1.70
            if interior.covers(box(X-1.36,Y-2.66,X+1.36,Y+2.66)):
                tractor(f.frame(X,Y),H(X,Y)+.187)
            # Crossings at the main entrances.
            for y in (ya,yb):
                paint(box(X-1.73,y-1.68,X+1.73,y+1.68).intersection(local),.256,'#caba9e')
