"""Outdoor courts, Wushan campus. All XY coordinates are local projected metres.

References: OSM archived ways, SCAU campus map, university venue photos
https://tyb.scau.edu.cn/tycg/list.htm and campus upgrade proposal figures 3-43,
3-54, 3-57, 3-59, 3-62. Reconstructed courts are marked separately. Colour,
line widths, fencing and fittings represent the campus at model scale.
"""
from math import atan2, cos, sin, pi, dist, hypot, ceil, acos
from collections import Counter,defaultdict
import shapely as sh
from shapely.affinity import affine_transform
from shapely.geometry import box,Polygon,Point,LineString
from east_halls import Frame

TITLES={'basketball':'篮球场','tennis':'网球场','badminton':'羽毛球场','volleyball':'排球场','pickleball':'匹克球场'}

def _axis(g):
    rect=g.minimum_rotated_rectangle
    a,b,c,*_=rect.exterior.coords
    if dist(a,b)<dist(b,c):a,b,c=b,c,rect.exterior.coords[3]
    return *rect.centroid.coords[0],dist(a,b),dist(b,c),atan2(b[1]-a[1],b[0]-a[0])%pi

def _xy(x,y,a):
    return [cos(a),-sin(a),sin(a),cos(a),x,y]

def _rect(x,y,l,w,a):
    return affine_transform(box(-l/2,-w/2,l/2,w/2),_xy(x,y,a))

def _group(x,y,t):
    if x>950:
        if y>250:return '启林北',('北篮' if t=='basketball' else '北排' if t=='volleyball' else '北匹')
        return '启林南','南'+TITLES[t][0]
    if x>430:
        k=('泰东' if x>680 else '泰北' if y>-390 else '泰西南')
        return '泰山',k+TITLES[t][0]
    if x<-1300:return '华山','华'+TITLES[t][0]
    if y>400:return '六一','六一北弯' if x<0 else '燕山宿舍'
    if y<-430:return '黑山','黑山'
    if x<-700:return '主区','主'+TITLES[t][0]
    return '嵩山','嵩'+TITLES[t][0]

def layout(G):
    """Return display plans with metadata. Preserve original GIS objects."""
    fields=[]; numbers=Counter()
    def add(g,t,i='',note='',source='OpenStreetMap'):
        x,y=g.centroid.coords[0]; zone,group=_group(x,y,t)
        numbers[zone,t]+=1
        n=numbers[zone,t]
        hoops=(1 if i=='922693994' else 2) if t=='basketball' else 0
        name=zone+TITLES[t]+(' · 半场' if hoops==1 else ' '+str(n))
        ident='osm:'+i if i else 'scau:'+zone+':'+t+':'+str(n)
        fields.append((g,dict(name=name,kind='pitch',sport=t,osm_id=i,source=source,
             zone=zone,review=note,court_id=ident,group_id=group,hoops=hoops)))
    for g,d in G['landscape']:
        t=d['sport']
        if d['kind']!='pitch' or t not in TITLES:continue
        i=d['osm_id']; source='OpenStreetMap';note=''
        x,y,l,w,a=_axis(g)
        if i=='969710162':
            # The OSM way includes the broad shoulder at the north bend.
            g=_rect(x+2,y,28.3,15.3,a);note='北弯道内按单片场和周边缓冲带表现'
        elif i=='918104242':
            g=_rect(x+13.8*cos(a),y+13.8*sin(a),l,w,a);note='原轮廓与车道相交，场地沿长边北移示意'
        elif i=='1207103157':
            g=_rect(x-.7*sin(a),y+.7*cos(a),13.45,6.32,a);note='缩小至球线范围并避开南侧路缘'
        elif i=='912254646':
            g=_rect(x,y,24.4,11.15,a);note='避开相邻建筑，保留双打线范围'
        elif i=='875393852':
            t='volleyball';g=_rect(x,y,18.3,9.2,a)
            note='嵩山西侧一片根据校园图与修缮建议书推定为排球场'
            source+=' + 校园图、建议书图3-57'
        elif t=='badminton' and x>1000:
            # The official aerial photo shows a 6-by-2 bank and a transverse
            # row of three. The reported repair quota is not a land survey.
            t='pickleball';note='按体育学院航拍示意，部分场地可兼用羽毛球'
            source+=' + 体育学院实景、建议书图3-62'
            if y<330:
                g=_rect(1158.75 if y<310 else 1160.25,y,13.51,6.35,a)
                note+='，横排东移避开底图屋顶'
        elif i=='922693994':
            note='原地图 hoops=1，按单篮架半场处理'
        add(g,t,i,note,source)
    def extra(x,y,l,w,a,t,ref):
        add(_rect(x,y,l,w,a*pi/180),t,note='位置与尺寸按资料估算',source=ref)
    for y in (348,308):
        for x in (1194,1214,1234):
            extra(x,y,27.5,14.7,90.6,'basketball','校园图、建议书图3-62')
    extra(1175.2,348,18,9,90.6,'volleyball','体育学院启林北航拍、建议书图3-62')
    for x in (1134.3,1152.6):
        extra(x,20,18.1,9.2,91,'volleyball','体育学院启林南航拍、建议书图3-59')
    for x in (1097,1114):
        extra(x,-48.8,24.3,10.9,91.6,'tennis','校园图、建议书图3-59')
    for y in (-527,-563):
        extra(-516,y,27.6,14.8,90,'basketball','校园图原五山篮球场、学生社区资料')
    return fields
