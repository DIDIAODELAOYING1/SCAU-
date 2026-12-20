"""Wushan gymnasium, design interpretation after the SCUT drawings and photographs.
https://www.gooood.cn/south-china-agricultural-university-gym-by-scut.htm
https://www.archiposition.com/items/9628ce9147
"""
from math import cos,sin,atan2,hypot,pi
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
from icons_extra import _layer,_edges,_rim,_post,_panel
from east_halls import _glyph

white='#f4f0df'
cream='#e1dcd0'
steel='#6e7878'
glaze='#426271'
def cyl(m,x,y,r,z,h,c=white,n=12):
    m.loop([(x+r*cos(2*pi*k/n),y+r*sin(2*pi*k/n)) for k in range(n)],z,z+h,c)
def rail(m,x,y,length,z,side=0):
    for k in range(round(length/.36)+1):
        m.box(x+k*.36,y,z,.047,.054,1.02,steel)
    m.box(x+length/2,y,z+1.01,length,.12,.09,'#706750')
def stair(m,x,y,w,n,rise,d,top=0):
    for i in range(n):
        m.box(x,y+d*(i+.5),top,w,abs(d)+.015,(i+1)*rise,cream if i%2 else '#d0cec0')
    for u in [x-w/2,x+w/2]:
        a,b=(u,y,top),(u,y+d*n,top+rise*n)
        m.face([a,b,(u,b[1],b[2]+.84),(u,y,top+.84)],white)
def text(m,title,x,y,z,size,north):
    s=-1 if north else 1
    for j,c in enumerate(title):
        a=x+s*size*1.09*(j-(len(title)-1)/2)
        for l,r,b,t in _glyph(c):
            m.face([(a+s*u*size,y,z+v*size)for u,v in [(l,b),(r,b),(r,t),(l,t)]],white)
def canopy(m,x,y,r,h,idx):
    z=h-1.18
    cyl(m,x,y,.228,0,z)
    cyl(m,x,y,.46,z-1.55,.14)
    cyl(m,x,y,.34,z-1.69,.17,'#ffdf8d')
    def point(j,u,a=0):
        t=pi*j/3
        return (x+r*cos(t)*u,y+r*sin(t)*u,z+(h-z)*u+a)
    for j in range(6):
        if (j+idx)%3:
            m.face([point(j,0),point(j,1),point(j+1,1)],['#eee9db','#fbf8ea','#e0dfda'][j%3])
        else:
            for n in range(15):
                f=n/15
                m.face([point(j,f),point(j,f+.017),point(j+1,f+.017),point(j+1,f)],white)
        m.face([point(j,1),point(j+1,1),point(j+1,1,.135),point(j,1,.135)],cream)
        m.face([point(j,0,-.17),point(j,1,-.17),point(j,1,.06),point(j,0,.06)],white)
