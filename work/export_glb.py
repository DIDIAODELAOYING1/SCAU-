"""Write standard glTF 2.0 binary streams from the same triangles as export2.py.

Keep one mesh per building and one primitive per surface type, with linear
vertex colours for the original paintwork. Reuse tree meshes across nodes.
Only one group's corner arrays are in memory at a time.
"""
import json
import math
from pathlib import Path
import shutil
import struct
import tempfile
import numpy as np

COPYRIGHT = '© OpenStreetMap contributors, Overture Maps Foundation · ODbL 1.0'
ORIGIN = [740899,2563289]
FAMILIES = {
    # name, optional texture directory, roughness multiplier or solid value, metal, normal strength
    'brick': ('烧结红砖','brick',1.,0.,.76),
    'tile': ('琉璃瓦','tile',.88,0.,.82),
    'concrete': ('混凝土与涂料','concrete',1.,0.,.40),
    'grass': ('草地','grass',1.,0.,.68),
    'asphalt': ('沥青','asphalt',1.,0.,.54),
    'water': ('湖水','water',.86,0.,.40),
    'bronze': ('青铜',None,.46,.77,0.),
    'metal': ('合金框及栏杆','metal',1.,.83,.42),
    'glass': ('建筑玻璃','glass',.90,0.,.15),
    'bark': ('树皮',None,.83,0.,0.),
    'foliage': ('叶片与花瓣',None,.67,0.,0.),
    'matte': ('哑光饰面',None,.74,0.,0.),
    'polished': ('石材','granite',1.,0.,.47),
    'paver': ('步道砖','paver',1.,0.,.54),
    'cement': ('水泥路面','cement',1.,0.,.51),
}
KEYS = list(FAMILIES)

def surface(group,c):
    r,g,b = (int(c)>>i&255 for i in (0,8,16))
    code = bytes((r,g,b)).hex()
    layer = group['layer']
    if layer=='trees':
        return 'bark' if r>1.18*g and b<.8*g and r<146 else 'foliage'
    if group.get('key')=='bull':
        return 'polished' if min(r,g,b)>115 or code=='625b4c' else 'bronze'
    if layer=='water':
        return 'water' if b>r+16 or g>r+22 else 'polished'
    if layer in ('road','street','viaduct'):
        if code in ('b9b7a9','a6a69a','b4bab5','6c7b80','737e7c'):
            return 'asphalt'
        if code in ('faf1d9','e8dac2'):
            return 'paver'
        if code in ('efe6d2','f3f1e5','ae6755','d5c6ae','b4b09d','d3ccbb','c9c4b6','dfd9c7','cac2ac'):
            return 'cement'
        return 'metal' if code in ('50625b','36504b','a17753','9c7953','57716b',
                                   '697d73','49675e','376b60','437766','45645e') else 'matte'
    if layer in ('garden','ground'):
        if g>r and g>b and r>b:
            return 'grass'
        if '行政楼南广场' in group['name'] and min(r,g,b)>120:
            return 'polished'
        if code in ('e0dfd2','e6ddc4','e7d9bd'):
            return 'concrete'
        return 'matte'
    if layer not in ('buildings','icons'):
        return 'matte'
    if code in ('206248','2c7656','23573d','397967','286552','57927a','2a5a36',
               '1a422e','46744c','60918a','327269','336f67','387c72','336f4a','204d37'):
        return 'tile'
    if code in ('303a40','283439','586467','31494d','a48058','d3ac65','ffbe39'):
        return 'metal'
    if b>r+13 and g>=r+9 and g<b+14 and r<161:
        return 'glass'
    if group.get('key')=='southgate':
        return 'polished'
    if 118<r<222 and r>1.29*g and b<g and b>31 and g>42:
        return 'brick'
    if r>=165 and g>=156 and b>=132 and r-b<68:
        return 'concrete'
    return 'matte'


def linearize(rgb):
    c = rgb.astype('f4')/255
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)


