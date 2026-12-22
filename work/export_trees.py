"""Deterministic, reusable tree meshes. Normalised in a cylinder (radius=height=1).
The model generator supplies each trunk's actual XYZ and scale, in metres.
"""
from math import cos, sin, pi, tau, dist
import random
import numpy as np

LABELS = ['阔叶乔木', '宫粉紫荆', '黄花风铃木', '榕类', '小乔木', '棕榈', '周边常绿']
PALETTES = [
    ['416137', '586f3c', '486944', '547d3d'],
    ['eaacbb', 'f2cad1', 'e0a2bd', 'edb2b7'],
    ['eab943', 'f2c251', 'e3ad32', 'f6cf67'],
    ['395935', '31583d', '486537', '4c6939'],
    ['507437', '608240', '5f733e', '568344'],
    ['366847', '305638', '50774a', '385a3a'],
    ['6c805f', '677e59', '6e815c', '728866'],
]
# Culling neighborhoods affect only tessellation; tree coordinates never change.
FOCUS = [
    (-124,-653,92), (-486,-336,132), (-486,-420,102), (-675,-240,114),
    (-742,-330,98), (-908,-146,83), (-485,-97,92), (656,-660,54),
    (-215,-466,66), (320,-590,45), (566,-583,45),
]


def instance_key(i,record):
    x,y,z,h,r,t,angle,color = record
    t = int(t)
    d = min(dist((x,y),(u,v))/radius for u,v,radius in FOCUS)
    quality = 2 if d < 1 else 1 if d < 2.3 or (t in (1,2,5) and d < 5) else 0
    return t, quality, (i + int(color.lstrip('#'),16)) % (4 if quality else 2)


