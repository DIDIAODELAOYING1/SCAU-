"""Teaching buildings 3 and 6, SCAU Wushan. Local XY coordinates in metres.
Visual interpretation of the aerial and ground views in the university article
https://www.thepaper.cn/newsDetail_forward_9841528 (photographs 9, 10, 17, 18).
Facade modules, heights and unseen sides are indicative, not survey measurements.
"""
from math import cos,sin,atan2,hypot,pi
from shapely.geometry import Polygon,box
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient
from east_halls import Frame,_arc,WHITE,STEEL,CHALK,SILVER,INK,SHADOW

BRICK='#b75f45'
BAND='#eab58f'
METAL='#dae2e5'
TEAL='#31515c'
DARK='#20383f'
ROOF='#c9c6bd'
SAND='#dbd2bd'
JASPER='#853e31'


def _local(f,g):
    return affine_transform(g,[f.c,f.s,-f.s,f.c,-f.x*f.c-f.y*f.s,f.x*f.s-f.y*f.c])


def _edges(p):
    outline=list(orient(p).exterior.coords)
    return zip(outline,outline[1:])


def _bar(f,a,b,z,w,h,c):
    x,y=b[0]-a[0],b[1]-a[1]
    f.block((a[0]+b[0])/2,(a[1]+b[1])/2,z,hypot(x,y),w,h,c,atan2(y,x))


def _window(f,x,z,w,h,j,col=METAL,deep=False):
    # Two-part casements with a high transom and contrasting blinds.
    f.front(x,-.079,z,w,h,col)
    for a in (-1,1):
        f.front(x+a*w*.237,-.108,z+.072,w*.452,h-.146,
                (TEAL,'#718286','#889190','#54737c','#43525a')[(a+j)%5])
    f.front(x,-.131,z+h*.71,w-.07,.047,col)
    if deep:
        f.block(x,-.16,z-.072,w+.19,.38,.105,WHITE)
        f.block(x,-.17,z+h,w+.18,.41,.102,WHITE)


def _strip(f,a,b,z0,h,nx,nz,w=.65,glaze=False):
    length=hypot(b[0]-a[0],b[1]-a[1])
    s=f.frame(*a,atan2(b[1]-a[1],b[0]-a[0]))
    gap=length/nx
    for j in range(nx):
        for i in range(nz):
            _window(s,(j+.5)*gap,z0+h*i+h*.255,w*gap,.56*h,j*3+i,deep=glaze)


def _circle(f,x,y,r,z,width,h,n=48,col=WHITE):
    a=_arc(x,y,r,0,2*pi,n)
    b=_arc(x,y,r-width,0,2*pi,n)
    for j in range(n):
        f.m.loop([f.pt(*p,0)[:2] for p in (a[j],a[j+1],b[j+1],b[j])],z,z+h,col)


def _stair_tower(f):
    # Five elevated circular gallery rims surrounding the brick stair core.
    u,v,r=-12.34,17.45,12.82
    rise=4.31
    f.post(u,v,.03,r-3.04,21.5,BRICK,48)
    f.post(u,v,.06,r-2.99,1.43,'#988d7f',48)
    f.block(-1.23,17.47,.11,4.31,6.6,21.32,BRICK)
    for k in range(1,6):
        z=k*rise
        f.post(u,v,z-.43,r,.45,WHITE,48)
        f.post(u,v,z-.57,r-.26,.16,SHADOW,48)
        if k==5:
            _circle(f,u,v,r,z,.26,.62,48,SILVER)
            z+=.62
        for h in (.77,.99) if k<5 else (.47,):
            _circle(f,u,v,r-.15,z+h,.063,.073,48,METAL)
        for j in range(72):
            a=pi*j/36
            x=u+(r-.19)*cos(a);y=v+(r-.19)*sin(a)
            f.block(x,y,z,.045,.054,.99 if k<5 else .48,METAL,a)
            if j%6==0:
                f.block(u+(r-1.7)*cos(a),v+(r-1.7)*sin(a),k*rise-.77,
                        3.12,.18,.39,WHITE,a)
    for j in range(16):
        a=2*pi*j/16
        if min(a,2*pi-a)<.55:continue
        s=f.frame(u+9.74*cos(a),v+9.74*sin(a),a+pi/2)
        for k in range(1,5):
            z=k*rise
            if j in (7,8):
                s.block(0,-.09,z,1.94,.16,2.56,SILVER)
                s.front(0,-.19,z+.03,1.73,2.42,DARK if k==1 else '#b3c3cd')
                s.front(0,-.205,z,.08,2.47,WHITE)
            elif j%2==0:
                s.ac(0,-.29,z+2.08)
                s.ac(0,-.29,z+2.78)
                s.block(.64,-.134,z,.092,.085,4.28,CHALK)
            else:_window(s,0,z+.79,1.12,2.33,j+k)
    # Name rock faces east, towards Yuehan Road.
    stone=f.frame(-27,13.92,-pi/2)
    stone.m.loop([stone.pt(*p,0)[:2] for p in [(-.7,-.5),(.82,-.5),(.64,.48),(-.81,.41)]],
                 -.21,2.78,'#d3ba8c')
    for i,ch in enumerate("第三教学楼"):
        stone.sign(ch,.01,-.526,2.28-i*.48,.436,.45,INK)