WHITE='#fff8dc'
STEEL='#335362'
BASKET='#1e5184'
POST='#286758'
DARK='#284649'
PAD='#d76c46'
# court, run-off, key or service, accent
SWATCHES={
 'basketball':('#529bc2','#c26858','#b75546','#367ba4'),
 'tennis':('#e58785','#4289bd','#eb9990','#375c67'),
 'volleyball':('#df8192','#679fc1','#ed9b9c','#3e6f87'),
 'badminton':('#519e87','#608d84','#60ab9a','#478175'),
 'pickleball':('#ed83b7','#9da0ae','#288dcc','#4b648a')
}

def _palette(d):
    t=d['sport']
    if t=='basketball':
        if d['zone']=='启林南':return '#69b3d3','#be555d','#cb5060','#458daf'
        if d['zone']=='六一' and d['group_id']=='燕山宿舍':return '#90a9a5','#b7ae95','#c86f57','#799795'
        if d['zone']=='华山':return '#619fbe','#cd6851','#d35a48','#366e89'
    if t=='tennis' and d['zone']=='泰山':return '#ee9395','#248ece','#f5a4a0','#395978'
    if t=='tennis' and d['zone']=='嵩山':return '#539e99','#c57359','#68b0a6','#395978'
    return SWATCHES[t]

class Ground:
    def __init__(self,m,g,surface,height):
        self.x,self.y,self.l,self.w,self.a=_axis(g)
        self.f=Frame(m,self.x,self.y,self.a)
        self.xy=_xy(self.x,self.y,self.a)
        self.height=height
        self.surface=surface
        self.paths=[]
    def level(self,x,y):
        return self.height(*self.f.pt(x,y,0)[:2])+.32
    def paint(self,g,col,dz=.32):
        self.surface(self.f.m,affine_transform(g,self.xy),dz,col)
    def line(self,pts):
        self.paths.append(pts if hasattr(pts,'geom_type') else LineString(pts))
    def finish(self,width):
        markings=sh.union_all([p.buffer(width/2,cap_style=2,join_style=2) for p in self.paths],grid_size=.001)
        self.paint(markings,WHITE,.37)

