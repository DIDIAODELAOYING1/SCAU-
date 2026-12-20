"""Early campus and first two lecture buildings. Simplified photo reconstructions.
https://scau.edu.cn/2025/0220/c18772a399504/page.htm
https://scau.edu.cn/2025/0220/c18772a399726/page.htm
https://scau.edu.cn/2025/0220/c18772a399727/page.htm
https://www.thepaper.cn/newsDetail_forward_9841528
https://www.sohu.com/a/331521663_750868
"""
from math import pi,tau,radians,atan2,cos,sin,hypot
from shapely.geometry.polygon import orient
from east_halls import Frame
from icons_scau import Frame as Roof

BRICK='#bc5e42'
RED='#ae4430'
PINK='#d09883'
STONE='#b4a18a'
IVORY='#f6eddb'
WHITE='#f1f2e9'
JADE='#2a7766'
SILL='#c8ccc4'
GLASS='#40616b'
TEAL='#709291'
GOLD='#cf9c46'
INK='#293e44'
SLATE='#718487'


def glazing(f,x,y,z,w,h,n=4,frame=SILL,glass=GLASS):
    f.front(x,y,z,w,h,frame)
    for j in range(n):
        f.front(x+w*((j+.5)/n-.5),y-.033,z+.082,w/n-.089,h-.164,glass)
    f.front(x,y-.053,z+h*.724,w,.059,frame)


def stair(f,x,y,width,n,h):
    for j in range(n):
        f.block(x,y-.336*j-.158,-.51,width,.348,.51+h*(1-j/n),IVORY if j%2==0 else '#e4dcca')
    for s in (-1,1):
        for j in range(n):
            f.block(x+s*width*.5,y-.336*j-.153,-.42,.31,.36,.73+h*(1-j/n),STONE)


def roof(f,x,y,z,w,d,h):
    origin=f.pt(x,y,0)
    r=Roof(f.m,[origin[:2]],f.a)
    r.roof(0,0,z,w,d,h)
    # Glazed ribs follow the two long, lightly swept roof slopes.
    for k in range(-int(w*.986),int(w*.986)+1):
        x0=k*.5
        top=max(.25*w,(w-d*.8)/2)
        top=min(top,w*.41)
        for s in (-1,1):
            prev=None
            for u,t in [(0,0),(.34,.21),(.72,.61),(1,1)]:
                bend=min(.55,h*.12)*max(0,(abs(x0)*2/w-.78)/.22)*(1-u)**2
                pos=(x0*(1-u)+top*(x0*2/w)*u,s*d/2*(1-u),z+h*t+bend+.033)
                if prev:
                    a,b,c=prev;X,Y,Z=pos
                    q=[(a-.051,b,c),(a+.051,b,c),(X+.051,Y,Z),(X-.051,Y,Z)]
                    r.face(q if s<0 else q[::-1],'#4c9073')
                prev=pos