def prototype(t,quality,seed):
    """Emit forks, trunk flares, aerial roots, layered canopies and flower sprays."""
    rng = random.Random(15001*t+1031*quality+seed)
    prng = np.random.default_rng(15001*t+1031*quality+seed)
    ran = rng.uniform
    vertices, colors = [], []
    clusters, tints = [], []

    def rgb(code):
        return np.array(list(bytes.fromhex(code)),dtype=float)

    bark = rgb('76583e')
    shade = rgb(PALETTES[t][seed])
    floral = t in (1,2)
    green = rgb('577133') if floral else shade

    def face(a,b,c,col):
        vertices.append([a,b,c])
        colors.append(col)

    def ring(a,r,z):
        return np.array([r*cos(a),r*sin(a),z],dtype=float)

    def branch(a,b,r1,r2,n=4,col=bark):
        # Branch axes measured in a latent 1:1:2 coordinate system.
        direction = (b-a)*[1,1,2]
        if np.linalg.norm(direction)<.0001:
            return
        direction /= np.linalg.norm(direction)
        axis = np.array((0.,1,0)) if abs(direction[2])>.95 else np.array((0.,0,1))
        x = np.cross(axis,direction)
        x /= np.linalg.norm(x)
        y = np.cross(direction,x)
        section = [((x*cos(tau*j/n)+y*sin(tau*j/n))*[1,1,.5]) for j in range(n)]
        for j,p in enumerate(section):
            q = section[(j+1)%n]
            face(a+r1*p,a+r1*q,b+r2*q,col)
            face(a+r1*p,b+r2*q,b+r2*p,col)

    stem = ring(ran(0,tau),ran(.012,.08),ran(.35,.43) if t!=5 else .77)
    if t==5:
        # Fan of curved leaves with a folded central vein and drooping leaflets.
        root = ring(0,0,-.09)
        n = [1,4,8][quality]
        for j in range(n):
            a = root+(stem-root)*j/n
            b = root+(stem-root)*(j+1)/n
            branch(a,b,.046,.039,5+quality,bark*ran(.75,1.2))
        for j in range([9,13,17][quality]):
            a = j*2.4+ran(-.14,.14)
            f = (j+1)/17
            length = .99-.32*f if quality else .96
            leaf = shade*ran(.82,1.37)
            segs = [4,6,9][quality]
            def F(u,w):
                v = w*.168*(.09+sin(pi*u)**.75)
                return stem + ring(a,length*u,.15*sin(pi*u)+(.39*f-.235)*u-.27*abs(v))+ring(a+pi/2,v,0)
            for k in range(segs):
                u,v = k/segs,(k+1)/segs
                for s in [-1,1]:
                    lo = F(u,0)
                    p = F(v,0)
                    q = F(v,s)
                    r = F(u,s)
                    if quality:
                        r += ring(a,.048,-.025)
                    if s<0:
                        face(lo,r,q,leaf*.83)
                        face(lo,q,p,leaf*.92)
                    else:
                        face(lo,p,q,leaf*.98)
                        face(lo,q,r,leaf*1.15)
    else:
        width = .092 if t==3 else .075 if t==0 else .053
        root = ring(0,0,-.10)
        knee = stem*.22
        if quality:
            branch(root,knee,1.38*width,width,6+quality)
            branch(knee,stem,width,width*.72,6+quality)
        else:
            branch(root,stem,width,width*.65)
        if quality==2:
            for j in range(5):
                a = j*tau/5+ran(-.17,.17)
                branch(knee,ring(a,ran(.15,.28),-.045),width*.43,width*.24)

        def crown(center,r,h,color):
            n = [5,6,7][quality]
            top = center+ring(ran(0,tau),r*ran(.07,.32),h)
            bottom = center+ring(ran(0,tau),r*ran(.07,.22),-h*.83)
            k = ran(0,tau)
            rim = [center+ring(k+j*tau/n,r*ran(.81,1.17),h*ran(-.31,.26)) for j in range(n)]
            if quality:
                high = [center+ring(k+(j+.43)*tau/n,r*ran(.52,.95),h*ran(.39,.81)) for j in range(n)]
            for j,p in enumerate(rim):
                q = rim[(j+1)%n]
                face(q,p,bottom,color*ran(.50,.76))
                if not quality:
                    face(p,q,top,color*ran(.81,1.23))
                    continue
                A,B = high[j],high[(j+1)%n]
                face(p,q,A,color*ran(.70,1.06))
                face(A,q,B,color*ran(.86,1.16))
                face(A,B,top,color*ran(1.01,1.25))
            if quality==0:
                return
            # Leaf whorls grow out of actual triangular faces, avoiding detached
            # flowers and floating twigs. Clump profiles differ by species.
            outer = np.array(vertices[-4*n:])
            count = 76 if quality==2 else 18
            sides = 4 if floral and quality==2 else 3
            root = outer[prng.integers(0,len(outer),count)]
            center_xyz = np.einsum('ij,ijk->ik',prng.dirichlet([1.2,1.2,1.2],count),root)
            d = center_xyz-center
            d /= np.maximum(np.linalg.norm(d*[1,1,2],axis=1,keepdims=True),.001)
            theta = prng.random((count,1))*tau + np.arange(sides)[None,:]*tau/sides
            L = prng.uniform(.054,.117,(count,1)) * (.85 if r<.29 else 1.)
            ray = np.stack((np.cos(theta),np.sin(theta),prng.uniform(-.47,.54,(count,sides))),axis=2)
            offsets = (d[:,None,:]+ray*.75)*L[:,:,None]
            left = np.stack((-np.sin(theta),np.cos(theta),prng.uniform(-.22,.22,(count,sides))),axis=2)
            rim = left*L[:,:,None]*.46
            base = np.broadcast_to(center_xyz[:,None,:],offsets.shape)
            mid = base+offsets*.59
            end = base+offsets
            polygons = np.stack((base,mid-rim,end,base,end,mid+rim),axis=2)
            clusters.append(polygons.reshape(-1,3,3))
            tint = np.tile(color,(count,1))
            if floral:
                tint[prng.random(count)<.17] = green
            tint *= np.clip(1.07+d[:,2,None]*.55+prng.normal(0,.15,(count,1)),.55,1.56)
            tints.append(np.repeat(tint,2*sides,axis=0)*prng.uniform(.83,1.16,(count*2*sides,1)))

        count = [6,9,11][quality]
        for j in range(count):
            a = j*2.4+ran(-.18,.18)
            f = j/(count-1)
            base = stem+ring(a,ran(.14,.26),ran(.074,.145))
            z = .54+.29*f+ran(-.042,.042)
            p = ring(a,(.61-.39*f*f)*ran(.79,1.07),z)
            if quality:
                branch(stem,base,width*.45,width*.27,4)
                branch(base,p,width*.28,width*.096,3)
                if t==3 and j%2==0:
                    strand = ring(a,ran(.18,.48),ran(.48,.56))
                    branch(strand,strand+ring(a,.029,-strand[2]-.037),.014,.007,3,bark*.75)
            else:
                branch(stem,p,width*.40,width*.12,3)
            col = shade*ran(.84,1.22)
            if floral and j%5==0:
                col = green*ran(.78,1.2)
            crown(p,ran(.31,.47) if quality else .48,min(.988-z,ran(.16,.225)),col)
            if quality==2:
                p2 = p+ring(a+.45,ran(.14,.24),ran(-.064,.084))
                branch(base,p2,width*.2,width*.07,3)
                crown(p2,ran(.17,.28),min(1-p2[2],ran(.09,.138)),shade*ran(.9,1.17))
        crown(ring(0,0,.79),.49,.21,shade)

    xyz = np.concatenate([np.asarray(vertices),*clusters],axis=0).astype('<f4')
    colors = np.concatenate([np.asarray(colors),*tints],axis=0)
    xyz[:,:,:2] /= max(1.,np.linalg.norm(xyz[:,:,:2],axis=-1).max())
    xyz[:,:,2] /= max(1.,xyz[:,:,2].max())
    color = np.ones((len(colors),4),dtype='u1')*255
    color[:,:3] = np.clip(colors,0,255)
    group = dict(layer='trees',name=f'{LABELS[t]} · L{2-quality} · {seed+1}',n=len(color),
                 tree_type=t,detail=quality,prototype=seed)
    return group,xyz,color.view('<u4').ravel()
