"""Reopen the Blender scene, inspect its embedded assets and check every GLB primitive.
blender -b models/Digital-SCAU.blend --python-exit-code 1 -P work/validate_models.py
"""
import hashlib
import json
import math
from pathlib import Path
import struct
import numpy as np
import bpy


def validate(path,expected):
    def parse(a):
        comp={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
        count={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        dtype=np.dtype(comp[a['componentType']])
        view=doc['bufferViews'][a['bufferView']]
        size=dtype.itemsize*count
        stride=view.get('byteStride',size)
        start=a.get('byteOffset',0)
        n=a['count']
        assert n>0 and size<=stride and start+(n-1)*stride+size<=view['byteLength']
        return np.ndarray((n,count),dtype,buffer=buf,offset=base+view['byteOffset']+start,
                          strides=(stride,dtype.itemsize))
    buf=path.read_bytes()
    tag,v,size,meta,t=struct.unpack_from('<4s4I',buf)
    assert tag==b'glTF' and v==2 and len(buf)==size==expected['bytes']
    assert t==0x4e4f534a
    doc=json.loads(buf[20:20+meta])
    length,kind=struct.unpack_from('<II',buf,20+meta)
    assert kind==0x004e4942 and length==doc['buffers'][0]['byteLength']
    base=28+meta
    assert base+length==size
    assert len(doc['nodes'])==expected['nodes'] and len(doc['meshes'])==expected['meshes']
    assert set(doc['scenes'][0]['nodes'])==set(range(len(doc['nodes'])))
    for view in doc['bufferViews']:
        assert view['byteOffset']%4==0 and 0<view['byteLength']<=length-view['byteOffset']
    for image in doc.get('images',[]):
        view=doc['bufferViews'][image['bufferView']]
        i=base+view['byteOffset']
        assert buf[i:i+2]==bytes([255,216])
    sums,parts=[],0
    for mesh in doc['meshes']:
        count=0
        for p in mesh['primitives']:
            parts+=1
            a=p['attributes']
            data={k:parse(doc['accessors'][v]) for k,v in a.items()}
            indices=parse(doc['accessors'][p['indices']])
            assert len(indices)%3==0 and int(indices.max())<len(data['POSITION'])
            count+=len(indices)//3
            assert all(np.isfinite(arr).all() and len(arr)==len(data['POSITION']) for arr in data.values())
            assert np.abs(np.linalg.norm(data['NORMAL'],axis=1)-1).max()<.0001
            pos=doc['accessors'][a['POSITION']]
            assert np.allclose(data['POSITION'].min(axis=0),pos['min'])
            assert np.allclose(data['POSITION'].max(axis=0),pos['max'])
            mat=doc['materials'][p['material']]
            if 'normalTexture' in mat:
                assert 'TEXCOORD_0' in data
        sums.append(count)
    assert sum(sums)==expected['trianglesStored']
    actual=sum(sums[node['mesh']] for node in doc['nodes'])
    assert actual==expected.get('trianglesDisplayed',sum(sums))
    for node in doc['nodes']:
        assert all(math.isfinite(x) for x in node['translation'])
        if 'rotation' in node:
            assert abs(np.linalg.norm(node['rotation'])-1)<.00001
            assert min(node['scale'])>0
    if 'offsetGLTF' in expected:
        assert doc['scenes'][0]['extras']['campusTranslation']==expected['offsetGLTF']
        assert doc['nodes'][0]['translation']==[0,0,0]
    return dict(file=path.name,sha256=hashlib.sha256(buf).hexdigest(),primitives=parts,
                displayedTriangles=actual,embeddedJpegs=len(doc.get('images',[])))


def main():
    path=Path(bpy.data.filepath)
    folder=path.parent
    report=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
    scene=bpy.context.scene
    mesh_objects=[obj for obj in scene.objects if obj.type=='MESH']
    assert len(mesh_objects)==report['campus']['nodes']
    assert sum(len(obj.data.polygons) for obj in mesh_objects)==report['campus']['trianglesDisplayed']
    assert len(bpy.data.cameras)==report['blend']['cameras']
    assert all(m.color_attributes.get('色彩') for m in bpy.data.meshes)
    images=sum(bool(img.packed_file) for img in bpy.data.images)
    assert images==report['blend']['packedImages']
    assert all(img.packed_file for img in bpy.data.images if img.source=='FILE')
    assert path.stat().st_size==report['blend']['bytes']
    checks=[validate(folder/report['campus']['file'],report['campus'])]
    for k,item in report['landmarks'].items():
        checks.append(validate(folder/'landmarks'/item['file'],item))
        obj=next(o for o in mesh_objects if (o.get('key') or o.get('osm_id'))==k)
        assert np.allclose(list(obj.location),item['offsetENU'])
        assert len(obj.data.polygons)==item['trianglesStored']
    validation=dict(blender=bpy.app.version_string,blendSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    scene=scene.name,packedImages=images,cameras=len(bpy.data.cameras),glb=checks)
    if report.get('flight'):
        entry=report['flight']
        cam=scene.objects[entry['camera']]
        assert cam.type=='CAMERA'
        assert scene.render.fps==60 and scene.frame_start==1 and scene.frame_end==3240
        src=Path(__file__).with_name('path2.json').read_bytes()
        assert hashlib.sha256(src).hexdigest()==entry['sourceSHA256']
        table=np.array(json.loads(src))
        assert len(table)==entry['anchors']
        errors=[]
        for i in [0,140,164,168,265,313,388,425,583,701,887,1002,1080]:
            scene.frame_set(1+3*i)
            x,y,z,a,p,w=table[i]
            a,p=np.deg2rad([a,p])
            ratio=1.13+.72*np.clip((w-260)/2000,0,1)
            unit=np.array([np.cos(p)*np.sin(a),-np.cos(p)*np.cos(a),np.sin(p)])
            assert np.linalg.norm(np.array(cam.matrix_world)[:3,2]-unit)<1.e-5
            errors.append(float(np.linalg.norm(np.array(cam.location)-[x,y,z]-w*ratio*unit)))
            assert abs(cam.data.lens-ratio*36)<.0001
        assert max(errors)<.005
        scene.frame_set(1)
        validation['flight']=dict(samples=len(errors),maxAnchorError_m=max(errors))
    (folder/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf8')
    print('Checked',len(checks),'GLB files and',len(mesh_objects),'mesh objects.')

if __name__=='__main__':
    main()
