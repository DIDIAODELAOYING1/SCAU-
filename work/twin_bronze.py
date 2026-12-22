"""力耕不息. Original sectional sculpture, in metres. No trace of the VIS artwork.
Absolute dimensions and site are provisional. See docs/geometry.md.
"""
from math import sin,cos,pi,tau
import numpy as np
from scipy.interpolate import PchipInterpolator

BASE='#625b4c'
METAL='#70573b'
HIGHLIGHT='#96744b'
SHADOW='#473a2f'
PATINA='#514a3d'

def _unit(v):
    return v/max(1e-8,np.linalg.norm(v))

def _loft(m,profile,n,colour,axis=(0,1,0),steps=2):
    """Interpolate elliptical sections normal to a curved spine, with parallel transport."""
    Q=np.asarray(profile,float)
    p=PchipInterpolator(np.arange(len(Q)),Q)
    axis=np.array(axis,float)
    rings=[]
    for t in np.linspace(0,len(Q)-1,steps*(len(Q)-1)+1):
        x,y,z,a,b=p(t)
        tangent=_unit(p(t,nu=1)[:3])
        if np.linalg.norm(tangent)<.01:
            tangent=_unit(p(t+.01)[:3]-p(t-.01)[:3])
        arm=_unit(np.cross(tangent,axis))
        axis=_unit(np.cross(arm,tangent))
        ring=[tuple([x,y,z]+a*cos(tau*j/n)*axis+b*sin(tau*j/n)*arm) for j in range(n)]
        if rings:
            r=rings[-1]
            for j in range(n):
                m.face([r[j-1],r[j],ring[j],ring[j-1]],colour)
        rings.append(ring)
    m.face(rings[0][::-1],colour)
    m.face(rings[-1],colour)

def _base(m):
    m.box(0,0,-.47,6.15,3.09,.867,'#5d615f')
    for z,w,d,h,c in [(.397,2.48,1.11,.09,'#746f68'),
                      (.487,2.39,1.075,.068,'#9a8975'),(.555,2.43,1.12,.087,'#8b8078'),
                      (.642,2.36,1.03,.068,PATINA)]:
        m.loop([(w*cos(tau*j/48),d*sin(tau*j/48)) for j in range(48)],z,z+h,c)
    # Low ochre boulder and a tilted text plane, reproduced as ordinary text.
    from east_halls import _glyph
    rings=[]
    def rock(x,y,z):return x,y-2.37,z+.38*y
    for r,h in [(1,-.47),(1.05,.37),(.89,.72),(.765,.79)]:
        ring=[rock(1.37*r*cos(tau*j/18)*(1+.052*cos(j*3.51)),.693*r*sin(tau*j/18),h) for j in range(18)]
        if rings:
            for j in range(18):
                m.face([rings[-1][j-1],rings[-1][j],ring[j],ring[j-1]],'#c39159' if j%2 else '#b98854')
        rings.append(ring)
    m.face(ring,'#d1a265')
    for j,ch in enumerate('力耕不息'):
        for l,r,b,t in _glyph(ch):
            m.face([rock((j-1.5)*.448+.32*u,(v-.47)*.47,.802) for u,v in [(l,b),(r,b),(r,t),(l,t)]],'#243c39')

