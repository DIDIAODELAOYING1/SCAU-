"""88号楼, SCAU Wushan. OSM 614119172, local metres. South looks towards -Y.
Photo references for the proportions, front arcade, six hip roofs and rear canopy:
https://k.sina.com.cn/article_5787187353_158f1789902001s3c8.html
https://www.thepaper.cn/newsDetail_forward_22013839
https://huacheng.gz-cmc.com/pages/2022/03/23/ea95355c95d14858890c6e545b1b0551.html
https://commons.wikimedia.org/wiki/File:华南农业大学_行政办公楼北面_-_panoramio.jpg
Geometry is an interpretation. No photo textures or university artwork embedded.
"""
from math import cos, sin, pi, hypot
from random import Random
from icons_scau import Frame

RED='#ac4938'
RUST='#b6543e'
DARK='#85352a'
LINTEL='#ca6c4a'
WHITE='#f3e4c9'
LIME='#d8c9b0'
BASE='#9a9792'
CHAR='#303a40'
MULLION='#283439'
SILVER='#586467'
JADE='#206248'
TRIM='#2c7656'
TILE='#23573d'
PALE='#a5b499'
GLASS=['#577783','#46707c','#345969','#739299','#82a2a2','#587584']
GREEN=['#2d683e','#5e893e','#568040','#467839','#447443']
CLAY='#cfab7c'
SAND='#ead1a7'
BRONZE='#a48058'

