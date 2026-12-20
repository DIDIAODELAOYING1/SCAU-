"""Site-specific SCAU dining halls. Local projected coordinates in metres.
Main visual sources, inspected as references, no embedded photos:
https://www.thepaper.cn/newsDetail_forward_19891968
https://www.sohu.com/a/332322695_750868
https://www.sohu.com/a/414725897_761718
https://www.scau.edu.cn/17991/list.htm
The DAOXIANG outline is an interpretation around OSM node 4540665445.
"""
from math import sin,cos,atan2,hypot,pi
from functools import lru_cache
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
from shapely.affinity import affine_transform
from PIL import ImageFont

WHITE='#f1eee1'
SILVER='#ced5d3'
STONE='#c9bead'
SHADOW='#8d9592'
STEEL='#53636a'
INK='#283b45'
GOLD='#ebbe62'
LIGHT='#8ab3bf'
BLUE='#5d8598'
DARK='#395668'
AZURE='#3a7997'
CLAY='#b7705f'
RED='#ab293a'
CHALK='#e2dbcb'

def _arc(x,y,r,a,b,n):
    return [(x+r*cos(a+(b-a)*j/n),y+r*sin(a+(b-a)*j/n)) for j in range(n+1)]

def daoxiang_footprint():
    # The 2005 building has a curved east terrace and a projecting west wing.
    # No OSM building polygon here. Retain adjacent extracted roof fragments.
    q=[(1195.9,531.3),(1225.3,531.3),(1225.3,550.2)]
    q+=_arc(1227,574.2,24,-pi/2,0,14)
    q += [(1251,582.6),(1244.7,582.6),(1244.7,594.6),
          (1188.4,594.6),(1188.4,554.1),(1195.9,554.1)]
    return orient(Polygon([(round(x,3),round(y,3)) for x,y in q]))


@lru_cache(None)
def _glyph(ch):
    # Convert glyph runs into small planar quads on the metal signs.
    for font in ('msyhbd.ttc','simhei.ttf','NotoSansCJK-Bold.ttc','PingFang.ttc'):
        try:
            f=ImageFont.truetype(font,56)
            break
        except OSError:pass
    else:return ()
    data=f.getmask(ch,'L')
    w,h=data.size
    runs=[]
    for j in range(h):
        start=None
        for i in range(w+1):
            on=i<w and data[j*w+i]>=104
            if on and start is None:start=i
            if not on and start is not None:
                runs.append(((start-w/2)/56,(i-w/2)/56,(h-j-1)/56,(h-j)/56))
                start=None
    return runs


