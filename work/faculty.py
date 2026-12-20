"""Site-specific extensions to the Wushan building generator. Local metres in UTM 49N.
Exterior studies: SCAU campus map and teaching unit websites listed in guide.md.
All openings and inferred courtyards are schematic. Surveyed plan is retained in GIS.
"""
from math import sin,cos,pi,tau,ceil,atan2,hypot,radians
from shapely.geometry import Polygon, Point,box
from shapely.geometry.polygon import orient
from east_halls import Frame
from academic_sites import DATA
brick='#bb5941'; clay='#bd6f57'; salmon='#ce8565'; cream='#f2e4cb'; ivory='#fff6e5'
chalk='#eaeae1'; grey='#c7c9c4'; sand='#e9cfa2'; metal='#99a7a9'; ox='#9b4736'; gold='#f2cb79'
blue=['#426274','#526f79','#32546a','#577582','#769396']; jade=['#285653','#37706b','#56817a']
slate='#5a6260'; shadow='#253e44'; roof='#cfcec0'; terra='#a9563c'; yellow='#d99245'
# Wall, trim, bay pattern and window pitch for each hall
STYLES={
 '400487945':(chalk,metal,'horizontal',4.2),'914297532':(brick,ivory,'ribbon',4.85),
 '1005782930':(brick,cream,'ribbon',4.1),'400487949':(brick,ivory,'horizontal',3.8),
 '8503653':(brick,chalk,'masonry',4.15),'8503654':(clay,ivory,'masonry',4.3),
 '1005782929':(clay,sand,'ribbon',4.4),'693341416':(salmon,chalk,'brise',3.85),
 '8504759':(brick,ivory,'piers',4.5),'8503651':(salmon,cream,'glass',4.1),
 '613986255':(clay,sand,'glass',4.2),'205502513':(yellow,cream,'masonry',3.6),
 '205486720':(brick,chalk,'ribbon',4.57),'875393865':(clay,cream,'heritage',3.3),
 '693341414':('#bc8268',cream,'heritage',3.18),'613986253':(cream,brick,'horizontal',3.96),
 '383469184':(terra,cream,'heritage',3.2),'1065818660':(salmon,ivory,'masonry',3.41),
 '614119186':(metal,ivory,'brise',3.35),'693341411':(cream,terra,'masonry',3.17),
}
def orient_frame(m,x,y,deg=0):
    return Frame(m,x,y,radians(deg))
def walk(g):
    if g.geom_type=='Polygon':
        if not g.is_empty and g.area>1:yield orient(g)
    else:
        for p in getattr(g,'geoms',[]):yield from walk(p)
def facades(m,g,n,h,style,top=0):
    wall,trim,mode,pitch=style
    z0=.32;step=(h-z0-.42)/n
    m.prism(g,-.06,z0,slate)
    m.prism(g,z0,h-.47,wall)
    m.prism(g.buffer(.32,join_style=2,mitre_limit=2),h-.47,h-.16,trim)
    m.prism(g,h-.16,h,roof)
    m.prism(g.difference(g.buffer(-.21,join_style=2)),h,h+.38,grey)
    for s in walk(g):
        for r in [s.exterior,*s.interiors]:
            nodes=list(r.coords)
            for a,b in zip(nodes,nodes[1:]):
                dx=b[0]-a[0];dy=b[1]-a[1];length=hypot(dx,dy)
                if length<2.32:continue
                f=Frame(m,*a,atan2(dy,dx))
                num=max(1,round(length/pitch));wd=length/num
                ribbon=mode in ('horizontal','ribbon','glass')
                depth=.92 if ribbon else .49 if mode=='heritage' else .64
                ww=wd*depth;wh=step*(.63 if mode!='glass' else .87)
                if mode=='glass' and length<15:ww*=.6;wh*=.81
                for j in range(n):
                    z=z0+step*j
                    if mode=='horizontal' or mode=='ribbon' and j%2==0 or mode=='brise' and j+1==n:
                        f.block(length*.5,-.11,z+.1,length+.05,.33,.23 if j else .41,trim)
                    if mode=='piers' and j==n-2:f.block(length*.5,-.17,z,length,.44,step,trim)
                    for k in range(num):
                        x=wd*(k+.5);sill=z+(step-wh)*.65
                        col=blue[(j+2*k+int(length))%5]
                        # Frames, separate shaded glazing, transoms, deep projecting sills.
                        fy=-.43 if mode=='piers' and j==n-2 else -.032
                        f.front(x,fy,sill-.075,ww+.16,wh+.15,trim if not ribbon else metal)
                        f.front(x,fy-.025,sill,ww,wh,col)
                        f.front(x,fy-.044,sill,.079,wh,trim)
                        if ribbon or mode=='heritage':f.front(x,fy-.045,sill+wh*.69,ww,.075,trim)
                        if mode in ('heritage','masonry','brise'):
                            f.block(x,-.131,sill-.11,ww+.31,.32,.114,trim)
                        if k%3==0 and j>0 and j%2==0 and mode=='masonry':
                            f.block(x-ww*.26,-.29,sill-.29,.76,.51,.41,grey)
                            f.front(x-ww*.26,-.55,sill-.245,.57,.29,slate)
                if mode in ('piers','brise','glass') and length>6:
                    for k in range(num+1):
                        if mode=='piers':
                            f.block(wd*k,-.25,.23,.51,.68,h-step*2-.21,wall)
                        else:
                            f.block(wd*k,-.12,.31,.21,.41,h-.59,trim)
                            if mode=='brise':f.block(wd*k+.3,-.15,step,.12,.48,h-step-.3,trim)
    # Rooftop stair enclosures and louvred mechanical plant only inside the roof plate.
    pts=[]
    for piece in walk(g.buffer(-4.5,join_style=2)):
        p=piece.representative_point();pts.append((p.x,p.y))
        if piece.area>600:
            for i in (.14,.47,.74,.88):
                p=piece.exterior.interpolate(i,normalized=True)
                if all(hypot(p.x-a,p.y-b)>19 for a,b in pts):pts.append((p.x,p.y))
    for k,(x,y) in enumerate(pts[:min(5,ceil(g.area/950))]):
        if mode=='heritage':continue
        if k==0:
            m.box(x,y,h,6,5.21,2.05,wall);m.box(x,y,h+2.05,6.64,5.8,.24,trim)
            m.box(x,y-2.64,h+.05,1.38,.06,1.96,shadow)
        else:
            for t in (-1,1):
                m.box(x+t*1.71,y,h,2.6,4,1.07,metal)
                for j in range(6):m.box(x+t*1.71,y-1.51+j*.61,h+1.07,2.52,.39,.064,slate)