def prepare(g,xyz,colors):
    if not np.isfinite(xyz).all():
        raise ValueError(g)
    ns = np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    lengths = np.linalg.norm(ns,axis=1)
    valid = lengths>1.e-8
    xyz,colors = xyz[valid],colors[valid]
    ns = ns[valid]/lengths[valid,None]
    if not len(colors):
        return None
    # Face-colour inference uses the nominal palette before colour adjustment.
    palette,index = np.unique(colors,return_inverse=True)
    family = np.array([KEYS.index(surface(g,c)) for c in palette],dtype='u1')[index.ravel()]
    rgb = colors.view('u1').reshape(-1,4)[:,:3].astype('f4')
    for key,scale in [('asphalt',(.64,.66,.70)),('grass',(.72,.83,.64)),
                      ('water',(.60,.80,.78)),('glass',(.86,.88,.86)),('tile',(1.08,1.05,1.05)),
                      ('concrete',(1.095,1.115,1.13)),('brick',(1.07,1.045,1.06))]:
        rgb[family==KEYS.index(key)] *= scale
    if g['layer'] in ('buildings','icons'):
        mask = family==KEYS.index('glass')
        pos = xyz[mask].mean(axis=1)
        rgb[mask] *= (.89+.105*np.sin(.37*pos[:,0]+.23*pos[:,1]+.4*pos[:,2]))[:,None]
    if g['layer']=='city':
        rgb *= [.90,.925,.94]
    rgb = np.clip(rgb,0,255).round().astype('u1')
    # The continuous XY chart is used on horizontal surfaces. On facades
    # and roofs, U follows the eave and V the slope, both at 2.88 m/repeat.
    horizontal = np.abs(ns[:,2])>.985
    U = np.column_stack((-ns[:,1],ns[:,0],np.zeros(len(ns),dtype='f4')))
    U[horizontal] = [1,0,0]
    U /= np.linalg.norm(U,axis=1)[:,None]
    V = np.cross(ns,U)
    V[horizontal] = [0,1,0]
    lo,hi = xyz.min(axis=(0,1)),xyz.max(axis=(0,1))
    origin = (lo+hi)*.5
    origin[2] = lo[2]
    if g['layer']=='trees':
        origin *= 0
    xyz = xyz-origin
    uv = np.stack((np.einsum('ijn,in->ij',xyz,U),np.einsum('ijn,in->ij',xyz,V)),axis=2)/2.88
    # Slowly drift the lawn UVs in world space. Changing the phase at shared
    # corners prevents a visible texture grid without seams along terrain tiles.
    grass = family==KEYS.index('grass')
    if np.any(grass):
        p = xyz[grass]+origin
        a,b = p[:,:,0],p[:,:,1]
        uv[grass, :, 0] += .34*np.cos(.134*a+.083*b)+.21*np.sin(.177*b-.055*a)
        uv[grass, :, 1] += .29*np.cos(.087*b-.095*a)+.19*np.sin(.198*a+.149*b)
        variation = .047*np.cos(.106*a-.078*b)+.053*np.sin(.224*b+.041*a)+.041*np.sin(.188*a+.135*b)
        colors = np.repeat(rgb[:,None,:],3,axis=1)
        colors[grass] = np.clip(colors[grass]*(1.+variation[:,:,None]*[1.42,.82,.41]),0,255)
        rgb = colors
    else:
        rgb = rgb[:,None,:]
    return dict(g=g,xyz=xyz,origin=origin,ns=ns,uv=uv,rgb=rgb,family=family,lo=lo,hi=hi)


def convert(v):
    return [float(v[0]),float(v[2]),float(-v[1])]