def _ring(f,x,z):
    # A small tube approximated by top and outer faces, plus a tapered open net.
    for j in range(12):
        a=pi*j/6;b=pi*(j+1)/6
        def pt(angle,r,h):return (x+r*cos(angle),r*sin(angle),z+h)
        f.face([pt(a,.19,0),pt(a,.25,0),pt(b,.25,0),pt(b,.19,0)],'#eb6231')
        f.face([pt(a,.25,-.045),pt(b,.25,-.045),pt(b,.25,0),pt(a,.25,0)],'#df5032')
        f.face([pt(a,.224,-.03),pt(a+.10,.224,-.03),pt(a+.18,.135,-.415),pt(a,.135,-.415)],WHITE)
        f.face([pt(a,.136,-.415),pt(b,.136,-.415),pt(b,.14,-.385),pt(a,.14,-.385)],WHITE)

def _basket(c,side,xend):
    # Positive local x is from the rim towards the weighted base.
    f=c.f.frame(xend*side,0,0 if side==1 else pi)
    plinth=c.level(side*(xend+.71),0)
    z=c.level(side*(xend-1.48),0)
    f.block(.75,0,plinth-.12,1.17,1.18,.44,BASKET)
    f.block(.77,0,plinth+.32,1.07,1.02,.11,STEEL)
    f.block(.42,0,plinth+.34,.22,.32,z+3.23-plinth,BASKET)
    f.block(.36,0,plinth+.38,.36,.49,1.46,PAD)
    f.block(-.374,0,z+3.39,1.71,.225,.19,BASKET)
    a=(.39,z+2.04);b=(-1.16,z+3.45)
    brace=[(a[0],a[1]-.1),(a[0],a[1]+.1),(b[0],b[1]+.1),(b[0],b[1]-.1)]
    for i in range(4):
        p=brace[i-1];q=brace[i]
        f.face([(p[0],-.09,p[1]),(q[0],-.09,q[1]),(q[0],.09,q[1]),(p[0],.09,p[1])],BASKET)
    for y in [-.09,.09]:f.face([(x,y,h) for x,h in brace],BASKET)
    # Cyan glass, outer frame, painted target and a red rim.
    f.block(-1.19,0,z+2.92,.104,1.87,1.135,STEEL)
    for s in (-1,1):
        def mark(y,h,w,d,col,dx=.066):
            x=-1.19+dx*s
            f.face([(x,y-w/2,z+h),(x,y+w/2,z+h),(x,y+w/2,z+h+d),(x,y-w/2,z+h+d)],col)
        mark(0,2.981,1.756,1.013,'#bcdbe2')
        for y in (-.3,.3):mark(y,3.069,.043,.461,WHITE,.076)
        for h in (3.045,3.516):mark(0,h,.64,.044,WHITE,.077)
    f.block(-1.26,0,z+2.92,.12,1.85,.082,BASKET)
    f.block(-1.33,0,z+2.997,.21,.16,.074,'#df5032')
    _ring(f,-1.615,z+3.05)

def _basketball(c,d,palette):
    col,outer,key,accent=palette
    half=d['hoops']==1
    # The one-hoop way has nearly equal sides and a single baseline.
    lx=min(14,c.l/2-.19)
    ly=min(7.5,c.w/2-.16)
    xscale=(lx/7 if half else lx/14);yscale=ly/7.5
    court=box(-lx,-ly,lx,ly)
    c.paint(court,col);c.line(court.exterior)
    if not half:
        c.line([(0,-ly),(0,ly)])
        center=Point(0,0).buffer(1.78*yscale,quad_segs=7)
        c.paint(center,'#e8ebda',.351);c.line(center.exterior)
        # Contrasting seams in the painted centre circle.
        seams=[]
        for sign in [-1,1]:
            seams.append(LineString([(sign*(.26+1.04*(i/6)**2)*yscale,i/6*1.2*yscale) for i in range(-6,7)]))
        c.paint(sh.union_all(seams).buffer(.085,quad_segs=2),accent,.36)
    for s in ((1,) if half else (-1,1)):
        def xy(a,b):return (s*(lx-a*xscale),b*yscale)
        area=Polygon([xy(u,v) for u,v in [(0,-2.45),(5.8,-2.45),(5.8,2.45),(0,2.45)]])
        c.paint(area,key,.345); c.line(area.exterior)
        def arc(x,r,angle,n):
            return [xy(x+r*cos((2*j/n-1)*angle),r*sin((2*j/n-1)*angle)) for j in range(n+1)]
        c.line([xy(0,-6.6),*arc(1.575,6.75,pi/2-acos(6.6/6.75),26),xy(0,6.6)])
        free=arc(5.8,1.8,pi/2,12)
        c.paint(Polygon(free),'#f1e9d4',.351);c.line(free)
        c.line(arc(1.575,1.25,pi/2,10))
        for u in (1.85,2.85,3.85,4.85):
            for v in (-1,1):c.line([xy(u,2.45*v),xy(u,2.68*v)])
        _basket(c,s,lx)
    c.finish(.139)