def porch(f,title,w=12,h=5.1,col=ivory):
    f.block(0,-1.98,-.1,w+.84,4.11,.49,grey)
    f.glass(0,-.59,.4,w,h-.5,max(4,round(w/1.26)),3,(shadow,*blue[:2]),metal)
    for x in (-w*.43,w*.43):
        f.block(x,-3.09,.13,.6,.61,h+.15,col)
        f.block(x,-3.09,.1,.88,.88,.59,slate)
    f.block(0,-1.96,h,w+1.24,4.91,.45,col)
    f.block(0,-4.37,h-.48,w+1.23,.22,1.09,shadow)
    f.sign(title,0,-4.51,h-.38,min(.78,w*.81/len(title)),min(.98,w*.87/len(title)),gold)
    f.steps(0,-4.23,w*.96)
def lattice(f,x,y,z,w,d):
    for a in (-1,1):
        for b in (-1,1):f.block(x+a*w/2,y+b*d/2,z,.32,.32,2.85,metal)
        f.block(x,y+a*d/2,z+2.78,w+.4,.35,.33,ivory)
    for k in range(round(w/1.48)+1):f.block(x+w*(k/round(w/1.48)-.5),y,z+2.88,.22,d+.76,.22,ivory)
def drum(f,r,h,n=24,levels=4,wall=brick,open_top=False):
    f.post(0,0,.04,r,h,wall,n)
    dp=h/levels
    for j in range(levels):
        f.post(0,0,j*dp+.24,r+.52,.31,ivory,n)
        for k in range(n):
            a=(k+.5)*tau/n
            e=f.frame((r*cos(pi/n)+.07)*sin(a),-(r*cos(pi/n)+.07)*cos(a),a)
            e.front(0,0,j*dp+dp*.26,2*r*sin(pi/n)*.9,dp*.6,blue[k%4])
    f.post(0,0,h+.04,r+.63,.47,chalk,n)
    if open_top:
        f.post(0,0,h+.52,r*.62,.07,shadow,n)
        f.post(0,0,h+.6,r*.54,.09,blue[3],n)
def court(g,coords):
    p=Polygon(coords)
    return g.difference(p.intersection(g.buffer(-5,join_style=2)))
def screens(f,w,h,n,cols=blue,trim=ivory):
    f.block(0,-.435,.2,w+.54,.99,h-.19,trim)
    f.glass(0,-.979,.46,w,h-.83,round(w/1.58),n*2,cols,metal)
    for a in (-1,1):f.block(a*w*.5,-1.11,.08,.42,.55,h+.16,trim)
    f.block(0,-.24,h,w+1.53,3.28,.42,trim)
def arches(f,n,w,h):
    for j in range(n):
        x=(j-(n-1)/2)*w
        r=w*.33
        f.front(x,-.68,h-5,2*r,3.3,shadow)
        arc=[(x+r*cos(a*pi/16),-.68,h-1.7+r*sin(a*pi/16)) for a in range(17)]
        f.face(arc,blue[0]);f.front(x,-.71,h-5,.116,4.75,cream)