class Frame:
    """Positive y points into the building. Positive x is to the observer's right."""
    def __init__(self,m,x,y,a=0):
        self.m=m;self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def pt(self,x,y,z):
        return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c,z)
    def frame(self,x,y,a=0):
        return Frame(self.m,*self.pt(x,y,0)[:2],self.a+a)
    def block(self,x,y,z,w,d,h,col,angle=0):
        self.m.box(*self.pt(x,y,z),w,d,h,col,self.a+angle)
    def face(self,q,col):
        self.m.face([self.pt(*p) for p in q],col)
    def front(self,x,y,z,w,h,col):
        self.face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],col)
    def prism(self,g,z1,z2,col):
        self.m.prism(affine_transform(g,[self.c,-self.s,self.s,self.c,self.x,self.y]),z1,z2,col)
    def post(self,x,y,z,r,h,col,n=12):
        self.m.loop([self.pt(a,b,0)[:2] for a,b in _arc(x,y,r,0,2*pi,n)[:-1]],z,z+h,col)
    def sign(self,text,x,y,z,h,gap,col):
        for j,ch in enumerate(text):
            pos=x+(j-(len(text)-1)*.5)*gap
            for a,b,bottom,top in _glyph(ch):
                self.front(pos+(a+b)*h*.5,y,z+bottom*h,(b-a)*h,(top-bottom)*h+.0003,col)
    def cross(self,x,y,z,w,h,col):
        for s in (-1,1):
            d=.062
            self.face([(x-s*w/2-d,y,z),(x-s*w/2+d,y,z),(x+s*w/2+d,y,z+h),(x+s*w/2-d,y,z+h)],col)
    def steps(self,x,y,w,n=3):
        for j in range(n):self.block(x,y-.36*j,-.39,w,.39,.81-.135*j,STONE)
    def rail(self,x,y,z,w,h=.99,col=STEEL):
        n=max(1,round(w/2.1))
        for j in range(n+1):self.block(x-w/2+j*w/n,y,z,.065,.065,h,col)
        for k in (.27,.53,.79,1): self.block(x,y,z+h*k,w,.07,.048,col)
    def glass(self,x,y,z,w,h,n,bands,colors=(DARK,BLUE,LIGHT),frame=SILVER):
        dx=w/n;dh=h/bands
        self.front(x,y,z,w,h,frame)
        for k in range(n):
            u=x-w/2+dx*(k+.5)
            for j in range(bands):
                self.front(u,y-.022,z+j*dh+.035,dx-.067,dh-.07,colors[(j*3+k*2+k//4+j//3)%len(colors)])
            if k%3==0:self.block(u-dx*.5,y-.045,z,.073,.1,h,frame)
        for j in range(bands+1):
            self.block(x,y-.037,z+dh*j-.031,w,.087,.062,frame)
    def ac(self,x,y,z,angle=0):
        t=self.frame(x,y,angle)
        t.block(0,0,z,1.01,.51,.69,SILVER)
        t.block(-.08,-.26,z+.07,.57,.033,.54,STEEL)
        t.face([(x,-.285,z+.34+y) for x,y in _arc(-.08,0,.225,0,2*pi,10)[:-1]],INK)
        for i in range(3):t.front(.345,-.27,z+.12+i*.11,.174,.026,SHADOW)
    def parapet(self,g,z,h,col,width=.21):
        self.prism(g.difference(g.buffer(-width,join_style=2)),z,z+h,col)


def _sidewalls(m,g,levels,rise,skip,cols=(DARK,BLUE),sill=1.02):
    """Solid and glazed bays alternating around the service elevations."""
    q=list(orient(g).exterior.coords)
    for a,b in zip(q,q[1:]):
        x,y=b[0]-a[0],b[1]-a[1];w=hypot(x,y)
        if w<3 or skip(a,b):continue
        s=Frame(m,*a,atan2(y,x))
        n=max(1,round(w/4.02));pitch=w/n
        for j in range(n):
            pos=pitch*(j+.5)
            for k in range(levels):
                z=.28+k*rise+sill
                s.front(pos,-.022,z-.1,pitch*.78,rise-1.47,CHALK)
                for l in (-1,0,1):s.front(pos+l*pitch*.238,-.052,z,pitch*.223,rise-1.68,cols[(k+j+l)%len(cols)])
                s.front(pos,-.064,z+rise-2.38,pitch*.716,.075,WHITE)
                s.block(pos,-.12,z-.132,pitch*.8,.27,.12,STONE)
            if j%2==0:s.block(pos-pitch*.5,-.044,.31,.27,.15,rise*levels,WHITE)


def _roofgarden(f,x,y,w,d):
    f.block(x,y,9.13,w,d,.52,'#b4a58e')
    f.block(x,y,9.65,w-.52,d-.52,.06,'#7b934b')
    for j,dx in enumerate((-.32,-.16,.05,.28,.21)):
        u=x+w*dx;v=y+d*(.23 if j%2 else -.22);r=min(w*.16,d*.247)
        f.post(u,v,9.64,.15,1.12,'#846040',7)
        q=_arc(u,v,r,0,2*pi,7)[:-1]
        for k,a in enumerate(q):
            b=q[k-1]
            f.face([(*b,10.79),(*a,10.79),(u+.18,v-.4,11.83+.25*(j%3))],('#76934d','#456748','#729357')[j%3])
            f.face([(*a,10.79),(*b,10.79),(u,v,10.3)],'#466d53')


def _xinyuan(m,points):
    """Two-storey Yanshan canteen, after the summer 2024 dining hall refit.

    2022 aerial for the staggered plan, equipment and planted roof:
    https://www.thepaper.cn/newsDetail_forward_19891968
    2025 photos 3 and 4 for the open ground-floor colonnade and upper glazing:
    https://www.scau.edu.cn/2025/0122/c17646a398299/page.htm
    The old incubator letters are omitted. Small directory signs, dimensions,
    interior colours and service elevations are interpretive.
    """
    f=Frame(m,-209.43,533.65,.011951)
    g=Polygon(points)
    q=affine_transform(g,[f.c,f.s,-f.s,f.c,-f.x*f.c-f.y*f.s,f.x*f.s-f.y*f.c])
    tile='#f4f3ec'; cream='#f4d390'; wall='#c67965';metal='#b5bdbc'
    # The two terraces are recessed by different amounts. The lower floor
    # starts behind a deep, walkable porch underneath the glazed upper floor.
    x0=23.1; pitch=8.58; x1=x0+10*pitch; center=(x0+x1)/2
    arcade=q.difference(box(x0,-2,x1,4.86))
    upper=q.difference(box(x0,-2,x1,.85))
    f.prism(q,0,.44,STONE)
    f.prism(arcade,.44,4.17,wall)
    f.prism(upper,4.17,8.84,wall)
    f.prism(q,8.84,9.12,'#d8d4c9')
    f.prism(arcade.buffer(.12,join_style=2),4.17,4.47,CHALK)
    f.parapet(q,9.12,.32,STONE)
    _sidewalls(m,g,2,4.16,lambda a,b:max(a[1],b[1])<536,(DARK,'#708b91'))
    # East and west wings in red ceramic tile, edged in sand yellow.
    for lo,hi in ((0,x0),(x1,128.84)):
        u=(lo+hi)/2; w=hi-lo
        for k in range(2):
            z=.86+4.17*k
            f.glass(u,-.055,z,w-1.51,3.05,round(w/1.42),3,
                    ('#586d70','#798b8d','#6b7a77','#799396'),metal)
            f.block(u,-.19,z-.14,w-1.23,.42,.15,CHALK)
            f.block(u,-.21,z+3.06,w-.48,.48,.18,WHITE)
        f.block(u,-.05,4.16,w-.33,.38,.55,wall)
        f.block(u,-.21,8.51,w-.44,.55,.29,tile)
        for x in (lo+.29,hi-.29):
            f.block(x,-.156,.09,.65,.61,9.89,cream)
            f.block(x,2.71,8.77,.66,5.56,1.21,cream)
    # A blue-tinted roof extension, and the narrow lattice at the west end.
    f.block(15.52,3.28,9.35,14.5,6.18,.15,'#b8ced3')
    for j in range(13):f.block(8.35+j*1.19,3.28,9.5,.053,6.17,.05,SILVER)
    for k in range(6):f.block(1+k*1.27,3,9.43,.21,5.97,.2,WHITE)
    # Smooth paving with pale blue bands in front of three shallow risers.
    f.block(center,-4.87,-.93,89.6,10.08,.992,'#cccac3')
    for y in (-4.23,-8.8):f.block(center,y,.062,89.6,.59,.012,'#a5bcb9')
    for j in range(11):
        f.block(x0+j*pitch,-5.73,.063,.58,8.3,.017,'#a5bcb9')
    for j in range(3):
        f.block(center,-.31-.47*j,-.28,85.59,.5,.72-.126*j,'#d8d5cb')
        f.block(center,-.542-.47*j,.42-.126*j,85.58,.06,.024,'#f4f1e7')
    f.block(center,2.43,.43,85.71,4.94,.025,'#e3e2d8')
    f.block(center,2.33,4.154,85.8,5.38,.356,tile)
    f.block(center,.18,3.94,85.8,.53,.53,tile)
    f.block(center,.27,4.48,85.79,1.47,.16,'#a0a69e')
    # Round white piers, upper floor window boxes and operable vents.
    for j in range(11):
        x=x0+pitch*j
        if j not in (0,10):
            f.post(x,.35,.44,.365,8.65,tile,16)
            f.post(x,.35,.441,.39,.15,CHALK,16)
            f.block(x,2.45,3.925,.38,4.8,.26,WHITE)
        if j==10:continue
        u=x+pitch*.5
        f.block(u,.42,4.48,pitch-.87,1.29,4.45,metal)
        f.block(u,-.21,4.37,pitch-.71,.92,.25,WHITE)
        f.block(u,-.29,8.67,pitch-.7,1.01,.21,WHITE)
        f.glass(u,-.248,4.65,pitch-.97,4.07,6,4,
                ('#566668','#a2a29a','#7e9090','#577478','#91918a'),metal)
        for k in range(7):
            xx=u+(k-3)*(pitch-.97)/6
            f.block(xx,-.34,4.46,.077,.21,4.26,tile)
            if k==6:continue
            cx=xx+(pitch-.97)/12
            if (k+j)%3==0:
                # Top-hung window, tilted outwards at the foot.
                f.face([(cx-.57,-.77,5.77),(cx+.57,-.77,5.77),
                        (cx+.57,-.39,6.66),(cx-.57,-.39,6.66)],'#87a6b1')
                f.block(cx,-.77,5.728,1.21,.07,.069,WHITE)
            elif k in (1,4):
                for l in range(5):f.front(cx-.42+l*.21,-.32,5.74,.074,1.87,'#c8b99f')
        for z in (5.62,6.69,7.71):f.block(u,-.37,z,pitch-.91,.068,.066,WHITE)
        # The full-height rear glazing is set back, catching warm light from inside.
        f.glass(u,4.796,.49,pitch-.04,3.42,7,3,
                ('#908876','#b6aa8a','#c5b595','#8a9084','#95866f'),metal)
        f.block(u,2.91,4.116,2.61,.19,.042,'#fff3bf')
        if j in (1,3,4,5,6,8):
            f.front(u,4.69,.46,3.27,2.64,'#4b4e45')
            for sign in (-1,1):
                # Folded door leaves and paired pulls.
                t=f.frame(u+sign*1.58,4.63,sign*.83)
                t.glass(-sign*.69,0,.47,1.38,2.56,1,1,('#867964',),SILVER)
                t.block(-sign*1.22,-.111,1.19,.045,.09,.65,CHALK)
            f.front(u,4.62,2.96,3.38,.1,'#eed197')
    # Local wayfinding is kept below the arcade, away from the roofline.
    for j,label in ((3,'莘园'),(6,'春晖园')):
        u=x0+(j+.5)*pitch
        f.block(u,4.54,3.075,3.5,.18,.75,'#8d4431')
        f.sign(label,u,4.425,3.145,.6,.87,'#f8e2b9')
    # Split-level roof behind the projecting corridor and open pergola.
    f.block(center,5.77,9.11,85.99,.34,1.24,wall)
    f.rail(center,5.79,10.35,85.95,.71,STEEL)
    for j in range(11):f.block(x0+j*pitch,5.73,9.12,.66,.57,1.43,cream)
    for j in range(28):
        if j%7!=2:f.ac(26.83+j*2.87,5.16,9.13)
    for x2 in (23.4,92.03):
        for j in range(10):f.block(x2+1.81*j,2.18,9.13,.22,7.19,.27,tile)
        for y in (-1.26,1.83):f.block(x2+8.13,y,9.1,16.58,.21,.27,tile)
    f.block(center,-.49,8.89,85.68,1.95,.26,'#c6bca6')
    f.block(center,-1.46,8.87,85.82,.14,.21,WHITE)
    # Roof beds and two low, continuous service ducts from the aerial.
    f.rail(41.71,29.39,9.38,82.85)
    f.rail(101.37,26.35,9.38,35.61)
    for j in range(2):
        y=17.86+j*2.48
        f.block(77.5,y,9.15,49.35,1.31,.71,STEEL)
        f.block(77.5,y,9.86,49.69,1.59,.096,'#948d84')
        for k in range(23):f.block(53.54+2.19*k,y,9.18,.11,1.64,.77,SILVER)
    for j in range(6):
        x=37+7.41*j
        f.block(x,27,9.12,2.05,1.22,1.62,SHADOW)
        f.block(x,27,10.73,2.13,1.45,.16,SILVER)
        f.block(x+1.3,27.04,9.3,1.18,1.09,.77,'#a58a75')
    for x,y,w,d in [(20,17,15,11),(39,13.1,11,8),(113.4,12.4,14,9)]:
        _roofgarden(f,x,y,w,d)
    f.block(11.6,29.24,9.11,13.3,6.74,1.87,wall)
    f.block(11.6,29.24,10.98,13.68,7.06,.23,WHITE)
    for x in (14,23):
        for y in (23,28):f.block(x,y,9.1,.12,.12,3.91,STEEL)
    f.block(18.5,25.5,13.01,9.44,5.37,.12,'#87b0c5')


def _heyuan(m,points):
    # Keep the surveyed outline. The visitor entrance is on the southeast bevel.
    g=orient(Polygon(points))
    f=Frame(m,987.85,271.43,atan2(36.43,-69.29))
    q=affine_transform(g,[f.c,f.s,-f.s,f.c,-f.x*f.c-f.y*f.s,f.x*f.s-f.y*f.c])
    f.prism(q,0,.42,STONE)
    m.prism(g,.42,13.87,'#89a7b3')
    for j in (4.51,9.01):
        m.prism(g.buffer(.115,join_style=2),j,j+.27,SILVER)
    f.prism(q,13.87,14.17,WHITE)
    def entry(a,b):return a[1]<240 and b[1]<253 and max(a[0],b[0])>960
    _sidewalls(m,g,3,4.5,entry)
    roof=q.buffer(-4.75,join_style=2)
    f.prism(roof,14.17,17.15,CHALK)
    f.prism(roof.buffer(.29,join_style=2),17.15,17.4,SILVER)
    f.parapet(roof,17.4,.34,WHITE)
    f.parapet(q,14.17,.35,SILVER)
    # Three connected bays trace the south wall, entrance bevel, and short east return.
    south=Frame(m,927.01,231.79,atan2(-2.64,35.55))
    face=Frame(m,962.56,229.15,atan2(9.85,16.64))
    end=Frame(m,979.2,239,atan2(12.85,8.78))
    for bay,w,n in ((south,35.65,5),(face,19.34,2),(end,15.56,2)):
        bay.block(w/2,-1.8,-.43,w,3.6,.83,STONE)
        bay.block(w/2,-2.82,16.89,w+.32,2.88,.53,WHITE)
        bay.block(w/2,4.25,16.89,w,.46,.49,WHITE)
        if bay is not face:
            bay.block(w/2,1.38,16.93,w,5.62,.37,WHITE)
            bay.block(w/2,-.07,.44,w-.12,.22,13.38,'#81a4b4')
            for j in range(n):
                u=(j+.5)*w/n
                for side in [-1,1]:
                    bay.glass(u+side*1.42,-.206,1.17,1.85,12.3,2,9,(DARK,BLUE,INK),SILVER)
            for j in range(1,12):bay.front(w/2,-.185,.56+j*1.09,w,.039,'#5d8294')
        for j in range(n+1):
            x=j*w/n
            bay.block(x,.1,16.74,.34,8.6,.53,WHITE)
            if j==n and bay is not end:continue
            if bay is face and j==1:continue
            if j==0 and bay is not south:x-=.58
            bay.post(x,-2.39,-.32,.42,17.3,SILVER,16)
            for z in (.11,4.18,8.58,12.98,16.5):bay.post(x,-2.39,z,.431,.059,SHADOW,16)
    for x,y in ((962.56,229.15),(979.2,239)):
        w=Frame(m,x,y)
        w.post(0,0,16.88,4.22,.48,WHITE,22)
        w.post(0,0,-.27,3.6,.66,STONE,20)
    south.glass(32.15,-.32,.5,6.2,16.32,3,10,('#8fa9b0','#829a9f','#b0c0bf'),CHALK)
    for j in range(5):
        south.cross(32.15,-.51,.61+j*3.22,5.88,3.0,WHITE)
        south.block(32.15,-.48,.48+j*3.22,6.24,.29,.15,WHITE)
    face.glass(9.67,-.22,.44,19.15,13.58,14,13,('#415266','#48576a','#606e7c','#384959','#4c6375'),SHADOW)
    for x in (.24,19.09):face.block(x,-.39,.38,.5,.72,14.01,WHITE)
    for x in (5.61,13.72):face.block(x,-.97,.4,.87,1.72,5.51,WHITE)
    face.block(9.67,-.97,5.42,8.91,1.72,1.07,WHITE)
    face.glass(9.67,-1.08,.44,7.22,3.51,6,2,(INK,DARK,STEEL),SILVER)
    for j in range(7):face.block(9.67,-1.24,4.34+.145*j,7.38,.31,.105,STEEL)
    face.block(9.67,-1.52,3.71,7.28,.44,.69,'#be4e34')
    for label,x in [('入口',7.8),('出口',11.54)]:face.sign(label,x,-1.77,3.82,.451,.57,WHITE)
    face.block(9.67,-2.1,4.18,8.3,2.13,.12,'#b9ceca')
    for j in range(8):face.block(5.74+j*1.12,-2.1,4.08,.086,2.12,.15,SHADOW)
    face.sign('荷园',9.67,-.47,7.22,1.67,3.77,GOLD)
    face.steps(9.67,-3.67,17.9,3)
    face.block(9.67,-6.88,-.41,16.6,4.95,.51,STONE)
    for j in range(10):face.block(2.46+j*1.61,-6.88,.105,.044,4.87,.016,CHALK)
    # Curved end pavilion with a ring of blades wrapping the upper storey.
    cx,cy=8.2,23.67
    f.post(cx,cy,17.35,12.39,.31,WHITE,36)
    f.post(cx,cy,17.66,11.54,1.26,STEEL,36)
    for i in range(30):
        a=i*pi/15
        f.block(cx+11.76*cos(a),cy+11.76*sin(a),17.60,.54,.18,1.42,CHALK,a)
    f.post(cx,cy,18.93,12.12,.23,SILVER,36)
    for i in range(18):
        a=i*pi/9;b=(i+1)*pi/9
        f.face([(cx+12.08*cos(t),cy+12.08*sin(t),19.16) for t in (a,b)]+[(cx,cy,19.96)],'#e6e6de' if i%2 else WHITE)
    for i in range(5):
        f.block(25.5+5*i,36,17.4,3.45,5.24,1.02,SHADOW)
        f.block(25.5+5*i,36,18.42,3.64,5.45,.12,SILVER)
        for j in range(5):
            f.block(25.5+5*i,34.6+.71*j,18.54,3.35,.35,.068,STEEL)
    for j in range(3):
        f.block(38,19.5+4.12*j,17.4,21.2,2.75,.27,WHITE)
        for k in range(9): f.block(29+2.25*k,19.5+4.12*j,17.67,2.18,2.56,.053,BLUE)
    # Small circular stairwell at the southwest bend in the footprint.
    f.post(43.34,48.18,17.29,6.02,.53,CHALK,28)
    f.post(43.34,48.18,17.82,5.55,.45,SHADOW,28)
    f.post(43.34,48.18,18.27,5.86,.22,WHITE,28)


def _daoxiang(m,points):
    f=Frame(m,0,0)
    q=orient(Polygon(points))
    # Open roof lightwell. Its exact dimensions are illustrative.
    void=box(1216.7,565.4,1226.3,577.1)
    wing=box(1195,528,1225.31,550.22).intersection(q)
    corner=box(1225.3,550.2,1252,582.6)
    back=q.difference(corner)
    arc=Polygon([(1225.3,582.6),(1225.3,555.25)]+_arc(1227,574.2,18.95,-pi/2,0,14)+[(1245.95,582.6)])
    base=back.union(arc).buffer(.001,join_style=2).difference(void)
    m.prism(q,0,.42,STONE)
    m.prism(base,.4,9.05,SILVER)
    m.prism(q.difference(void),4.39,4.94,WHITE)
    m.prism(base,9.05,9.36,'#d7d7ce')
    f.parapet(base,9.36,.32,WHITE)
    # South elevation seen from block 57, broad blue glazing with a stepped sill.
    s=Frame(m,1195.9,531.3)
    s.glass(14.7,-.076,.57,29.05,3.71,18,2,(AZURE,DARK,INK),WHITE)
    s.glass(14.7,-.077,5.12,29.05,3.39,18,2,('#6da5bb',AZURE,'#5a97ae'),SILVER)
    s.block(14.7,-.12,8.57,29.42,.42,1.03,'#b7c0be')
    for x in (0.18,7.48,21.94,29.24):
        s.block(x,-.19,0,.41,.41,9.41,WHITE)
        s.block(x,-.22,.25,.58,.55,.71,STONE)
    s.block(14.72,-.94,4.32,29.76,2.02,.64,SHADOW)
    s.block(14.72,-1.91,4.53,29.91,.15,.21,SILVER)
    s.glass(14.7,-.21,.43,6.73,3.16,4,2,(INK,DARK),SILVER)
    s.block(14.7,-.29,3.37,7.76,.34,.45,STEEL)
    s.steps(14.7,-.31,22.5,3)
    s.rail(14.7,-1.77,4.98,28.93,1.04,SHADOW)
    s.sign('稻香园',14.7,-1.88,5.11,1.82,4.61,GOLD)
    for k in range(10):
        s.block(1.48+k*2.92,.54,9.53,.074,.077,1.55,STEEL)
    for z in (9.91,10.52,11.01):s.block(14.7,.55,z,27.18,.091,.08,STEEL)
    s.sign('绿色餐饮',14.7,.46,9.73,1.67,4.72,'#27876d')
    for side in (-1,1):
        t=s.frame(29.4 if side>0 else 0,0 if side>0 else 19.49,side*pi/2)
        t.glass(9.86,-.045,.96,18.38,3.25,13,2,(BLUE,AZURE,DARK),WHITE)
        t.glass(9.86,-.045,5.22,18.38,3.26,13,2,(AZURE,LIGHT,BLUE),WHITE)
        t.block(9.84,-.11,4.42,19.84,.25,.54,WHITE)
    # Curved open gallery. Repeating windows and extractor fans behind each pillar.
    for i in range(14):
        a=-pi/2+(i+.5)*pi/28
        t=f.frame(1227+18.948*cos(a),574.2+18.948*sin(a),a+pi/2)
        for z in (.96,5.39):
            t.front(0,-.056,z,1.4,3.24,WHITE)
            t.front(0,-.076,z+.05,1.09,3.09,AZURE)
            t.front(0,-.091,z+2.01,1.11,.081,WHITE)
            if i%3!=1 and z>4:
                t.front(0,-.112,z+2.09,1.1,1.02,SILVER)
                t.face([(x,-.128,z+2.6+y) for x,y in _arc(0,0,.44,0,2*pi,14)[:-1]],STEEL)
                t.cross(0,-.151,z+2.27,.62,.63,SHADOW)
        t.block(0,-5.03,4.42,2.718,.22,.71,CHALK)
        for y in (5.11,4.74):t.block(0,-y,4.63,2.713,.063,.049,STONE)
        t.rail(0,-4.82,5.1,2.687,.99,SHADOW)
        if i%3==0:
            t.block(0,-4.64,.35,.57,.59,4.13,WHITE)
            t.block(0,-4.64,.32,.69,.67,.35,STONE)
        if i%3==2:t.ac(0,-1.15,4.94)
    for i in range(3):
        t=f.frame(1245.95,575.62+2.8*i,pi/2)
        t.glass(0,-.025,.85,2.71,7.93,2,5,(AZURE,BLUE),SILVER)
        t.block(0,-4.52,.35,.48,.51,4.19,WHITE)
        t.rail(0,-4.89,4.94,2.81,1.04,SHADOW)
    for k in range(7):
        a=-pi/2+(k+.5)*pi/14
        t=f.frame(1227+21.6*cos(a),574.2+21.6*sin(a),a+pi/2)
        t.block(0,0,.43,1.45,.53,.79,STEEL)
        t.block(0,0,1.22,1.53,.57,.075,STONE)
        for x in (-.51,.51):
            t.block(x,-.64,.42,.39,.39,.49,SHADOW)
            t.block(x,-.78,.88,.39,.092,.47,STEEL)
    s=f.frame(1227,550.2)
    s.block(5.48,-.25,4.52,4.39,.78,1.62,WHITE,.264)
    s=s.frame(5.41,-.67,.264)
    s.face([(x,-.08,5.33+y) for x,y in _arc(0,0,.89,0,2*pi,24)[:-1]],'#903d3c')
    s.sign('稻香',0,-.11,5.39,.583,.663,WHITE)
    s.sign('园',0,-.11,4.75,.597,.61,WHITE)
    s.sign('饭堂',2.19,-.117,4.94,1.03,1.21,'#963c3b')
    _sidewalls(m,base,2,4.36,lambda a,b:min(a[1],b[1])<552 or min(a[0],b[0])>1225 and min(a[1],b[1])<581,(BLUE,AZURE))
    for i in range(4):
        f.block(1200.84+3.18*i,576.18,9.36,2.68,7.62,.54,SHADOW)
        f.block(1200.84+3.18*i,576.18,9.9,2.8,7.79,.16,WHITE)
        for j in range(6):
            f.block(1200.84+3.18*i,573.26+j*1.14,10.06,2.35,.82,.07,BLUE)
    for a in (0,1):
        f.block(1236.12,582.42+a*5.08,9.36,9.21,3.77,1.4,SHADOW)
        f.block(1236.12,582.42+a*5.08,10.76,9.47,3.93,.15,SILVER)


def build(m,i,points):
    fn={'613936879':_xinyuan,'205491391':_heyuan,'4540665445':_daoxiang}.get(str(i))
    if fn is None:return False
    fn(m,points)
    return True