def _net(c,halfwidth,kind):
    middle,edge,drop={
        'tennis':(.91,1.07,.92),'badminton':(1.52,1.55,.77),
        'volleyball':(2.39,2.43,1.0),'pickleball':(.864,.914,.885)
    }[kind]
    vball=kind=='volleyball'
    width=halfwidth+(.5 if vball or kind=='tennis' else .16)
    f=c.f
    n=max(14,ceil(2*width/.28))
    def point(q,dz=0):
        return (0,q,c.level(0,q)+middle+(q/width)**2*(edge-middle)+dz)
    for s in (-1,1):
        z=c.level(0,s*width)
        f.block(0,s*width,z-.11,.27,.29,.22,STEEL)
        f.block(0,s*width,z,.108,.108,edge+.08,POST)
        f.block(0,s*width,z+edge+.03,.132,.132,.1,WHITE)
        if vball:
            f.block(0,s*width,z,.22,.22,1.38,BASKET)
            f.block(0,s*halfwidth,z+edge-.99,.044,.044,1.74,PAD)
    # Mesh ribbons between the posts. An open grille keeps the ground visible.
    for i in range(1,n):
        q=width*(2*i/n-1)
        f.face([point(q-.011,-drop),point(q+.011,-drop),point(q+.011),point(q-.011)],DARK)
    for j in range(5):
        u=width*(2*j/5-1);v=u+width*.4
        for k in range(5):
            z=-drop*k/4
            f.face([point(u,z),point(v,z),point(v,z+(.07 if k==0 else .021)),point(u,z+(.07 if k==0 else .021))],DARK if k else WHITE)
        a,b=point(u,.07),point(v,.07)
        f.face([(-.03,*a[1:]),(.03,*a[1:]),(.03,*b[1:]),(-.03,*b[1:])],WHITE)

def _racket(c,d,palette):
    t=d['sport'];col,outer,service,accent=palette
    lx,ly={'pickleball':(6.7,3.05),'badminton':(6.7,3.05),
           'tennis':(11.885,5.485),'volleyball':(9,4.5)}[t]
    lx=min(lx,c.l/2-.045);ly=min(ly,c.w/2-.045)
    rect=box(-lx,-ly,lx,ly)
    c.paint(rect,col);c.line(rect.exterior)
    if t=='tennis':
        w=ly*.75
        c.paint(box(-6.4,-w,6.4,w),service,.34)
        for s in [-1,1]:
            c.line([(s*6.4,-w),(s*6.4,w)])
            c.line([(-lx,s*w),(lx,s*w)])
            c.line([(s*lx,0),(s*(lx-.22),0)])
        c.line([(-6.4,0),(6.4,0)])
    elif t=='volleyball':
        c.paint(box(-3,-ly,3,ly),service,.34)
        for x in (-3,0,3):c.line([(x,-ly),(x,ly)])
    elif t=='pickleball':
        c.paint(box(-2.13,-ly,2.13,ly),service,.34)
        for s in (-1,1):
            c.line([(s*2.13,-ly),(s*2.13,ly)])
            c.line([(s*2.13,0),(s*lx,0)])
    else:
        c.paint(box(-1.98,-ly,1.98,ly),service,.34)
        for s in (-1,1):
            c.line([(-lx,s*ly*.85),(lx,s*ly*.85)])
            c.line([(s*1.98,0),(s*lx,0)])
            for x in (1.98,lx-.69):c.line([(s*x,-ly),(s*x,ly)])
    c.finish(.112 if t in ('tennis','volleyball') else .09)
    _net(c,ly,t)
