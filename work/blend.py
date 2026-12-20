"""Run as blender -b --factory-startup --python-exit-code 1 -P work/blend.py

Use -- --mock for an isolated smoke test. No campus data needed for the test.
Optional arguments after -- include --no-glb and --preview.
"""
import argparse
import colorsys
import json
import math
from pathlib import Path
import struct
import sys
import time

import bpy
from mathutils import Vector, Quaternion
import numpy as np


HOME = Path(__file__).resolve().parent
LAYER_NAMES = {
    "ground": "01  地形底座   Terrain",
    "garden": "02  绿地   Gardens",
    "road": "03  道路   Roads",
    "water": "04  水域   Water",
    "sports": "05  运动场地   Sports",
    "trees": "06  植被   Trees",
    "buildings": "07  建筑   Buildings",
    "icons": "08  地标   Landmarks",
    "city": "09  校外建筑   Context",
    "street": "10  周边街道   Streets",
    "viaduct": "11  华南快速与紫荆桥   Expressways",
    "cameras": "12  取景   Cameras",
    "lights": "13  日光   Lighting",
}
SITES = [
    # Label, OSM way, name fragment, azimuth clockwise east of south,
    # elevation and minimum frame width in metres.
    ("03  行政楼与稻香草海", "614119172", "行政楼", 4, 16, 179),
    ("04  5号楼与校史馆", "614119155", "校史馆", -70, 31, 145),
    ("05  红满堂", "205489317", "红满堂", 22, 31, 65),
    ("06  综合体育馆", "1492101744", "竞赛馆", -22, 35, 272),
    ("07  华南农业博物馆", "205503560", "农业博物馆", 18, 37, 127),
    ("08  天文台", "360701428", "天文台", 14, 25, 92),
    ("09  图书馆", "614119184", "图书馆总馆", 33, 40, 204),
    ("10  南门牌坊", "southgate", "南门牌坊", 4, 10, 45),
]
COPYRIGHT = "© OpenStreetMap contributors, Overture Maps Foundation · ODbL 1.0"


def mock_file(path):
    """Small synthetic, local test. Exercise all layers and camera selection."""
    groups, chunks = [], []
    def add(layer, name, x, y, z, w, d, h, color, **props):
        vs = np.array([(x+sx*w/2,y+sy*d/2,q) for q in (z,z+h)
                       for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]],dtype="<f4")
        points = [[2,1,0],[3,2,0],[4,5,6],[4,6,7]]
        for i in range(4):
            j = (i+1)%4
            points += [[i,j,j+4],[i,j+4,i+4]]
        colors = np.tile(np.array([*color,255],dtype="u1"),(12,1))
        colors[2:4,:3] = (50,127,100) if h>2 else color
        groups.append(dict(layer=layer,name=name,n=12,**props))
        chunks.extend([vs[points].tobytes(),colors.tobytes()])
    add("ground","地形",-487,-314,-6,475,268,6,(220,199,168))
    for j,layer in enumerate(["garden","road","water","sports","trees"]):
        add(layer,layer,-593+j*54,-388,0,38,50,1,(97,130+j*16,125))
    add("buildings","示例楼",-548,-271,0,54,17,20,(197,130,104),sid="sample")
    for j,(_,key,name,_,_,_) in enumerate(SITES):
        x,y = (-487,-314) if not j else (-682+j*45,-219)
        h = 43 if not j else 18
        add("icons",name,x,y,0,129 if not j else 27,34,h,(190,96,69),
            osm_id=key,kind="测试",height_m=h,area_m2=351.2,aliases=["示例","Test"])
    header = json.dumps({"groups":groups},ensure_ascii=False).encode("utf8")
    header += b' '*((-len(header))%4)
    path.write_bytes(struct.pack("<I",len(header))+header+b''.join(chunks))


