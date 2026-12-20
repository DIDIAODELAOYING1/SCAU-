import io,base64,json,shutil,zipfile,struct,hashlib,itertools,os,importlib.metadata as md,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from academic_sites import ROWS
from PIL import Image
from shapely.geometry import shape
P=Path(__file__).resolve().parent
O=P.parent/'outputs'
pre=O/'预览';pre.mkdir(exist_ok=True)
sports={47:'泰山运动场',48:'华山运动场',49:'六一运动场',50:'启林南运动场',51:'农学院东侧入口',52:'生命科学学院北侧入口',53:'泰山运动场主席台',54:'启林北球场',55:'华山运动场看台',56:'六一运动场看台',57:'启林南运动场看台'}
supplement=[('hall6','红满堂沙盘')]+[(f'hero{i}',name) for i,name in sports.items()]+[(name,name) for name in ['四座运动场','两座院楼入口','看台与球场']]+[('athletes','运动场与球场目录'),('agri5_door','农学院入口沙盘'),('life5_door','生命科学学院入口沙盘'),('pickle5','匹克球场沙盘'),('route5','院楼间测距'),('he980_detail','荷园入口沙盘'),('zhi980_detail','芷园入口沙盘'),('xin980_detail','莘园入口沙盘'),('入口与试验田','入口与试验田'),('六座教学楼','六座教学楼'),('学院院楼','学院院楼'),('directory','学院与教学楼目录'),('gateway','农林讲习所沙盘'),('farming','启林北试验田沙盘'),('study4','教四沙盘'),('hero18','农林讲习所门楼'),('hero19','莘园入口'),('hero20','启林北试验田'),('hero21','荷园门厅')]+[(f'hero{i}',r[1]) for i,r in enumerate(ROWS[:25],22)]
for f,n in supplement+[('showcase','建筑总览'),('albumview','校园建筑图集'),('hero14','矩形沙盘'),('hero15','行政楼侧面'),('hero11','南门牌坊'),('hero12','奥冠综合体育馆'),('hero13','树伞广场'),('hero6','绿榕园饭堂'),('hero7','芷园饭堂'),('hero8','莘园饭堂'),('hero9','荷园饭堂'),('hero10','稻香园饭堂'),('hero16','稻香园外廊'),('hero17','芷园入口'),('overview','全校鸟瞰'),('hero4','紫荆桥近景'),('bridge','紫荆桥与华南快速'),('express','华南快速高架段'),('blossom','行政楼前紫荆林'),('pavilion','林风亭'),('garden','二十四节气广场'),('fountain','狮头喷水池'),('dairy','华农酸奶文化馆'),('hero5','西园饭堂'),('grove','树木园林荫径'),('qgis_test','地理信息图层'),('hero1','行政楼'),('hero2','5号楼'),('hero3','红满堂'),('aoguan','综合体育馆'),('gate','南门暮色'),('walking','步行测距')]:
    Image.open(P/(f+'.png')).verify()
    shutil.copy2(P/(f+'.png'),pre/(n+'.png'))
shutil.copy2(P/'guide.md',O/'使用说明与数据来源.md')
html=(O/'五山校园沙盘.html').read_text(encoding='utf8')
assert not any(s in html for s in ['__PORTFOLIO__','__SCENE__','__AO__','__GLOW__','__BASE__','__BUNDLE__','<script src='])
gallery=json.loads(html.split('<script id="photos" type="application/json">')[1].split('</script>')[0])
assert len(gallery)==57
assert base64.b64encode((P/'scene.gz').read_bytes()).decode('ascii') in html, '3D scene is stale'
# Check the actual upper shell of Hongmantang in the scene shared by Blender and the viewer.
scene=(P/'scene.bin').read_bytes()
off=4+struct.unpack_from('<I',scene)[0]
for group in json.loads(scene[4:off])['groups']:
    count=group['n']
    if group.get('osm_id')=='205489317':
        triangles=np.frombuffer(scene,dtype='<f4',offset=off,count=count*9).reshape(-1,3,3)
        surface=np.frombuffer(scene,dtype='u1',offset=off+count*36,count=count*4).reshape(-1,4)
        upper=surface[triangles[:,:,2].min(1)>group['z']+8.5,:3]
        assert (np.ptp(upper.astype(float),axis=1)<36).all() and (upper==[209,210,204]).all(axis=1).sum()>4000
        print('Verified pale upper shell in packaged scene')
        break
    off+=count*40