def _obstacles(G):
    barriers=[g.buffer(.32,quad_segs=2) for layer in ('buildings','water') for g,d in G[layer]]
    barriers += [g.buffer(d['width_m']*.5+(d['width_m']>=5)+.24,quad_segs=2)
                 for layer in ('roads','transport','streets') for g,d in G[layer]]
    return sh.union_all(barriers,grid_size=.018)

def _fence(m,p,q,h,height,stats):
    length=dist(p,q)
    if length<1.25:return
    n=ceil(length/3.7);w=length/n
    f=Frame(m,*p,atan2(q[1]-p[1],q[0]-p[0]))
    def z(u):return height(*f.pt(u,0,0)[:2])+.30
    # Low-poly posts, wire mesh and a solid top rail.
    for i in range(n+1):
        t=w*i
        f.block(t,0,z(t)-.16,.112,.11,h+.27,POST)
        stats['fence_posts']+=1
    for i in range(n):
        u=w*i;v=w*(i+1)
        zu=z(u);zv=z(v)
        def wire(p,q,a,b,k,dy=0):
            f.face([(p,dy,a),(q,dy,b),(q,dy,b+k),(p,dy,a+k)],POST)
        wire(u,v,zu+h,zv+h,.078)
        wire(u,v,zu+.074,zv+.074,.053)
        wire(u,v,zu+h*.5,zv+h*.5,.043)
        f.face([(u,-.04,zu+h+.079),(v,-.04,zv+h+.079),(v,.04,zv+h+.079),(u,.04,zu+h+.079)],POST)
        # Cross diagonal weave. All four panel edges clip the strands.
        count=ceil(w/.86)
        for j in range(-count+1,count):
            left=max(0,j/count);right=min(1,1+j/count)
            for s in [1,-1]:
                def point(t):
                    a=t if s==1 else 1-t
                    return (u+w*a,zu+(zv-zu)*a+(t-j/count)*(h-.055)+.047)
                x0,z0=point(left);x1,z1=point(right)
                wire(x0,x1,z0,z1,.028,s*.013)

def _lamp(f,x,y,z):
    f.block(x,y,z-.11,.46,.46,.45,STEEL)
    f.block(x,y,z+.29,.16,.16,7.35,STEEL)
    f.block(x,y,z+7.57,1.38,.11,.11,STEEL)
    for s in [-1,1]:
        f.block(x+s*.55,y,z+7.64,.59,.38,.37,STEEL)
        f.block(x+s*.55,y,z+7.625,.51,.41,.25,'#ffedb0')

def _bench(f,x,y,z):
    for k in (-.94,.94):
        f.block(x+k,y,z-.21,.135,.51,.66,STEEL)
        f.block(x+k,y+.22,z+.4,.075,.075,.55,STEEL)
    for j in range(3):
        f.block(x,y+(j-1)*.17,z+.43,2.65,.145,.11,'#dda86c')
    for j in range(2):
        f.block(x,y+.22,z+.63+j*.18,2.65,.115,.15,'#dea466')

def _court_groups(fields):
    # Only connect courts separated by shared pedestrian buffers, never the
    # diagonally adjacent banks separated by a building or a long access lane.
    groups=defaultdict(list)
    for g,d in fields:
        code=d['group_id']
        if d['sport']=='pickleball':code+=('/2' if g.centroid.y<330 else '/1')
        groups[code].append((g,d))
    for code,items in groups.items():
        rest=list(items)
        while rest:
            cluster=[rest.pop(0)]
            for g,d in cluster:
                for ix in reversed(range(len(rest))):
                    if rest[ix][0].distance(g)<9.6:
                        cluster.append(rest.pop(ix))
            yield code,cluster