def blocks(path):
    with path.open("rb") as stream:
        length, = struct.unpack("<I",stream.read(4))
        meta = json.loads(stream.read(length).decode("utf8"))
        for g in meta["groups"]:
            n = int(g["n"])
            if n < 0:
                raise ValueError(g)
            if n:
                p = np.fromfile(stream,dtype="<f4",count=n*9).reshape(n,3,3)
                rgba = np.fromfile(stream,dtype="<u4",count=n).reshape(n)
                yield g,p,rgba
        if stream.read(1):
            raise ValueError("Unexpected data beyond the final group")


def srgb(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4


def pigment(rgb):
    h,s,v = colorsys.rgb_to_hsv(*(i/255 for i in rgb))
    if s<.16:
        return "象牙白" if v>.87 else "石灰" if v>.48 else "墨灰"
    h *= 360
    if h<21 or h>343:
        return "砖红" if v<.84 else "陶橙"
    if h<49:
        return "浅砂" if s<.35 else "赭石"
    if h<72:
        return "麦黄"
    if h<130:
        return "草木绿"
    if h<175:
        return "松绿"
    if h<245:
        return "湖蓝"
    return "紫荆"


def material(key,cache):
    key = int(key)&0xffffff
    if key in cache:
        return cache[key]
    rgb = tuple((key>>b)&255 for b in (0,8,16))
    code = bytes(rgb).hex().upper()
    mat = bpy.data.materials.new(f"{pigment(rgb)}  #{code}")
    mat.diffuse_color = tuple(srgb(i/255) for i in rgb)+(1.,)
    mat.roughness = .29 if rgb[2]>rgb[0]+20 and rgb[1]>77 else .73
    mat.use_backface_culling = False
    # The factory Principled BSDF also handles flat colours in glTF.
    if bpy.app.version < (5,0,0) and not mat.use_nodes:
        mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs["Base Color"].default_value = mat.diffuse_color
    node.inputs["Roughness"].default_value = mat.roughness
    cache[key] = mat
    return mat


def assign_props(obj,props):
    for k,v in props.items():
        if v is not None and k not in ("n", "name"):
            obj[k] = v if isinstance(v,(str,int,bool,float)) else json.dumps(v,ensure_ascii=False)


def add_group(group,tri,colors,collection,materials):
    if not np.isfinite(tri).all():
        raise ValueError("Non-finite coordinates in "+str(group.get("name")))
    # Preserve source winding, especially roofs, undercuts and the plinth walls.
    # Discard zero-area triangles before merging equal float32 vertices.
    norm = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    good = np.einsum('ij,ij->i',norm,norm)>1.e-18
    if not good.all():
        tri,colors = tri[good],colors[good]
    if not len(tri):
        return None
    raw = np.ascontiguousarray(tri).reshape(-1,3)
    raw[raw==0] = 0.    # signed zeros have different byte records
    _,idx,loops = np.unique(raw.view('V12').reshape(-1),return_index=True,return_inverse=True)
    verts = raw[idx]
    # Identical faces violate Blender topology. Merge literal repeats, but
    # keep opposing surfaces (e.g. leaves, adjacent solids) on separate loops.
    loops = loops.reshape(-1,3)
    face_key = np.sort(loops,axis=1)
    _,first,inv = np.unique(face_key.view(f'V{3*loops.itemsize}').ravel(),return_index=True,return_inverse=True)
    ref = first[inv.ravel()]
    copies = np.flatnonzero(ref!=np.arange(len(loops)))
    if len(copies):
        original = ref[copies]
        direction = np.einsum('ij,ij->i',norm[good][copies],norm[good][original])
        repeats = (direction>0) & (colors[copies]==colors[original])
        separate = copies[~repeats]
        if len(separate):
            offset = len(verts)
            verts = np.concatenate((verts,verts[loops[separate].ravel()]))
            loops[separate] = np.arange(offset,len(verts)).reshape(-1,3)
        keep = np.ones(len(loops),dtype=bool)
        keep[copies[repeats]] = False
        loops,colors = loops[keep],colors[keep]
    lo,hi = verts.min(axis=0),verts.max(axis=0)
    origin = (lo+hi)*.5
    origin[2] = lo[2]
    palette,mats = np.unique(colors,return_inverse=True)
    name = str(group.get('name') or group.get('sid') or group['layer'])
    mesh = bpy.data.meshes.new(name)
    for k in palette:
        mesh.materials.append(material(k,materials))
    n = len(loops)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co",(verts-origin).ravel())
    mesh.loops.add(3*n)
    mesh.loops.foreach_set("vertex_index",loops.astype(np.int32).ravel())
    mesh.polygons.add(n)
    mesh.polygons.foreach_set("loop_start",np.arange(0,3*n,3,dtype=np.int32))
    mesh.polygons.foreach_set("material_index",mats.astype(np.int32).ravel())
    mesh.shade_flat()
    mesh.update(calc_edges=True)
    if mesh.validate():
        raise ValueError("Invalid mesh: "+name)
    obj = bpy.data.objects.new(name,mesh)
    obj.location = origin
    assign_props(obj,group)
    collection.objects.link(obj)
    return lo,hi


def view(azimuth,elevation):
    a,b = math.radians(azimuth),math.radians(elevation)
    # An explicit roll keeps +Y up in the perfectly vertical plan view.
    return Quaternion((0,0,1),a) @ Quaternion((1,0,0),math.pi/2-b)


def camera(collection,label,focus,width,rotation):
    data = bpy.data.cameras.new(label)
    data.type = 'ORTHO'
    data.ortho_scale = float(width)
    data.clip_start = .2
    data.clip_end = 16000.
    data.display_size = 12
    data.passepartout_alpha = .9
    obj = bpy.data.objects.new(label,data)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = rotation
    obj.location = Vector(focus) + rotation @ Vector((0,0,width*1.4))
    collection.objects.link(obj)
    return obj


def full_view(bounds,rotation):
    # Project each object's bounding box onto the camera axes, fit the 16:9 frame.
    corners = np.array([(x,y,z) for lo,hi in bounds for x in (lo[0],hi[0])
                        for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
    m = np.array(rotation.to_matrix())
    projected = corners @ m
    lo,hi = projected.min(axis=0),projected.max(axis=0)
    size = hi-lo
    return (lo+hi)*.5 @ m.T, max(size[0],size[1]*16/9)*1.09


def build_views(scene,collection,bounds,sites):
    rot = view(6,46)
    center,width = full_view(bounds,rot)
    scene.camera = camera(collection,"01  五山校园全景",center,width,rot)
    top = view(0,90)
    camera(collection,"02  正北俯视",*full_view(bounds,top),top)
    camera(collection,"11  紫荆桥与华南快速",(438,-588,19),332,view(30,26))
    camera(collection,"12  华南快速高架段",(560,73,11),520,view(-43,35))
    for label,key,_,az,el,span in SITES:
        if key not in sites:
            continue
        lo,hi = sites[key]
        center_local = (lo+hi)*.5
        center_local[2] = lo[2]+.41*(hi[2]-lo[2])
        rotation = view(az,el)
        _,required = full_view([(lo,hi)],rotation)
        camera(collection,label,center_local,max(span,1.085*required),rotation)
    for index,key,az,el,frame in [
        (13,'317102401',34,23,158),(14,'317102400',-120,24,110),
        (15,'205495147',54,25,111),(16,'613936879',12,30,175),
        (17,'205491391',46,29,134),(18,'4540665445',27,26,105),
        (19,'1492101746',-158,26,119)]:
        target=next((ob for ob in scene.objects if ob.get('osm_id')==key),None)
        if target:
            loc=(target['x'],target['y'],target['z']+.43*target['height_m'])
            if index==19:loc=(79,-635,target['z']+6)
            camera(collection,f"{index:02d}  {target.name}",loc,frame,view(az,el))
    if (HOME/'summary.json').is_file() and len(bounds)>100:
        marks=json.loads((HOME/'summary.json').read_text(encoding='utf8'))['marks']
        seq=[q for q in marks if q.get('key') in ['nonglin','qilinfield']]+[q for q in marks if q.get('section')]
        for j,q in enumerate(seq,20):
            offset={'205495146':(-3,46),'957193796':(9,-13),'205485830':(-5,-13)}.get(q['key'],(0,0))
            obj=next((o for o in scene.objects if o.get('osm_id')==q['key']),None)
            h=obj.get('height_m',10) if obj else (8.1 if q['key']=='nonglin' else 2)
            camera(collection,f"{j:02d}  {q['name']}",(q['x']+offset[0],q['y']+offset[1],q['z']+.43*h),q['view_m']*1.1,view(q['azimuth'],q['pitch']))
        for i,q in enumerate([q for q in marks if q.get('kind')=='运动场'],48):
            camera(collection,f"{i:02d}  {q['name']}",(q['x'],q['y'],q['z']+2),q['view_m'],view(q['azimuth'],q['pitch']))
        for j,key,dx,dy,h,w,a,p in [(52,'400487945',29,-6,9,46,85,11),(53,'1005782929',-26,29,9,45,-176,10)]:
            b=next(o for o in scene.objects if o.get('osm_id')==key)
            camera(collection,f"{j:02d}  {b.name}入口",(b['x']+dx,b['y']+dy,b['z']+h),w,view(a,p))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            space.clip_start = .2
            space.clip_end = 16000.
            space.lens = 50
            space.overlay.show_overlays = False
            space.shading.type = 'SOLID'
            space.shading.light = 'STUDIO'
            space.shading.studio_light = 'studio.sl'
            space.shading.color_type = 'MATERIAL'
            space.shading.background_type = 'VIEWPORT'
            space.shading.background_color = (.74,.785,.76)
            space.shading.show_cavity = True
            space.shading.cavity_type = 'SCREEN'
            space.shading.curvature_ridge_factor = .32
            space.shading.curvature_valley_factor = .68
            space.shading.show_object_outline = False
            space.shading.show_specular_highlight = False
            space.shading.show_shadows = True
            space.shading.shadow_intensity = .23
            reg = space.region_3d
            reg.view_perspective = 'ORTHO'
            reg.view_rotation = rot
            reg.view_location = center
            reg.view_distance = float(width*.745)


def illumination(scene,collection):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 48
    scene.cycles.device = 'GPU'
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.render.resolution_x = 2560
    scene.render.resolution_y = 1440
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//五山全景"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.display.light_direction = (-.61,-.45,.65)
    world = bpy.data.worlds.new("暖白天光")
    scene.world = world
    if bpy.app.version < (5,0,0) and not world.use_nodes:
        world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs["Color"].default_value = (.84,.918,1,1)
    bg.inputs["Strength"].default_value = .46
    # Keep a neutral paper sky visible behind the model with cooler fill on walls.
    nodes,links = world.node_tree.nodes,world.node_tree.links
    ray = nodes.new("ShaderNodeLightPath")
    ray.location = (-610,250)
    switch = nodes.new("ShaderNodeMixShader")
    switch.location = (220,220)
    paper = nodes.new("ShaderNodeBackground")
    paper.location = (-50,0)
    paper.inputs[0].default_value = (.87,.93,.90,1)
    paper.inputs[1].default_value = 1.61
    bg.location = (-50,185)
    out = next(n for n in nodes if n.type=='OUTPUT_WORLD')
    out.location = (470,200)
    links.new(ray.outputs["Is Camera Ray"],switch.inputs[0])
    links.new(bg.outputs[0],switch.inputs[1])
    links.new(paper.outputs[0],switch.inputs[2])
    links.new(switch.outputs[0],out.inputs["Surface"])
    data = bpy.data.lights.new("暖阳",type='SUN')
    data.energy = 3.15
    data.color = (1,.901,.763)
    data.angle = math.radians(5.4)
    sun = bpy.data.objects.new("西南暖阳",data)
    sun.rotation_euler = view(-41,46).to_euler()
    sun.location = (-1860,-1230,1340)
    collection.objects.link(sun)


def main(args):
    started = time.perf_counter()
    src = HOME/("blend_mock.bin" if args.mock else "scene.bin")
    target = HOME/"blend_mock" if args.mock else HOME.parent/"outputs"/"五山校园"
    target.parent.mkdir(exist_ok=True,parents=True)
    if args.mock:
        mock_file(src)
    if not src.is_file():
        raise FileNotFoundError(src)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = "五山校园 · 华南农业大学"
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'METERS'
    scene.unit_settings.scale_length = 1.
    scene["CRS"] = "EPSG:32649"
    scene["origin_easting_m"] = 740899.0
    scene["origin_northing_m"] = 2563289.0
    scene["axis"] = "X 东 / Y 北 / Z 上"
    scene["attribution"] = COPYRIGHT
    scene["scope"] = "五山校园展示模型，建筑高度与造型含估算，树木为示意。"
    collections,materials,bounds,sites = {},{},[],{}
    def layer(key):
        if key not in collections:
            c = bpy.data.collections.new(LAYER_NAMES.get(key,key))
            scene.collection.children.link(c)
            collections[key] = c
        return collections[key]
    for k in LAYER_NAMES:
        layer(k)
    for g,verts,colors in blocks(src):
        box = add_group(g,verts,colors,layer(g["layer"]),materials)
        if box is None:
            continue
        bounds.append(box)
        if g["layer"] in ('buildings','icons'):
            for _,key,frag,_,_,_ in SITES:
                if str(g.get("osm_id",""))==key or key==str(g.get("sid","")) or frag in str(g.get("name","")):
                    sites[key] = box
    if not bounds:
        raise ValueError("No geometry found")
    illumination(scene,layer("lights"))
    build_views(scene,layer("cameras"),bounds,sites)
    bpy.context.view_layer.update()
    ntri = sum(len(m.polygons) for m in bpy.data.meshes)
    print(f"SCAU {len(bounds)} meshes, {ntri:,} triangles, {len(materials)} materials, "
          f"{len(bpy.data.cameras)} cameras, {time.perf_counter()-started:.1f} s",flush=True)
    if args.mock:
        assert len(bounds)==15 and ntri==180 and len(sites)==len(SITES)
        assert bpy.data.objects["02  正北俯视"].matrix_world[1][1]>.999
        for m in bpy.data.meshes:
            assert len(m.vertices)==8 and not m.validate()
            assert all(p.material_index<len(m.materials) and p.area>0 and not p.use_smooth for p in m.polygons)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(target.with_suffix(".blend")),compress=True)
    if 'FINISHED' not in result:
        raise RuntimeError(result)
    if not args.no_glb:
        result = bpy.ops.export_scene.gltf(
            filepath=str(target.with_suffix(".glb")),export_format='GLB',
            export_copyright=COPYRIGHT,export_materials="EXPORT",export_normals=True,
            export_cameras=False,export_lights=False,export_extras=True,
            export_texcoords=False,export_animations=False,export_yup=True,
            export_skins=False,export_morph=False)
        if 'FINISHED' not in result:
            raise RuntimeError(result)
    if args.preview:
        scene.render.resolution_percentage = 35 if args.mock else 100
        scene.cycles.samples = 3 if args.mock else 18
        scene.render.filepath = str(target.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)
    print(f"SCAU completed in {time.perf_counter()-started:.1f} seconds",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock",action="store_true")
    parser.add_argument("--no-glb",action="store_true")
    parser.add_argument("--preview",action="store_true")
    main(parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
