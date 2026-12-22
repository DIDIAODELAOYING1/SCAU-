"""Blender 5.3+ | blender -b --factory-startup --python-exit-code 1 -P work/export2.py
Consumes model.py scene.bin + trees.json. GLB and Blender share the same
triangles, colour semantics, coordinates and metres-based UVs.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import collections
import bpy
from mathutils import Vector
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import blend as base
from export_glb import FAMILIES, KEYS, ORIGIN, COPYRIGHT, GLB, prepare, convert
import export_trees as canopy


LANDMARKS={
    '614119172':'01_行政楼',
    'southgate':'02_南门牌坊',
    '614119155':'03_五号楼校史馆',
    '205489317':'04_红满堂',
    '614119184':'05_图书馆总馆',
    'clock':'06_泰山钟楼',
    'zijing':'07_紫荆桥',
    '205485830':'08_教六与丁颖礼堂',
    'bull':'09_力耕不息铜牛',
}


def make_material(key,root):
    label,folder,rough,metal,normal_strength = FAMILIES[key]
    mat=bpy.data.materials.new(label)
    mat.roughness=rough
    mat.metallic=metal
    mat.use_backface_culling=False
    nodes=mat.node_tree.nodes
    connect=mat.node_tree.links.new
    def new(type_,x,y):
        node=nodes.new('ShaderNode'+type_)
        node.location=(x,y)
        return node
    main=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    main.inputs['Roughness'].default_value=rough
    main.inputs['Metallic'].default_value=metal
    if key in ('glass','tile','water'):
        main.inputs['Coat Weight'].default_value=.24 if key=='tile' else .42
        main.inputs['Coat Roughness'].default_value=.12
    if key=='water':
        main.inputs['IOR'].default_value=1.333
    if key=='foliage':
        main.inputs['Subsurface Weight'].default_value=.055
        main.inputs['Subsurface Scale'].default_value=.009
    vertex=new('VertexColor',-1130,510)
    vertex.layer_name='色彩'
    paint=vertex.outputs[0]
    def load(which,y):
        file=root/folder/(which+'.jpg')
        if not file.is_file():
            return None
        image=bpy.data.images.load(str(file),check_existing=True)
        image.name=folder+'_'+which
        if which!='basecolor':
            image.colorspace_settings.name='Non-Color'
        image.pack()
        desired='//../materials/'+folder+'/'+file.name
        image.filepath_raw='/'*240
        image.filepath_raw=desired
        for packed in image.packed_files:
            packed.filepath='/'*240
            packed.filepath=desired
        tex=new('TexImage',-1130,y)
        tex.image=image
        return tex.outputs['Color']
    def multiply(a,b,x,y):
        mix=new('MixRGB',x,y)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        connect(a,mix.inputs[1])
        connect(b,mix.inputs[2])
        return mix.outputs[0]
    if folder:
        base_color=load('basecolor',280)
        normal=load('normal',-360)
        orm=load('orm',-30)
        if base_color:
            paint=multiply(base_color,paint,-800,360)
        if normal:
            nm=new('NormalMap',-735,-373)
            nm.inputs['Strength'].default_value=normal_strength
            connect(normal,nm.inputs['Color'])
            connect(nm.outputs[0],main.inputs['Normal'])
        if orm:
            split=new('SeparateColor',-780,-50)
            connect(orm,split.inputs[0])
            paint=multiply(paint,split.outputs[0],-520,360)
            scale=new('Math',-500,-70)
            scale.operation='MULTIPLY'
            scale.inputs[1].default_value=rough
            connect(split.outputs[1],scale.inputs[0])
            connect(scale.outputs[0],main.inputs['Roughness'])
    connect(paint,main.inputs['Base Color'])
    return mat


def blender_mesh(data,materials):
    """Weld equal corners in editable meshes; split coincident, two-sided faces."""
    xyz,uv,rgb,family=(data[k] for k in ('xyz','uv','rgb','family'))
    raw=np.ascontiguousarray(xyz).reshape(-1,3)
    raw[raw==0]=0
    _,idx,loops=np.unique(raw.view('V12').ravel(),return_index=True,return_inverse=True)
    verts=raw[idx]
    loops=loops.reshape(-1,3).astype('<i4')
    keys=np.sort(loops,axis=1)
    _,indices=np.unique(keys.view('V12').ravel(),return_index=True)
    if len(indices)<len(loops):
        copies=np.ones(len(loops),dtype=bool)
        copies[indices]=False
        offset=len(verts)
        verts=np.concatenate((verts,verts[loops[copies].ravel()]))
        loops[copies]=np.arange(offset,len(verts)).reshape(-1,3)
    mesh=bpy.data.meshes.new(data['g']['name'])
    palette,ids=np.unique(family,return_inverse=True)
    for k in palette:
        mesh.materials.append(materials[KEYS[k]])
    n=len(loops)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set('co',verts.ravel())
    mesh.loops.add(3*n)
    mesh.loops.foreach_set('vertex_index',loops.ravel())
    mesh.polygons.add(n)
    mesh.polygons.foreach_set('loop_start',np.arange(0,3*n,3,dtype='i4'))
    mesh.polygons.foreach_set('material_index',ids.astype('i4').ravel())
    mesh.shade_flat()
    mesh.update(calc_edges=True)
    if mesh.validate():
        raise RuntimeError('Invalid faces in '+mesh.name)
    if data['g']['layer']!='trees':
        chart=mesh.uv_layers.new(name='UVMap',do_init=False)
        chart.uv.foreach_set('vector',uv.astype('f4').ravel())
    colors=mesh.color_attributes.new(name='色彩',type='BYTE_COLOR',domain='CORNER')
    rgba=np.ones((n,3,4),dtype='f4')
    rgba[:,:,:3]=rgb.astype('f4')/255
    colors.data.foreach_set('color_srgb',rgba.ravel())
    mesh.color_attributes.active_color=colors
    mesh.update()
    return mesh


def camera(scene,collection,name,target,azimuth,elevation,distance,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_start=.10
    data.clip_end=14000
    data.display_size=3
    cam=bpy.data.objects.new(name,data)
    cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=base.view(azimuth,elevation)
    cam.location=Vector(target)+cam.rotation_quaternion @ Vector((0,0,distance))
    collection.objects.link(cam)
    return cam


def flight_camera(scene,collection,path):
    """Reproduce the web camera in a separately selectable Blender camera."""
    path=Path(path)
    if not path.exists():
        return None
    raw=path.read_bytes()
    rows=json.loads(raw)
    if len(rows)!=1081:
        raise RuntimeError('Run work/flight2.py before exporting.')
    obj=camera(scene,collection,'A9  五山航拍 · 54 秒',(0,0,0),0,0,1,40)
    obj.data.sensor_fit='HORIZONTAL'
    obj.data.sensor_width=36
    obj.data.clip_end=30000.
    scene.render.fps=60
    scene.render.fps_base=1.
    scene.frame_start=1
    scene.frame_end=3240
    # At 20 Hz each anchor spans three frames. The last anchor lies at the
    # time just after the final frame. Use linear interpolation in Blender.
    for i,(x,y,z,a,p,w) in enumerate(rows):
        ratio=1.13+.72*min(1.,max(0.,(w-260.)/2000.))
        obj.rotation_quaternion=base.view(a,p)
        obj.location=Vector((x,y,z))+obj.rotation_quaternion @ Vector((0,0,w*ratio))
        obj.data.lens=36*ratio
        for prop in ('location','rotation_quaternion'):
            obj.keyframe_insert(data_path=prop,frame=1+3*i)
        obj.data.keyframe_insert(data_path='lens',frame=1+3*i)
    for anim in (obj,obj.data):
        for layer in anim.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for point in curve.keyframe_points:
                            point.interpolation='LINEAR'
                        curve.update()
    for sec,title in [(0,'全校'),(6.8,'南门牌坊'),(13,'稻香草海'),(15,'行政楼'),
                      (19,'洪泽湖'),(22,'红满堂'),(26,'图书馆'),(30,'教学区'),
                      (35,'紫荆桥'),(39,'泰山宿舍'),(45,'启林北试验田'),(52,'拉升')]:
        scene.timeline_markers.new(title,frame=1+round(sec*60))
    scene.frame_set(1)
    return dict(camera=obj.name,seconds=54,fps=60,anchors=len(rows),
                sourceSHA256=hashlib.sha256(raw).hexdigest())


def studio(scene,layers,bounds,sites):
    base.illumination(scene,layers['lights'])
    base.build_views(scene,layers['cameras'],bounds,sites)
    scene.render.filepath='//五山校园'
    scene.cycles.samples=48
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.035
    scene.cycles.device='CPU'
    scene.view_settings.exposure=-.27
    sun=next(iter(layers['lights'].objects))
    sun.data.energy=3.96
    sun.data.angle=.032
    world=scene.world
    world.name='广州春日 · 天空散射'
    world.node_tree.nodes.clear()
    sky=world.node_tree.nodes.new('ShaderNodeTexSky')
    sky.sky_type='MULTIPLE_SCATTERING'
    sky.sun_disc=False
    sky.sun_elevation=math.radians(46)
    sky.sun_rotation=math.radians(221)
    sky.aerosol_density=1.28
    sky.location=(-530,0)
    bg=world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value=.195
    bg.location=(-140,0)
    out=world.node_tree.nodes.new('ShaderNodeOutputWorld')
    out.location=(140,0)
    world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0])
    world.node_tree.links.new(bg.outputs[0],out.inputs['Surface'])
    for args in [
        ('A1  南门 · 五开间',(-123.78,-653.21,12.8),13,10,45,41),
        ('A2  行政楼 · 春日',(-486,-326,30),11,17,207,43),
        ('A3  稻香草海 · 斜俯视',(-486,-367,28),-29,31,249,40),
        ('A4  洪泽湖畔 · 红满堂',(-676.55,-239,16),-28,21,83,49),
        ('A5  五号楼 · 西庭',(-910,-146,24),-78,20,144,38),
        ('A6  图书馆 · 东南',(-485,-104,25),20,31,266,41),
        ('A7  紫荆桥 · 桥面',(434,-587,21),-42,26,312,38),
        ('A8  洪泽湖 · 西岸',(-725,-316,14),-44,38,384,41),
    ]:
        c=camera(scene,layers['cameras'],*args)
        if args[0].startswith('A2'):
            scene.camera=c
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='VERTEX'
                space.clip_start=.1
                space.clip_end=14000
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=2


def shoulders(g,xyz,colors):
    """Close the visible sides of display-height roads without moving their tops.

    The input uses coincident XY grids and open surfaces at separate elevations.
    Extract only count-one edges in each pavement layer. Drop their bottom
    corners into the terrain and keep the solid side a neutral grey.
    """
    if g['layer']!='road' or '主道' not in g['name']:
        return None
    faces=[]
    for code in ['efe6d2','faf1d9','b9b7a9','a6a69a']:
        c=int.from_bytes(bytes.fromhex(code+'ff'),'little')
        selected=xyz[colors==c]
        if not len(selected):
            continue
        segs=selected[:,[[0,1],[1,2],[2,0]],:].reshape(-1,2,3).copy()
        segs[segs==0]=0.
        keys=np.sort(segs.view('V12').reshape(-1,2),axis=1)
        _,idx,n=np.unique(keys.view('V24').ravel(),return_index=True,return_counts=True)
        outline=segs[idx[n==1]]
        a,b=outline[:,0,:],outline[:,1,:]
        down=np.array([0,0,-.48],dtype='f4')
        faces.extend((np.stack((a,a+down,b+down),axis=1),np.stack((a,b+down,b),axis=1)))
    if faces:
        points=np.concatenate(faces)
        meta=dict(layer='road',name='铺装边缘 · 接地侧面',n=len(points))
        cols=np.full(len(points),int.from_bytes(bytes.fromhex('a8a69bff'),'little'),dtype='<u4')
        return meta,points,cols
    return None


def blocks(src):
    for g,xyz,colors in base.blocks(src):
        if g['layer']=='road':
            # Source display offsets on painted dashes were large enough to
            # cast separate shadows. Retain 6–14 mm over pavement and gate pad.
            if '主道' in g['name']:
                stripe=colors==int.from_bytes(bytes.fromhex('fff5ccff'),'little')
                xyz[stripe,:,2]-=.061
                gate=stripe & (xyz[:,:,0].mean(axis=1)>-137) & (xyz[:,:,0].mean(axis=1)<-111)
                gate &= (xyz[:,:,1].mean(axis=1)>-668) & (xyz[:,:,1].mean(axis=1)<-645)
                xyz[gate,:,2]+=.010
            if '过街' in g['name']:
                xyz[colors==int.from_bytes(bytes.fromhex('ede8d8ff'),'little'),:,2]-=.060
        yield g,xyz,colors
        side=shoulders(g,xyz,colors)
        if side:
            yield side


def main(args):
    start=time.perf_counter()
    def log(*values):
        print(f'[{time.perf_counter()-start:.1f}s]',*values,flush=True)
    src=Path(args.input).resolve()
    trees=Path(args.trees).resolve()
    target=Path(args.output).resolve()
    target.mkdir(exist_ok=True,parents=True)
    single=target/'landmarks'
    single.mkdir(exist_ok=True,parents=True)
    root=Path(args.materials).resolve()
    if not args.test:
        for _,folder,*_ in FAMILIES.values():
            if folder:
                for k in ('basecolor','orm','normal'):
                    assert (root/folder/(k+'.jpg')).is_file(),(folder,k)
    tree_records=json.loads(trees.read_text(encoding='utf-8'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    scene=bpy.context.scene
    scene.name='华南农业大学 · 五山校区'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    scene.unit_settings.scale_length=1.
    scene['CRS']='EPSG:32649'
    scene['origin_easting_m'],scene['origin_northing_m']=ORIGIN
    scene['axis']='X 东 / Y 北 / Z 上'
    scene['attribution']=COPYRIGHT
    scene['scope']='Z 为展示相对高程。建筑细节与树木为参数化推定。'
    layers={}
    for key,label in base.LAYER_NAMES.items():
        layers[key]=bpy.data.collections.new(label)
        scene.collection.children.link(layers[key])
    materials={k:make_material(k,root) for k in KEYS}
    bounds,sites,features=[],{},{}
    total=GLB(target/'Digital-SCAU.glb',root)
    report=dict(sceneSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
                treesSHA256=hashlib.sha256(trees.read_bytes()).hexdigest(),
                crs='EPSG:32649',originEN=ORIGIN,landmarks=features)
    groups=collections.Counter()
    triangles=0
    for g,xyz,colors in blocks(src):
        if g['layer']=='trees':
            continue
        d=prepare(g,xyz,colors)
        if not d:
            continue
        loc=d['origin'].tolist()
        mesh=blender_mesh(d,materials)
        obj=bpy.data.objects.new(g['name'],mesh)
        obj.location=loc
        base.assign_props(obj,g)
        layers[g['layer']].objects.link(obj)
        total.node(total.mesh(d),loc,g)
        triangles+=len(d['xyz'])
        groups[g['layer']]+=1
        box=(d['lo'],d['hi'])
        bounds.append(box)
        key=g.get('key') or g.get('osm_id')
        sites[key]=box
        if key in LANDMARKS:
            path=single/(LANDMARKS[key]+'.glb')
            part=GLB(path,root,local=True)
            part.node(part.mesh(d),loc,g)
            item=part.close()
            item.update(name=g['name'],offsetENU=loc,offsetGLTF=convert(loc),
                        sizeENU=(d['hi']-d['lo']).tolist(),layer=g['layer'])
            features[key]=item
            log('Landmark',key,len(mesh.polygons))
        if len(bounds)%150==0:
            log('Static groups',len(bounds))
    if not args.test:
        assert set(features)==set(LANDMARKS),set(LANDMARKS)-set(features)
    cache={}
    tree_counts=collections.Counter()
    for i,record in enumerate(tree_records):
        x,y,z,h,r,t,angle,color=record
        k=canopy.instance_key(i,record)
        if k not in cache:
            d=prepare(*canopy.prototype(*k))
            cache[k]=(blender_mesh(d,materials),total.mesh(d))
        mesh,idx=cache[k]
        name=f'{canopy.LABELS[t]}_{i+1:05d}'
        obj=bpy.data.objects.new(name,mesh)
        obj.location=(x,y,z)
        obj.rotation_euler.z=angle
        obj.scale=(r,r,h)
        layers['trees'].objects.link(obj)
        total.node(idx,[x,y,z],dict(name=name,layer='trees',tree_type=t,detail=k[1]),record)
        triangles+=len(mesh.polygons)
        tree_counts[k[1]]+=1
    log('Tree instances',len(tree_records),'prototypes',len(cache))
    report['treePrototypes']=len(cache)
    report['treeCountsByDetail']=tree_counts
    report['staticGroups']=groups
    report['campus']=total.close()
    report['campus']['trianglesDisplayed']=triangles
    log('GLB',report['campus'])
    studio(scene,layers,bounds,sites)
    if not args.test:
        report['flight']=flight_camera(scene,layers['cameras'],src.with_name('path2.json'))
    bpy.context.view_layer.update()
    path=target/'Digital-SCAU.blend'
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params is not None:
                    space.params.directory=b'/'*240
                    space.params.directory=b'//'
    result=bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    assert 'FINISHED' in result
    report['blend']=dict(file=path.name,bytes=path.stat().st_size,version=bpy.app.version_string,
                         cameras=len(bpy.data.cameras),meshes=len(bpy.data.meshes),
                         packedImages=sum(bool(img.packed_file) for img in bpy.data.images),
                         objects=len(scene.objects))
    (target/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    log('Finished',report['blend'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',default=HERE/'scene.bin')
    parser.add_argument('--trees',default=HERE/'trees.json')
    parser.add_argument('--output',default=HERE.parent/'models')
    parser.add_argument('--materials',default=HERE.parent/'materials')
    parser.add_argument('--test',action='store_true',help='permit missing landmarks and textures during smoke tests')
    main(parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