def _roof_frame(f,x,y,w,d,z,oculus=0):
    f.block(x,y-d/2,z,w+.3,.32,.41,CHALK)
    f.block(x,y+d/2,z,w+.3,.32,.41,CHALK)
    for i in range(5):
        a=x-w/2+w*i/4
        if not oculus or i in (0,4):
            f.block(a,y,z,.31,d,.4,SILVER)
        for b in (y-d/2,y+d/2):
            f.block(a,b,z-2.51,.33,.33,2.55,WHITE)
    if oculus:
        _circle(f,x,y,oculus,z,.42,.43,32,WHITE)
        for j in range(8):
            a=j*pi/4;r=oculus-.11
            _bar(f,(x+r*cos(a),y+r*sin(a)),
                 (x+w/2*round(cos(a)),y+d/2*round(sin(a))),z,.31,.35,SILVER)
        for j in (-1,1):
            for k in (-1,1):_bar(f,(x+w*j/2,y),(x,y+d*k/2),z,.23,.29,CHALK)


def _three(m,g):
    # Looking south from the north entrance, the cylinder is on the left.
    f=Frame(m,-640.67,-13.10,pi+.004768)
    q=_local(f,g)
    main=q.intersection(box(0,-1,99,42))
    # The two roof openings extend down to the ground. Walkways span only the edges.
    court=box(27.9,10.94,45.7,29.66)
    rear=box(59.85,12.34,81.37,28.91)
    portals=box(29.6,-1,44.22,6.94).union(box(73.5,-1,77.5,6.94))
    shell=main.difference(court.union(rear)).difference(portals)
    f.prism(q,.02,.29,SAND)
    f.prism(shell,.29,22.15,BRICK)
    f.prism(shell,22.14,22.45,ROOF)
    f.parapet(shell,22.45,.37,CHALK)
    for a,b in _edges(main):
        length=hypot(a[0]-b[0],a[1]-b[1])
        if max(a[1],b[1])<.2 or length<5:continue
        _strip(f,a,b,.31,3.64,max(1,round(length/4.12)),6,.78,True)
    for hole in (court,rear):
        for a,b in _edges(hole):
            # Inner windows face towards the centre of the court.
            _strip(f,b,a,.29,3.64,5,6,.78)
        for k in range(1,6):
            ledge=hole.difference(hole.buffer(-1.44,join_style=2))
            f.prism(ledge,.29+k*3.64-.22,.29+k*3.64,SILVER)
            f.parapet(hole.buffer(-1.39,join_style=2),.29+k*3.64,.72,CHALK,.12)
    for lo,hi in ((29.59,44.23),(73.49,77.51)):
        x=(lo+hi)/2;w=hi-lo
        for k in range(6):
            z=.29+k*3.64
            f.glass(x,6.86,z+.14,w-.05,2.83,max(2,round(w/1.29)),2)
            f.block(x,3.42,z+3.32,w+.06,7.58,.32,WHITE)
            if k:f.rail(x,-.18,z,w-.12,.91)
        f.block(x,3.42,22.11,w,7.58,.32,ROOF)
    # Paired dark vertical circulation shafts on the recessed entry.
    for x in (27.83,45.97):
        f.block(x,-.19,.27,3.53,1.97,22.62,WHITE)
        f.glass(x,-1.228,.52,2.92,22.07,3,24,(DARK,TEAL,'#36434b'),STEEL)
    for lo,hi,n in ((.19,25.93,8),(47.87,73.45,8),(77.54,98.51,4)):
        step=(hi-lo)/n
        for j in range(n):
            x=lo+(j+.5)*step
            if n==8:f.block(x-step*.5,-.21,.32,.34,.63,22.34,WHITE)
            for k in range(6):
                z=.29+k*3.64
                _window(f,x,z+.93,step*.805,2.15,j+k,deep=n==4)
                if n==8 and j in (1,3,6) and k:
                    f.ac(x,-.42,z+1.47)
                    f.ac(x,-.42,z+2.16)
                    f.block(x+.61,-.41,z,.08,.08,3.64,SILVER)
        f.block((lo+hi)/2,-.18,21.95,hi-lo,.43,.36,SILVER)
    for j in range(3):f.block(36.92,-.34-.36*j,-.22,14.71,.39,.51-.113*j,SAND)
    _roof_frame(f,36.8,20.3,24.8,24.8,24.86,8.19)
    for x,y,w in ((13.4,3.5,24.3),(60.5,3.5,25.1),(68,36.8,24)):
        _roof_frame(f,x,y,w,6.28,24.83)
        f.block(x+w/2-1.9,y,22.45,3.83,6.24,2.62,WHITE)
        f.block(x+w/2-1.9,y,25.06,4,6.43,.17,ROOF)
    _stair_tower(f)


