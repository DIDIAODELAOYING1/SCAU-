"""Taishan and Qilin teaching complexes; metres relative to the project UTM origin.
OSM plans and elevation references including
https://www.thepaper.cn/newsDetail_forward_9841528
https://www.thepaper.cn/newsDetail_forward_12305402
https://www.sohu.com/a/331521663_750868
https://hnxb.scau.edu.cn/index.aspx?conid=546
Blocks, floor heights and all architectural details are photo interpretations.
"""
from math import pi,tau,cos,sin,radians,atan2,hypot,ceil
import numpy as np
from shapely.geometry import Polygon,LineString,box
from scipy.interpolate import PchipInterpolator
from east_halls import Frame

WHITE='#f4f3e9'
SILVER='#cacfcc'
EDGE='#dce1e0'
WALL='#82a4b9'
AZURE='#6391af'
BLUE='#537b92'
COVE='#36576b'
GLASS=('#345569','#688d9d','#598093','#405f72')
GRAY='#a4afa9'
GOLD='#f6b532'
HONEY='#efaa28'
SLATE='#486b80'
HALLS={'205495143':(19.96,22.13,9.8),'205495154':(15.78,17.55,8.6),'205495149':(14.68,14.83,8.1)}


def panel(f,x,y,z,w,h,n=6,bands=1):
    f.front(x,y,z,w,h,SILVER)
    for i in range(n):
        for j in range(bands):
            f.front(x+w*((i+.5)/n-.5),y-.041,z+h*j/bands+.067,w/n-.094,h/bands-.132,GLASS[(i+i//2+j//3)%4])


def rail(f,x,y,z,w):
    for level in (.15,.42,.69,1.01):
        f.front(x,y,z+level,w,.069,WHITE)
    for j in range(7):
        f.front(x+(j/6-.5)*w,y-.02,z,.067,1.07,WHITE)
    f.block(x,y,z+1.065,w,.104,.081,EDGE)


def post(f,x,y,r,z,h,c=WHITE,n=8):
    f.post(x,y,z,r,h,c,n)


def clock(m):
    # Four tapered recessed faces and fine dial markings, with tower proportions
    # interpreted from SCAU Visual Identity System page 069 and campus images.
    m.box(0,0,-.71,6.48,6.48,.99,GRAY)
    m.box(0,0,.28,5.21,5.21,.23,EDGE)
    for j in range(4):
        f=Frame(m,0,0,j*pi/2)
        f.face([(-2.33,-2.33,.49),(2.33,-2.33,.49),(2.075,-2.075,31.18),(-2.075,-2.075,31.18)],'#e8e0d9')
        f.face([(0,-2.33,8.8),(1.64,-2.16,31.13),(-1.64,-2.16,31.13)],WHITE)
        for r,y,col in [(1.508,-2.205,GRAY),(1.385,-2.23,WHITE)]:
            f.face([(r*cos(tau*k/40),y,29.05+r*sin(tau*k/40)) for k in range(40)],col)
        for k in range(12):
            a=k*pi/6
            def pointer(length,width,start=0,Y=-2.265):
                f.face([(v*cos(a)-u*sin(a),Y,29.05+v*sin(a)+u*cos(a)) for v,u in
                    [(start,-width),(length,-width),(length,width),(start,width)]],COVE)
            pointer(1.305,.065 if k%3 else .10,1.034)
            if k==2:pointer(1.02,.048,0,-2.292)
            if k==5:pointer(.722,.078,0,-2.298)
        f.face([(.126*cos(tau*k/10),-2.312,29.05+.126*sin(tau*k/10)) for k in range(10)],SLATE)
        for i in range(60):
            a=i*tau/60
            f.face([(r*cos(a+t),-2.277,29.05+r*sin(a+t)) for t,r in [(-.009,1.30),(.009,1.30),(.009,1.357),(-.009,1.357)]],COVE)
            f.face([(r*cos(a+t),y,29.05+r*sin(a+t)) for t,r,y in [(0,1.52,-2.20),(tau/60,1.52,-2.20),(tau/60,1.49,-2.25),(0,1.49,-2.25)]],SLATE)
    m.box(0,0,31.10,4.3,4.3,.26,WHITE)
    m.box(0,0,31.36,.12,.12,2.64,GRAY)


def lecture_hall(m,i,g):
    """Single high lecture room under a broad, thin cantilevered disc roof."""
    a,b,h=HALLS[i]
    x,y=g.centroid.coords[0]
    f=Frame(m,x,y,.018)
    n=56
    def ring(t,r,z):return (a*r*cos(t),b*r*sin(t),z)
    def disc(r,z,d,color):
        m.loop([f.pt(*ring(tau*j/n,r,0))[:2] for j in range(n)],z,z+d,color)
    disc(1.00,-.43,.85,'#bcb5a9')
    disc(.991,.42,.11,'#e2d7bf')
    disc(.799,.53,h-1.97,WHITE)
    disc(.821,.54,.58,GRAY)
    disc(.831,h-1.58,.31,COVE)
    disc(.982,h-.68,.26,SILVER)
    disc(1.0,h-.47,.47,WHITE)
    disc(.967,h,.033,'#d5d7cf')
    # Raised seams in the broad roof and exposed radial trusses underneath.
    for j in range(-14,15):
        dx=a*j/16
        L=b*(.962**2-(dx/a)**2)**.5
        f.block(dx,0,h+.032,.061,L*2,.055,WHITE)
    for j in range(n):
        t=tau*j/n;u=tau*(j+1)/n
        def strip(r,z,d,color):
            f.face([ring(t,r,z),ring(u,r,z),ring(u,r,z+d),ring(t,r,z+d)],color)
        if j%14 not in (0,1,2,3):
            strip(.805,.998,h-2.72,GLASS[(j//3)%4])
            for k in range(1,6):
                strip(.807,1.1+(h-2.83)*k/6,.084,COVE)
            X,Y,_=ring(t,.808,0)
            f.block(X,Y,1.01,.174,.181,h-2.44,SLATE,t)
        else:
            strip(.808,1.71,h-4.19,SILVER)
        if j%7==0:
            X,Y,_=ring(t,.827,0)
            post(f,X,Y,.208,.41,h-1.01,WHITE)
            X,Y,_=ring(t,.961,0)
            post(f,X,Y,.090,.42,h-1.01,WHITE)
        f.face([ring(t,.805,h-1.69),ring(t,.979,h-.72),ring(t,.979,h-.61),ring(t,.805,h-1.56)],EDGE)
        f.face([ring(t,.807,h-1.56),ring(u,.962,h-.66),ring(u,.962,h-.58),ring(t,.807,h-1.44)],SILVER)
    for t in (pi/4,3*pi/4):
        X,Y,_=ring(t,.81,0)
        q=f.frame(X,Y,t+pi/2)
        q.block(0,0,.528,3.36,.27,2.99,COVE)
        q.block(0,-.083,3.25,3.74,.79,.265,WHITE)
        for k in (-1,0,1):q.block(k*1.5,-.174,.55,.103,.1,2.7,SILVER)
        for k in range(4):q.block(0,-.22-k*.38,-.23,4.79,.415,.745-.125*k,EDGE)


def stair(f,w,depth,h,levels,tone):
    f.block(0,0,0,w,depth,h,tone)
    panel(f,0,-depth/2-.032,.76,w-.78,h-1.49,6,levels*2)
    for j in range(levels+1):
        f.block(0,-depth/2-.071,j*h/levels,w+.11,.252,.277,WHITE)
        if j<levels:
            s=(j%2)*2-1
            l=.39*w
            f.face([(-s*l,-depth/2-.14,j*h/levels+.40),(s*l,-depth/2-.14,(j+1)*h/levels-.32),
                    (s*l,-depth/2-.14,(j+1)*h/levels+.02),(-s*l,-depth/2-.14,j*h/levels+.74)],SILVER)
    for s in (-1,1):
        for j in range(levels):
            for k in (-1,1):f.block(s*(w*.5+.035),k*.49,j*h/levels+1.17,.095,.57,.75,SLATE)
    f.block(0,0,h,w+.31,depth+.25,.285,WHITE)


def fourth(m):
    # Northern balcony faces the three circular auditoria. Smooth the original
    # OSM nodes into a continuous classroom arc, retaining each end alignment.
    north=[(643.8,-692.8),(658.1,-689.3),(682.2,-687.8),(711.4,-690.1),(739.3,-696.3),
           (743.4,-697.2),(774.4,-708.7),(803.2,-723),(824.8,-735.8)]
    south=[(645.1,-708.4),(679.1,-706.2),(710.5,-709.5),(743.8,-719),(775.1,-730.9),(800.8,-743.3),(814.5,-750.5)]
    def line(q):
        a,b=zip(*q);p=PchipInterpolator(a,b)
        return [(x,float(p(x))) for x in np.linspace(a[0],a[-1],27)]
    front=line(north)[::-1];back=line(south)
    footprint=Polygon(front+back)
    core=Polygon([(x,y-2.17) for x,y in front]+back)
    m.prism(core,0,22.6,WALL)
    for j in range(7):
        z=j*3.78
        m.prism(footprint.buffer(.16,join_style='mitre'),z,z+.30,WHITE)
    shell=footprint.buffer(.23,join_style='mitre')
    m.prism(shell.difference(footprint.buffer(-.04,join_style='mitre')),22.95,23.59,WHITE)
    m.prism(footprint.buffer(-.13),22.98,23.03,GRAY)
    for face,pts in enumerate((front,back)):
        for j,((x,y),(X,Y)) in enumerate(zip(pts,pts[1:])):
            ang=atan2(Y-y,X-x);w=hypot(Y-y,X-x)
            f=Frame(m,(X+x)/2,(Y+y)/2,ang)
            for k in range(6):
                z=k*3.78+.302
                if face==0:
                    # Set-back door and clerestory visible through the open gallery.
                    f.front(.31*w,1.625,z+.03,1.20,2.67,COVE)
                    panel(f,-.13*w,1.604,z+1.09,w*.502,1.42,3)
                    if k>0:
                        rail(f,0,-.161,z,w)
                        if j%2==0:f.block(0,-.255,z-.372,w*.63,.223,1.641,GOLD)
                else:
                    panel(f,0,-.055,z+.748,w*.85,2.035,5)
                    f.block(0,-.272,z+2.815,w*.91,.64,.151,EDGE)
            if not face:
                f.block(w/2-.142,.325,.19,.351,.46,22.65,WHITE)
                for i in range(4):f.block(w*(i/4-.434),.75,23.62,.14,3.04,.172,EDGE)
                f.block(0,-.548,23.49,w+.115,.272,.25,WHITE)
            else:f.block(w/2-.171,-.11,.42,.39,.241,22.12,EDGE)
    for x,y,ang in [(651.2,-689.43,9),(686.42,-686.4,-3),(730.5,-692.53,-13),(811.71,-726.04,-30)]:
        stair(Frame(m,x,y,radians(ang)+pi),7.89,6.04,24.56,6,EDGE)
    for x,y,t in [(673,-699,2),(745,-709,-17),(791,-730,-24)]:
        m.box(x,y,23.02,11.12,5.07,1.91,SILVER,radians(t))
        m.box(x,y,24.93,11.78,5.46,.209,WHITE,radians(t))


def laboratory(m,g):
    # Seven teaching levels including raised open ground floor. Long south
    # gallery overlooking the clock and hall, and a rear laboratory slab.
    f=Frame(m,*g.centroid.coords[0],.022)
    b=f.block
    rise=3.86
    for y,d in [(-14.51,20.2),(15.25,17.61)]:
        b(0,y+1.04,3.63,175,d-2.36,23.14,WALL)
        for x in np.linspace(-84,84,23):
            for v in (-1,1):b(x,y+v*(d/2-2.03),-.22,.701,.768,4.18,WHITE)
        for j in range(1,8):
            z=j*rise
            b(0,y,z-.28,176.0,d,.30,WHITE)
            if j==7:break
            for k in range(21):
                x=(k-10)*8.295
                panel(f,x,y-d*.5+2.16,z+.91,6.172,1.832,5)
                panel(f.frame(x,y+d*.5,pi),0,.011,z+.798,6.79,2,5)
                if y<0 and k%5 in (1,2,3):
                    rail(f,x,y-d*.5+.093,z,8.30)
                    if j<6:b(x,y-d*.5-.056,z-.176,8.31,.263,.482,GOLD)
                elif y<0:
                    b(x,y-d*.5+1.077,z,8.31,2.28,3.612,AZURE)
                    panel(f,x,y-d*.5-.092,z+.986,4.03,1.632,4)
                else:rail(f,x,y-d*.5+.08,z,8.3)
        b(0,y,27.03,175.2,d-.46,.19,GRAY)
        for s in (-1,1):
            b(0,y+s*(d/2-.08),27.06,176.14,.24,.59,WHITE)
            b(s*87.92,y,27.06,.186,d,.59,WHITE)
    for x in (-82.24,-39.92,0,39.92,82.24):
        b(x,.971,.12,10.42,14.27,26.98,BLUE)
        b(x,.971,27.1,11.01,14.34,.393,WHITE)
        b(x,-13.9,0,11.43,20.56,5.01,BLUE)
        b(x,-22.3,4.14,9.947,5.75,23.54,WALL)
        panel(f,x,-25.21,4.77,6.942,21.92,5,11)
        b(x,-18.61,27.5,11.12,13.88,1.88,'#447b71')
        b(x,-18.61,29.38,11.38,14.15,.29,WHITE)
        for side in (-1,1):
            b(x+side*4.134,-25.257,3.91,.455,.52,23.94,WHITE)
        for j in range(2,6):
            b(x,-25.27,j*rise,8.5,.44,.41,EDGE)
    for x in (-65,-20,20,65):
        b(x,15.26,27.25,9.72,5.17,1.75,SILVER)
        b(x,15.26,28.98,10.27,5.59,.297,WHITE)


def language_school(m):
    """Concave entrance court, detached columns, gold roof sign and teaching wings."""
    X,Y=749.95,174.21
    def arc(r,a=81,b=198,n=32):
        return [(X+r*cos(t),Y+r*sin(t)) for t in np.linspace(radians(a),radians(b),n+1)]
    def band(r1,r2,a=81,b=198,n=32):
        return Polygon(arc(r1,a,b,n)+arc(r2,a,b,n)[::-1])
    def radial(angle,r):
        t=radians(angle)
        return Frame(m,X+r*cos(t),Y+r*sin(t),t-pi/2)
    m.prism(band(43.76,62.11),0,26.78,SLATE)
    for k in range(8):
        z=k*3.806
        m.prism(band(39.91 if k<7 else 38.83,62.61),z,z+.352,EDGE)
    m.prism(band(38.47,63.14),26.88,27.32,WHITE)
    m.prism(band(39.18,62.52),27.32,27.443,GRAY)
    m.prism(band(38.65,38.96),27.31,27.85,EDGE)
    for n in range(14):
        t=81+(n+.5)*117/14
        f=radial(t,40.19)
        back=radial(t,62.21).frame(0,0,pi)
        if n in (2,5,8,11):
            f.block(0,.47,3.91,4.331,1.49,19.531,EDGE)
            panel(f,0,-.33,4.25,1.11,10.26,1,6)
            for i in range(4):
                for j in range(5):
                    for k in range(2):f.front((i-1.5)*.65,-.31,15.14+j*.96+k*4.61,.24,.37,BLUE)
            if n==8:
                for i,ch in enumerate('图书馆'):f.sign(ch,0,-.432,21.61-2.19*i,1.43,1.49,HONEY)
        elif n in (0,13,6,7,3,4,9,10):
            f.block(0,.12,3.75,5.88,.295,16.919,WALL)
            panel(f,0,-.069,4.059,5.57,15.07,4,8)
            for j in (4,11.33,18.86):f.block(0,-.163,j,5.93,.52,.537,SILVER)
        for j in range(7):
            z=3.806*j+.392
            panel(back,0,-.067,z+1.02,7.632,1.84,6)
            panel(f,0,3.061,z+.27,5.584,2.64,4)
            if j>0 and n not in (2,5,8,11):rail(f,0,.122,z,5.89)
        f.block(2.929,.21,.18,.356,.602,26.45,WHITE)
        if n%3==2:
            for x in (-2.42,2.42):post(f,x,-.414,.462,.22,26.55,SILVER,12)
    # The two diagonal piers support an open roof gallery above the entrance.
    f=radial(139.5,39.06)
    for sign in (-1,1):
        def v(x,y,z):return (x+sign*(.55+z*.157),y,z)
        for j in range(10):
            a=tau*j/10;b=a+tau/10
            f.face([v(.427*cos(a),.427*sin(a),.56),v(.427*cos(b),.427*sin(b),.56),
                    v(.427*cos(b),.427*sin(b),26.93),v(.427*cos(a),.427*sin(a),26.93)],SILVER)
    for i,ch in enumerate('外国语学院'):
        s=radial(139.5-(i-2)*6.34,39.19)
        s.sign(ch,0,0,27.76,2.13,2.41,'#d4a648')
        s.block(0,.08,27.34,.135,.135,.704,GRAY)
    for j in range(7):
        f.block(0,-.45-.429*j,-.38,15.3,.464,1.13-j*.112,EDGE)
    for k in (-1,1):
        f.block(k*7.63,-1.69,.034,.357,3.9,1.17,SILVER)
    for a in (93,148,181):
        t=radial(a,53.64)
        t.block(0,0,27.392,8.63,5.85,1.566,SILVER)
        t.block(0,0,28.965,9.07,6.26,.244,WHITE)


def fifth(m):
    language_school(m)
    # Three classroom slabs linked to A by an elevated north-south spine.
    rise=3.806
    for index,(X,Y,w,d) in enumerate([(724.76,269.03,72.83,16.28),(724.84,305.58,72.21,18.02),(727.95,357.33,96.96,17.81)]):
        f=Frame(m,X,Y,.0157)
        b=f.block
        b(0,1.04,.08,w-1.32,d-2.47,22.89,WALL)
        for k in range(7):b(0,0,rise*k,w,d,.318,EDGE)
        n=round(w/7.46);step=w/n
        for j in range(n):
            x=step*(j+.5)-w/2
            front=f.frame(x,-d*.5)
            back=f.frame(x,d*.5,pi)
            for k in range(6):
                z=k*rise+.322
                panel(front,-.871,2.208,z+1.55,step*.6,1.002,4)
                front.front(step*.349,2.179,z+.073,1.324,2.657,SLATE)
                if k:rail(front,0,.143,z,step)
                panel(back,0,.032,z+.791,step*.843,2.067,5)
                back.block(0,-.221,z+2.74,step*.884,.66,.118,EDGE)
            front.block(step/2-.152,.31,0,.311,.47,23,WHITE)
            back.block(step/2-.194,.113,.14,.301,.415,22.8,BLUE)
            for i in range(4):front.block(step*(i/4-.38),1.55,23.645,.167,3.62,.193,WHITE)
        for side in (-1,1):
            b(0,side*(d*.50-.036),23.14,w+.25,.196,.58,WHITE)
        b(0,0,23.158,w-.38,d-.5,.12,GRAY)
        stair(f.frame(-w/2-1.82,0,-pi/2),8.98,6.35,24.18,6,'#c7bbac')
        # Vertical blue end walls flank the glazed classroom stair landings.
        q=f.frame(w/2-.43,0,pi/2)
        q.block(0,0,0,d-1.53,1.24,23.59,SLATE)
        panel(q,0,-.663,.691,d-2.09,21.72,8,12)
        for s in (-1,1):
            x=s*(d/2-2.05)
            q.block(x,-.589,.1,2.946,1.854,24.26,'#b4c3c8')
            for k in range(6):
                for j in range(3):
                    for i in (-1,0,1):q.front(x+i*.589,-1.529,1.31+k*rise+j*.563,.255,.282,COVE)
        for j in (0,3,6):q.block(0,-.733,j*rise,d-1.68,1.107,.46,EDGE)
        for p in (-.253,.253):
            b(p*w,.72,23.26,8.23,4.16,1.22,SILVER)
            b(p*w,.72,24.48,8.83,4.65,.24,WHITE)
    # Retain the open pedestrian passage below the bridges.
    for x,y,L in [(688.15,240,42.14),(687.54,286.48,21.95),(686.45,331.46,36.04)]:
        f=Frame(m,x,y,pi/2+.016)
        for j in range(1,7):
            z=j*rise
            f.block(0,0,z,L,5.95,.369,EDGE)
            for s in (-1,1):
                n=ceil(L/7.81)
                for k in range(n):
                    t=f.frame(L*((k+.5)/n-.5),s*2.82,pi if s>0 else 0)
                    rail(t,0,0,z+.392,L/n)
                f.block(0,s*2.951,z+.024,L,.131,.205,AZURE)
        for i in range(1,ceil(L/10)):
            for s in (-1,1):post(f,L*(i/ceil(L/10)-.5),s*2.43,.349,-.42,23.27,SILVER)


def build(m,i,g):
    if i=='205495146':fourth(m)
    elif i in HALLS:lecture_hall(m,i,g)
    elif i=='205381523':laboratory(m,g)
    elif i=='957193796':fifth(m)
    else:return False
    return True
