from pathlib import Path
import subprocess,base64,json,os,shutil,sys,re
p=Path(__file__).resolve().parent
root=p.parent
def data(k):return base64.b64encode((p/k).read_bytes()).decode()
def read(k):return (p/k).read_text(encoding='utf-8')
deps=next((k for k in [p/'node_modules',root.parents[1]/'node_modules',root.parents[1]/'work/node_modules'] if (k/'three').exists()),None)
if not deps:raise FileNotFoundError('请先在 work 目录执行 npm ci')
env={**os.environ,'NODE_PATH':str(deps)}
tool=deps/('@esbuild/win32-x64/esbuild.exe' if os.name=='nt' else '.bin/esbuild')
js='\n'.join(read(k+'.js') for k in ('viewer','exhibit','twin','actions'))
js=js.replace('/*V2_SCENE*/',read('world.js')).replace('/*V2_PBR*/',read('surface.glsl')).replace('/*V2_SKY*/',read('sky.glsl'))
(p/'entry.js').write_text(js,encoding='utf8')
subprocess.run([tool,'entry.js','--bundle','--minify','--target=es2022','--outfile=bundle.js','--legal-comments=inline'],cwd=p,check=True,env=env)
js=read('bundle.js').replace('__AO__',data('shade.png')).replace('__BASE__',data('plinth.png')).replace('__GLOW__',data('glow.png'))
for i in range(3):js=js.replace(f'__ATLAS{i}__',data(f'../materials/atlas{i}.jpg'))
photos=root/'references/photos.json'
cams=json.loads(photos.read_text(encoding='utf-8-sig')) if photos.exists() else []
calibration=json.loads((root/'docs/model-accuracy.json').read_text(encoding='utf8'))
for camera in calibration['referenceCameras']:
    item=next(c for c in cams if c['id']==camera['photo'])
    item.update(pose=[camera['orbit'][k] for k in ('x','y','z','a','p','w')],rmse=camera['holdout']['rmse_px'])
js=js.replace('__CAMDATA__',base64.b64encode(json.dumps(cams,ensure_ascii=False).encode()).decode())
flight=p/'path2.json'
js=js.replace('__TRAJECTORY__',base64.b64encode(flight.read_bytes() if flight.exists() else b'[]').decode())
js=js.replace('__SHORE__',data('shore_patches.json')).replace('</script','<\\/script')
embedded=js
js=js.replace('data:image/jpeg;base64,','work/')
plates={i:'plate'+str(i)+'.jpg' for i in range(1,58)}
html=read('index.html').replace('__PORTFOLIO__',json.dumps(plates)).replace('__BUNDLE__',js).replace('__SCENE__',read('base64.txt')).replace('__STUDIO__',read('studio.html')).replace('__CSS__',read('studio.css'))
html=html.replace('</body>','<!--\n'+read('THREE-LICENSE.txt')+'-->\n</body>')
(root/'index.html').write_text(html,encoding='utf8')
print('HTML bytes',(root/'index.html').stat().st_size)
if '--portable' in sys.argv:
    # The desktop distribution includes the same assets without any external file reads.
    tiles={}
    for t in sorted((root/'tiles').glob('*.js')):
        key,payload=re.fullmatch(r"window.scauTile\('([\d_]+)','([\w+/=]+)'\);",t.read_text('ascii').strip()).groups()
        tiles[key]=payload
    photosB64=base64.b64encode(json.dumps(cams,ensure_ascii=False).encode()).decode()
    for item in cams:
        item['image']='data:image/jpeg;base64,'+data('../references/'+item['file'])
    embedded=embedded.replace(photosB64,base64.b64encode(json.dumps(cams,ensure_ascii=False).encode()).decode())
    album={i:data(name) for i,name in plates.items()}
    compare=read('../compare.html')
    shots={version+'/'+img.stem:'data:image/jpeg;base64,'+data('../qa/'+version+'/'+img.name)
           for version in ['original','final'] for img in (root/'qa'/version).glob('[0-9][0-9]-*.jpg')}
    compare=compare.replace("const src=(stage,i)=>'qa/'+stage+'/'+shots[i][0]+'.jpg';",
            "const images="+json.dumps(shots)+";const src=(stage,i)=>images[stage+'/'+shots[i][0]];")
    compare=compare.replace('href="index.html#614119172"','href="#" onclick="window.close();return false"')
    init="window.localTiles="+json.dumps(tiles)+";window.localCompare=URL.createObjectURL(new Blob(["+json.dumps(compare,ensure_ascii=False).replace('</','<\\/')+"],{type:'text/html;charset=utf-8'}));"
    portable=read('index.html').replace('__PORTFOLIO__',json.dumps(album)).replace('__BUNDLE__',init+embedded).replace('__SCENE__',read('base64.txt')).replace('__STUDIO__',read('studio.html')).replace('__CSS__',read('studio.css').replace('url("qa/final/04-corner.jpg")','none'))
    portable=portable.replace('<a class="still" href="compare.html">先看校园图集</a>','可离线使用')
    portable=portable.replace('</body>','<!--\n'+read('THREE-LICENSE.txt')+'-->\n</body>')
    path=root.parent/'Digital-SCAU-Offline.html'
    path.write_text(portable,encoding='utf8')
    print(path.name,path.stat().st_size,len(tiles),'tiles',len(cams),'photos',len(shots),'comparison images')