def _hall_curve(t):
    # Bowed end of the taller teaching wing above the lecture theatre.
    u=1-t
    return (5.53*u**3+3*26.1*u*u*t+3*32.9*u*t*t+24.25*t**3,
            .07*u**3+3*.07*u*u*t+3*38.9*u*t*t+72.7*t**3)


def _six_steps(f):
    f=f.frame(6.25,0)
    # Three flights with a shared mid-landing and four planted, sloping dividers.
    breaks=[(18.15,23.4),(24.63,32.7),(33.93,39.18)]
    f.block(28.66,14.46,3.93,23.61,6.85,.62,BRICK)
    for l,r in breaks:
        w=r-l;u=(l+r)/2
        for j in range(28):
            y=-6.87+.551*j+(2.48 if j>=14 else 0)
            z=.35+.15*(j+1)
            f.block(u,y,z-.44,w,.574,.44,SAND if j%2==0 else '#d0c8b8')
        f.block(u,1.8,1.96,w,2.52,.49,SAND)
    for x in (17.54,24.015,33.315,39.79):
        for y1,y2,h1,h2 in [(-7.15,.57,.35,2.45),(.57,3.05,2.45,2.45),(3.05,10.76,2.45,4.55)]:
            def slope(offset,w,z,d,c):
                for s in (-1,1):
                    x1=x+offset+s*w/2
                    pts=[(x1,y1,h1+z-d),(x1,y2,h2+z-d),(x1,y2,h2+z),(x1,y1,h1+z)]
                    f.face(pts if s>0 else pts[::-1],c)
                f.face([(x+offset-w/2,y1,h1+z),(x+offset+w/2,y1,h1+z),
                        (x+offset+w/2,y2,h2+z),(x+offset-w/2,y2,h2+z)],c)
                f.front(x+offset,y1,h1+z-d,w,d,c)
            slope(0,1.22,.21,.73,'#b79779')
            slope(0,1,.235,.11,'#667d42')
            n=round((y2-y1)/.57)
            for k in range(n):
                t=(k+.5)/n
                f.block(x,y1+(y2-y1)*t,h1+(h2-h1)*t+.185,.91,.54,
                        .15+.056*(k%3),('#8b9b43','#658244','#697735')[k%3])
            for sign in (-1,1):
                slope(sign*.548,.075,1.12,.069,STEEL)
                slope(sign*.548,.049,.76,.053,STEEL)
                for k in range(n+1):
                    t=k/n
                    f.block(x+sign*.548,y1+(y2-y1)*t,h1+(h2-h1)*t+.19,.038,.038,.93,STEEL)
    # Side faces of the elevated landing, freestanding above the shallow pool.
    f.block(28.66,13.96,4.24,23.67,6.91,.31,SAND)
    for x in (17.65,39.67):
        f.block(x,14.11,.06,.75,6.46,4.15,BRICK)
        f.rail(x,13.87,4.55,1.07)
        f.frame(x,13.82,pi/2).rail(0,0,4.55,6.32,1.04)