# Zhaoyang Lake. Compare the two college profiles and pp. 97/108 in the
# 2019 SCAU Alumni anniversary issue. Frames are local metres; dimensions,
# interior openings and the depth of the arcades are photographic estimates.
redtile='#b4503e'
limestone='#efece1'
railgrey='#c0c9c8'
labglass=('#52707a','#63828b','#3a5a66','#547583')

def labfront(f,width,height,levels,bay=4.6,base=0,band=False):
    '''Local elevation on y=0. Extend the sill around each lab bay.'''
    step=(height-base)/levels
    num=max(1,round((width-1.8)/bay))
    pitch=(width-1.8)/num
    for k in range(levels):
        z=base+step*k
        f.block(0,-.05,z+.1,width,.19,.17 if not band else .63,limestone)
        for j in range(num):
            x=pitch*(j+.5-num/2)
            w=pitch*(.95 if band else .83)
            sill=z+step*.3
            f.front(x,-.057,sill-.09,w+.20,step*.54+.18,railgrey)
            f.front(x,-.089,sill,w,step*.54,labglass[(k+j*3)%4])
            for t in (-1,1):f.front(x+w*t/6,-.10,sill,.069,step*.54,limestone)
            f.front(x,-.103,sill+step*.36,w,.065,limestone)
        f.block(0,-.176,z+step*.3-.135,width-1.7,.4,.139,railgrey)

def roof_walk(f,x,y,w,d,h,pitch=5.1):
    f.block(x,y,h,w,d,.15,roof)
    for side in (-1,1):
        f.block(x,y+side*(d-.3)*.5,h+.13,w,.26,.48,limestone)
        f.block(x,y+side*(d-.55)*.5,h+2.95,w+.6,.38,.51,limestone)
    count=round(w/pitch)
    for j in range(count+1):
        u=x+w*(j/count-.5)
        for side in (-1,1):
            f.block(u,y+side*(d-.55)*.5,h+.13,.29,.32,2.84,limestone)
        f.block(u,y,h+2.97,.29,d-.35,.3,grey)

def stair_flight(f,x,y,z,w,rise,n,step=.39):
    # Bottom step faces the viewer at the negative-y edge.
    for k in range(n):
        f.block(x,y+step*(k+.5),z-.09,w,step+.006,.09+rise*(k+1)/n,'#cabaac' if k%2 else '#d5cabd')
    for k in (-1,0,1):
        u=x+k*(w*.5+.12)
        if k:
            for j in range(n):
                f.block(u,y+step*(j+.5),z-.1,.32,.396,.35+rise*(j+1)/n,grey)
        for j in range(0,n,3):
            f.block(u,y+step*j,z+rise*(j+.4)/n,.078,.087,.98,metal)
        for dh in (.48,.99):
            f.face([(u-.063,y,z+dh),(u+.063,y,z+dh),(u+.063,y+n*step,z+rise+dh),(u-.063,y+n*step,z+rise+dh)],railgrey)
            for s in (-1,1):
                f.face([(u+s*.052,y,z+dh-.096),(u+s*.052,y,z+dh),(u+s*.052,y+n*step,z+rise+dh),(u+s*.052,y+n*step,z+rise+dh-.096)],metal)

def entry_doors(f,width,z,h):
    f.block(0,.10,z,width,.26,h,shadow)
    n=round(width/1.35)
    for k in range(n):
        x=width*((k+.5)/n-.5);leaf=width/n-.05
        f.front(x,-.069,z+.14,leaf,h-.26,labglass[(k+2)%4])
        f.block(x-leaf*.5,-.092,z,.057,.09,h,railgrey)
        f.front(x,-.11,z+h*.72,leaf,.073,limestone)
        if abs(x)<3.7:
            f.block(x+(-1 if k%2 else 1)*leaf*.38,-.155,z+.84,.044,.082,.68,limestone)
            f.front(x,-.132,z+.96,leaf,.071,'#b5653f')