def build(m,i,points):
    if str(i)!='614119172': return False
    f=Frame(m,points,.01194)
    f.ox-=.96
    f.oy-=.04
    rng=Random(614119172)
    b=f.box
    F=f.face
    def cap(x,y,z,w,d,h,col=LIME):
        b(x,y,z,w,d,h,col)
        b(x,y,z+h,w+.16,d+.16,.12,WHITE)
    def terrace(x,y,z,w,d,h=.79):
        b(x,y,z-.14,w+.28,d+.28,.22,BASE)
        b(x,y,z+.08,w-.15,d-.15,.06,'#bdb5a8')
        for s in [-1,1]:
            cap(x,y+s*(d/2-.09),z,w,.18,h,RED)
            cap(x+s*(w/2-.09),y,z,.18,d-.3,h,RED)
    def rib(p,q,t,r,col):
        # Tapered caps tracing the swept hips.
        def corners(a,scale):
            x,y,z=a
            return [(x+scale*j,y+scale*k,z) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        A=corners(p,t);B=corners(q,r)
        for j in range(4):F([A[j-1],A[j],B[j],B[j-1]],col)

    def roof(x,y,z,w,d,h,r,tip=.67):
        # r is the half-length of the ridge. Three-dimensional upward corner sweep.
        a=w/2;v=d/2
        def pos(k,u,t,shift=0):
            A=a+(r-a)*t;B=v*(1-t)
            s=1 if k<2 else -1
            xx,yy=(s*A*u,-s*B) if k%2==0 else (s*A,s*B*u)
            lift=tip*abs(u)**7*(1-t)**2
            return (x+xx,y+yy,z+h*(.55*t+.45*t*t)+lift+shift)
        def sheet(A,B,C,D,color):
            F([A,B,C,D] if C!=D else [A,B,C],color)
        for k in range(4):
            n=2*max(7,round((a if k%2==0 else v)/.42))
            for j in range(n):
                u=2*j/n-1;l=2*(j+1)/n-1
                p,q=pos(k,u,0),pos(k,l,0)
                p0,q0=pos(k,u,0,-.45),pos(k,l,0,-.45)
                F([p0,q0,q,p],WHITE)
                F([(x,y,z-.45),q0,p0],LIME)
                F([pos(k,u,0,-.085),pos(k,l,0,-.085),q,p],PALE)
                color=TRIM if j%5==0 else JADE if j%2==0 else TILE
                for t1,t2 in [(0,.15),(.15,.42),(.42,.72),(.72,1)]:
                    sheet(pos(k,u,t1),pos(k,l,t1),pos(k,l,t2),pos(k,u,t2),color)
                    # Folded caps follow the upturn in both axes. Taper the
                    # beads where the hip converges rather than crossing it.
                    if j%2==0 or w<27:
                        mid=(u+l)*.5;lift=.076
                        for lo,hi,az,bz,c in [(mid-.32/n,mid,.007,lift,'#336f4a'),
                                            (mid,mid+.32/n,lift,.007,'#204d37')]:
                            sheet(pos(k,lo,t1,az),pos(k,hi,t1,bz),
                                  pos(k,hi,t2,bz),pos(k,lo,t2,az),c)
                if j%2==0:
                    # Shallow stone corbels below the eaves.
                    xs,ys,zs=p0
                    b(x+(xs-x)*.972,y+(ys-y)*.972,zs-.19,.40 if k%2 else .14,
                      .14 if k%2 else .40,.2,WHITE)
            for j in range(7):
                rib(pos(k,1,j/7,.125),pos(k,1,(j+1)/7,.125),.127,.127,PALE)
            px,py,pz=pos(k,1,0)
            b(px,py,pz-.14,.22,.22,.51,PALE)
        if r:
            b(x,y,z+h-.03,2*r+.57,.46,.32,TRIM)
            b(x,y,z+h+.28,2*r+.33,.24,.09,PALE)
            for sign in [-1,1]:
                b(x+sign*r,y,z+h+.03,.29,.39,.64,TRIM)
        else:
            f.lathe(x,y,[(.36,z+h-.21,TILE),(.24,z+h+.08,TRIM),(.32,z+h+.4,JADE),(.17,z+h+.55,TRIM),(0,z+h+.94,TILE)],10)
    class Wall:
        def __init__(self,x,y,k=0):
            self.x=x; self.y=y; self.k=k
            self.a,self.b=((1,0),(0,1),(-1,0),(0,-1))[k]
        def xy(self,u,v):return self.x+u*self.a+v*self.b,self.y+u*self.b-v*self.a
        def cut(self,u,v,z,w,h,c):f.panel(*self.xy(u,v),z,w,h,c,self.k)
        def bar(self,u,v,z,w,d,h,c):b(*self.xy(u,v),z,w,d,h,c,self.k*pi*.5)
        def polygon(self,coords,v,col):
            F([(*self.xy(u,v),z) for u,z in coords],col)
        def window(self,u,z,w=2.28,h=2.1,n=3,offset=.02):
            # Shadow reveal, glazing, sidelights, top vent, and sill.
            c=self.cut;v=offset
            c(u,v,z,w,h,MULLION)
            pitch=(w-.08)/n
            for j in range(n):
                x=u+(j-(n-1)*.5)*pitch
                c(x,v+.021,z+.09,pitch-.067,h*.71,rng.choice(GLASS))
                c(x,v+.021,z+.78*h,pitch-.067,h*.17,rng.choice(GLASS[:3]))
            # Inset sash geometry. A sloping reveal ties the projecting
            # outer frame to the glass and returns a shadow at the lintel.
            def section(d,depth):
                return [(*self.xy(u+side*(w*.5+d),v+depth),alt)
                        for side,alt in [(-1,z-d),(1,z-d),(1,z+h+d),(-1,z+h+d)]]
            inner=section(-.034,.022)
            lip=section(.013,.123)
            outer=section(.076,-.029)
            for i in range(4):
                F([inner[i-1],lip[i-1],lip[i],inner[i]],SILVER if i==1 else MULLION)
                F([lip[i-1],outer[i-1],outer[i],lip[i]],CHAR if i==3 else SILVER)
            c(u,v+.072,z+h*.753,w-.063,.055,CHAR)
            self.bar(u,v+.035,z-.064,w+.078,.152,.078,SILVER)
        def stack(self,u,z,w,h,n,nx=3):
            self.cut(u,.022,z,w,n*h,CHAR)
            for row in range(n):
                self.cut(u,.034,z+row*h+.087,w-.06,.98,SILVER)
                self.window(u,z+row*h+1.14,w-.03,h-1.15,nx,.052)
        def offices(self,width,nx,n,base=2.64,pitch=3.75):
            # Stacked grey spandrels terminate below a row of punched windows.
            cell=width/nx
            for j in range(nx):
                x=cell*(j+.5-.5*nx)
                self.stack(x,base,cell*.635,pitch,n-1)
                self.window(x,base+(n-1)*pitch+1.04,cell*.635,1.98)
            self.bar(0,.06,base+n*pitch+.1,width+.1,.24,.10,DARK)
    def lantern(x,y,z,w,d,h,nx,ny):
        b(x,y,z,w,d,h,CHAR)
        for k in range(4):
            wall=Wall(*[(x,y-d/2),(x+w/2,y),(x,y+d/2),(x-w/2,y)][k],k)
            length,n=(w,nx) if k%2==0 else (d,ny)
            for j in range(n):
                u=length*((j+.5)/n-.5)
                wall.window(u,z+.18,length/n-.09,h-.35,3)
            for j in range(n+1):
                wall.bar(length*(j/n-.5),.31,z,.37,.44,h+.06,WHITE)
    # 8 main rows on a raised basement, recessed ninth and tenth rows under the roof.
    b(0,7.15,-.22,65.2,27.9,3.07,BASE)
    b(0,7.15,2.64,65,27.7,30.61,RUST)
    terrace(0,7.15,33.23,65,27.7,.75)
    for sign in [-1,1]:
        Wall(sign*32.5,7.15,1 if sign==1 else 3).offices(26.9,7,8)
    for side,y in [(0,-6.7),(2,21.0)]:
        wall=Wall(0,y,side)
        # Central curtain wall and the upper brise-soleil screen.
        wall.cut(0,.042,1.02,14.8,32.4,CHAR)
        for j in range(8):
            z=2.65+j*3.78
            wall.window(0,z+.3,14.7,2.98,12,.068)
            wall.bar(0,.115,z-.21,14.8,.17,.58,SILVER)
            for sign in [-1,1]:
                wall.bar(sign*3.65,.152,z+.18,.108,.16,3.25,CHAR)
        for sign in [-1,1]:
            # The front and back photograph both show six bays per half.
            W=Wall(*wall.xy(sign*19.82,0),side)
            W.offices(24.1,6,8)
            W.bar(0,.088,32.67,24.15,.25,.79,WHITE)
            W.bar(0,.104,33.46,24.3,.32,.09,SILVER)
            for u in [-11.96,11.96]:
                W.bar(u,.088,2.65,.64,.24,30.01,RUST)
            # Stepped red loggias, four bays each.
            T=Wall(*wall.xy(sign*23.04,-1.84),side)
            T.bar(0,0,33.47,16.41,.96,.73,RED)
            T.bar(0,.031,34.13,16.58,1.04,.16,WHITE)
            T.bar(0,0,36.34,16.47,.96,.95,RUST)
            T.bar(0,0,36.22,16.50,1.01,.16,DARK)
            for j in range(-2,3):
                T.bar(3.96*j,0,34.2,.68,.82,2.18,RED)
                T.bar(3.96*j,0,34.18,.99,1.01,.29,WHITE)
                T.bar(3.96*j,.47,35.96,.30,.18,.32,LINTEL)
        U=Wall(*wall.xy(0,-1.92),side)
        U.bar(0,0,33.3,15.2,.38,6.33,CHAR)
        for j in range(14):
            U.bar(0,.275,33.54+j*.42,15.4,.26,.11,SILVER)
        for x in range(-7,8):U.bar(x,.312,33.43,.074,.34,6.23,MULLION)
        for s in [-1,1]:
            for u in [9.92,12.23]:U.bar(s*u,.3,33.41,.47,.48,6.27,WHITE)
    lantern(0,7.15,33.51,55.84,21.3,6.0,14,6)
    cap(0,7.15,39.38,56.89,22.6,.2)
    roof(0,7.15,40.05,62.25,30.35,6.47,13.3,1.45)
    # Pair of projecting, lower side towers. Glazed top pavilions occupy
    # only the front of the terraces, as seen in the aerial images.
    for s in [-1,1]:
        x=s*33.08
        b(x,-5.25,-.25,15.96,12.24,2.99,BASE)
        b(x,-5.25,2.64,15.93,12.24,23.25,RUST)
        Wall(x,-11.37).offices(15.0,4,6)
        Wall(x+s*7.965,-5.25,1 if s>0 else 3).offices(11.57,3,6)
        Wall(x-s*7.965,-9.1,3 if s>0 else 1).offices(4.04,1,6)
        Wall(x+s*4.14,.87,2).offices(7.79,2,6)
        terrace(x,-5.25,25.67,15.98,12.24,.65)
        lantern(x,-7.29,26.36,13.85,7.54,2.35,4,2)
        cap(x,-7.29,28.64,14.69,8.2,.13)
        roof(x,-7.29,29.23,19.31,11.72,2.31,6.04,.74)
    # Rear limestone portico, shown in the north-face photograph.
    b(0,23.3,.01,17.65,4.81,1.04,BASE)
    for n in range(6):b(0,26+n*.365,.02,18.25,.365,1.0-.14*n,LIME)
    for x in [-7.58,-4.15,4.15,7.58]:
        b(x,24.86,.91,.922,.95,7.17,WHITE)
        b(x,24.86,7.22,1.23,1.16,.81,LIME)
    b(0,23.5,7.75,16.45,5.75,1.04,WHITE)
    roof(0,23.5,9.12,19.24,7.36,2.16,6.7,.43)
    # Low two-level link galleries and a thin green-tiled canopy.
    for sign in [-1,1]:
        x=sign*29.67
        b(x,-6,-.2,37.63,10.39,2.91,BASE)
        b(x,-8.59,2.67,37.62,5.65,9.73,RED)
        b(sign*44.03,-5.74,2.63,7.25,8.51,9.71,RUST)
        b(x,-12.22,2.47,37.61,2.58,.36,LIME)
        b(x,-12.22,7.88,37.69,2.49,.42,LINTEL)
        b(x,-12.22,8.29,37.77,2.49,.13,WHITE)
        b(x,-12.16,11.94,37.67,2.96,.37,WHITE)
        for j in range(11):
            xx=sign*(11.21+j*3.684)
            b(xx,-13.08,2.7,.63,.71,5.3,RUST)
            b(xx,-13.08,2.7,.72,.81,.45,BASE)
            b(xx,-13.08,8.44,.46,.47,3.53,LIME)
            b(xx,-13.08,11.53,.67,.69,.41,WHITE)
            if j==10:continue
            W=Wall(xx+sign*1.842,-11.46)
            W.window(0,3.23,2.5,3.89)
            W.window(0,8.62,2.66,2.72)
            b(xx+sign*1.842,-13.08,8.42,3.51,.42,.73,RED)
            b(xx+sign*1.842,-13.08,9.14,3.51,.49,.14,SILVER)
        for j in range(96):
            a=x-18.83+j*.3925
            F([(a,-13.92,12.32),(a+.3925,-13.92,12.32),(a+.3925,-10.95,13.11),(a,-10.95,13.11)],JADE if j%2 else TILE)
    # Main portico. Four square piers, three deep open portals, three groups of lights.
    b(0,-13.26,.01,22.5,14.05,2.71,BASE)
    b(0,-7.02,2.68,21.94,.87,10.04,DARK)
    for j in range(-2,3):
        Wall(j*3.95,-7.46).window(0,2.81,3.61,5.04,4)
    for x in [-9.96,-3.42,3.42,9.96]:
        for y in [-19.51,-11.67]:
            b(x,y,2.61,1.38,1.38,6.45,RUST)
            b(x,y,2.61,1.51,1.5,.83,BASE)
            b(x,y,3.43,1.57,1.57,.14,LIME)
            b(x,y,8.64,1.55,1.54,.39,DARK)
    b(0,-13.84,8.92,21.35,12.76,3.82,RUST)
    b(0,-13.84,8.9,21.69,13.04,.36,LIME)
    b(0,-13.84,9.33,21.41,12.83,.12,DARK)
    for x,n in [(-7.24,3),(0,6),(7.24,3)]:
        for j in range(n):
            Wall(x+(j-(n-1)/2)*.924,-20.23).window(0,10.26,.55,1.46,1)
    b(0,-13.84,12.36,21.76,13.18,.16,DARK)
    cap(0,-13.84,12.54,22.25,13.76,.24)
    roof(0,-13.84,13.34,25.8,17.3,4.81,6.5,.79)
    _corners(f,Wall,terrace,lantern,roof)
    # Narrow rainwater pipes, wall brackets and condenser grilles on the
    # less visible rear elevation are generic details, not counted fixtures.
    rear=Wall(0,21.0,2)
    for s in (-1,1):
        for x in (7.74,31.77):
            rear.bar(s*x,.221,0,.112,.147,33.05,'#847265')
            for row in range(9):
                rear.bar(s*x,.199,.77+3.75*row,.162,.252,.104,'#a99887')
        for x,levels in ((11.782,(1,2,3)),(23.83,(1,3,4,6))):
            for row in levels:
                z=2.95+row*3.75
                rear.bar(s*x,.279,z,1.12,.531,.636,'#d9d5c5')
                rear.bar(s*x,.294,z-.085,1.251,.575,.09,'#8f9490')
                rear.cut(s*x,.561,z+.046,1.02,.536,'#606864')
                for j in range(7):
                    rear.cut(s*x,.577,z+.084+j*.073,1.015,.028,'#b2afa3')
    # Two banks of recessed lamps below the portico and bronze door pulls.
    for x in (-6.74,0,6.74):
        for y in (-17.12,-13.8,-10.38):
            b(x,y,8.845,.49,.49,.078,'#6b695d')
            b(x,y,8.836,.32,.32,.021,'#ffde8a')
    for j in range(-2,3):
        for s in (-1,1):b(j*3.95+s*.152,-7.639,3.57,.049,.087,1.127,BRONZE)
    _forecourt(f,rng)
    return True

def _corners(f,Wall,terrace,lantern,roof):
    b=f.box
    def mural(wall,mirror):
        # Layered warm sandstone frame. Abstract mountain, sun and rice stalk
        # silhouettes suggest the reliefs without copying the historical panels.
        wall.bar(0,.057,3.74,8.64,.12,6.71,CHAR)
        wall.bar(0,.15,4.10,7.83,.16,6.04,BRONZE)
        wall.bar(0,.26,4.29,7.48,.16,5.70,SAND)
        for k in (-1,1):
            wall.bar(3.51*k,.35,4.44,.062,.046,5.4,CLAY)
            wall.bar(0,.35,7.14+2.63*k,6.95,.046,.073,CLAY)
        for j in range(9):
            x=-3.42+.76*j
            wall.polygon([(x,5.95),(x+.76,5.95),(x+.76,7.1+.28*sin((j+1)*1.43)),(x,7.1+.28*sin(j*1.43))],.363,CLAY)
        for k in range(16):
            a=k*pi/8; a2=a+pi/8
            wall.polygon([(1.63*mirror,8.31),(1.63*mirror+.68*cos(a),8.31+.68*sin(a)),(1.63*mirror+.68*cos(a2),8.31+.68*sin(a2))],.382,CLAY)
        for j in range(11):
            x=(j-5)*.57;h=1.25+(.5+.5*sin(j*2.46))*1.67
            wall.bar(x,.414,4.76,.09,.10,h,BRONZE)
            for k in range(4):
                v=(2*(k%2)-1)
                z=4.87+h*(.26+.16*k)
                q=[(x,z),(x+.32*v,z+.34),(x+.08*v,z+.18)]
                wall.polygon(q if v>0 else q[::-1],.472,BRONZE)
        for k in range(3):wall.bar(0,.43,4.78+.21*k,6.78,.056,.07,CLAY)
    for s in [-1,1]:
        x=55.76*s
        b(x,-10.68,-.4,15.68,18.65,3.12,BASE)
        b(x,-10.68,2.71,15.52,18.47,9.65,RED)
        for k in range(4):
            wall=Wall(*[(x,-19.915),(x+7.76,-10.68),(x,-1.445),(x-7.76,-10.68)][k],k)
            if k==0 or k==1 and s==1 or k==3 and s==-1:
                mural(wall,s)
                for sign in [-1,1]:
                    wall.stack(sign*(6.06 if k==0 else 7.32),3.0,1.22,2.73,3,2)
            else:
                for j in range(4):wall.window((j-1.5)*3.54,4,2.17,5.76)
            wall.bar(0,.06,11.53,18.63 if k%2 else 15.65,.24,.17,WHITE)
        terrace(x,-10.68,11.83,15.6,18.61,.65)
        lantern(x,-10.68,12.36,11.75,14.3,2.89,5,5)
        roof(x,-10.68,15.67,20.5,22.83,5.65,0,.86)

def _forecourt(f,rng):
    b=f.box
    b(0,-15.2,.02,25.12,13.63,2.71,BASE)
    b(0,-15.2,2.73,25.28,13.7,.10,'#ccc4b3')
    for j in range(-8,9):
        b(j*1.46,-15.2,2.83,.036,13.67,.017,BASE)
    for j in range(9):b(0,-21.8+j*1.48,2.83,25.06,.032,.015,BASE)
    for n in range(16):
        z=2.83-.162*n
        b(0,-22.23-.386*n,-.11,25.56,.394,z+.063,'#c5b9a8')
        b(0,-22.23-.386*n,z-.047,25.61,.407,.05,LIME)
        for side in [-1,1]:
            b(side*12.61,-22.23-.386*n,z-.15,.42,.401,.43,WHITE)
    # Stone riser joints and thin steel handrails above the stair cheeks.
    for side in (-1,1):
        for j in range(6):
            b(side*12.61,-22.23-1.158*j,3.09-.486*j,.062,.062,.551,SILVER)
        for s in (-1,1):
            q=[(side*12.61+s*.046,-22.14-.386*j,3.59-.162*j+h)
               for j,h in [(0,0),(15.4,0),(15.4,.081),(0,.081)]]
            f.face(q if s<0 else q[::-1],SILVER)
        f.face([(side*12.61+s*.046,-22.14-.386*j,3.671-.162*j)
               for s,j in [(-1,0),(-1,15.4),(1,15.4),(1,0)]],SILVER)
    for j in range(16):
        for k in range(-7,8):
            b(k*1.609+(j%2)*.598,-22.43-j*.386,2.661-.162*j,.018,.02,.11,BASE)
    # Edge of the pavement is about 0.20 above the foundation datum.
    for side in [-1,1]:
        def ramp(t,r,z):
            x=12.53+23.6*sin(t*pi*.5)+r*sin(t*pi*.5)
            y=-17.84-(10.74+r)*(1-cos(t*pi*.5))+r
            # Offset along changing normals so the lane turns to face south.
            return side*x,y,2.79-2.57*(3-2*t)*t*t+z
        def quad(points,color):
            f.face(points if side>0 else points[::-1],color)
        for j in range(20):
            t=j/20;t1=(j+1)/20
            quad([ramp(t,-2.58,0),ramp(t1,-2.58,0),ramp(t1,2.58,0),ramp(t,2.58,0)],'#888e8e')
            for s in [-1,1]:
                r=s*2.58
                quad([ramp(t,r-.145,.17),ramp(t1,r-.145,.17),ramp(t1,r+.145,.17),ramp(t,r+.145,.17)],LIME)
                for p in [-1,1]:
                    R=r+p*.145
                    q=[(*ramp(k,R,0)[:2],-.26) for k in [t,t1]]+[ramp(k,R,.17) for k in [t1,t]]
                    quad(q if p<0 else q[::-1],BASE)
    def palm(x,y,h,spread):
        f.lathe(x,y,[(.24,-.22,BASE),(.2,h*.7,'#896042'),(.159,h,'#7a5e39')],7)
        for k in range(14):
            a=k*2.4+rng.uniform(-.08,.08)
            c,s=cos(a),sin(a)
            L=spread*(.78+.35*rng.random())
            drop=(k%4)*.28
            def p(t,r):
                u=L*t
                v=.36*sin(t*pi)*r
                return x+u*c-v*s,y+u*s+v*c,h+L*(t*(1.21-.41*drop)-t*t*(1.01+.72*drop))-.24*abs(v)
            shade=rng.choice(GREEN)
            for j in range(6):
                q=j/6;u=(j+1)/6
                for r in [-1,1]:
                    P=[p(q,0),p(u,0),p(u,r),p(q,r)]
                    if j==0:P=P[:3]
                    if j==5:P.pop(2)
                    f.face(P if r>0 else P[::-1],shade)
    for s in [-1,1]:
        for j in range(5):
            x=15.5+j*3.18
            palm(s*x,-22.38-(x-15.5)*.296,8.54+.45*cos(2.5*x),3.28)
        for j in range(5):
            palm(s*(31.41+3.66*j),-15.86-.74*sin(j*2.1),11.72+1.78*sin(2+j*2.1),3.27)

