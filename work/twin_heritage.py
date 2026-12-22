"""West-facing former College and the lawn shelter, study based on SCAU photographs.
The dimensions here are model parameters. Axes are those of icons_scau.Frame.
"""
from math import pi,tau,sin,cos
from east_halls import Frame as SignFrame

RED='#a74a39'
DARK='#633531'
GOLD='#bf9150'
LIME='#e6d6b8'
STONE='#b7aea1'
ROOF='#255942'
PALE='#68926d'
JADE='#41805a'
WOOD='#93513d'

def sign(f,text,x,y,z,h,gap,col):
    m=SignFrame(f.mesh,*f.xyz(0,0,0)[:2],f.a)
    m.sign(text,x,y,z,h,gap,col)

def historic_roof(f,x,y,z,w,d,h,angle=0.):
    """Seamed, swept hip roof. Each course has a shallow pan and a raised roll."""
    ca,sa=cos(angle),sin(angle)
    ridge=min(w*.41,max(.25*w,(w-d*.8)/2))
    def to(a,b,v):return x+a*ca-b*sa,y+a*sa+b*ca,z+v
    for k in range(4):
        side=1 if k<2 else -1
        def p(u,t,dz=0):
            A=w*.5+(ridge-w*.5)*t
            B=d*.5*(1-t)
            a,b=(side*A*u,-side*B) if k%2==0 else (side*A,side*B*u)
            return to(a,b,h*(.56*t+.44*t*t)+min(.8,h*.205)*abs(u)**6*(1-t)**2+dz)
        n=max(16,round((d if k%2 else w)/.335))
        for j in range(n):
            a=j*2/n-1;b=a+2/n
            f.face([to(0,0,-.24),p(b,0,-.24),p(a,0,-.24)],DARK)
            f.face([p(a,0,-.24),p(b,0,-.24),p(b,0),p(a,0)],WOOD)
            f.face([p(a,0,-.1),p(b,0,-.1),p(b,0,.04),p(a,0,.04)],JADE)
            t0=0
            for t in (.23,.57,1.):
                for u,v,dz,dz1,c in [(a,a+.65/n,0,.074,JADE),(a+.65/n,b,.074,0,ROOF if j%5 else '#376b4c')]:
                    f.face([p(u,t0,dz),p(v,t0,dz1),p(v,t,dz1*(1-t)),p(u,t,dz*(1-t))] if t==1 else
                           [p(u,t0,dz),p(v,t0,dz1),p(v,t,dz1),p(u,t,dz)],c)
                t0=t
            if j%3==0:
                f.box(*p(a,.032,-.34),.12,.58,.135,RED,angle+pi*k/2)
        for j in range(10):
            a=j/10;b=(j+1)/10
            f.face([p(.985,a,.093),p(1,a,.2),p(1,b,.2),p(.985,b,.093)],PALE)
        f.box(*p(1,0,-.16),.19,.19,.46,JADE,angle)
    f.box(x,y,z+h-.07,2*ridge+.4,.44,.29,JADE,angle)
    f.box(x,y,z+h+.20,2*ridge+.3,.225,.118,PALE,angle)
    for s in (-1,1):
        a,b,v=to(s*ridge,0,h)
        f.lathe(a,b,[(.18,v+.12,JADE),(.21,v+.32,PALE),(.14,v+.49,JADE),(.07,v+.72,PALE),(0,v+.86,ROOF)],8)
        for j in (1,2,3):
            f.box(*to(s*(ridge+.09*j),0,h+.28+.08*j),.11,.24,.14,JADE,angle)

def historic_windows(f,x,y,w,d,h,base,nx,ny,sides):
    rise=(h-base-.25)/3
    for k in sides:
        dx,dy=((1,0),(0,1),(-1,0),(0,-1))[k]
        count,span=(ny,d) if k%2 else (nx,w)
        pitch=(span-1.1)/count
        for j in range(count):
            u=(j+.5-.5*count)*pitch
            def front(a,b,z,du,dv,c):
                f.panel(x+dx*(u+a)+dy*(w/2+b),y+dy*(u+a)-dx*(d/2+b),z,du,dv,c,k)
            for i in range(3):
                z=base+(i+.2)*rise
                width=.58*pitch
                front(0,.062,z,width,.625*rise,'#312e2a')
                for a in (-1,0,1):
                    front(a*width*.319,.081,z+.074,width*.299,.625*rise-.15,('#48525a','#505c62','#657981')[(j+i+a)%3])
                for t in (.21,.432):
                    front(0,.109,z+t*rise,width,.072,DARK)
                f.box(x+dx*u+dy*(w/2+.088),y+dy*u-dx*(d/2+.088),z-.067,width+.17,.235,.102,STONE,k*pi/2)