def heritage(m,i,g):
    angle={'614119153':95.25,'614119152':-84.75,'371361763':4.34}[i]
    is4=i=='371361763'
    f=Frame(m,*g.centroid.coords[0],radians(angle));b=f.block
    w=40.94 if is4 else 38.54
    # Half-sunken ground storey and two open galleries.
    b(0,0,-.41,w+.24,20.8,2.48,STONE)
    b(0,0,1.996,w+.59,21.18,.33,IVORY)
    b(0,1.29,2.31,w,18.03,8.268,BRICK)
    for s in (-1,1):
        b(s*(w/2-2.83),-8.765,2.31,5.69,3.31,8.25,BRICK)
        for j in range(2):
            glazing(f,s*(w/2-2.83),-10.446,3.192+j*4.126,3.29,2.581,4,STONE,GLASS)
        for j in range(5):
            side=f.frame(w*s/2,3.904*(j-2),s*pi/2)
            for k in range(2):glazing(side,0,-.033,3.212+k*4.126,2.068,2.59,3,STONE)
    for j in range(10):
        x=w*((j+.5)/10-.5)
        rear=f.frame(x,10.33,pi)
        for k in range(2):glazing(rear,0,-.046,3.176+4.126*k,2.125,2.51,3,STONE)
        glazing(f,x,-10.422,.562,2.02,.955,4,STONE,INK)
        glazing(rear,0,-.13,.562,2.02,.955,4,STONE,INK)
    pitch=(w-11.10)/5
    for j in range(5):
        x=(j-2)*pitch
        for k in range(2):
            z=2.334+k*4.125
            if j==2 and k==0:
                b(0,-7.81,z,3.64,.211,3.026,'#633d32')
                glazing(f,0,-7.942,z+.26,3.259,2.68,4,STONE,INK)
                b(0,-7.895,z+3.12,3.677,.139,.814,IVORY)
            else:glazing(f,x,-7.772,z+.65,pitch-.81,2.737,5,STONE,GLASS)
            if j!=2 or k>0:
                b(x,-10.103,z+.043,pitch,.234,.431,PINK)
                b(x,-10.103,z+.993,pitch,.296,.132,IVORY)
                for v in range(9):
                    b(x+pitch*((v+.5)/9-.5),-10.102,z+.461,.139,.175,.547,PINK)
        for sign in (-1,1):
            X=x+sign*pitch/2
            q=[(X,-10.33,9.28),(X-sign*.71,-10.33,10.018),
               (X-sign*1.23,-10.33,10.286),(X,-10.33,10.426)]
            f.face(q if sign<0 else q[::-1],PINK)
    for j in range(6):
        x=(j-2.5)*pitch
        f.post(x,-10.016,2.28,.33,8.17,PINK,12)
        for z in (2.29,6.31,10.11):b(x,-10.016,z,.858,.872,.315,'#c58b76')
    b(0,-9.164,6.197,w-10.93,2.934,.273,PINK)
    b(0,0,10.403,w+.69,21.82,.319,IVORY)
    roof(f,0,0,10.73,w+2.31,22.584,3.023 if is4 else 3.12)
    if is4:roof(f,0,-9.12,6.506,w-8.64,4.73,1.49)
    stair(f,0,-10.47,8.288,13,2.334)
    for s in (-1,1):
        for j in range(13):b(s*1.397,-10.66-.336*j,-.09,.285,.36,2.83-j*.178,STONE)
        f.post(s*4.16,-10.63,2.36,.23,.54,PINK)
        f.post(s*4.16,-10.63,2.9,.15,.34,IVORY)


def alumni(m,g):
    f=Frame(m,*g.centroid.coords[0],.004);b=f.block
    b(0,0,-.427,26.68,10.11,1.286,STONE)
    b(0,0,.859,26.67,10.07,3.455,BRICK)
    b(0,1.21,4.31,23.53,7.32,1.963,BRICK)
    for s in (-1,1):
        glazing(f,s*7.716,-5.065,1.652,5.821,2.134,6,'#6d4336')
        for j in range(5):
            b(s*(4.87+j*1.433),-5.209,1.219,.96,.31,.328,'#87503c')
            b(s*(4.87+j*1.433),-5.219,1.547,1.176,.296,.169,'#718443')
    for j in range(-4,5):
        glazing(f,j*2.473,-2.487,4.423,1.298,1.594,2,'#5e332a',INK)
        glazing(f.frame(0,5.088,pi),j*2.704,-.013,1.763,1.749,2.097,3,STONE)
    glazing(f,0,-5.092,.86,3.18,2.951,4,'#66352c',INK)
    for s in (-1,1):
        b(s*3.443,-5.452,.766,.465,.57,2.98,RED)
        b(s*2.061,-5.141,1.496,.335,.142,1.866,GOLD)
    roof(f,0,1.034,6.239,25.847,8.888,1.310)
    roof(f,0,-5.34,3.84,8.687,2.712,.652)
    stair(f,0,-5.099,6.54,6,.861)


