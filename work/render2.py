"""Render the eight selected campus views from the saved Blender scene."""
import argparse
import json
from pathlib import Path
import sys
import time
import bpy

HERE=Path(__file__).resolve().parent


def configure_device(scene,cpu):
    scene.cycles.device='CPU'
    if not cpu:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        for mode in ('OPTIX','CUDA','HIP','METAL'):
            try:
                prefs.compute_device_type=mode
                prefs.refresh_devices()
                for device in prefs.devices:
                    device.use=device.type==mode
                enabled=[dev.name for dev in prefs.devices if dev.use]
                if enabled:
                    scene.cycles.device='GPU'
                    return [mode,*enabled]
            except (TypeError,RuntimeError):
                continue
    return ['CPU']


def render(args):
    scene=bpy.context.scene
    folder=Path(args.output).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    scene.render.engine='CYCLES'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=args.width
    scene.render.resolution_y=round(9*args.width/16)
    scene.render.use_persistent_data=True
    scene.render.use_stamp_filename=False
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.cycles.adaptive_threshold=.024
    scene.cycles.use_adaptive_sampling=True
    device=configure_device(scene,args.cpu)
    results=dict(device=device,blender=bpy.app.version_string,
                 resolution=[scene.render.resolution_x,scene.render.resolution_y],
                 maxSamples=scene.cycles.samples,views=[])
    print('Rendering',results,flush=True)
    for prefix in args.shots:
        start=time.perf_counter()
        cam=next(c for c in scene.objects if c.type=='CAMERA' and c.name.startswith(prefix+' '))
        scene.camera=cam
        scene.render.filepath=str(folder/(prefix+'.png'))
        result=bpy.ops.render.render(write_still=True)
        if 'FINISHED' not in result:
            raise RuntimeError(result)
        results['views'].append(dict(file=prefix+'.png',camera=cam.name,lens_mm=cam.data.lens,
                                     locationENU=list(cam.location),
                                     rotationWXYZ=list(cam.rotation_quaternion),
                                     elapsedSeconds=round(time.perf_counter()-start,2)))
        (folder/'cameras.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default=HERE.parent/'media'/'blender')
    parser.add_argument('--width',default=2560,type=int)
    parser.add_argument('--samples',default=32,type=int)
    parser.add_argument('--shots',nargs='+',default=['A7','A8','A3','A1','A2','A4','A5','A6'])
    parser.add_argument('--cpu',action='store_true')
    render(parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
