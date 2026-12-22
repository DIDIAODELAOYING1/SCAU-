"""Optional cross-check in an independent glTF reader (tested with trimesh 5.2.2)."""
import argparse
import json
from pathlib import Path
import numpy as np
import trimesh


def check(root,include_campus=False):
    manifest=json.loads((root/'manifest.json').read_text(encoding='utf8'))
    out={}
    for key,record in manifest['landmarks'].items():
        scene=trimesh.load_scene(root/'landmarks'/record['file'],process=False)
        count=sum(len(g.faces) for g in scene.geometry.values())
        assert count==record['trianglesStored']
        width,height,depth=scene.extents
        delta=np.max(np.abs(np.array([width,depth,height])-np.array(record['sizeENU'])))
        assert delta<.001
        out[key]=dict(file=record['file'],triangles=count,boundingBoxError_m=float(delta),
                      meshes=len(scene.geometry))
    result=dict(importer='trimesh '+trimesh.__version__,items=out)
    if include_campus:
        # Keep instances linked. Loading every reference as real triangles
        # needlessly materialises the duplicated crowns on memory-limited PCs.
        campus=manifest['campus']
        site=trimesh.load_scene(root/campus['file'],process=False,skip_materials=True)
        stored=sum(len(g.faces) for g in site.geometry.values())
        displayed=sum(len(site.geometry[site.graph[node][1]].faces)
                      for node in site.graph.nodes_geometry)
        assert stored==campus['trianglesStored']
        assert displayed==campus['trianglesDisplayed']
        assert np.isfinite(site.bounds).all()
        result['campus']=dict(file=campus['file'],skip_materials=True,
                              trianglesStored=stored,trianglesDisplayed=displayed,
                              boundsGLTF=site.bounds.tolist())
        print('Imported full campus geometry.',stored,displayed)
    (root/'landmark-import.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
    print('Imported',len(out),'files.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',nargs='?',type=Path,default=Path(__file__).resolve().parents[1]/'models')
    parser.add_argument('--campus',action='store_true')
    args=parser.parse_args()
    check(args.root,args.campus)
