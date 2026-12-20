"""Four grounds. UTM x east / y north. Hardscape dimensions fitted to the mapped tracks.
Reference: https://tyb.scau.edu.cn/tycg/list.htm and SCAU project proposal figs 3-45 to 3-61.
"""
from math import sin,cos,pi,atan2,dist,sqrt,acos,ceil,hypot
from shapely.geometry import Polygon,box,LineString
from shapely.affinity import affine_transform
from east_halls import Frame
# track OSM, display name, pitch length / width, lane color, D area, verge, grass stripe pair, camera
FIELDS={
 'taishan':('865195424','泰山运动场',104,68,'#cf5547','#3667b2','#446fb9',('#327451','#78ae46'),65,42,252,'东区操场。西侧是白色弧形顶棚和彩色座席，蓝色弯道内区南端设投掷扇区。'),
 'huashan':('922693989','华山运动场',103,68,'#bb5343','#bf604e','#458a78',('#315d4d','#548052'),61,44,242,'红色跑道内铺深绿条纹草坪。西侧分段看台中央有三座小棚，北端放置跳高垫。'),
 'liuyi':('969710160','六一运动场',101,67,'#c8553d','#be5742','#679b82',('#42794b','#8eb650'),-69,45,248,'燕山片区。东侧是阶梯看台、围网和白色屏板，北弯道里有篮球场，南端保留两块扇形区。'),
 'qilin':('875393856','启林南运动场',105,65,'#427cc0','#c85342','#4b89c0',('#4c8a4a','#92b948'),59,42,250,'蓝色跑道与红色弯道内区。西侧设绿色阶梯，东侧是计分屏、跳远道和球场。')}
# local origin at mid-field and +y along the track, towards the northern curve
def frames(G):
    byid={d['osm_id']:g for g,d in G['landscape']}
    for k,v in FIELDS.items():
        g=byid[v[0]].minimum_rotated_rectangle
        x,y=g.centroid.coords[0];a,b,c=list(g.exterior.coords)[:3]
        if dist(a,b)<dist(b,c):a,b=b,c
        t=atan2(b[1]-a[1],b[0]-a[0])%pi-pi/2
        yield k,x,y,t
def place(x,y,t,g):
    return affine_transform(g,[cos(t),-sin(t),sin(t),cos(t),x,y])
def flat_areas(G):
    for k,x,y,t in frames(G):
        b=dict(taishan=(-76,51),huashan=(-60,47),liuyi=(-52,55),qilin=(-54,55))[k]
        yield place(x,y,t,LineString([(0,-42),(0,42)]).buffer(48).union(box(b[0],-65,b[1],65)))
def panel(f,x,y,w,d,z,c):
    a,b=w*.5,d*.5
    f.face([(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)],c)
def arc(f,x,y,r,a,b,w,z,c,n):
    for i in range(n):
        u=a+(b-a)*i/n;v=u+(b-a)/n
        f.face([(x+rr*cos(t),y+rr*sin(t),z) for rr,t in [(r,u),(r+w,u),(r+w,v),(r,v)]],c)