def _six(m,g):
    # The straight southwest OSM edge follows the front of the deep canopy.
    f=Frame(m,-255.19,-476.90,atan2(-38.33,40.14))
    q=_local(f,g)
    wing=[_hall_curve(j/33) for j in range(34)]
    tower=_arc(5.53,17.67,17.6,pi,1.5*pi,24)
    high=Polygon(wing+[(-25.9,38.63),(-12.07,24.38)]+tower[:-1])
    low=q.intersection(box(-38,17.67,69,88))
    # Full-width reflecting pools on both sides of the staircase. The southern
    # OSM edge crosses water, so place the shallow pools over the base slab.
    water=box(-15.2,-7.56,61.95,18.1)
    f.prism(water,-1.16,.14,'#846f57')
    f.prism(water,.14,.166,'#344e47')
    f.parapet(water,.166,.18,'#d3c6ae',.43)
    f.block(25.21,-8.32,-1.11,74.48,1.92,1.43,SAND)
    for x in (-9.7,58.21):
        f.block(x,7.78,-.64,3.05,20.39,.99,SAND)
    # Elevated auditorium, sheltered side entrances and perimeter colonnade.
    f.prism(low.intersection(box(-26.95,22.8,58.3,83.6)),.02,4.23,BRICK)
    f.prism(low,4.23,17.12,BRICK)
    f.prism(low,17.11,17.35,ROOF)
    f.parapet(low,17.35,.63,BRICK)
    for h in (4.14,8.26,12.41,16.59):
        f.prism(low.buffer(.052,join_style=2),h,h+.24,BAND)
    for x in (45.12,54.3,65.68):
        f.block(x,18.48,.14,1.31,1.72,4.38,BRICK)
    for t in (.16,.31,.49,.64,.83):
        p=low.exterior.interpolate(t,normalized=True)
        if p.x>43:f.block(p.x-.83,p.y,.09,1.44,1.22,4.13,BRICK)
    # Tall fifth storey wraps around the covered round atrium.
    f.prism(high,.12,21.63,BRICK)
    f.prism(high,21.62,21.85,'#827b71')
    f.parapet(high,21.85,.56,BRICK)
    for z in (4.15,8.24,12.39,16.56,20.79):
        f.prism(high.buffer(.055,join_style=2),z,z+.205,BAND)
    # Rotunda ground floor glazing and small punched windows in the solid brick drum.
    cx,cy=5.53,17.67
    for j in range(18):
        a=pi+(j+.5)*pi/36
        s=f.frame(cx+17.67*cos(a),cy+17.67*sin(a),a+pi/2)
        s.glass(0,0,.58,1.585,3.46,2,2,(DARK,'#5b6253','#788585'),STEEL)
        if j%4==2:
            for k in range(1,5):_window(s,0,4.14*k+1.01,1.53,1.71,k+j)
    for j,(a,b) in enumerate(zip(wing,wing[1:])):
        span=hypot(b[0]-a[0],b[1]-a[1])
        s=f.frame(*a,atan2(b[1]-a[1],b[0]-a[0]))
        if j<9:
            s.glass(span/2,-.073,.58,span-.015,3.43,2,2,(DARK,'#5b6253','#788585'),STEEL)
        if j<9 and j%2==1:
            for k in range(1,5):
                _window(s,span/2,4.14*k+1.03,1.71,1.64,j+k)
        if 9<=j<31:
            s.glass(span/2,-.06,17.32,span-.08,2.7,2,2,
                    ('#3d4d53','#61777b','#41565d'),METAL)
    # Glazing and terracotta ribs on the north side, set away from the auditorium.
    _strip(f,(24.25,72.7),(-25.9,38.63),.11,4.14,15,5,.67,True)
    _strip(f,(-25.9,38.63),(-12.07,24.38),.11,4.14,5,5,.59)
    _strip(f,(-26.89,18.51),(-12.07,17.47),4.25,4.14,3,3,.36)
    _strip(f,(-19.14,31.57),(-26.71,24.22),4.25,4.14,2,3,.4)
    f.block(-23.02,19.02,.03,1.34,1.62,4.29,BRICK)
    # White shallow conical roof and radial seams over the central atrium.
    _circle(f,cx,cy,16.04,21.81,.23,.69,48,SILVER)
    rim=_arc(cx,cy,15.89,0,2*pi,48)
    for j,(a,b) in enumerate(zip(rim,rim[1:])):
        f.face([(*a,22.39),(*b,22.39),(cx,cy,24.76)],('#e9e9e3','#e2e5e3')[j//4%2])
        if j%4==0:
            t=atan2(a[1]-cy,a[0]-cx)
            f.face([(a[0]+.07*sin(t),a[1]-.07*cos(t),22.43),
                    (a[0]-.07*sin(t),a[1]+.07*cos(t),22.43),
                    (cx,cy,24.79)],SILVER)
    f.post(cx,cy,24.69,1.28,.23,SILVER,16)
    for j in range(10):
        u=13.65+(j-4)*.11;y=35.5+j*2.33
        f.block(u,y,21.83,18.4,2.29,.37,'#9baeb2')
        f.block(u,y+.97,22.22,18.53,.14,.13,METAL)
    for j in range(6):f.block(4.36+3.7*j,46,22.24,.09,23.52,.105,WHITE)
    for j in range(5):f.ac(15.5+2.2*j,31,21.89)
    for j in range(5):f.ac(39+2.2*j,27,17.38)
    for j in range(3):f.ac(43.2+2.23*j,13.85,14.68)
    # Ding Ying Hall's broad shaded facade sits behind the grand stair.
    f.block(35.84,19.48,.14,26.11,3.82,4.46,BRICK)
    f.glass(34.93,17.43,4.59,10.25,3.31,7,2,(DARK,'#58646b',INK),SILVER)
    f.glass(40.08,17.44,9.21,28.02,2.69,16,3,(DARK,TEAL,'#475e65'),SILVER)
    for x in (29.9,33.2,36.2,42.4,46.2):
        _window(f.frame(x,17.57),0,13.51,1.76,2.25,1)
    f.block(35.04,17.32,7.83,7.62,.14,.8,'#9c4936')
    f.sign('丁颖礼堂',35,17.219,7.862,.77,1.22,WHITE)
    for x,label in ((63.96,"第六教学大楼"),(61.32,"科技交流中心")):
        for j,ch in enumerate(label):
            f.sign(ch,x,17.44,15.08-1.73*j,1.41,1.43,'#fbf0d6')
    # A single projecting canopy on a rectangular brick pier with a recessed grid.
    f.block(54.42,.51,.07,2.01,2.06,13.28,BRICK)
    for z in (4.14,8.26,12.41):
        f.block(54.42,.51,z,2.035,2.096,.24,BAND)
    for x in (5.71,55.04):
        f.block(x,8.27,12.52,.67,18,2.07,'#dfd7c7')
    f.block(30.34,-.49,12.45,50.1,.62,2.19,'#e2ddd2')
    f.block(30.34,8.38,14.34,49.93,18.24,.31,'#b2ada4')
    for j in range(6):f.block(30.34,-.39+j*3.45,14.653,49.85,.058,.026,'#8a847f')
    for j in range(12):f.block(6.45+j*4.34,8.41,14.652,.054,17.93,.017,'#8a847f')
    for i in range(21):f.block(6.25+2.4*i,8.44,12.97,.19,17.79,1.4,STEEL)
    for j in range(8):f.block(30.39,.17+2.4*j,13.13,49.13,.2,1.14,STEEL)
    f.block(30.34,8.51,13.81,49.22,17.96,.13,'#bcc7c2')
    _six_steps(f)
    # Secondary entrance by the water below the curved stair landing.
    f.block(-9.83,11.54,.27,3.5,14.98,.22,SAND)
    f.frame(-9.83,11.5,pi/2).rail(0,1.73,.49,14.8,.98)
    f.frame(-9.83,11.5,pi/2).rail(0,-1.73,.49,14.8,.98)
    _circle(f,cx,cy,19.57,4.02,2.05,.34,48,'#c9bdac')


def build(m,i,g):
    if i=='205503549':_three(m,g)
    elif i=='205485830':_six(m,g)
    else:return False
    return True
