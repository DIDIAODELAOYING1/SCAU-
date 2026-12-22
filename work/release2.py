"""Check the 2.0 artifacts as a set, then assemble a local release."""
from pathlib import Path
import json,hashlib,sys,zipfile,struct,re,base64,sqlite3,gzip
from urllib.parse import unquote,urlsplit
from PIL import Image

root=Path(__file__).resolve().parents[1]
parent=root.parent
def read(p):
    return json.loads((root/p).read_text('utf-8-sig'))
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def check():
    # Check all release guides; archived upstream documentation is retained verbatim.
    broken=[]
    for p in [root/'README.md',root/'PROJECT_STATUS.md',*root.glob('docs/*.md'),*root.glob('references/**/*.md')]:
        if p.name=='flight.md':continue
        for href in re.findall(r'\]\(([^)]+)\)',p.read_text('utf-8-sig')):
            url=urlsplit(href)
            if not url.scheme and url.path and not (p.parent/unquote(url.path)).exists():
                broken.append([p.name,href])
    assert not broken,broken
    assert read('qa/acceptance/offline.json')['passed']
    assert all(x['pass'] for x in read('qa/acceptance/result.json').values())
    if (root/'original.html').exists():assert sha('original.html')=='f2b5931d837cfaab93f80c0ad2b7f9609b03cca79a6681b974903343fe60c144'
    assert len(list(root.glob('outputs/GIS/*.geojson')))==13
    with zipfile.ZipFile(root/'outputs/GIS/五山校区.qgz') as archive:assert archive.testzip() is None
    db=sqlite3.connect((root/'work/reference/campus-geography.gpkg').as_uri()+'?mode=ro',uri=True)
    assert db.execute('pragma quick_check').fetchone()==('ok',)
    db.close()
    a=read('docs/model-accuracy.json')
    assert len(a['records'])==696
    for rec in a['records']:
        assert read(rec['file'])['grade']==rec['grade']
    m=read('models/manifest.json')
    v=read('models/validation.json')
    assert sha('work/scene.bin')==a['scene']['sha256']==m['sceneSHA256']
    assert sha('work/trees.json')==m['treesSHA256']
    assert sha('models/Digital-SCAU.blend')==v['blendSHA256']
    for g in v['glb']:
        p='models/'+('' if g['file']==m['campus']['file'] else 'landmarks/')+g['file']
        assert sha(p)==g['sha256'],p
    assert len(v['glb'])==10 and len(m['landmarks'])==9
    main,mobile=[read('media/'+stem+'.json') for stem in ['Digital-SCAU','Digital-SCAU-720p']]
    assert sha('work/path2.json')==main['trajectory_sha256']==m['flight']['sourceSHA256']
    assert main['sha256']==mobile['source_sha256']
    for i in main,mobile:
        assert sha('media/'+i['file'])==i['sha256'] and i['frames']==1620 and i['duration_s']==54
    assert read('qa/flight.json')['hitCount']==0
    cams=read('qa/final/cameras.json')
    assert cams==read('qa/original/cameras.json') and len(cams)==19
    for key in cams:
        for edition in 'original','final':
            with Image.open(root/'qa'/edition/(key+'.jpg')) as img:
                assert img.size==((390,844) if key=='15-portrait' else (1280,720))
                img.verify()
    for i in range(1,9):
        with Image.open(root/'media/blender'/f'A{i}.png') as img:
            assert img.size==(2560,1440)
            img.verify()
    assert len(read('materials/catalog.json'))==15
    for item in read('materials/catalog.json'):
        for name in ['basecolor.jpg','normal.jpg','orm.jpg','detail-normal.jpg','height.png']:
            assert (root/'materials'/item['key']/name).is_file()
    scene=(root/'work/base64.txt').read_bytes()
    raw=gzip.decompress(base64.b64decode(scene,validate=True))
    end=4+struct.unpack_from('<I',raw)[0]
    data=json.loads(raw[4:end])
    assert len(data['groups'])==a['scene']['groups'] and len(data['walkBridges'])==4
    assert sum(g['n'] for g in data['groups'])*40+end==len(raw)
    assert len({g['tile'] for g in data['groups'] if 'tile' in g})==38
    track=base64.b64encode((root/'work/path2.json').read_bytes())
    for p in root/'index.html',parent/'Digital-SCAU-Offline.html':
        html=p.read_bytes()
        assert scene in html and track in html and b'__BUNDLE__' not in html
        assert p.stat().st_size==read('qa/performance.json')['files'][p.name]
    print('Verified links, GIS, 696 records, scene sources, 10 GLBs, Blender, 2 films, 19 pairs, 8 stills, 15 material sets, web and portable pages.',flush=True)

def package():
    archive=parent/'Digital-SCAU-2.0.zip'
    fast={'.mp4','.png','.jpg','.tif','.gz','.qgz','.blend','.zip'}
    files=[parent/n for n in ('打开数字校园.cmd','打开说明.txt','Digital-SCAU-Offline.html')]
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.is_symlink():continue
        rel=path.relative_to(root)
        if set(rel.parts)&{'__pycache__','.git','node_modules','.venv','movie-cache','geodeps','r1'}:continue
        if rel.as_posix() in ('qa/r1.log','work/entry.js','work/bundle.js'):continue
        if path.name=='original.html' or path.suffix=='.log':continue
        if path.name.startswith('.env') or path.suffix.lower() in ('.pyc','.blend1','.tmp','.bak'):continue
        files.append(path)
    with zipfile.ZipFile(archive,'w',allowZip64=True) as z:
        for path in files:
            method=zipfile.ZIP_STORED if path.suffix.lower() in fast else zipfile.ZIP_DEFLATED
            z.write(path,path.relative_to(parent).as_posix(),compress_type=method,compresslevel=1)
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist())==len(set(z.namelist()))==len(files)
        bad=z.testzip()
        if bad:raise ValueError(bad)
    keys=[archive,parent/'Digital-SCAU-Offline.html',root/'index.html',root/'models/Digital-SCAU.blend',root/'models/Digital-SCAU.glb',root/'media/Digital-SCAU.mp4',root/'media/Digital-SCAU-720p.mp4']
    (parent/'SHA256SUMS.txt').write_text(''.join(sha(k)+'  '+k.relative_to(parent).as_posix()+'\n' for k in keys),'utf8')
    print('Archive CRC verified',len(files),'files,',archive.stat().st_size,'bytes')
if __name__=='__main__':
    check()
    if '--zip' in sys.argv:package()