def _edge(fa,fb,u):
    return (fa[0]+(fb[0]-fa[0])*u,fa[1]+(fb[1]-fa[1])*u)

def _sides(rect):
    q=list(rect.exterior.coords)
    return list(zip(q,q[1:]))

def _surround(m,G,fields,surface,height,stats):
    """Union aprons within each group. Subtract streets, banks, and other uses."""
    avoid=_obstacles(G)
    campus=sh.union_all([g for g,d in G['boundary']])
    tracks=[g for g,d in G['landscape'] if d['kind']=='track']
    rim=sh.union_all([g.buffer(3.0).difference(g.buffer(-9)) for g in tracks])
    obstacle=sh.union_all([avoid,rim]).buffer(0)
    sh.prepare(obstacle)
    sh.prepare(campus)
    already=Polygon()
    used=[]
    for label,group in _court_groups(fields):
        info=group[0][1];t=info['sport']
        shape=sh.union_all([g for g,d in group]).convex_hull
        courtset={d['court_id'] for g,d in group}
        others=[g.buffer(1.68,join_style=2) for g,d in fields if d['court_id'] not in courtset and g.distance(shape)<7]
        ban=sh.union_all(others)
        border={'basketball':2.42,'tennis':3.25,'volleyball':2.42,'pickleball':1.8,'badminton':1.05}[t]
        rect=shape.minimum_rotated_rectangle.buffer(border,join_style=2)
        apron=rect
        if obstacle.intersects(apron):apron=apron.difference(obstacle)
        if not ban.is_empty:apron=apron.difference(ban)
        if not campus.contains(apron):apron=apron.intersection(campus)
        if not already.is_empty and already.intersects(apron):apron=apron.difference(already.buffer(.125))
        if apron.is_empty:continue
        surface(m,apron,.302,_palette(info)[1])
        already=already.union(apron)
        stats['aprons']+=1
        if t in ('tennis','volleyball','pickleball') or label=='北篮':
            # Leave an opening to reach each bank. Avoid hard obstacles where
            # the nominal rectangle has already been clipped for clearance.
            fence_height={'tennis':3.55,'volleyball':2.91,'pickleball':1.92,'basketball':2.56}[t]
            clear=apron.buffer(-.085,quad_segs=1)
            for p,q in _sides(rect.buffer(-.22,join_style=2)):
                length=dist(p,q)
                gap=min(.16,1.34/length)
                for a,b in [(p,_edge(p,q,.5-gap)),(_edge(p,q,.5+gap),q)]:
                    lines=LineString([a,b]).intersection(clear)
                    for seg in sh.get_parts(lines):
                        if seg.length>1.5:
                            _fence(m,seg.coords[0],seg.coords[-1],fence_height,height,stats)
        if label=='北匹/1':
            for x in (1124.5,1145.1):
                for y in (331.0,349.8):_fence(m,(x,y),(x,y+15.25),1.84,height,stats)
            for x in (1106,1126,1146):_fence(m,(x,348),(x+16.8,348),1.84,height,stats)
        if label in ('六一北弯','主篮','主羽','华羽'):continue
        # Lights and wooden benches are illustrative, on verified clear aprons.
        valid=apron.buffer(-.42)
        def free(pos,footprint):
            return valid.covers(footprint) and all(h.distance(footprint)>.56 for h,d in group) and all(dist(pos,k)>3.65 for k in used)
        for idx,(g,d) in enumerate(group):
            c=Ground(m,g,surface,height)
            if t=='basketball':
                for side in (-1,1):
                    x,y=side*c.l*.35,c.w*.5+1.46
                    p=c.f.pt(x,y,0)[:2]
                    if free(p,Point(p).buffer(.24,quad_segs=2)):
                        _lamp(c.f,x,y,c.level(x,y))
                        stats['floodlights']+=1;used.append(p)
            elif t in ('tennis','volleyball'):
                for side in (-1,1):
                    x,y=side*c.l*.315,c.w*.5+1.52
                    p=c.f.pt(x,y,0)[:2]
                    if free(p,Point(p).buffer(.24,quad_segs=2)):
                        _lamp(c.f,x,y,c.level(x,y))
                        stats['floodlights']+=1;used.append(p)
            if t in ('tennis','volleyball','basketball'):
                x,y=c.l*.2 if t!='basketball' else 0,c.w*.5+1.42
                p=c.f.pt(x,y,0)[:2]
                if free(p,_rect(*p,2.8,.62,c.a)):
                    _bench(c.f,x,y,c.level(x,y))
                    stats['benches']+=1;used.append(p)