def court(m,g):
    # Recessed vehicle passage, raised U-shaped deck and independent hexagonal shade trees.
    _layer(m,g,-.19,3.62,'#9b9fa0')
    _rim(m,g,3.62,3.89,white,.22)
    plaza=Polygon([(23,-610),(112,-610),(111,-669),(59,-669)])
    _layer(m,plaza,-.1,.28,'#dad5c9')
    m.box(77,-639,.28,8.7,60,.05,'#848986')
    for y in range(-665,-611,6):m.box(77,y,.34,.13,2,.011,'#fdf0c7')
    # Slightly alternating canopies leave a central axis and follow the pool's angled wall.
    for j,(x,y) in enumerate([(x,-615-r*9.18) for r in range(6) for x in ([39+5*r,60,91,106] if r<2 else [50+4*(r-2),91,106] if r<4 else [62,92,106])]):
        canopy(m,x+(-.95 if j%2 else 0),y,6.65,9.9+(1.62 if round((-615-y)/9.18)%2 else 0),j)
        if j%4==1:
            cyl(m,x,y,1.92,.32,.38,'#a15a3c',20)
            cyl(m,x,y,1.83,.7,.32,'#719656',20)
    # Axial decks above the glazed shop fronts, ramp returns and ribbons of stairs.
    m.box(82,-664,3.5,52,5.8,.45,cream)
    rail(m,56,-661.2,52,3.93)
    for x in range(60,109,8):cyl(m,x,-664,.44,.13,3.41)
    stair(m,100,-647,9,22,.165,-.59,.30)
    stair(m,61,-635,7,22,.165,-.53,.30)
    for a,b in [(61,-655),(99,-655)]:
        m.box(a,b,.1,11,7,3.5,glaze)
        m.box(a,b,3.6,11.8,8,.27,white)
    for j in range(4):cyl(m,52,-625,7.1-j*.96,.285+j*.014,.013,['#c08478','#daafa0','#cf8a78','#e9bcac'][j],32)
    m.box(98,-610.2,.26,16,.64,1.53,'#5d625c')
    text(m,'华南农业大学体育馆',98,-609.86,.54,1.13,True)
    rail(m,18,-678,82,3.93)
