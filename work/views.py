"""Perspective photographs of SCAU landmarks and their surroundings, in memory only.

blender -b outputs/五山校园.blend --threads 8 -P work/views.py
Append -- --draft to test framing at 23% resolution, or -- --only 1 2.
"""
import argparse
from math import radians,pi
from pathlib import Path
import sys
from time import perf_counter

import bpy
from mathutils import Vector,Quaternion


WORK = Path(__file__).resolve().parent
# OSM way, view azimuth from south, elevation, frame width at subject,
# target XYZ relative to the building's origin, 35mm-equivalent focal length,
# aperture, sun azimuth / elevation. Distances are in local metres.
SHOTS = {
    1: ("614119172", 3, 13, 171, (0,-5,19), 70, .46, -31, 36),
    5: ("317102401",34,19,158,(2,-6,6),61,.55, -8,36),
    6: ("317102400",-127,19,105,(-3,1,7),59,.54,-85,39),
    7: ("205495147",52,25,107,(4,-7,7),53,.77, 26,43),
    8: ("613936879",12,30,177,(4,-3,5),59,.59,-24,42),
    9: ("205491391",46,28,113,(12,-11,7),48,.94,54,48),
    10: ("4540665445",26,22,111,(1,-8,4),61,.53,-12,35),
    11: ("southgate",4,8,42,(0,0,6.8),59,.88,-31,36),
    12: ("1492101744",155,27,451,(-38,0,8),60,.19,123,37),
    13: ("1492101744",-157,16,98,(-89,18,6),58,.72,145,32),
    14: (None,4,49,4620,(0,-122,3),95,.12,-46,43),
    16: ("4540665445",10,9,36,(19,-17,5),32,.76,-29,33),
    17: ("205495147",58,12,57,(21,-14,8),21,1.06,33,38),
    18: ("nonglin",178,11,28,(0,1,3.6),29,1.49,141,39),
    19: ("613936879",0,7,34,(3,-13,4),22,1.3,-26,43),
    20: (None,20,48,215,(1044,570,0),64,1,-19,36),
    21: ("205491391",41,16,46,(22.4,-29,8.56),21,1.24,62,43),
    22: ("614119192",13,21,143,(7,-5,9),52,.71,-21,38),
    23: ("362332924",-21,19,103,(0,-5,9),57,.66,-51,41),
    24: ("205503549",-149,31,159,(6,0,10),59,.8,-143,42),
    25: ("205495146",72,28,279,(-4,36,7),62,.71,24,42),
    26: ("957193796",52,31,284,(9,-13,10),52,.65,34,45),
    27: ("205485830",-29,24,133,(-5,-13,9),55,.8,-73,36),
    15: ("614119172",-23,29,195,(0,-7,13),58,.31,-48,38),
    2: ("614119155",-101, 27, 125, (-6,0, 5), 63, .29, -58, 37),
    4: (None, 24, 19, 284, (434,-587,21), 65, .26, -33, 37),
    3: ("205489317",177, 24, 53, (0, 0, 4.2), 56, .62, 127, 34),
}


sys.path.insert(0,str(WORK))
from academic_sites import ROWS
for j,(key,name,n,h,w,a,p,*_) in enumerate(ROWS[6:25],28):
    SHOTS[j]=(key,a,p+(1 if j in [28,31,32,33,37,39,45] else 5),w*(1.28 if j in [28,31,32,33,37,39,45] else 1.11),(0,-7 if j in [28,31,32,37,39,45] else -2,h*.40),57,.82,a-28,42)