else:raise ValueError('Hongmantang missing')
del scene
for i in range(1,58):
    pic=base64.b64decode(gallery[str(i)],validate=True)
    assert pic==(P/f'plate{i}.jpg').read_bytes(),f'outdated gallery image {i}'
    im=Image.open(io.BytesIO(pic))
    assert im.format=='JPEG' and im.size==((3840,2160) if i in (1,11,12,14) else (2048,1152) if 28<=i<=46 and i not in (28,34) else (2560,1440) if i>=18 else (3200,1800))
    im.verify()
    png=Image.open(P/f'hero{i}.png')
    assert png.size==im.size
    png.verify()
data={p.stem:json.loads(p.read_text(encoding='utf8'))['features'] for p in (O/'GIS').glob('*.geojson')}
assert len(data)==13 and len(data["entrances"])==2 and len(data["courts"])==82 and len(data['buildings'])==670 and len(data['landmarks'])==66 and len(data['neighborhood'])==2595 and len(data['transport'])==157
assert all(shape(f['geometry']).is_valid and not shape(f['geometry']).is_empty for fs in data.values() for f in fs)
# Check the viewer's 70 distinct court footprints and the two mapped entrance approaches.
from shapely import transform
from pyproj import Transformer
tr=Transformer.from_crs(4326,32649,always_xy=True)
def projected(f):
    return transform(shape(f['geometry']),tr.transform,interleaved=False)
pitches=[f for f in data['courts'] if f['properties'].get('court_id')]
assert len({f['properties']['court_id'] for f in pitches})==len(pitches)==70
assert sum(not f['properties'].get('osm_id') for f in pitches)==13
fields=list(map(projected,pitches))
buildings=[projected(f) for f in data['buildings'] if not f['properties'].get('review')]
for a,b in itertools.chain(itertools.combinations(fields,2),itertools.product(fields,buildings)):
    assert not a.intersects(b) or a.intersection(b).area<.1
for f in data['entrances']:
    road=f['properties']['road_id']
    assert any(projected(f).distance(projected(r))<.05 for r in data['roads'] if r['properties']['osm_id']==road)