def lifescience(m,h):
    # North-side view: increasing local X is west. The western recess
    # below the two-storey link is open through to the second stair.
    p=orient_frame(m,140.92,94.69,181.12)
    a=-15.38
    for x0,x1,y0,y1 in [(-68,-22.2,0,19.63),(-8.56,0,0,18.51),
                         (-83.73,18.65,36.4,57.03),(-34,-22.18,19.61,36.41),
                         (-92.16,-68.01,19.64,38.6),(-68.04,-64.1,19.61,36.45)]:
        w=x1-x0;d=y1-y0
        p.block((x0+x1)/2,(y0+y1)/2,.01,w,d,h-.13,redtile)
        p.block((x0+x1)/2,(y0+y1)/2,h-.13,w+.6,d+.56,.24,roof)
    labfront(p.frame(-45.1,0),45.8,h,6,4,band=True)
    labfront(p.frame(-45.1,19.63,pi),45.8,h,6)
    labfront(p.frame(-32.54,57.03,pi),102.38,h,6,4.15,band=True)
    labfront(p.frame(-68,9.82,-pi/2),19.6,h,6)
    labfront(p.frame(-80.1,19.64),24.12,h,6)
    labfront(p.frame(-92.16,29.12,-pi/2),18.9,h,6,4.2,band=True)
    labfront(p.frame(-83.73,47.82,-pi/2),18.36,h,6)
    labfront(p.frame(-49.14,36.4),30.12,h,6,4.43)
    labfront(p.frame(18.65,46.72,pi/2),20.63,h,6)
    labfront(p.frame(-7.51,36.4),29.38,h,6,4.32)
    # A framed glazed bay on the north face and red brick end strips.
    p.block(-45.1,-.24,.12,36.8,.52,h-.26,limestone)
    labfront(p.frame(-45.1,-.5),36.8,h,6,3.94,band=True)
    for x in (-66.91,-23.53):
        p.block(x,-.29,.07,1.14,.53,h-.12,redtile)
        for k in range(6):
            p.block(x,-.49,k*h/6+.25,1.32,.21,.16,limestone)
    # Upper gallery spans the approach. Under its soffit there is no south portal.
    p.block(a,8.5,13.4,13.74,14.9,7.8,limestone)
    b=p.frame(a,1.05)
    for k in range(2):
        level=13.4+3.84*k
        b.glass(0,-.086,level+.48,13.3,3.10,10,2,labglass,railgrey)
        b.block(0,-.38,level,13.75,1.16,.35,limestone)
        b.rail(0,-.962,level+.36,13.65,1.01,metal)
    b.block(0,-.28,21.13,13.73,1.3,.29,limestone)
    b.rail(0,-.94,21.4,13.76,1.02)
    for k in range(8):
        b.block(-5.6+k*1.59,7.38,13.29,.11,14.7,.13,grey)
    # Tower inscriptions align with the actual staircase cores.
    for x,y,mark in [(-4.28,-.45,True),(14.4,36.15,False)]:
        t=p.frame(x,y)
        t.block(0,4.4,.04,8.5,8.9,h+3.28,redtile)
        t.block(.47,-.14,.16,5.28,.46,h+3.16,limestone)
        t.glass(-3.25,-.11,.21,1.83,h+2.9,2,13,labglass,metal)
        t.front(3.62,-.135,.16,.47,h+3,limestone)
        t.block(0,4.25,h+3.22,8.94,9.24,.28,limestone)
        if mark:
            for k,char in enumerate('生命科学学院'):
                t.sign(char,.42,-.388,h+.23-k*2.08,1.57,1.6,'#785126')
            wing=t.frame(4.27,9.6,pi/2)
            for j in range(6):
                wing.block(0,-.03,j*h/6+.17,17.41,.19,.18,limestone)
                wing.glass(-1.94,-.14,j*h/6+.87,2.1,2.49,2,2,labglass,metal)
            for j in (-8,0,8):wing.block(j,-.054,.24,.34,.36,h+.32,limestone)
        else:
            for j in range(4):t.post(j-1.5,1.2,h+3.42,.105,2.1,metal)
    # Roof-level open beams and two connecting bridges.
    roof_walk(p,-45,9.65,45.2,19.35,h)
    roof_walk(p,-32.55,46.66,101.9,20.15,h)
    p.block(a,.15,h+2.96,13.88,.55,.55,redtile)
    for j in range(3):p.block(-19.5+4.65*j,7.5,h+3.0,.32,15.15,.39,grey)
    for i in (-58,-41,-29,-10):
        p.block(i,46.66,h+.18,5.84,5.8,1.78,limestone)
        p.block(i,46.66,h+1.94,6.07,6.06,.17,grey)
    p.post(-27.8,29.3,h+.11,4.07,.53,limestone,24)
    for i in range(20):
        t=pi*2*i/20;s=pi*2*(i+1)/20
        p.face([(-27.8+4.06*cos(t),29.3+4.06*sin(t),h+.64),(-27.8+4.06*cos(s),29.3+4.06*sin(s),h+.64),(-27.8,29.3,h+2.1)],ivory if i%2 else limestone)
    # Courtyard galleries turn through a right angle to the vestibule.
    side=p.frame(-22.17,17.77,pi/2)
    for j in range(6):
        z=j*h/6
        side.block(.28,-.31,z+.16,35.23,.65,.26,limestone)
        side.rail(5.4,-.78,z+.46,24.29,1.02,metal)
        for k in range(7):
            side.front(-4.93+k*3.28,-.048,z+.72,2.75,2.67,labglass[(j+k)%4])
    for x in (-19.7,-11.3):
        p.post(x,35.03,4.43,.37,h-4.49,limestone,14)
    p.block(a,10.73,-.05,13.68,32.87,2.75,'#d2c5ad')
    for j in range(11):p.block(a,-5.15+j*3.03,2.703,13.7,.054,.013,grey)
    for k in (-1,1):
        for j in range(2):
            u=a+k*5.87;v=3.9+12.6*j
            p.block(u,v,2.704,.94,6.26,.46,'#b7ad9f')
            p.block(u,v,3.14,1.07,6.34,.11,limestone)
            p.block(u,v,3.26,.83,6.05,.31,'#759165')
        p.block(a+k*6.51,-3.3,2.71,.33,5,.44,limestone)
    for j in range(4):
        p.block(-8.63,2.28+4.36*j,2.66,.29,.33,10.94,limestone)
    for j in range(3):
        p.block(-8.68,4.5+4.35*j,3.67,.09,2.74,2.19,metal)
        p.block(-8.74,4.5+4.35*j,3.77,.08,2.5,1.96,labglass[0])
    p.block(a,31.7,-.04,13.68,9.65,4.25,'#d4c6ae')
    stair_flight(p,a,23.01,2.7,12.98,1.5,10)
    p.block(a,34.62,4.21,13.63,3.61,4.03,shadow)
    entrance=p.frame(a,32.69)
    entry_doors(entrance,12.15,4.24,3.86)
    for q in (-6.22,6.22):entrance.block(q,-1.15,4.22,.44,2.14,4.65,limestone)
    entrance.block(0,-.74,8.08,13.64,3.32,.46,limestone)
    entrance.sign('College of Life Sciences',0,-2.43,8.12,.38,.357,'#8b5e2c')
    entrance.sign('生命科学学院',0,-2.43,8.68,.75,1.36,gold)
    stair_flight(p,a,-11.94,.12,11.47,2.58,16)
    p.block(a,-15.37,-.19,13.63,6.91,.38,'#d3cab7')
    # Commemorative rock and the red inscription beside the approach stairs.
    stone=p.frame(a-8.7,-10.46,-.11)
    outline=[(-1.22,.14),(-1.51,1.4),(-1.15,3.5),(-.53,4.3),(.64,4.43),(1.23,3.72),(1.68,2.30),(1.33,.68),(.95,.12)]
    for i,(x,z) in enumerate(outline):
        x1,z1=outline[(i+1)%len(outline)]
        stone.face([(x,-.35,z),(x1,-.35,z1),(0,-.82,2.23)],('#958e78','#b6ab91','#aca38e')[i%3])
        stone.face([(x,-.35,z),(x,.93,z),(x1,.93,z1),(x1,-.35,z1)],'#887f6e')
        stone.face([(x,.93,z),(0,1.27,2.12),(x1,.93,z1)],'#988f77')
    for j,char in enumerate('生命科学学院'):stone.sign(char,.06,-.848,3.66-j*.52,.47,.45,'#aa422e')