def build(mesh,G,surface,height):
    fields=layout(G)
    stats=Counter()
    _surround(mesh,G,fields,surface,height,stats)
    for g,d in fields:
        c=Ground(mesh,g,surface,height)
        palette=_palette(d)
        if d['sport']=='basketball':
            _basketball(c,d,palette)
            stats['hoops']+=d['hoops']
        else:
            _racket(c,d,palette)
            stats['nets']+=1
        stats[d['sport']]+=1
    return dict(stats)
def grade(G,adjust,xx,yy,zz):
    """Level each connected precinct, retaining the track's grade at shared edges.

    The model uses a 16 m grid. Also pin the corners of cells touching a
    court so even its out-of-bounds strips and net posts rest on the apron.
    """
    import athletics
    import numpy as np
    pitches=defaultdict(list)
    groups={'泰西南篮':'泰山', '泰北篮':'泰山','华网':'华山','华排':'华山','华篮':'华山',
            '南网':'启林南','南篮':'启林南','南排':'启林南','六一北弯':'六一'}
    for g,d in layout(G):
        group=d['group_id']
        key=groups.get(group,group)
        if key.startswith('北'):key='启林北'
        if key.startswith('嵩'):key='嵩山'
        if key.startswith('泰东'):key='泰山'
        pitches[key].append(g)
    step=abs(float(xx[0,1]-xx[0,0]))
    def domain(g):
        a,b,c,d=g.bounds
        return (xx>=a-step)&(xx<=c+step)&(yy>=b-step)&(yy<=d+step)
    def vertices(g):
        mask=domain(g)
        mask[mask]=sh.intersects(g,sh.box(xx[mask]-step,yy[mask]-step,xx[mask]+step,yy[mask]+step))
        return mask
    keep=[]
    names={'huashan':'华山','taishan':'泰山','liuyi':'六一','qilin':'启林南'}
    for k,g in zip(athletics.FIELDS,athletics.flat_areas(G)):
        zone=names[k]
        x,y=g.centroid.coords[0]
        target=zz[np.unravel_index(((xx-x)**2+(yy-y)**2).argmin(),zz.shape)]
        keep.append((vertices(g),target))
        pitches.setdefault(zone,[])
        # The shared surface is locked before and after grading the outer banks.
        pitches[zone].append(g)
    order=list(pitches)
    snap={}
    for k,items in pitches.items():
        g=sh.union_all(items)
        mask=domain(g)
        mask[mask]=sh.distance(g,sh.points(xx[mask],yy[mask]))<6
        snap[k]=float(np.median(zz[mask]))
    for k,(_,z) in zip(athletics.FIELDS,keep):
        snap[names[k]]=float(z)
    # Use one mild transition band around the aprons. Never smooth one
    # track into the next or let later interpolation modify a finished field.
    for k in order:
        g=sh.union_all(pitches[k]).buffer(2.05,quad_segs=2)
        adjust(g.buffer(4,quad_segs=2),32,1,snap[k])
        keep.insert(0,(vertices(g),snap[k]))
    for mask,z in keep:
        zz[mask]=z