def beam(f,a,b,w,c):
    dx,dy,dz=[j-i for i,j in zip(a,b)]
    n=hypot(dx,dy)
    if n<1e-7:
        f.block(a[0],a[1],min(a[2],b[2]),w,w,abs(dz),c);return
    l=hypot(n,dz)
    u=(-dy/n,dx/n,0);v=(-dx*dz/n/l,-dy*dz/n/l,n/l)
    def ring(p):
        return [tuple(p[j]+(m*u[j]+k*v[j])*w*.5 for j in range(3)) for m,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    h,g=ring(a),ring(b)
    for i in range(4):f.face([h[i-1],h[i],g[i],g[i-1]],c)
W='#fff9e5';ST='#485c5d';AL='#dee0da';DARK='#2d454e'
def dash(f,x,y,r,w,h,n,col=W):
    digits=['012345','12','01643','01623','5612','05623','054326','012','0123456','051623']
    lines=[(0,.44,.38,.09),(.19,.22,.09,.43),(.19,-.22,.09,.43),(0,-.44,.38,.09),(-.19,-.22,.09,.43),(-.19,.22,.09,.43),(0,0,.38,.09)]
    for i in digits[n]:
        u,v,a,b=lines[int(i)];panel(f,x+u*w,y+v*h,a*w,b*h,r,col)
def goal(f,small=False):
    w,h,d=(2.45,1.92,1.22) if small else (3.66,2.44,1.72)
    q=.28
    for s in [-1,1]:
        x=s*w
        f.block(x,0,q,.114,.12,h,W)
        f.block(x,d*.5,q,.088,d,.09,W)
        beam(f,(x,0,h+q),(x,d,h+q-.58),.073,W)
        f.block(x,d,q,.069,.07,h-.58,W)
        for j in range(1,6):
            z=q+(h-.58)*j/6
            beam(f,(x,0,z),(x,d,z),.024,AL)
    for y,z,t in [(0,h+q,.12),(d,q,.078),(d,h+q-.58,.088)]:
        f.block(0,y,z,2*w+.105,t,t,W)
    for j in range(1,8):
        f.block(0,d,q+(h-.58)*j/8,2*w,.022,.02,AL)
    for j in range(1,23):
        x=-w+2*w*j/23
        f.block(x,d,q,.022,.025,h-.58,AL)
        beam(f,(x,0,h+q),(x,d,h+q-.58),.02,AL)
def pitch(f,k):
    _,name,l,w,red,dcol,outer,greens,*_=FIELDS[k]
    mid=42.19;R=36.5;lane=1.22
    # Tartan, run-offs, field and curved drainage kerb.
    for rad,z,col in [(R+11.47,.195,outer),(R+8*lane,.21,red),(R,.22,dcol)]:
        panel(f,0,0,rad*2,mid*2,z,col)
        for a in [0,pi]:
            u=f.frame(0,0,a)
            u.face([(rad*cos(pi*j/64),mid+rad*sin(pi*j/64),z) for j in range(65)],col)
    for a in [0,pi]:
        u=f.frame(0,0,a)
        panel(u,R+4*lane,-.5,8*lane,114,.214,red)
        for i in range(9):
            r=R+i*lane
            if i:panel(u,r-lane/2,mid+1.7,.11,1.1,.24,W)
            arc(u,0,mid,r-.048,0,pi,.096,.241,W,64)
            panel(u,r,-.5,.095,114,.244,W)
            if i==8:break
            # Staggered starting positions and exchange markings.
            start=(i*lane*2*pi+.3)/(r+.62)
            for offset,col,width in [(0,W,.137),(.46,'#efc852',.098)]:
                t=start+offset
                u.frame((r+.61)*cos(t),mid+(r+.61)*sin(t),t).face([(-.6,-width/2,.257),(.6,-width/2,.257),(.6,width/2,.257),(-.6,width/2,.257)],col)
            dash(u,r+.61,mid-3.05,.257,1.31,1.67,i+1)
            for j in [-33,-18,-5,12,26]:
                panel(u,r+.3,j,.59,.115,.25,'#eed462' if j<0 else W)
        for v in [mid,-mid,-54,55.4]:panel(u,R+lane*4,v,lane*8,.135,.252,W)
    # Striped turf plus a complete regulation-style set of pitch markings.
    U=w/2;V=l/2
    for i in range(18):
        panel(f,0,(l+2)*((i+.5)/18-.5),w+1.7,(l+2)/18,.235,greens[i%2])
    line=lambda x,y,a,b:panel(f,x,y,a,b,.266,'#fffce8')
    line(0,0,w,.165)
    arc(f,0,0,9.08,0,2*pi,.157,.267,W,60)
    arc(f,0,0,0,0,2*pi,.235,.27,W,16)
    for a in [0,pi]:
        u=f.frame(0,0,a)
        panel(u,U,0,.16,l,.266,W)
        panel(u,0,V,w,.16,.266,W)
        for dep,width in [(16.5,40.32),(5.5,18.32)]:
            for s in [-1,1]:panel(u,s*width*.5,V-dep*.5,.16,dep,.267,W)
            panel(u,0,V-dep,width,.16,.268,W)
        arc(u,0,V-11,0,0,2*pi,.23,.268,W,13)
        ang=acos(5.5/9.15)
        arc(u,0,V-11,9.07,pi*1.5-ang,pi*1.5+ang,.16,.268,W,26)
        goal(u.frame(0,V+.03))
        for s in [-1,1]:
            arc(u,s*U,V,.93,pi if s>0 else -pi/2,1.5*pi if s>0 else 0,.135,.268,W,8)
            u.block(s*U,V,.27,.065,.065,1.58,W)
            u.face([(s*U,V,1.85),(s*(U+.65),V-.2,1.68),(s*U,V,1.44)],'#edbb36')
            goal(u.frame(U+.36,s*24,-pi/2),True)
    if k in ('qilin','taishan','liuyi'):
        for s in [-1,1]:
            u=[(s*3.1,-V-4,.247),(s*28,-V-4,.247),(s*23,-V-10,.247),(s*15,-V-16,.247),(s*8,-V-19,.247)]
            f.face(u if s<0 else u[::-1],'#859458' if k=='qilin' else '#b3a078' if k=='taishan' else '#8d9458')
            arc(f,2.85*s,-V-3.7,0,0,pi*2,1.18,.25,'#a6afad',18)
        if k=='taishan':
            for s in [-1,1]:
                u=f.frame(0,0,0)
                beam(u,(s*4,-V-5,.262),(s*6,-V-14,.262),.14,W)
                beam(u,(s*4,-V-5,.262),(s*18,-V-6,.262),.14,W)
    if k=='huashan':
        for i,(x,col) in enumerate([(-15,'#874733'),(7,'#4788ad')]):
            f.block(x,63,.24,6,4,.93,col);f.block(x,63,1.17,6.1,4.08,.1,'#d8e5e7' if i else '#813f34')
            for s in [-1,1]:f.block(x+2.65*s,60.87,.24,.086,.087,2.1,AL)
            f.block(x,60.87,2.19,5.48,.055,.053,'#edd589')
        for s in [-1,1]:sand(f,22*s,-64*s,5.8,7.7)
def sand(f,x,y,w,l):
    panel(f,x,y,w+.27,l+.27,.269,'#8f8c7f');panel(f,x,y,w,l,.277,'#dfc391')
    for j in range(1,7):panel(f,x,y-l/2+j*l/7,w*.89,.068,.28,'#c9ad7d')
def jump(f,x,y,l):
    panel(f,x,y,3.52,l+10,.245,'#b84938')
    for xp in [-1.49,0,1.49]:panel(f,x+xp,y,.106,l,.262,W)
    for j in [-1,1]:
        panel(f,x,y+j*(l*.5-1.6),3.03,.26,.266,W)
        sand(f,x,y+j*(l*.5+3.5),3.42,7)
def score(f,x,y,z,w,h,c='#273739'):
    for s in [-1,1]:
        f.block(x+s*w*.34,y,.2,.29,.37,z-.1,ST)
        f.block(x+s*w*.34,y,.19,.8,.81,.35,'#a4a39a')
    f.block(x,y,z,w,.5,h,DARK)
    f.front(x,y-.26,z+.14,w-.34,h-.29,c)
    if c=='#273739':
        for j in [-1,1]:f.front(x+j*w*.249,y-.29,z+h*.37,w*.17,.14,'#eca645')
        for j in [.42,.61]:f.front(x,y-.28,z+h*j,.145,.15,'#eca645')
def benches(f,x,y):
    for q in [-1,1]:
        t=f.frame(x,y+q*10,pi*.5 if x<0 else -pi*.5)
        for a in [-4,0,4]:
            t.block(a,0,.24,.088,.089,2.6,ST);t.block(a,-1.8,.24,.089,.089,2.35,ST)
        t.block(0,-.9,2.65,8.38,2.29,.16,'#d7dfdc')
        t.block(0,-.38,.25,7.66,.53,.51,'#819fa4')
        for i in range(11):t.block((i-5)*.69,-.16,.76,.59,.1,.49,'#4681a1')
def seats(f,mid,width,rows,depth,rise,col,base=.37,individual=False):
    # Alternating treads, fascias, steps and individually separated seat shells.
    for i in range(rows):
        y=(i+.5)*depth;top=base+(i+1)*rise
        f.block(mid,y,.12,width,depth+.001,top-.12,'#c4bdad' if i%2==0 else '#d3cebd')
        f.block(mid,y-depth*.49,top-.044,width,.029,.045,'#f4e8c7')
        if individual:
            count=int((width-1.18)/.61);unit=(width-1.18)/count
            for j in range(count):
                x=mid+(j-(count-1)*.5)*unit
                panel(f,x,y+.05,unit-.037,.43,top+.109,col)
                f.front(x,y-.165,top,unit-.037,.11,col)
                f.front(x,y+.267,top+.1,unit-.078,.275,col)
                panel(f,x,y+.27,unit-.078,.056,top+.376,col)
        else:
            panel(f,mid,y+.062,width-1.15,.53,top+.017,col)
            f.front(mid,y-.21,top-.041,width-1.15,.054,col)
        for s in (-1,1):
            f.block(mid+s*(width-.53)*.5,y-depth*.75,top-rise*.5-.071,.53,depth*.51,.071,'#b2aca1')
def taishan_stand(f):
    # Long-span arched roof, open truss facing the green and four seat sections.
    f.block(0,9.2,-.08,125.6,20.1,.44,'#c3c2b8')
    f.block(0,13.3,.36,92,9.7,4.78,'#ece5d5')
    f.block(0,13.3,5.14,93.1,10.2,.23,'#bbc2b5')
    for s in [-1,1]:
        for i in range(10):
            x=s*(2.2+4.54*i)
            f.block(x,18.19,1.6,3.58,.17,2.07,'#51717a')
            f.block(x,18.29,1.57,.085,.135,2.16,AL)
            if i in [2,7]:f.block(x,18.31,.38,2.1,.18,2.55,DARK)
        f.block(s*50,6.8,.36,6.2,11.2,3.41,'#f1ecdf')
        f.front(s*50,1.17,.41,3.3,2.63,DARK)
        f.block(s*50,6.8,3.77,6.6,11.82,.21,'#c8cbbb')
        for i in range(12):
            f.block(s*(54.2+i*.38),6,.37,.39,6,(12-i)*.28,'#ded9c9')
    for j,col in enumerate(['#44966a','#dfaa39','#be433e','#347ab0']):
        seats(f,(j-1.5)*22.5,22.32,10,.853,.435,col,individual=True)
    f.rail(0,9.46,5.36,91,1.13)
    for i in range(-6,7):
        x=i*7.38
        f.block(x,15.5,5.34,.42,.45,7.76-.00178*x*x,AL)
    def roof(x,y):
        k=sqrt(max(0.,1-(x/64)**2))
        return 1.53+12.86*k+1.35*sin(pi*(y+1.8)/22)*k+.4*cos(pi*x/13)*k
    N=48
    for i in range(N):
        a,b=-64+128*i/N,-64+128*(i+1)/N
        for j in range(7):
            l,r=-2.2+j*3.13,-2.2+(j+1)*3.13
            f.face([(x,y,roof(x,y)) for x,y in [(a,l),(b,l),(b,r),(a,r)]],('#f6f2e4','#f5f2e7','#eeecdd','#f0efea')[(i//6)%4])
            if i%6==0:beam(f,(a,l,roof(a,l)+.05),(a,r,roof(a,r)+.05),.121,'#d5d4c6')
        for yp in [-2.2,19.7]:
            z0=roof(a,yp);z1=roof(b,yp)
            for j in [0,1.1]:beam(f,(a,yp,z0-j),(b,yp,z1-j),.235 if not j else .165,AL)
            beam(f,(a,yp,z0),(a,yp,z0-1.1),.105,AL)
            beam(f,(a,yp,z0-1.1*(i%2)),(b,yp,z1-1.1*((i+1)%2)),.131,'#f3f2e9')
    for s in [-1,1]:
        for yp in [-2.2,19.7]:f.block(63.9*s,yp,.25,1.35,1.17,1.46,AL)
    f.block(0,10,5.35,12,4.7,3.12,'#cfcebd')
    f.glass(0,7.61,5.78,11.8,2.42,10,1)
def other_stand(f,k):
    if k=='huashan':
        # Two light ceramic seating banks, with shade between them.
        for s in [-1,1]:
            for j in [0,1]:
                seats(f,s*(16.8+j*19.8),19.55,6,.806,.317,'#739dbe' if j else '#c7e3e4',individual=True)
                f.rail(s*(16.8+j*19.8),4.85,2.24,19.4,.96)
        for j in [-1,0,1]:
            x=4.52*j
            for a in [-2.14,2.14]:
                for y in [.2,4.27]:f.block(x+a,y,.21,.116,.116,3.6,AL)
            for h in range(3):f.block(x,.85+h*1.13,.22,4.28,.94,.55+h*.31,'#d4ceba')
            q=[(x-2.2,-.2,3.8),(x+2.2,-.2,3.8),(x+2.2,4.64,3.8),(x-2.2,4.64,3.8)]
            for i in range(4):f.face([q[i-1],q[i],(x,2.36,4.93)],W)
    elif k=='qilin':
        for j in range(4):
            x=(j-1.5)*27.4
            seats(f,x,26.94,4,.73,.26,'#4d9e87')
            f.rail(x,3.12,1.42,26.84,.84,'#528893')
    else:
        for j in range(4):
            x=(j-1.5)*20
            seats(f,x,19.75,5,.69,.324,'#aaa89c')
        for j in range(27):f.block((j-13)*3.04,3.7,1.89,.099,.109,3.67,'#286352')
        for j in range(8):f.block(0,3.7,1.95+j*.49,79.4,.041,.045,'#407a64')
        score(f,1,3.28,2.85,14.4,5.43,'#e5e5d8')
        t=f.frame(-47.5,1)
        t.block(0,0,.17,11.8,5.08,3.53,'#ece4ce');t.block(0,-.41,3.7,12.43,6.7,.23,AL)
        t.rail(0,-2.68,3.93,11.84)
        for u in [-4.2,-1.4,1.4,4.2]:t.front(u,-2.56,.2,2.32,2.93,'#456a69')
def light(f,x,y):
    t=f.frame(x,y,atan2(-x,y))
    t.block(0,0,.18,1.12,1.12,.82,'#b5b7b1')
    t.post(0,0,.89,.203,16.6,'#9eaaab',8)
    for z in [16.7,17.44]:
        t.block(0,0,z,3.16,.137,.21,ST)
        for i in range(4):
            u=(i-1.5)*.78
            t.block(u,-.21,z-.25,.7,.42,.56,ST);t.front(u,-.43,z-.19,.6,.43,W)
def surround(f,k):
    if k=='qilin':
        score(f.frame(55,0,pi*.5),0,0,2.16,9.43,4.42)
        jump(f,50.6,0,85.2)
        benches(f,54.9,0)
    if k=='liuyi':
        jump(f,48.08,0,78.4)
    if k=='taishan':
        jump(f,-48.6,0,74)
        jump(f.frame(0,-93,pi/2),0,0,61)
        for s in [-1,1]:panel(f,0,s*71,90,52,.187,'#4068ae')
    for s in [-1,1]:
        for a in [-1,1]:
            light(f,46.7*s,61.5*a)
    if k=='huashan':light(f,47,1)
    if k!='taishan':
        x={'huashan':-50.4,'liuyi':50.2,'qilin':-48.95}[k]
        other_stand(f.frame(x,0,pi/2 if x<0 else -pi/2),k)
    # Low perimeter fence with openings to the straight and the paths.
    for s in [-1,1]:
        u=f.frame(0,0,pi if s<0 else 0)
        for j in range(32):
            if j in [4,5,15,16,25,26]:continue
            a,b=pi*j/32,pi*(j+1)/32
            v=lambda t,z:(48.5*cos(t),42.19+48.5*sin(t),z)
            for z in [.72,1.29]:beam(u,v(a,z),v(b,z),.068,'#477671')
            for t in [a,(a+b)/2]:beam(u,v(t,.14),v(t,1.31),.083,'#477671')
def draw(Mesh,G,height):
    for k,x,y,t in frames(G):
        m=Mesh(0,0,height(x,y))
        f=Frame(m,x,y,t)
        pitch(f,k);surround(f,k)
        m.emit('sports',FIELDS[k][1],key=k,x=round(x,2),y=round(y,2),kind='运动场')
def main_stand(m,G):
    _,x,y,t=next(r for r in frames(G) if r[0]=='taishan')
    taishan_stand(Frame(m,x,y,t).frame(-51.7,-.18,pi/2))
def stand_area(k,x,y,t):
    a,b,length={'huashan':(-55.47,-50.45,93),'liuyi':(50.1,54,80),'qilin':(-52.31,-48.95,109),'taishan':(-71.2,-49.5,128)}[k]
    return place(x,y,t,box(a,-length/2,b,length/2))