def agronomy(m,h):
    # Lake-facing, local positive X runs north along Yonggen Road. The
    # photographed shadow line bows inward in front of the central lobby.
    p=orient_frame(m,45.85,256,90.92)
    def bow(x):return -.00445*(x-1)**2
    wall='#c65c40'
    pale='#efdec8'
    aluminum='#b9bab1'
    step=h/8
    # Double courts, with parallel west laboratories, centre spine and two wings.
    for u,v,y in [(-42.43,-27.6,10.7),(-6.38,7.86,10.7),(29.16,44.98,10.7)]:
        p.block((u+v)/2,(60.1+y)/2,.01,v-u,60.1-y,h-.19,wall)
        p.block((u+v)/2,(60.1+y)/2,h-.17,v-u+.24,60.1-y+.34,.27,roof)
        for x,q in ((u,-pi/2),(v,pi/2)):
            labfront(p.frame(x,27.68,q),33.64,h,8,4.39)
    p.block(1.275,52.42,.01,87.41,15.36,h-.2,wall)
    p.block(1.275,52.42,h-.16,87.75,15.64,.28,roof)
    labfront(p.frame(1.275,60.10,pi),87.36,h,8,4.65,band=True)
    for x in (-16.99,18.51):
        labfront(p.frame(x,44.74),21.19,h,8,3.72)
        labfront(p.frame(x,10.7,pi),21.19,h,8,3.68,band=True)
        for k in range(8):
            p.block(x,42.92,k*step+.13,21.28,3.65,.23,pale)
            p.rail(x,41.13,k*step+.38,21.06,1.04,metal)
    for x in (-42.43,44.98):
        t=p.frame(x,26,(-1 if x<0 else 1)*pi/2)
        labfront(t.frame(26.2*(1 if x>0 else -1),0),15.2,h,8,3.4)
        labfront(t.frame(-24.75*(1 if x>0 else -1),0),18.15,h,8,3.99)
    # The northeastern lab block has many small sun shades / AC units.
    frontxs=[-42.43+i*87.41/36 for i in range(37)]
    front=[(x,bow(x)) for x in frontxs]
    wing=Polygon([*front,(44.98,10.7),(-42.43,10.7)])
    p.prism(wing.difference(box(-12,-6,2.2,4.6)),.02,step*1.25,wall)
    # Set the plain inner wall back from the rounded rails on the long central bay.
    p.prism(wing.difference(box(-27.2,-7,5.9,.93)),step*1.25,7*step,wall)
    p.prism(wing.difference(box(-27.2,-7,5.9,.93)).difference(box(10,-15,45,-.35)),7*step,h-.25,pale)
    p.prism(wing.buffer(1.48,join_style=2),h-.24,h+.21,limestone)
    p.prism(wing,h+.21,h+.27,roof)
    for i in range(36):
        x0,x1=frontxs[i:i+2]
        x=(x0+x1)*.5;dy=bow(x1)-bow(x0);w=hypot(x1-x0,dy)
        s=p.frame(x,(bow(x0)+bow(x1))*.5,atan2(dy,x1-x0))
        if x>10:
            for k in range(7):s.block(0,-.115,k*step+.13,w+.05,.28,.195,pale)
            if x>12:
                s.block(0,.11,step*7,w+.02,.75,.36,pale)
                s.rail(0,-.23,step*7+.37,w,1.04,metal)
            if i%2==0:
                for k in range(7):
                    s.glass(0,-.092,k*step+1,3.3,1.89,3,2,labglass,limestone)
                    s.block(0,-.28,k*step+.90,3.69,.67,.125,pale)
                    if k>0:s.ac(-1,-.47,k*step+.13)
                s.post(0,.18,step*7,.27,step-.13,pale)
        elif -27<x<6:
            for k in range(8):
                z=k*step
                if k==0 or k==1 and -12<x<3:continue
                s.block(0,-.2,z,w+.032,.83,.28,pale)
                s.block(0,-.52,z+.2,w+.044,.22,1.12,pale)
                s.block(0,-.571,z+1.22,w+.042,.26,.12,limestone)
                s.block(0,-.18,z+step-.29,w+.03,1,.32,limestone)
                s.glass(0,.41,z+1.22,w-.046,step-1.53,2,2,labglass,aluminum)
                if i%3==1:
                    s.block(-.76,.21,z+1.16,.54,.52,step-1.31,wall)
                    if k>1 and k<7:s.ac(.91,-.13,z+1.36)
        elif x<-27:
            for k in range(8):
                s.block(0,-.21,k*step,w+.12,.6,.21,pale)
                s.front(0,-.074,k*step+1.22,w*.72,1.77,labglass[i%3])
                s.block(0,-.17,k*step+.84,w*.8,.43,.12,pale)
    # Open entrance beneath the concave central arcade.
    e=p.frame(-4.9,0)
    e.block(0,1.89,.03,14.19,5.43,.88,'#c5b9a4')
    e.block(0,-2.03,.03,14.2,2.45,.88,'#cfbea7')
    e.block(0,1.41,4.8,14.43,6.83,.24,metal)
    for k in range(10):e.block(-6.0+1.34*k,1.41,4.7,.083,6.82,.12,pale)
    e.block(0,-1.92,4.72,14.64,.32,1.04,limestone)
    e.sign('农学院',0,-2.105,4.83,.87,1.64,'#8b512a')
    for u in (-6.58,6.58):
        e.post(u,-1.4,.9,.34,3.85,pale,18)
        e.post(u,-1.4,.83,.47,.33,aluminum,18)
        e.block(u,4.04,.9,.68,1.16,3.86,pale)
    entry_doors(e.frame(0,4.39),12.66,.92,3.8)
    stair_flight(p,-4.9,-5.14,.15,12.72,.76,5)
    e.block(0,-7.86,-.13,13.52,5.57,.31,'#c4b69e')
    for k in range(7):e.block(-5.59+k*1.86,-7.85,.187,.087,5.54,.013,limestone)
    for x in (-15.22,-21.08,-26.33):
        p.post(x,bow(x)+.29,.23,.38,step*1.96,pale,16)
    for x in (-23.54,-18.27,-13.62):
        s=p.frame(x,bow(x)-.05,atan2(-.0089*(x-1),1))
        w=4.54 if x<-15 else 2.81
        s.glass(0,-.14,.83,w,2.62,4,2,labglass,limestone)
        s.block(0,-.16,.64,w+.28,.43,.21,pale)
    for x in (-10.39,-6.75,-3.11,.53):
        s=p.frame(x,bow(x)-.02,atan2(-.0089*(x-1),1))
        s.glass(0,-.10,5.78,3.48,1.74,3,2,labglass,limestone)
    # Two stairs projecting off the curved elevation, one with a concrete crown.
    for x,r,top in [(-37.4,3.45,h-.36),(7.54,2.54,h+3.84)]:
        y=bow(x)-.18
        p.post(x,y,.03,r,top-.09,wall if x<0 else aluminum,28)
        for k in range(8):
            p.post(x,y,k*step+.32,r+.081,.21,limestone,28)
            for j in range(14):
                a=(j-6.5)*pi/14
                t=p.frame(x+(r+.012)*sin(a),y-(r+.012)*cos(a),a)
                t.front(0,-.006,k*step+.71,2*r*sin(pi/28)-.067,2.69,labglass[(j+k)%4])
                t.front(0,-.019,k*step+2.64,2*r*sin(pi/28),.074,limestone)
        p.post(x,y,top-.22,r+.18,.27,pale,28)
    p.glass(11.04,bow(11.04)-.19,.42,2.46,h-.91,3,16,labglass,aluminum)
    p.block(-29.64,-2.98,.1,4.45,3.04,h-.31,pale)
    for k in range(7):p.front(-29.64,-4.54,1.42+k*step,.95,1.23,shadow)
    # Raised red metal letters above the north wing and a light roof guardrail.
    for x,ch in zip((21.3,30.6,39.9),'农学院'):
        t=p.frame(x,bow(x)+.35,atan2(-.0089*(x-1),1))
        for m1 in (-.65,.65):t.block(m1,0,h+.26,.086,.12,2.59,metal)
        t.sign(ch,0,-.092,h+1.26,2.24,2.24,'#b9412c')
    for x in (-35.1,1.05,37.12):
        p.block(x,37.13,h+.12,5.68,6.3,2.3,pale)
        p.block(x,37.13,h+2.39,5.97,6.6,.17,roof)
        p.front(x,33.91,h+.3,1.53,1.99,metal)
    for x in (-16.99,18.51):
        for y in (10.69,44.76):p.rail(x,y,h+.14,21.21,.86,metal)
    p.rail(1,60,h+.13,87,.81,metal)

