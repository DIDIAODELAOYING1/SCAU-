"""Five SCAU landmarks. Local X runs along the facade, local -Y faces out.

Dimensions in metres. Use the axes and envelopes of the five OSM ways.
Details are stylised after the SCAU heritage walk and architectural elevations.
"""
from math import sin, cos, pi, hypot

BRICK = '#b66049'
RED = '#a8493a'
ROSE = '#c67558'
IVORY = '#f5e7cc'
STONE = '#d9cbb4'
JADE = '#397967'
GREEN = '#286552'
RIDGE = '#57927a'
GOLD = '#d3ac65'
GLASS = '#476c75'
BLUE = '#699095'
SHADOW = '#31494d'


class Frame:
    def __init__(self, mesh, points, a):
        self.mesh = mesh
        self.a = a
        self.c, self.s = cos(a), sin(a)
        xs, ys = zip(*[(x*self.c+y*self.s, y*self.c-x*self.s) for x,y in points])
        self.ox = (max(xs)+min(xs))*.5
        self.oy = (max(ys)+min(ys))*.5

    def xyz(self, x, y, z):
        x += self.ox
        y += self.oy
        return (x*self.c-y*self.s, x*self.s+y*self.c, z)

    def face(self, pts, color):
        self.mesh.face([self.xyz(*p) for p in pts],color)

    def box(self, x,y,z,w,d,h,color,a=0):
        self.mesh.box(*self.xyz(x,y,z),w,d,h,color,self.a+a)

    def panel(self, x,y,z,w,h,color,side=0):
        # 0 south, 1 east, 2 north, 3 west
        dx,dy = ((1,0),(0,1),(-1,0),(0,-1))[side]
        self.face([(x+dx*u,y+dy*u,z+v) for u,v in
                   [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],color)

    def block(self,x,y,w,d,h,n,nx,ny,color=BRICK,base=.75,sides=(0,1,2,3),
              glass=GLASS,wide=.58):
        b = self.box
        b(x,y,0,w,d,h,color)
        b(x,y,0,w+.3,d+.3,base,STONE)
        b(x,y,h-.38,w+.65,d+.65,.42,IVORY)
        floor = (h-base-.25)/n
        for side in sides:
            count, length = (ny,d) if side%2 else (nx,w)
            if count<1:
                continue
            dx,dy = ((1,0),(0,1),(-1,0),(0,-1))[side]
            pitch = (length-1.1)/count
            for row in range(n):
                z = base + (row+.20)*floor
                for j in range(count):
                    u = (j+.5-count/2)*pitch
                    cx=x+dx*u+dy*(w/2+.045)
                    cy=y+dy*u-dx*(d/2+.045)
                    self.panel(cx,cy,z,wide*pitch,.625*floor,glass,side)

    def steps(self,x,y,width,n,step=.33,rise=.18):
        for i in range(n):
            self.box(x,y-(n-i-.5)*step,0,width+.12*(n-i),step,(i+1)*rise,
                     IVORY if i%2 else STONE)

    def roof(self,x,y,z,w,d,h,angle=0):
        # Three bands soften the pitch. Turn the eave corners up slightly.
        co,si = cos(angle),sin(angle)
        def pt(u,v,t):
            return (x+u*co-v*si,y+u*si+v*co,z+t)
        r = max(.25*w,(w-d*.8)/2)
        r = min(r,w*.41)
        def ring(t,alt,bend):
            a,b = w/2*(1-t)+r*t,d/2*(1-t)
            return [pt(i*a,j*b,alt+bend*(abs(i*j)**4))
                    for i,j in [(-1,-1),(-.78,-1),(.78,-1),(1,-1),
                                (1,0),(1,1),(.78,1),(-.78,1),(-1,1),(-1,0)]]
        edge = min(.55,h*.12)
        low=ring(0,-.27,edge)
        # Underside of eave.
        for j in range(10):
            self.face([pt(0,0,-.27),low[(j+1)%10],low[j]],GREEN)
        for t,alt,bend,color in [(0,0,edge,RIDGE),(.34,.21*h,edge*.42,JADE),
                                 (.72,.61*h,.04,JADE),(1,h,0,GREEN)]:
            high=ring(t,alt,bend)
            for j in range(10):
                k=(j+1)%10
                face = [low[j],low[k],high[k]]
                if high[k] != high[j]:
                    face.append(high[j])
                self.face(face,color)
            low=high
        self.box(x,y,z+h-.06,2*r+.45,.43,.34,RIDGE,angle)
        for sign in (-1,1):
            self.box(*pt(sign*r,0,h+.16),.42,.42,.39,GOLD,angle)
            for j in (-1,1):
                for t,u,zz,v in [(0,.34,edge,.21*h+edge*.42),
                                 (.34,.72,.21*h+edge*.42,.61*h+.04),
                                 (.72,1,.61*h+.04,h)]:
                    def p(a,b,shift):
                        return pt(sign*(w*.5*(1-a)+r*a)+shift,j*d*.5*(1-a),b+.105)
                    quad=[p(t,zz,-.17),p(t,zz,.17),p(u,v,.17),p(u,v,-.17)]
                    self.face(quad if j<0 else quad[::-1],RIDGE)

    def lathe(self,x,y,profile,n=32):
        # Sequence of (radius, height, material below ring), from bottom to top.
        prev = None
        for r,z,color in profile:
            new=[(x+r*cos(i*2*pi/n), y+r*sin(i*2*pi/n),z) for i in range(n)]
            if prev:
                for i in range(n):
                    j=(i+1)%n
                    face=[prev[i],prev[j],new[j]]
                    if r:
                        face.append(new[i])
                    self.face(face,color)
            prev=new


def _administration(f):
    b=f.box
    # Tall central tower, red masonry piers, vertical glazed central bay.
    f.block(-2.2,7.25,66,27.6,37.7,11,18,8,BRICK,1,(1,2,3))
    f.block(-2.2,-5.55,66,11.9,37.7,11,18,3,BRICK,1,(0,1,3))
    b(-2.2,-.08,36.36,66.55,1.2,1.35,BRICK)
    # Continuous stone trim across both masses.
    for z in [4.2,17.4,33.84,36.52]:
        b(-2.2,4.8,z,66.6,33,.29,STONE)
    for x in (-31.35,-24.2,-17,-9.9,5.5,12.6,19.8,27):
        b(x,-11.77,4,1.03,.73,32.5,ROSE)
        b(x,-11.87,35.85,1.48,.86,.77,IVORY)
    b(-1,-12.01,1,15.1,1.1,37.4,GLASS)
    for j in range(7):
        b(-1+(j-3)*2.43,-12.67,3,.29,.31,35.39,IVORY)
    for j in range(10):
        b(-1,-12.69,4.22+3.31*j,15.28,.28,.17,STONE)
    b(-2.2,4.8,37.62,67.1,33.7,.53,RED)
    f.roof(-2.2,4.8,38.25,70.7,36.6,4.55)
    # Raised base and lateral wings.
    for sign in (-1,1):
        x=-1+sign*39.7
        f.block(x,-5.66,16.8,11.55,23.1,6,5,3,BRICK,1,(0,2))
        b(x,-5.66,4,17.18,12,.32,STONE)
        b(x,-5.66,20,17.3,12.06,.34,IVORY)
        f.roof(x,-5.66,23.52,18.85,13.5,2.15)
        x=sign*55.5
        f.block(x,-10.52,15.1,18.14,25.95,7,4,5,BRICK,1)
        b(x,-10.52,4,15.6,18.52,.33,STONE)
        b(x,-10.52,22.38,15.6,18.52,.34,IVORY)
        for j in (-1,1):
            b(x+j*6.88,-19.82,1,1.3,.66,24.68,ROSE)
        f.roof(x,-10.52,26.38,20.4,17.1,3.25,pi/2)
    # The projecting low central pavilion has a separate green roof.
    b(-.84,-16.48,0,25.3,9.78,1.22,STONE)
    b(-.84,-15.6,1.22,23.8,7.6,7.38,SHADOW)
    for k in range(8):
        x=-.84+(k-3.5)*3.25
        b(x,-20.26,1.2,.83,1.13,7.03,BRICK)
        b(x,-20.26,7.73,1.22,1.48,.6,IVORY)
    b(-.84,-16.25,8.32,25.6,10.02,.68,RED)
    b(-.84,-16.25,9,26.04,10.45,.39,GOLD)
    f.roof(-.84,-16.24,9.7,28.6,12.92,3.3)
    f.steps(-.84,-21.35,21.9,7,.37,.175)


def _historic(f):
    from twin_heritage import historic_roof,west_porch,historic_windows
    b=f.box
    # This U opens to the west, as visible in the digitised footprint.
    f.block(0,8.11,52.55,22.54,11.78,3,15,6,BRICK,1.05,(0,2))
    b(0,8.11,4.36,53,23.17,.37,IVORY)
    b(0,8.11,11.77,53.4,23.6,.43,RED)
    historic_roof(f,0,8.11,12.56,56.43,25.28,3.53)
    historic_windows(f,0,8.11,52.55,22.54,11.78,1.05,15,6,(0,2))
    for sign in (-1,1):
        x=sign*36.55
        f.block(x,-.5,20.8,37.86,10.78,3,5,10,BRICK,1.02)
        b(x,-.5,4.33,21.23,38.3,.29,IVORY)
        b(x,-.5,10.8,21.76,38.83,.43,RED)
        historic_roof(f,x,-.5,11.56,41.39,23.95,3.15,pi/2)
        historic_windows(f,x,-.5,20.8,37.86,10.78,1.02,5,10,(0,1,2,3))
        for j in (-1,1):
            b(x+j*9.73,-19.63,.98,.75,.52,9.77,ROSE)
        # Shaded gallery with balustrade.
        x=sign*18.95
        b(x,-4.2,4.3,14.4,2.13,.34,STONE)
        for j in range(12):
            b(x+(j-5.5)*1.27,-5.18,4.6,.17,.18,.8,IVORY)
        b(x,-5.18,5.39,14.4,.26,.15,IVORY)
        for j in range(4):
            b(x+(j-1.5)*4.66,-4.85,4.57,.43,.42,7.22,RED)
    # Projecting six-column porch, shallow canopy and broad ceremonial stair.
    b(0,-6.44,0,23.91,6.7,1.55,STONE)
    west_porch(f)


def _museum(f):
    b=f.box
    # Horizontal double courtyard. The northern range extends past both wings.
    def wing(x,y,w,d,nx,ny,sides):
        f.block(x,y,w,d,12.15,3,nx,ny,ROSE,.95,sides,GLASS,.53)
        b(x,y,4.44,w+.34,d+.33,.24,STONE)
        b(x,y,8.15,w+.34,d+.33,.22,STONE)
        b(x,y,12.2,w+.21,d+.21,.55,BRICK)
        b(x,y,12.75,w+.25,d+.22,.19,IVORY)
        b(x,y,12.94,w-.77,d-.76,.05,'#acaaa0')
    wing(0,16.1,72.3,12.19,22,3,(0,1,2,3))
    for x in [-22,.45,22.95]:
        wing(x,-.57,9.28,21.13,2,6,(1,3))
    wing(.51,-16.62,54.1,11.08,16,3,(0,1,2,3))
    b(.5,-22.49,0,12.6,.79,11.65,BRICK)
    for n in range(3):
        b(.5,-22.96,1.1+3.66*n,9.57,.28,2.99,GLASS)
        for i in (-1,1):
            b(.5+i*1.58,-23.2,1.1+3.66*n,.23,.3,2.99,IVORY)
        b(.5,-23.19,4.09+3.66*n,11.2,1.1,.33,IVORY)
        if n<2:
            for i in range(11):
                b(.5+(i-5)*1.02,-23.67,4.39+3.66*n,.18,.17,.76,STONE)
            b(.5,-23.67,5.14+3.66*n,10.64,.24,.14,IVORY)
    b(.5,-22.23,11.78,13.31,2.16,1.87,RED)
    b(.5,-22.23,13.65,13.88,2.52,.23,IVORY)
    f.steps(.5,-23.1,10.6,6)


def _hall(f):
    # Reconstructed Hongmantang. SCAU campus heritage walk, photos 4 and 5.
    # A pale central cap over a window drum, with 20 separate perimeter shells.
    white,cap,lip,shadow='#f2f2e9','#d1d2cc','#ccd0cc','#a6b0ad'
    trim,window,glazing='#e4e5da','#415d60','#597576'
    n=20
    pitch=2*pi/n
    def xyz(a,r,z):return r*cos(a),r*sin(a),z
    def post(a,r,z,dr,dt,h,col):
        f.box(*xyz(a,r,z),dr,dt,h,col,a)
    def arcstrip(a,b,r0,z0,r1,z1,c):
        f.face([xyz(a,r0,z0),xyz(b,r0,z0),xyz(b,r1,z1),xyz(a,r1,z1)],c)
    f.lathe(0,0,[(16.1,0,STONE),(16.1,.35,STONE),(15.85,.42,trim),(15.85,.66,STONE),
                 (15.51,.73,trim),(15.51,.94,STONE),(14.64,.94,white),
                 (14.64,1.54,trim),(14.64,1.67,white),(14.50,1.69,trim),
                 (14.5,5.03,glazing),(14.74,5.05,white),(14.74,5.32,white),
                 (11.15,5.32,trim),(11.15,6.72,trim),(11.27,6.74,white),
                 (11.27,6.91,white),(11.11,6.91,trim),(11.11,8.23,window),
                 (11.31,8.24,white),(11.31,8.38,white),(12.18,8.42,lip),
                 (12.18,8.55,white),(11.94,8.60,white)],120)
    # Low, light grey-white cap with an oculus capped by a small raised vent.
    rings=[(11.94*(1-j/24),8.60+3.24*(1-(1-j/24)**2),cap) for j in range(25)]
    f.lathe(0,0,rings,120)
    f.lathe(0,0,[(1.98,11.71,lip),(1.98,11.85,white),(1.77,11.88,trim),
                  (1.77,12.18,window),(2.04,12.19,lip),(2.04,12.27,white),
                  (1.53,12.46,cap),(.75,12.61,cap),(0,12.65,cap)],60)
    f.lathe(0,0,[(.073,12.62,shadow),(.067,12.79,lip),(.025,14.0,shadow),(0,14.05,lip)],10)
    for i in range(n):
        a0=(i-.5)*pitch
        # Geometric clerestory mullions, cap joints and shaped drip edges.
        for k in range(4):
            post(a0+pitch*(k+.5)/4,11.134,6.91,.115,.044,1.32,'#b4c0bd')
        for j in range(20):
            p,q=2.08+j*.49,2.08+(j+1)*.49
            H=lambda r:8.613+3.24*(1-(r/11.94)**2)
            arcstrip(a0-.0017,a0+.0017,p,H(p),q,H(q),'#c2c5c0')
        for h in (1.01,4.97,6.77,8.31):
            r=14.75 if h<6 else 11.35
            for j in range(6):
                arcstrip(a0+pitch*j/6,a0+pitch*(j+1)/6,r,h,r,h+.046,'#babeb7')
        post(a0,14.96,1.01,.11,.12,4.04,'#ced2c8')
        for z in (1.24,2.93,4.66):post(a0,14.96,z,.14,.18,.055,'#888f8c')
        post(a0,1.86,11.84,.19,.085,.37,white)
        post(a0,11.16,6.83,.27,.31,1.53,white)
        post(a0+.5*pitch,11.13,6.88,.13,.083,1.4,trim)
        post(a0,14.72,.93,.75,.46,4.48,white)
        post(a0,14.75,4.95,.91,.65,.35,trim)
        for j in range(1,6):
            post(a0+pitch*j/6,14.52,1.67,.09,.067,3.41,trim)
        for j in range(6):
            a=a0+pitch*j/6;b=a+pitch/6
            for z in (2.64,3.77,4.68):
                arcstrip(a,b,14.555,z,14.555,z+.07,trim)
            arcstrip(a,b,11.166,7.64,11.166,7.73,white)
        # A ring of radial vaults with curved outer fascia. Arch crests descend
        # gently from the sill of the clerestory towards the outer eaves.
        def shell(t,u,dz=0.):
            c=(1-(2*t-1)**2)**.80
            return xyz(a0+pitch*t,11.13+4.22*u,6.74-u*(1.37-1.13*c)+dz)
        for j in range(12):
            t,v=j/12,(j+1)/12
            for k in range(3):
                u,w=k/3,(k+1)/3
                f.face([shell(t,u),shell(t,w),shell(v,w),shell(v,u)],white)
                f.face([shell(v,u,-.17),shell(v,w,-.17),shell(t,w,-.17),shell(t,u,-.17)],lip)
            f.face([shell(t,1,-.17),shell(v,1,-.17),shell(v,1),shell(t,1)],trim)
            f.face([shell(t,1,-.25),shell(v,1,-.25),shell(v,1,-.17),shell(t,1,-.17)],white)
            f.face([xyz(a0+pitch*t,14.5,5.28),xyz(a0+pitch*v,14.5,5.28),shell(v,.8,-.16),shell(t,.8,-.16)],window)
            if j%2==0 and j:
                post(a0+pitch*t,14.52,5.24,.086,.064,shell(t,.8,-.16)[2]-5.24,trim)
    # Low curved entrance canopy aligned with the path on the museum side.
    for j in range(30):
        a=pi/2+pitch*(j/10-1.5);b=a+pitch/10
        arcstrip(a,b,14.4,5.21,16.45,5.21,white)
        arcstrip(a,b,16.45,4.97,16.45,5.21,trim)
        arcstrip(a,b,16.45,4.97,14.4,4.97,lip)
        arcstrip(a,b,14.62,.93,14.62,4.96,window)
    for j in range(4):
        a=pi/2+pitch*(j-1.5)
        post(a,15.8,.79,.43,.50,4.22,white)
    for j in range(7):
        post(pi/2+pitch*(j/2-1.5),14.62,.92,.15,.12,4.06,trim)


def _observatory(f):
    b=f.box
    cement='#c2bfb3'
    f.block(-7.7,4.17,41.38,7.65,9.06,2,13,2,cement,.71)
    f.block(20.84,-2.47,15.25,14.36,8.56,2,5,4,cement,.71)
    # Two cylindrical observing rooms with hemispherical metal covers.
    for x,y in [(-12.52,1.22),(8.04,-1.13)]:
        f.lathe(x,y,[(5.12,0,STONE),(5.12,.7,STONE),(4.93,.74,IVORY),
                    (4.93,4.51,cement),(5.11,4.67,IVORY),(4.93,4.9,STONE),
                    (4.93,8.87,cement),(5.2,9.12,IVORY),(4.36,9.33,STONE),
                    (4.36,9.75,IVORY),(4.29,11.83,cement),
                    (4.51,12.22,IVORY),(4.56,12.44,GLASS)]+
                [(4.56*cos(i*pi/14) if i!=7 else 0,12.44+3.73*sin(i*pi/14),
                 '#80999b') for i in range(1,8)],24)
        for j in range(12):
            a=j*pi/6
            for z in (1.65,5.66):
                f.box(x+4.94*cos(a),y+4.94*sin(a),z,.15,1.09,2.08,GLASS,a)
        for j in range(14):
            def v(t,w):
                return (x+w,y-4.61*cos(t),12.44+3.81*sin(t))
            a,c=pi*j/14,pi*(j+1)/14
            f.face([v(a,-.39),v(a,.39),v(c,.39),v(c,-.39)],SHADOW)
    b(-2.02,.1,0,8.6,2.33,8.9,cement)
    b(-2.02,-1.17,.7,4.31,.24,3.25,SHADOW)
    b(-2.02,-1.35,4,6.48,1.8,.44,IVORY)
    b(-2.02,-1.27,5.12,4.31,.24,2.49,GLASS)
    b(-2.02,-1,8.77,8.84,1.9,.51,IVORY)
    f.steps(-2.02,-1.32,5.88,4)


_BUILDERS = {
    '614119172': (.01194, _administration),
    '614119155': (-pi/2+.08842, _historic),
    '205503560': (-.01887, _museum),
    '205489317': (0, _hall),
    '360701428': (.04554, _observatory),
}


def build(m, id, points):
    if str(id)=='693383712':
        from twin_heritage import pavilion
        pavilion(Frame(m,points,pi))
        return True
    spec = _BUILDERS.get(str(id))
    if spec is None:
        return False
    angle, fn = spec
    fn(Frame(m,points,angle))
    return True