SHOTS.update({
    28: ("400487945",69,27,158,(5,-3,13),51,.81,42,38),
    34: ("1005782929",-147,25,157,(-5,7,10),56,.78,-160,36),
    47: ("taishan",62,43,250,(-8,0,1),60,.47,57,42),
    48: ("huashan",66,46,245,(-3,-2,2),58,.48,44,44),
    49: ("liuyi",-61,45,249,(0,0,1),64,.47,-36,42),
    50: ("qilin",69,45,247,(6,0,1),57,.53,32,46),
    51: ("400487945",85,11,48,(29,-6,8),34,1.32,60,32),
    52: ("1005782929",-176,8,65,(-26,31,12.6),37,1.35,165,25),
    53: ("taishan",77,16,143,(-47,1,5),55,.88,78,27),
    54: (None,13,52,183,(1175,336,0),54,.77,-25,48),
    55: ("huashan",103,23,116,(-43,2,2),47,.78,55,37),
    56: ("liuyi",-73,22,115,(32,4,2),56,.7,-41,41),
    57: ("qilin",77,22,137,(-34,0,2),55,.78,48,44)
})
def rotation(azimuth,elevation):
    return Quaternion((0,0,1),radians(azimuth)) @ Quaternion((1,0,0),pi/2-radians(elevation))


def main(args):
    start = perf_counter()
    scene = bpy.context.scene
    print("Verified",sum(o.type=='CAMERA' for o in scene.objects),"cameras and",sum(o.type=='MESH' for o in scene.objects),"meshes",flush=True)
    scene.render.engine = 'CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use=dev.type=='OPTIX'
        if dev.use:print('GPU render:',dev.type,dev.name,flush=True)
    scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
    scene.cycles.samples = 3 if args.draft else 18
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.sample_clamp_indirect = 3.
    scene.render.use_persistent_data = True
    scene.render.resolution_x = 3200
    scene.render.resolution_y = 1800
    scene.render.resolution_percentage = 23 if args.draft else 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .14
    sun = next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
    sun.data.angle = radians(3.6)
    sun.data.color = (1.,.886,.744)
    sun.data.energy = 3.95
    data = bpy.data.cameras.new("建筑摄影")
    data.type = 'PERSP'
    data.clip_start = .25
    data.clip_end = 29000
    # Larger film gate with a proportional focal length gives miniature-style
    # focus falloff while preserving the field of view of an architectural lens.
    data.sensor_fit = 'HORIZONTAL'
    data.sensor_width = 360
    data.dof.use_dof = True
    data.dof.aperture_blades = 8
    camera = bpy.data.objects.new("建筑摄影",data)
    camera.rotation_mode = 'QUATERNION'
    scene.collection.objects.link(camera)
    scene.camera = camera
    for index in args.only:
        key,az,el,span,offset,lens,aperture,saz,sel = SHOTS[index]
        bld = next(o for o in scene.objects if (o.get("osm_id")==key or o.get("key")==key)) if key else None
        focus = Vector((bld['x'],bld['y'],bld['z']))+Vector(offset) if key else Vector(offset)
        if index==54:
            import json
            cs=json.loads((WORK/'summary.json').read_text(encoding='utf8'))['courts']
            focus.z=next(c['z'] for c in cs if c['zone']=='启林北')+1
        if index==20:
            import json
            site=next(g for g in json.loads((WORK/'summary.json').read_text(encoding='utf8'))['marks'] if g['key']=='qilinfield')
            focus.z=site['z']+1
        scene.render.resolution_percentage=22 if args.draft else 120 if index in [1,11,12,14] else 80 if index>=47 or index in (28,34) else 64 if index>=28 else 80 if index>=18 else 100
        scene.cycles.samples=3 if args.draft else 14 if index>=22 else 20
        data.lens = lens*10
        data.dof.aperture_fstop = aperture
        distance = span*data.lens/data.sensor_width
        data.dof.focus_distance = distance
        camera.rotation_quaternion = rotation(az,el)
        camera.location = focus+camera.rotation_quaternion @ Vector((0,0,distance))
        sun.rotation_euler = rotation(saz,sel).to_euler()
        scene.render.filepath = str(WORK/f"hero{index}{'_draft' if args.draft else ''}.png")
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
        if not args.draft:
            scene.render.image_settings.file_format='JPEG'
            scene.render.image_settings.quality=83
            bpy.data.images['Render Result'].save_render(str(WORK/f'plate{index}.jpg'),scene=scene)
            scene.render.image_settings.file_format='PNG'
        print(f"Hero {index} | {bld.name if key else '全景' if index==14 else '紫荆桥'} | total {perf_counter()-start:.1f} s",flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--only',nargs='+',type=int,choices=tuple(SHOTS),default=list(SHOTS))
    main(parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