def build(m,i,g):
    if i not in STYLES:return False
    name,n,h=DATA[i][:3]
    f=lambda x,y,a=0:orient_frame(m,x,y,a)
    # Voids inferred from the aerials, left independent of the geographic outlines.
    if i=='400487945':agronomy(m,h);return True
    if i=='1005782930':g=court(g,[(266,153),(319,153),(318,174),(266,174)])
    if i=='1005782929':lifescience(m,h);return True
    if i=='205486720':g=court(g,[(-20,-549),(21,-521),(18,-512),(-20,-512)])
    if i=='914297532':
        g=court(g,[(-12,351),(42,352),(42,374),(-12,372)])
        g=court(g,[(98,353),(144,356),(145,376),(99,375)])
    if i=='693341416':
        g=g.difference(Point(-1281,15).buffer(22,quad_segs=12))
        g=court(g,[(-1349,-56),(-1319,-55),(-1319,-42),(-1349,-43)])
    if i=='1005782930':g=g.difference(Point(245,183).buffer(17,quad_segs=10))
    if i=='613986253':g=g.difference(Point(-626,117).buffer(14.22,quad_segs=10))
    if i=='914297532':
        # The front laboratories form a concave white arcade facing Zhaoyang Lake.
        facades(m,g,7,26.7,STYLES[i])
        m.box(67,377.74,26.7,34,17,5,brick,.015)
        m.box(67,377.74,31.7,35.2,18.36,.45,ivory,.015)
        for a in (0,1):
            p=f(88+66*a,331+11*a,10)
            screens(p,7,26.6,7)
            p.block(0,2,26.65,7,7,2.45,brick)
        for k in range(20):
            t=(k+.5)/20
            p=f(88+66*t,329.7+25.1*t-13.7*t*t,21.3-24*t)
            p.block(0,1.21,.05,3.83,3.9,26.25,ivory)
            for l in range(7):
                p.front(0,-.78,1.12+l*3.62,3.43,2.02,blue[(k+l)%3])
                p.front(0,-.80,1.12+l*3.62,.15,2.02,metal)
                p.block(0,-.84,.86+l*3.62,3.7,.31,.18,chalk)
            p.block(0,.48,26.28,3.8,4.32,.44,ivory)
        porch(f(14,338.7,.86),'资源环境学院',16)
        lattice(f(93,383,1),0,0,26.81,41,7)
        return True
    facades(m,g,n,h,STYLES[i])
    if i=='400487949':
        # Lakeside stepped wing with a curved sun screen.
        p=f(200,339,-46)
        for j in range(16):
            x=(j-7.5)*3.31
            a=atan2(x,94)
            t=p.frame(x,-5.6+x*x/188,a);t.block(0,2,.25,3.74,5,h-.3,brick)
            for k in range(n):
                t.front(0,-.57,k*h/n+1.15,3.26,1.91,blue[(j+k)%3])
                t.block(0,-.67,k*h/n+.62,3.61,.48,.3,ivory)
        drum(f(213.5,285),7.3,h+.65,26,n,ivory)
        porch(f(221.4,272.7,23),'园艺学院',9,4.34)
    elif i=='1005782930':
        drum(f(245,183),16.37,15.1,28,4,brick,True)
        p=f(246,183)
        for j in range(12):
            t=j*tau/12;p.post(17.1*sin(t),17.1*cos(t),.05,.38,16.2,cream)
        p=f(278,139.46,.4);screens(p,13,h,n);porch(p,'林学与风景园林学院',18)
        lattice(p,22,6,h,29,8)
    elif i=='8503653':
        p=f(-999.6,345,9);screens(p,20,h,n)
        p.block(13,-.73,0,6.5,2.56,h+1.62,brick)
        for j,c in enumerate('兽医学院'):p.sign(c,13,-2.07,h-4.3-j*2.24,1.53,1.5,cream)
        porch(p,'兽医学院')
    elif i=='8503654':
        p=f(-880.34,373.6,10.55)
        p.block(0,-.12,.03,24,.99,12.07,cream)
        arches(p,5,4.22,11.18);porch(p,'动物科学学院',15,5.4)
        for side in [-1,1]:p.block(side*12,-.33,0,2,2.35,12.91,clay)
    elif i=='693341416':
        drum(f(-1281,15),22.15,8.19,40,2,brick,True)
        p=f(-1302,-42,88)
        screens(p,11,h,n);porch(p,'工程学院',15,4.61)
        for y in [-48,7]:
            lattice(f(-1335,y,1),0,0,h,43,14)
    elif i=='8504759':
        p=f(-673,34.7,1.52);screens(p,17,h+1.9,n,jade);porch(p,'食品学院',13,4.4)
        for j in range(2):
            p.block(0,-.28,h+.55+j*1.79,22-3*j,8.01,.48,cream)
    elif i in ('8503651','613986255'):
        right=i=='8503651'
        p=f(-723 if right else -790,230.34 if right else 248.1,2.4)
        screens(p,37 if right else 42,h-.62,n)
        for a in (-1,1):
            p.block(22.84*a,-.8,.04,5.28,2.01,h+.41,clay)
            for j in range(n):p.front(22.84*a,-1.83,.97+j*h/n,1.61,2,shadow)
        lattice(p,0,6,h,44,8)
        porch(p,'数学与信息学院  软件学院' if right else '材料与化学工程学院',19.32,5)
        if right:drum(f(-754.7,243.5),5.1,11.94,18,3,metal)
    elif i=='205486720':
        p=f(4.47,-551.5,31.42)
        for j in (-37,-19,0,19,37):p.block(j,-.24,0,1.46,1.16,h+.77,cream)
        lattice(p,0,4,h,78,8)
        screens(p.frame(-23,0),9,h,n);porch(p,'经济管理学院',15,5.4)
        p.block(0,-4.12,6.3,23,7.36,.54,chalk)
        for k in range(8):p.block(-9+k*2.5,-4.22,6.84,.14,8.16,.34,metal)
    elif i=='693341414':
        p=f(-971.8,3.57,6.35)
        p.glass(0,-.18,.17,18,11.88,10,6,(slate,shadow,blue[0]),metal)
        for j in range(4):p.block(-8+j*5.33,-1.5,0,1.13,3.71,13.79,clay)
        for j in (4.07,8.05,12.35):p.block(0,-1.26,j,18.4,4.52,.39,cream)
        porch(p,'人文与法学学院',13,3.67)
    elif i=='613986253':
        drum(f(-626,117),14.5,h,30,n,brick,True)
        porch(f(-645.3,108.8,.85),'湾区设计与艺术学院',11.6,4.1)
    elif i=='614119186':
        p=f(-755,126)
        for j in range(43):p.block(-25.2+j*1.2,-.81,2.5,.16,1.11,h-1.7,chalk,.12)
        porch(p,'音乐楼',9,3.5)
    elif i=='383469184':porch(f(-700.7,-288.3,.31),'体育学院',8,3.46,cream)
    elif i=='875393865':porch(f(-627,-161,-.8),'公共管理学院',13,4.2)
    elif i=='1065818660':porch(f(-1032,-8,6.3),'建筑系',8.2,3.5)
    elif i=='693341411':porch(f(-976.5,292,12.5),'兽医学院',8.2,3.6)
    elif i=='205502513':
        p=f(1102,-778.21,1.6);porch(p,'创客空间',18,5)
        for x in (-23,23):screens(p.frame(x,0),8,h,n)
    return True