def gallery(m,g,h,base,kind):
    # Each pleat is continuous from the bottom reveal to the roof line.
    # Staggered, sloping courses alternate light, medium and dark champagne aluminium.
    colors=('#bba88a','#cbb896','#d6c4a5','#e5d7be','#ece3cd','#f4eddd')
    _layer(m,g,-.02,base,'#334d59')
    _layer(m,g,base,h-.25,'#8f836d')
    _rim(m,g,h-.25,h,'#767d7d',.87)
    _rim(m,g,base-.26,base,cream,.92)
    for length,angle,pt in _edges(g):
        bays=max(1,round(length/3.54));w=length/bays
        for j in range(bays):
            a=j*w
            for k in range(2):
                _panel(m,pt,a+w*k/2+.04,a+w*(k+1)/2-.04,.14,base-.37,.035,['#476876','#5a7d88','#739099'][(j+2*k)%3])
            _post(m,pt,angle,a,.1,.098,.13,base-.4,.09,'#2c3e46')
            if j%2==0:cyl(m,*pt(a,.0,.79)[:2],.25,0,base-.05,cream)
            if j in [bays//2,bays//2-1] and bays>10:
                _post(m,pt,angle,a+w/2,3.42,w,2.1,.21,1.23,white)
                _panel(m,pt,a+.2,a+w-.2,.2,3.33,.12,'#284555')
            for s in [0,1]:
                l=a+w*s/2;r=l+w/2
                def corner(u,v):
                    hh=(h-.26-base)
                    t=v/14
                    x=l+u*(r-l);peak=u if s==0 else 1-u
                    return pt(x,base+hh*t+min(1,t*8,(1-t)*8)*.81*peak,.07+peak*.83)
                for v in range(14):
                    shade=min(5,max(0,round(1.2+v*.17+.77*sin(j*2.6+v*.47))+s+int(v in (2,9,12))))
                    m.face([corner(u,f) for u,f in [(0,v),(1,v),(1,v+1),(0,v+1)]],colors[shade])
            _post(m,pt,angle,a,base,.07,.07,h-base,.09,'#928a7d')
        if length>5:_panel(m,pt,0,length,3.91,4.05,.135,'#96a5a5')
    _layer(m,g.buffer(-.59,join_style=2),h,h+.03,'#c2c8ca')
def mainroof(m):
    def xyz(x,y,dz=0):return (x,y,23.73+2.05*max(0,1-((x-163)/47)**2)+dz)
    for i in range(96):
        x=115.75+i*.987
        def strip(l,r,h,c):
            m.face([xyz(u,v,h) for u,v in [(l,-693),(r,-693),(r,-615),(l,-615)]],c)
        strip(x,x+.987,0,'#bcc5cd')
        strip(x,x+.074,.092,'#e9e8df')
        for y in [-693,-615]:
            m.face([xyz(x,y),xyz(x+.987,y),(x+.987,y,23.61),(x,y,23.61)],steel)
    # Projecting north walk and a glazed double-height break aligned to the entrances.
    for z in (5.65,15.6):
        m.box(156,-610.4,z,70,6.35,.51,cream)
        rail(m,121,-607.28,70,z+.53)
    for x in range(122,192,9):cyl(m,x,-608,.41,0,15.65,cream)
    m.box(176,-612,5.98,12,1.4,17.5,glaze)
    for k in range(7):m.box(170+k*2,-611.24,6,.10,.14,17.55,steel)
    for k in range(6):m.box(176,-611.24,6+3*k,12,.15,.095,steel)
    stair(m,202,-600,13,22,.255,-.52)
    m.box(158,-606.94,5.47,30,.72,2.08,'#606968')
    text(m,'华南农业大学体育馆',158,-606.554,5.74,1.55,True)
    # Low east connector terrace.
    m.box(222.3,-650,0,19,71,5.19,'#607782')
    m.box(222.3,-650,5.19,19.4,71,.48,cream)
    m.box(218.7,-655,5.67,12.4,59,13.05,'#c6b79e')
    m.box(218.7,-655,18.72,12.9,59.4,.38,white)
    for j in range(19):m.box(224.9,-683+3*j,5.67,.2,.19,12.95,steel)
    m.box(229,-636,5.62,17,29,.37,cream)
def build(m,i,points):
    if i not in ('1492101743','1492101744','1492101745','1492101746'):return False
    g=orient(Polygon(points).simplify(.24))
    if i=='1492101746':court(m,g)
    elif i=='1492101744':
        gallery(m,orient(box(114.1,-694.88,212.1,-612.6)),23.7,6.28,i)
        mainroof(m)
    elif i=='1492101743':
        gallery(m,g,13.5,4.65,i)
        for j in range(6):
            x=-27.45+j*7.55
            a=[(x,-655,13.68),(x+7.48,-655,15.46),(x+7.48,-619,15.46),(x,-619,13.68)]
            m.face(a,'#dce0e0')
            m.face([a[1],(a[1][0],-655,13.65),(a[2][0],-619,13.65),a[2]],glaze)
            for y in (-655,-619):m.face([(x,y,13.61),(x+7.48,y,13.61),(x+7.48,y,15.46)],'#a0aab0')
            for j in range(11):m.box(x+7.5,-654+3.35*j,13.66,.075,.102,1.84,white)
        m.box(-12.6,-609.7,4,70,7,.43,white)
        for j in range(9):cyl(m,-43+7.74*j,-607.3,.29,.02,4.04,cream)
        rail(m,-47,-606.3,69,4.43)
        stair(m,-13,-597.9,15,21,.205,-.41)
    else:
        gallery(m,orient(box(234,-653,295.8,-615.6)),14.95,5.6,i)
        m.box(265,-634.5,14.96,59.8,35,.13,'#ced5d5')
        for x in range(236,295):m.box(x,-634.5,15.11,.099,34,.1,white)
        m.box(266,-613.76,5.32,78,7,.48,cream)
        for x in range(234,306,7):cyl(m,x,-611,.32,0,5.38)
        rail(m,228,-610.34,75,5.8)
        mech=g.intersection(box(296,-660,320,-615))
        _layer(m,mech,.01,12.28,'#656e70')
        for j in range(4):
            m.box(300.3,-648+8*j,12.35,6.3,6.4,1.27,'#adb5b3')
            cyl(m,300.3,-648+8*j,2.58,13.62,.15,steel,20)
        for x in range(297,316):
            length=34-(x-304)*2.56 if x>304 else 34
            m.box(x,-618-length/2,14.76,.13,length,.15,white)
        stair(m,276,-600,14,24,.235,-.445)
    return True