print('Checked 70 court footprints and both road links')
ids=[q['properties']['sid'] for q in data['buildings']]
assert len(set(ids))==670
raw=(O/'五山校园.glb').read_bytes();magic,version,n,j=struct.unpack_from('<4sIII',raw)
assert (magic,version,n)==(b'glTF',2,len(raw))
d=json.loads(raw[20:20+j]);assert len(d['meshes'])==len(json.loads((P/'summary.json').read_text(encoding='utf8'))['groups'])==741
print('GLB materials',len(d['materials']),'triangles',sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives']))
assert all(b.get('byteOffset',0)+b['byteLength']<=d['buffers'][0]['byteLength'] for b in d['bufferViews'])
assert all(a['count']>0 and a['bufferView']<len(d['bufferViews']) for a in d['accessors'])
assert all('uri' not in b for b in d['buffers'])
assert len(d['materials'])==939
assert sum(d['accessors'][p['indices']]['count'] for m in d['meshes'] for p in m['primitives'])==3*1994614
binary=memoryview(raw)[28+j:]
def array(i):
    a=d['accessors'][i];b=d['bufferViews'][a['bufferView']]
    assert 'byteStride' not in b
    dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(binary,dtype=dtype,offset=b.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC3':3}[a['type']])
for mesh in d['meshes']:
    for part in mesh['primitives']:
        xyz=array(part['attributes']['POSITION'])
        normals=array(part['attributes']['NORMAL'])
        ind=array(part['indices'])
        assert np.isfinite(xyz).all() and np.isfinite(normals).all() and xyz.size==normals.size
        assert ind.max()<xyz.size//3 and ind.size%3==0
        assert part['material']<len(d['materials'])
with zipfile.ZipFile(O/'GIS'/'五山校区.qgz') as project:
    assert project.testzip() is None
    root=ET.fromstring(project.read(next(f for f in project.namelist() if f.endswith('.qgs'))))
    refs=[q.text.split('|')[0] for q in root.findall('.//projectlayers/maplayer/datasource')]
    tifs=sorted((O/'GIS').glob('S2*_L2A.tif'))
    assert len(tifs)==2
    assert set(refs)=={'./'+k+'.geojson' for k in data}|{'./'+f.name for f in tifs}
    coverage=json.loads((O/'GeoNeMo-coverage.json').read_text(encoding='utf8'))
    assert coverage['overlap']['status']=='complete' and len(coverage['selections'])==6
    for r in coverage['windows']:
        fp=O/'GIS'/(r['record_id']+'.tif')
        assert hashlib.sha256(fp.read_bytes()).hexdigest()==r['sha256']
        assert all(q['area']['valid']>0 for q in r['regions'].values())
assert sum(len(f['properties']['units'].split('|')) for f in data['buildings'] if f['properties'].get('units'))==26
assert {f['properties']['osm_id'] for f in data['buildings']}.issuperset({r[0] for r in ROWS})
print('Validated mesh indices, materials, normals, map references and all teaching units')
print('GIS', {k:len(v) for k,v in data.items()})
import sys
sys.path.insert(0,str(P/'geodeps'))
req=''.join(k+'=='+md.version(k)+'\n' for k in ['numpy','scipy','shapely','pyproj','pillow','networkx','mapbox_earcut','playwright','rasterio'])
(P/'requirements.txt').write_text(req)
files=['athletics.py','courts.py','test_sports.py','geo_check.py','geonemo/skills/LICENSE','geonemo/skills/NOTICE','geonemo/earthsearch.json',*[str(f.relative_to(P).as_posix()) for f in (P/'geonemo/skills/skills').rglob('*') if f.suffix in ('.py','.md')], 'check_entry.py','academic_sites.py','faculty.py','study12.py','study36.py','study45.py','trial_farm.py','nonglin.py','plates4.py','test_faculty.py','showcase.html','testweb.py','release.py','guide.md','admin_detail.py','gate_detail.py','east_halls.py','west_halls.py','arena.py','forecourt.py','scau_sites.py','exhibit.js',*[f'plate{i}.jpg' for i in range(1,58)],'district.py','viaduct.py','food_icons.py','garden_icons.py','reference/outer.geojson','osmread.py','paths.py','prepare.py','model.py','make_qgis.py','blend.py','pack.py','icons_scau.py','icons_extra.py','views.py','viewer.js','actions.js','index.html','package.json','package-lock.json','requirements.txt','reference/N23E113.hgt.gz','reference/campus-geography.gpkg']
target=O/'华农五山沙盘-完整工程.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for f in sorted(O.rglob('*')):
        if f.is_file() and f.suffix.lower() in ['.png','.tif','.json','.geojson','.qgz','.html','.md','.blend','.glb']:z.write(f,f.relative_to(P.parent))
    for f in files:z.write(P/f,'work/'+f)
    for tif in tifs:z.write(tif,'work/geonemo/stage/'+tif.name)
    z.write(P/('reference/notice.txt' if (P/'reference/notice.txt').exists() else 'reference/data-notice.txt'),'work/reference/data-notice.txt')
    z.write(P/'node_modules/three/LICENSE','work/THREE-LICENSE.txt')
    osm=ET.parse(P/'greater.osm')
    for item in osm.getroot():
        for a in ['uid','user','changeset']:item.attrib.pop(a,None)
    z.writestr('work/greater.osm',ET.tostring(osm.getroot(),encoding='utf-8',xml_declaration=True))
    z.write(P/'guide.md','README.md')
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    print(len(z.namelist()),'files',target.stat().st_size)
    assert b'greater.osm' in z.read('work/osmread.py')
    assert all(not f.startswith('/') and '..' not in f for f in z.namelist())
    assert 57==sum(f.startswith('work/plate') and f.endswith('.jpg') for f in z.namelist())