def west_porch(f):
    b=f.box
    b(0,-3.89,1.53,21.69,1.58,5.88,'#b26644')
    b(0,-4.76,1.54,2.82,.22,3.37,DARK)
    f.panel(0,-4.89,1.56,2.52,3.16,'#1b2226')
    b(0,-4.827,4.975,3.01,.16,.93,'#e5dac9')
    sign(f,'华南农学院',0,-4.932,5.104,.505,.542,'#2c2924')
    for s in (-1,1):
        for i in (1,2):
            x=s*(4.55 if i==1 else 8.35)
            b(x,-4.76,2.13,2.63,.22,2.71,DARK)
            for j in range(5):
                f.panel(x+(j-2)*.481,-4.891,2.22,.417,2.51,'#455962')
            for j in range(3):
                f.panel(x,-4.922,2.61+.63*j,2.54,.077,DARK)
            b(x,-4.76,2.03,2.81,.365,.115,STONE)
    posts=(-10.41,-7.25,-2.397,2.397,7.25,10.41)
    for x in posts:
        f.lathe(x,-8.75,[(.54,1.51,STONE),(.54,1.8,STONE),(.48,1.83,LIME),
                (.476,2.021,GOLD),(.413,2.112,LIME),(.388,6.563,RED),
                (.445,6.62,GOLD),(.484,6.99,LIME)],16)
        b(x,-8.75,6.96,1.09,1.03,.18,LIME)
        b(x,-8.75,7.13,1.43,1.12,.179,WOOD)
        for s in (-1,1):
            for i in range(3):
                b(x+s*(.428+i*.137),-8.75,6.486+i*.16,.477,.62,.17,WOOD)
    b(0,-6.66,7.25,23.51,6.57,.704,LIME)
    b(0,-6.66,7.884,23.957,6.96,.214,RED)
    for j in range(92):
        b((j-45.5)*.254,-9.974,7.67,.091,.196,.133,LIME if j%3==1 else GOLD)
    historic_roof(f,0,-6.45,8.37,25.36,9.6,2.16)
    # Split the same rise into two flights, keeping the existing court elevation.
    for j in range(6):
        b(0,-10.019-j*.42,.0,17.36,.43,1.55-j*.145,STONE if j%2 else LIME)
        for s in (-1,1):
            b(s*8.646,-10.019-j*.42,1.55-j*.145,.33,.43,.5,LIME)
    b(0,-13.55,0,32.56,2.49,.687,STONE)
    for j in range(4):
        b(0,-14.99-j*.412,-.21,32.62,.419,.772-j*.117,LIME if j%2 else STONE)

def pavilion(f):
    """Two roofs with a small openwork drum. The likely shelter faces the lawn."""
    wood='#b66e56'
    # Reference shows paired polygonal tiers and a set of stone steps.
    for r,z,h,col in [(3.01,-.24,.887,STONE),(3.026,.647,.122,LIME),(2.96,.769,.036,'#ccba9f')]:
        f.mesh.loop([f.xyz(r*cos(tau*(i+.5)/8),r*sin(tau*(i+.5)/8),0)[:2] for i in range(8)],z,z+h,col)
    for j in range(4):f.box(0,-2.925-j*.263,-.19,1.96,.27,.84-.162*j,STONE if j%2 else LIME)
    for k in range(8):
        a=pi*k/4
        def p(x,y,z):return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z
        x,y,_=p(-.916,-2.21,0)
        f.lathe(x,y,[(.177,.76,LIME),(.177,1.,STONE),(.133,1.066,LIME),(.129,3.42,wood),(.157,3.58,DARK)],10)
        for z,h,col in [(3.06,.063,WOOD),(3.317,.13,WOOD),(3.447,.18,wood),(3.62,.118,WOOD),
                        (4.018,.076,wood),(4.384,.117,wood)]:
            f.box(*p(0,-2.21 if z<4 else -1.59,z),1.95 if z<4 else 1.39,.163,h,col,a)
        for j in range(-5,6):
            f.box(*p(j*.166,-2.201,3.11),.025,.033,.223,WOOD,a)
            f.box(*p(j*.122,-1.599,4.076),.04,.092,.31,WOOD,a)
        if k not in (0,4):
            for z,d,h,c in [(1.14,.399,.09,LIME),(1.58,.118,.07,STONE)]:
                f.box(*p(0,-2.27,z),1.84,d,h,c,a)
            for j in (-1,1):f.box(*p(j*.615,-2.28,.78),.152,.24,.38,STONE,a)
            for j in range(-4,5):f.box(*p(j*.171,-2.275,1.215),.054,.064,.378,LIME,a)
        for z,R,r,h in [(3.773,3.039,1.58,.274),(4.536,1.94,.04,.472)]:
            def point(u,t,dz=0):
                v=(1-t)*R+t*r
                return p(v*.4142*u,-v,z+h*t+.316*abs(u)**5*(1-t)**3+dz)
            for j in range(12):
                u=j/6-1;v=(j+1)/6-1
                f.face([point(u,0,-.116),point(v,0,-.116),point(v,0),point(u,0)],WOOD)
                f.face([point(v,0,-.116),point(u,0,-.116),(0,0,z-.135)],DARK)
                for i in range(3):
                    t=i/3;b=(i+1)/3
                    f.face([point(u,t),point(v,t),point(v,b),point(u,b)],JADE if j%2 else ROOF)
                if j%2==0:f.box(*point(u,.06,-.14),.06,.48,.084,WOOD,a)
            for j in range(3):
                u=j/3;v=(j+1)/3
                f.face([point(.96,u,.016),point(1,u,.13),point(1,v,.13),point(.96,v,.016)],PALE)
    f.lathe(0,0,[(.113,4.92,ROOF),(.092,5.11,JADE),(.156,5.221,PALE),(0,5.35,ROOF)],10)
    f.box(0,-2.307,3.29,1.118,.066,.383,'#2f2721')
    sign(f,'亭瑞华',0,-2.354,3.339,.284,.333,'#e5bb65')