def sculpture(m):
    _base(m)
    def path(q,n=14,c=METAL,axis=(0,1,0),steps=2):
        _loft(m,[(x,y,z+.705,a,b) for x,y,z,a,b in q],n,c,axis,steps)
    # Rib cage, short neck, high withers sloping down to the muzzle.
    path([(-1.6,0,.8,.14,.11),(-1.34,0,.92,.265,.264),(-1.11,0,1.033,.32,.374),
          (-.84,0,1.148,.429,.54),(-.58,0,1.15,.492,.599),(-.36,0,1.11,.46,.513),
          (.02,0,1.07,.47,.48),(.36,0,1.065,.483,.477),(.75,0,1.128,.456,.405),
          (.98,0,1.149,.375,.384),(1.21,0,1.154,.193,.279),(1.264,0,1.156,.034,.09)],24,steps=3)
    path([(-1.93,0,.41,.083,.082),(-1.893,0,.479,.183,.14),(-1.72,0,.581,.152,.15),
          (-1.63,0,.744,.227,.239),(-1.509,0,.831,.252,.236),(-1.375,0,.91,.20,.185)],18)
    path([(-1.954,0,.41,.03,.031),(-1.93,0,.482,.135,.095),
          (-1.86,0,.501,.178,.118),(-1.78,0,.505,.16,.076)],14,HIGHLIGHT)
    path([(-1.49,0,.59,.022,.03),(-1.27,0,.615,.086,.152),(-.88,0,.74,.147,.173),
          (-.552,0,.766,.11,.073)],10,PATINA)
    for sign in (-1,1):
        def side(q,n=14,c=METAL,axis=(0,1,0),steps=2):
            path([(x,y*sign,z,a,b) for x,y,z,a,b in q],n,c,axis,steps)
        # Long upturned horns, ears, brow, recessed eye and nostril.
        side([(-1.60,.136,.893,.097,.11),(-1.68,.249,.872,.101,.089),
              (-1.79,.364,.83,.067,.065),(-1.945,.446,.834,.043,.049),
              (-2.141,.472,.908,.003,.004)],12,HIGHLIGHT,(0,0,1),3)
        side([(-1.47,.149,.886,.05,.068),(-1.398,.298,.84,.118,.072),
              (-1.323,.408,.807,.061,.051),(-1.266,.462,.811,.006,.009)],10,BASE,(1,0,0))
        side([(-1.777,.152,.72,.013,.011),(-1.702,.214,.784,.033,.035),
              (-1.60,.217,.775,.006,.017)],8,HIGHLIGHT)
        side([(-1.744,.162,.724,.003,.008),(-1.702,.202,.727,.023,.029),
              (-1.669,.202,.732,.005,.008)],8,SHADOW)
        side([(-1.953,.088,.52,.004,.01),(-1.915,.119,.522,.021,.037),
              (-1.885,.125,.516,.008,.01)],8,SHADOW)
        # Contrapposto. Near foreleg stretches forward, the opposite back leg powers off.
        dx=-.515 if sign==1 else .38
        dy=.32 if sign==1 else .395
        fore=-.913+dx
        side([(-.715,.267,1.436,.085,.094),(-.7,.31,1.183,.213,.294),
              (-.674,.313,.946,.195,.256),(-.715,.347,.758,.138,.15),
              (-.851+dx*.55,dy,.468,.109,.118),(fore+.035,dy,.253,.074,.083),
              (fore,dy,.134,.090,.096)],14)
        dx=.55 if sign==1 else -.45
        hind=1.047+dx
        side([(1.052,.224,1.416,.077,.096),(.963,.276,1.179,.209,.22),
              (.768,.29,.879,.18,.205),(.938+dx*.56,.304,.618,.119,.132),
              (1.123+dx*.83,.313,.52,.104,.101),(hind,.331,.296,.065,.081),
              (hind-.05,.338,.13,.082,.097)],14)
        for x,y in [(fore,dy),(hind-.05,.336)]:
            for k in (-1,1):
                side([(x-.028,y+k*.048,.157,.044,.09),(x-.05,y+k*.05,.056,.052,.115),
                      (x-.071,y+k*.055,.002,.051,.12)],8,SHADOW)
        for j in range(4):
            u=-1.315+j*.074
            side([(u-.063,.2+j*.024,1.18+j*.078,.009,.011),
                  (u,.288+j*.031,1.02+j*.05,.022,.024),
                  (u+.18,.27+j*.026,.788,.01,.008)],7,BASE,(1,0,0))
    path([(1.05,.011,1.434,.052,.048),(1.211,.074,1.401,.048,.047),
          (1.356,.082,1.16,.033,.031),(1.27,.06,.975,.038,.041),
          (1.164,-.066,.879,.055,.062),(1.013,-.202,.874,.004,.007)],10,PATINA)
