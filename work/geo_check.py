"""NVIDIA GeoNeMo imagery selection and verification. Only --fetch makes network requests."""
from pathlib import Path
import json,sys,subprocess,os,hashlib
from urllib.parse import urlsplit
from shapely.geometry import shape, mapping, Point
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'geodeps'))
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from pyproj import Transformer
from shapely import transform
import numpy as np
GN=P/'geonemo'
S=GN/'skills'/'skills'/'geonemo-imagery-discovery'/'scripts'
stage=GN/'stage'
stage.mkdir(exist_ok=True)
O=P.parent/'outputs'
def invoke(args,payload):
    env=os.environ.copy();env.update(PYTHONPATH=str(P/'geodeps'),PYTHONUTF8='1')
    res=subprocess.run([sys.executable,str(S/(args[0]+'.py')),*args[1:]],input=json.dumps(payload).encode(),capture_output=True,env=env)
    if res.returncode:raise RuntimeError(res.stderr.decode()[:400]+res.stdout.decode()[:900])
    return json.loads(res.stdout)
data=json.loads((GN/'earthsearch.json').read_text(encoding='utf8'))
candidates=data['features']
assert len(candidates)==data['numberMatched'] and len(candidates)<=50
regions={}
for fn in ('landscape','buildings'):
    for r in json.loads((O/'GIS'/f'{fn}.geojson').read_text(encoding='utf8'))['features']:
        k=r['properties'].get('osm_id')
        name={'922693989':'华山','969710160':'六一','865195424':'泰山','875393856':'启林南','400487945':'农学院','1005782929':'生命科学学院'}.get(k)
        if name:regions[name]=r['geometry']
assert len(regions)==6
features=[dict(collection=r['collection'],record_id=r['id'],geometry=r['geometry']) for r in candidates]
selections={}
valid={r['id'] for r in candidates}
for name,geo in regions.items():
    result=invoke(['select_region_footprints','select'],dict(region=geo,records=features))
    selections[name]=result
    valid.intersection_update({r['record_id'] for r in result['data']['selected']})
    print(name,result['data']['matched_count'],result['data']['unverified_count'],flush=True)
ranked=sorted([r for r in candidates if r['id'] in valid], key=lambda r:r['properties']['eo:cloud_cover'])
report=dict(geonemo='https://github.com/NVIDIA/GeoNeMo/tree/d7d7f93cc6d8f9fb28ed6e3d832c229bd32e9d81',catalog='https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-l2a&bbox=113.332,23.148,113.374,23.174&datetime=2026-08-01T00:00:00Z/2026-12-17T23:59:59Z&limit=200',matched=len(candidates),selections=selections)
def store(x): (O/'GeoNeMo-coverage.json').write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
if '--fetch' in sys.argv:store(report)
rasters=[];measure=[]
for r in ranked[:2]:
    asset=r['assets']['visual'];url=asset['href'];dest=stage/(r['id']+'.tif')
    assert urlsplit(url).hostname=='sentinel-cogs.s3.us-west-2.amazonaws.com' and url.startswith('https://') and asset['gsd']==10
    if not dest.exists() and '--fetch' in sys.argv:
        print(url,flush=True)
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_CONNECTTIMEOUT='12',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='1',GDAL_HTTP_MULTIRANGE='SERIAL',GDAL_HTTP_RETRY_DELAY='1',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
            with rasterio.open('/vsicurl/'+url) as src:
                assert src.crs.to_epsg()==32649 and src.count==3 and src.res==(10.,10.)
                win=from_bounds(738890,2562080,742910,2564500,src.transform).round_offsets().round_lengths()
                bands=src.read(window=win)
                with rasterio.open(dest,'w',driver='GTiff',width=int(win.width),height=int(win.height),count=3,dtype=src.dtypes[0],nodata=src.nodata,crs=src.crs,transform=src.window_transform(win),compress='deflate') as out:out.write(bands)
    if not dest.exists():raise FileNotFoundError(dest)
    rasters.append(dict(collection=r['collection'],record_id=r['id'],file=dest.name,asset_id='visual',media_contract_version='2.0',media_type='image/tiff',media_role='source',georeferencing_method='affine_crs'))
    with rasterio.open(dest) as src:
        tr=Transformer.from_crs(4326,src.crs,always_xy=True)
        good=src.dataset_mask()>0
        pixels={}
        def count(g):
            m=geometry_mask([mapping(g)],out_shape=src.shape,transform=src.transform,invert=True)
            assert m.any()
            rgb=src.read()[:,m&good]
            return dict(total=int(m.sum()),valid=int((m&good).sum()),medianRGB=np.median(rgb,axis=1).round(1).tolist())
        for name,geo in regions.items():
            g=transform(shape(geo),tr.transform,interleaved=False)
            pixels[name]=dict(area=count(g))
            if g.area>10000:
                pixels[name].update(infield=count(g.buffer(-17)),track_band=count(g.buffer(5).difference(g.buffer(-5))))
        measure.append(dict(record_id=r['id'],date=r['properties']['datetime'],source=url,cloud_scene_percent=r['properties']['eo:cloud_cover'],gsd_m=asset['gsd'],sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),regions=pixels))
report['windows']=measure
report['overlap']=invoke(['verify_raster_overlap','verify','--staging-dir',str(stage)],dict(rasters=rasters))
report['limitations']='影像覆盖检验。有效掩膜和颜色统计不能证明门位、尺寸或无云。'
store(report)
import shutil
for row in rasters:shutil.copy2(stage/row['file'],O/'GIS'/row['file'])
print(report['overlap']['status'],measure[0]['regions'],flush=True)