class GLB:
    def __init__(self,path,textures,local=False):
        self.path = Path(path)
        self.file = tempfile.TemporaryFile(dir=self.path.parent)
        self.textures,self.local = Path(textures),local
        self.doc = dict(asset=dict(version='2.0',generator='Digital SCAU 2.0 / export_glb.py',
                                   copyright=COPYRIGHT),scene=0,
                        scenes=[dict(name=self.path.stem,nodes=[],extras=dict(
                            crs='EPSG:32649',utmOrigin=ORIGIN,metresPerUnit=1,
                            axes='+X east / +Y up / -Z north',vertical='display-relative'))],
                        nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
        self.mat = {}
        self.tex = {}
        self.count = 0
        self.node_count = 0

    def append(self,table,obj):
        t = self.doc.setdefault(table,[])
        t.append(obj)
        return len(t)-1

    def blob(self,data,target=None,stride=None):
        pos = self.file.tell()
        self.file.write(data)
        size = self.file.tell()-pos
        self.file.write(bytes((-size)%4))
        item = dict(buffer=0,byteOffset=pos,byteLength=size)
        if target:
            item['target']=target
        if stride:
            item['byteStride']=stride
        return self.append('bufferViews',item)

    def image(self,folder,kind):
        path = self.textures/folder/(kind+'.jpg')
        if not path.is_file():
            return None
        if path not in self.tex:
            image = self.append('images',dict(name=folder+'_'+kind,mimeType='image/jpeg',
                                      bufferView=self.blob(path.read_bytes())))
            self.tex[path] = self.append('textures',dict(source=image))
        return dict(index=self.tex[path])

    def material(self,key):
        if key in self.mat:
            return self.mat[key]
        name,folder,rough,metal,strength = FAMILIES[key]
        pbr = dict(metallicFactor=metal,roughnessFactor=rough)
        item = dict(name=name,doubleSided=True,pbrMetallicRoughness=pbr)
        if folder:
            color = self.image(folder,'basecolor')
            normal = self.image(folder,'normal')
            orm = self.image(folder,'orm')
            if color:
                pbr['baseColorTexture']=color
            if normal:
                item['normalTexture']=dict(**normal,scale=strength)
            if orm:
                pbr['metallicRoughnessTexture']=orm
                item['occlusionTexture']=orm
        self.mat[key] = self.append('materials',item)
        return self.mat[key]

    def mesh(self,data):
        g,xyz,ns,uv,rgb,family = (data[k] for k in ['g','xyz','ns','uv','rgb','family'])
        parts=[]
        linear = (linearize(rgb)*255).round().astype('u1')
        for i in np.unique(family):
            key = KEYS[i]
            mask = family==i
            textured = FAMILIES[key][1] is not None
            n = int(mask.sum())
            stride = 36 if textured else 28
            vertex = np.zeros((n,3,stride//4),dtype='<f4')
            vertex[:,:,:3] = xyz[mask][:,:,[0,2,1]]
            vertex[:,:,2] *= -1
            vertex[:,:,3:6] = ns[mask][:,None,[0,2,1]]
            vertex[:,:,5] *= -1
            vertex.view('u1')[:,:,24:27] = linear[mask]
            vertex.view('u1')[:,:,27] = 255
            if textured:
                vertex[:,:,7:9] = uv[mask]
                vertex[:,:,8] = 1.-vertex[:,:,8]
            vertex = vertex.reshape(-1,stride//4)
            _,indices,inverse = np.unique(vertex.view('V'+str(stride)).ravel(),
                                            return_index=True,return_inverse=True)
            unique = vertex[indices]
            buf = self.blob(unique,34962,stride)
            def attr(offset,type_,dtype=5126,**args):
                return self.append('accessors',dict(bufferView=buf,byteOffset=offset,type=type_,
                                      componentType=dtype,count=len(unique),**args))
            positions=unique[:,:3]
            attrs=dict(POSITION=attr(0,'VEC3',min=positions.min(axis=0).tolist(),
                                     max=positions.max(axis=0).tolist()),
                       NORMAL=attr(12,'VEC3'),COLOR_0=attr(24,'VEC4',5121,normalized=True))
            if textured:
                attrs['TEXCOORD_0']=attr(28,'VEC2')
            wide = len(unique)>65535
            index = self.append('accessors',dict(
                bufferView=self.blob(inverse.astype('<u4' if wide else '<u2').ravel(),34963),
                componentType=5125 if wide else 5123,count=n*3,type='SCALAR'))
            parts.append(dict(attributes=attrs,indices=index,material=self.material(key)))
        self.count += len(xyz)
        return self.append('meshes',dict(name=g['name'],primitives=parts))

    def node(self,mesh,origin,extra,tree=None):
        node = dict(name=extra['name'],mesh=mesh,translation=convert(origin),extras=extra)
        if self.local:
            self.doc['scenes'][0]['extras']['campusTranslation'] = convert(origin)
            node['translation'] = [0,0,0]
        if tree is not None:
            x,y,z,h,r,t,angle,color = tree
            node.update(scale=[r,h,r],rotation=[0,math.sin(angle/2),0,math.cos(angle/2)])
        index=self.append('nodes',node)
        self.doc['scenes'][0]['nodes'].append(index)
        self.node_count+=1

    def close(self):
        size = self.file.tell()
        self.doc['buffers']=[dict(byteLength=size)]
        meta = json.dumps(self.doc,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode('utf8')
        meta += b' '*((-len(meta))%4)
        self.file.seek(0)
        with self.path.open('wb') as out:
            out.write(struct.pack('<4s4I',b'glTF',2,28+size+len(meta),len(meta),0x4e4f534a))
            out.write(meta)
            out.write(struct.pack('<II',size,0x004e4942))
            shutil.copyfileobj(self.file,out,1024*1024)
        self.file.close()
        return dict(file=self.path.name,bytes=self.path.stat().st_size,meshes=len(self.doc['meshes']),
                    nodes=self.node_count,trianglesStored=self.count,materials=len(self.mat),images=len(self.tex))