def bust(f):
    b=f.block
    b(0,0,-.442,4.954,3.426,.547,STONE)
    b(0,0,.105,4.749,3.214,.311,'#6c884e')
    b(0,0,.371,2.197,1.69,1.894,'#623c38')
    b(0,0,2.265,2.39,1.869,.118,'#79473b')
    f.sign('丁颖教授像',0,-.866,1.616,.217,.24,GOLD)
    for j in range(3):b(0,-.856,1.402-j*.111,1.15-.107*j,.026,.037,GOLD)
    # Sculpted shoulder and head profile above the red stone pedestal.
    last=None
    for h,w,d,y in [(2.38,.757,.368,0),(2.586,.702,.417,0),(3.003,.490,.271,.01),
                    (3.619,.573,.32,.035),(3.91,.521,.266,.019),(4.030,.224,.202,.049),
                    (4.127,.152,.152,.011),(4.214,.184,.251,-.021),(4.41,.25,.259,-.018),
                    (4.622,.219,.239,-.017),(4.685,.14,.177,-.022),(4.71,.031,.068,-.04)]:
        new=[(w*cos(tau*j/14),y+d*sin(tau*j/14),h) for j in range(14)]
        if last:
            for j in range(14):
                f.face([last[j-1],last[j],new[j],new[j-1]],'#cca14c' if j%3 else '#e0b75c')
        last=new
    f.face(last,GOLD)
    b(0,-.285,4.319,.074,.119,.143,GOLD)
    for i,pts in enumerate([[(-.456,-.011,3.901),(-.708,-.102,3.204),(-.492,-.533,2.65)],
                            [(.46,-.028,3.901),(.810,-.021,3.318),(.503,-.282,3.054)]]):
        prev=None
        for (x,y,z),r in zip(pts,(.159,.128,.095)):
            q=[(x+r*cos(tau*j/8),y+r*sin(tau*j/8),z) for j in range(8)]
            if prev:
                for j in range(8):f.face([q[j-1],q[j],prev[j],prev[j-1]],GOLD)
            prev=q
    f.face([(-.451+.358*cos(tau*j/22),-.480,2.738+.339*sin(tau*j/22)) for j in range(22)],'#daae59')
    for s in (-1,1):
        f.face([(s*.181,-.222,4.018),(s*.266,-.306,3.806),(0,-.321,3.68)],'#e3bb61')
        b(s*.116,-.284,4.449,.108,.031,.036,'#845b25')


def first(m,g):
    f=Frame(m,-826,55,radians(-.70));b=f.block
    m.prism(g,0,22.15,'#dbd4bf')
    for k in range(7):
        z=k*3.682
        m.prism(g.buffer(.259,join_style=2),z,z+.219,IVORY)
    m.prism(g.buffer(-.193,join_style=2),22.313,22.414,'#bfb9a9')
    m.prism(g.difference(g.buffer(-.198,join_style=2)),22.301,22.786,WHITE)
    pts=list(orient(g).exterior.coords)
    for (x,y),(X,Y) in zip(pts,pts[1:]):
        w=hypot(X-x,Y-y)
        if w<3.2:continue
        side=Frame(m,x,y,atan2(Y-y,X-x))
        n=max(1,round(w/4.036));pitch=w/n
        for k in range(6):
            z=.232+k*3.682
            for j in range(n):
                u=pitch*(j+.5)
                glazing(side,u,-.037,z+.746,pitch-.25,2.011,4,WHITE,GLASS if (j+k)%4==0 else TEAL)
                side.block(u,-.235,z+2.777,pitch,.555,.143,SILL)
                if k and j%3==1:
                    side.block(u+1,-.277,z+.079,1.019,.572,.722,WHITE)
                    side.front(u+.89,-.588,z+.163,.555,.53,SLATE)
    b(0,-.531,.151,13.67,.921,4.19,'#876f5d')
    glazing(f,0,-1.031,.404,12.998,3.41,11,STONE,INK)
    for x in (-6.223,-3.053,3.053,6.223):b(x,-1.658,.34,.635,1.838,3.909,SLATE)
    for x,text in [(-3.053,'海洋学院'),(3.053,'第一教学大楼')]:
        b(x,-2.614,1.18,.539,.102,2.363,IVORY)
        for k,ch in enumerate(text):
            f.sign(ch,x,-2.69,3.403-(k+1)*(2.057/len(text)),.349,.376,INK)
    b(0,-1.423,3.937,14.17,3.387,.472,SLATE)
    b(0,-.585,6.951,15.19,1.476,1.758,'#c6aa83')
    for j,ch in enumerate('教學大樓'):
        x=(j-1.5)*1.662
        b(x,-1.358,7.111,1.387,.124,1.372,IVORY)
        f.sign(ch,x,-1.438,7.386,1.012,1.15,'#416356')
    stair(f,0,-2.432,12.79,3,.437)
    b(-41,37,22.362,17.94,10.97,2.713,'#e7deca')
    b(-41,37,25.056,18.47,11.486,.203,WHITE)
    b(41.5,11.33,22.38,8.812,8.47,1.974,'#d6cbb3')
    bust(f.frame(0,-7.032))


def second(m):
    f=Frame(m,-1155.85,-.50,radians(4.84));b=f.block
    for x,y,w,d in [(-.8,36.397,69.12,17.141),(0,14.487,62.411,9.462),
                     (-17.56,15.28,10.228,29.781),(17.56,15.28,10.228,29.781)]:
        b(x,y,0,w,d,19.23,WHITE)
        b(x,y,19.222,w+.53,d+.58,.38,SILL)
        b(x,y,19.587,w-.296,d-.41,.08,'#abaeaa')
        for angle,L,D in [(0,w,d),(pi,w,d),(pi/2,d,w),(-pi/2,d,w)]:
            t=f.frame(x,y,angle);n=max(1,round(L/3.83))
            for k in range(5):
                for j in range(n):
                    X=L*((j+.5)/n-.5)
                    t.front(X,-D/2-.025,.427+k*3.82,L/n-.515,.832,'#d8c5bd')
                    glazing(t,X,-D/2-.065,1.38+k*3.82,L/n-.515,1.81,3)
            t.block(0,-D/2,19.527,L,.239,.49,WHITE)
    for j in range(5):
        z=j*3.824
        b(0,5.268,z,28.42,9.077,.426,WHITE)
        if j:
            b(0,1.845,z+.426,26.775,.53,.919,'#ca7b65')
            b(0,1.845,z+1.345,26.775,.625,.124,WHITE)
    for x in (-11.16,-3.72,3.72,11.16):
        f.post(x,1.241,.341,.564,15.865,RED,16)
        b(x,1.241,0,1.293,1.274,.905,IVORY)
    for s in (-1,1):
        x=s*17.71
        b(x,4.11,.002,9.112,8.14,20.57,WHITE)
        b(x,4.11,20.56,10.374,9.418,.467,IVORY)
        b(x,4.11,21.024,8.807,8.112,.85,JADE)
        b(x-s*3.692,-.105,.09,.765,.42,20.46,RED)
        for j in range(5):
            b(x,4.113,3.149+j*3.827,9.163,8.311,.648,SILL)
            glazing(f,x,-.10,1.26+j*3.827,4.55,1.613,4)
    b(0,3.966,15.807,27.72,7.965,1.269,WHITE)
    for j in range(13):b((j-6)*2.114,4.611,17.059,.231,7.712,1.873,IVORY)
    b(0,4.532,18.853,27.51,7.934,.946,JADE)
    stair(f,0,.64,12.287,6,.863)
    b(0,5.165,.377,15.281,9.176,.488,RED)
    b(0,9.72,.81,12.946,.25,2.962,WHITE)
    glazing(f,0,9.545,.913,12.12,2.613,10,WHITE,GLASS)


def build(m,i,g):
    if i=='614119192':first(m,g)
    elif i=='362332924':second(m)
    elif i=='857432476':alumni(m,g)
    elif i in ('614119153','614119152','371361763'):heritage(m,i,g)
    else:return False
    return True
