"""Audit the GIS-to-mesh correspondence. Run after model.py in a trusted checkout."""
from pathlib import Path
from math import atan2,degrees,sin,cos,radians,dist
import json,pickle,struct,csv,collections,hashlib,sys
import numpy as np
from scipy.optimize import least_squares
from pyproj import Transformer
import shapely as sh
import networkx as nx

P=Path(__file__).resolve().parent
ROOT=P.parent
DOC=ROOT/'docs'
REF=ROOT/'references'
OUT=REF/'buildings'
base='https://github.com/DIDIAODELAOYING1/SCAU-/tree/1cddf672192387042fe53b8130649b08d68dd844/'
B_IDS={'614119172','614119184','614119155','205489317'}
def jread(f):return json.loads(f.read_bytes())
def jwrite(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n','utf8')

def fit(name,xyz,uv,origin,initial,size,check_xyz,check_uv):
    """Fit five free camera parameters in viewer coordinates, fixed horizontal field of view.
    origin is the object reference in local campus coordinates.
    """
    W,H=size
    f=1.13*W
    def predict(targets,params):
        X,Y,Z,a,p=params
        a,p=map(radians,(a,p))
        right=np.array([cos(a),sin(a),0])
        front=np.array([-sin(a)*cos(p),cos(a)*cos(p),-sin(p)])
        up=np.cross(right,front)
        R=np.array(targets)-[X,Y,Z]
        return np.column_stack([W/2+f*(R@right)/(R@front),H/2-f*(R@up)/(R@front)])
    def residual(v):return (predict(xyz,v)-uv).ravel()
    limits=[[-1e4,-1e4,-1e4,-2,-90],[1e4,1e4,1e4,2,90]] if name=='photo-five' else (-np.inf,np.inf)
    data=least_squares(residual,initial,bounds=limits,loss='soft_l1',f_scale=6.)
    X,Y,Z,a,p=data.x
    dist0=dist([X,Y,Z],np.mean(xyz,axis=0))
    eye=np.array(origin)+[X,Y,Z]
    aa,pp=map(radians,(a,p))
    at=eye+dist0*np.array([-sin(aa)*cos(pp),cos(aa)*cos(pp),-sin(pp)])
    def result(q,t):
        pixels=predict(q,data.x)
        err=np.linalg.norm(pixels-t,axis=1)
        return {'localXYZ_m':q,'imagePixels':t,'predictedPixels':pixels.round(2).tolist(),
                'rmse_px':round(float(np.sqrt(np.mean(err**2))),2),'max_px':round(float(err.max()),2)}
    return dict(photo=name,size=size,origin=origin,eye=eye.round(3).tolist(),
                orbit=dict(zip(('x','y','z','a','p','w'),np.round([*at,a,p,dist0/1.13],4).tolist())),
                fit=result(xyz,uv),holdout=result(check_xyz,check_uv))

def calibrate(meta):
    gate=next(m for m in meta['groups'] if m.get('key')=='southgate')
    # Hand readings on the licensed 960 px preview, origin at top-left.
    # Reference landmarks are paired tops of the finials and the road at the centre of each pier.
    gate_model=[[x,-1.82,h] for x,h in ((-13.87,11.184),(-9.66,12.512),(-4.16,14.49),(4.16,14.49),(9.66,12.512),(13.87,11.184))]
    gate_model+=[[x,-1.82,.144] for x,y,z in gate_model]
    gate_pixels=[[88,104],[202,67],[357,9],[599,4],[760,64],[880,94],
                 [81,425],[197,426],[348,426],[605,425],[767,425],[887,423]]
    results=[fit('photo-gate',gate_model,gate_pixels,[gate['x'],gate['y'],gate['z']],
        [0,-40,3,0,-5],[960,452],
        [[-3.5,-2.27,7.26],[3.5,-2.27,7.26],[-3.5,-2.87,10.99],[3.5,-2.87,10.99]],
        [[376,215],[577,214],[376,112],[575,111]])]
    from icons_scau import Frame
    G=pickle.load((P/'gis.pickle').open('rb'))
    def frame(key,a,xoff=0,yoff=0):
        p=next(g for g,d in G['buildings'] if d['osm_id']==key)
        start=next(g for g in meta['groups'] if g.get('osm_id')==key)
        f=Frame(None,list(p.exterior.coords),a)
        return list(f.xyz(xoff,yoff,start['z']))
    def rotated(item,ang):
        origin=np.asarray(item['origin'])[:2]
        AS=np.asarray([[cos(ang),-sin(ang)],[sin(ang),cos(ang)]])
        item['objectRotationCCW_deg']=round(degrees(ang),4)
        item['eye'][:2]=np.round(origin+AS@(item['eye'][:2]-origin),4).tolist()
        v=item['orbit'];v['a']=round(v['a']+degrees(ang),4)
        v['x'],v['y']=np.round(origin+AS@([v['x'],v['y']]-origin),4).tolist()
        return item
    west=-np.pi/2+.08842
    xvals=(-10.41,-7.25,-2.397,2.397,7.25,10.41)
    five_xyz=[[x,-8.75,z] for z in (1.55,6.563) for x in xvals]
    five_uv=[[x,y] for y in (436,359) for x in (350,390,455,518,581,625)]
    results.append(rotated(fit('photo-five',five_xyz,five_uv,
        frame('614119155',west),[0,-92,-3,0,-4],[960,643],
        [[-1.51,-4.87,5.91],[1.51,-4.87,5.91],[-12.68,-11.25,8.81],[12.68,-11.25,8.81]],
        [[470,375],[506,376],[309,305],[660,307]]),west))
    aa=.01194
    admin_xyz=[[x,-19.51,z] for z in (2.81,8.98) for x in (-9.96,-3.42,3.42,9.96)]
    admin_uv=[[372,418],[458,419],[552,419],[656,420],[372,257],[458,260],[552,263],[656,265]]
    results.append(rotated(fit('photo-admin',admin_xyz,admin_uv,
        frame('614119172',aa,-.96,-.04),[-33,-47,3,-49,-2],[960,629],
        [[-10.7,-20.25,9.27],[10.7,-20.25,9.27],[-10.7,-20.25,12.48],[10.7,-20.25,12.48]],
        [[355,248],[683,253],[355,160],[683,181]]),aa))
    # Drum symmetry leaves yaw unconstrained. Rotate a frontal fit to the
    # rough camera bearing given by the geotag, without treating it as ground truth.
    refpic=next(pic for pic in jread(REF/'photos.json') if pic['id']=='photo-hall')
    lon,lat=refpic['lon'],refpic['lat']
    e,n=Transformer.from_crs(4326,32649,always_xy=True).transform(lon,lat)
    loc=frame('205489317',0)
    heading=atan2(e-740899-loc[0],loc[1]+2563289-n)
    dome_xyz=[[-12.18,0,8.55],[12.18,0,8.55],[0,-12.18,8.55],[-2.04,0,12.27],[2.04,0,12.27],[0,0,12.65]]
    dome_uv=[[167,322],[666,323],[415,367],[372,249],[461,249],[414,236]]
    results.append(rotated(fit('photo-hall',dome_xyz,dome_uv,
        loc,[3,-53,19,0,10],[960,640],
        [[0,-11.11,6.91],[-11.11,0,6.91],[11.11,0,6.91]],
        [[414,401],[185,356],[652,356]]),heading))
    return results

# The observed fields are intentionally sparse. Geometry strings describe the model,
# not an inventory of the current buildings. Documentary floors count the recorded total.
KNOWN={
'614119172':('南','南面主门，北门廊',11,'paper09','中央和两翼坡顶、低门廊、双角亭，共六个主要绿瓦面，北侧另设雨篷。',
              '主门上方窄窗按 3、6、3 组合，中塔两侧各六开间，层间深色窗带。','红墙、青绿瓦、浅色石基、灰蓝玻璃','砖饰面、玻璃、金属','地下层划分、各排窗高、背面空调、落水管、手扶栏与棕榈树位'),
'614119155':('西偏南约 5°','西侧院落',3,'five','正厅与垂直两翼为坡顶，门廊另覆上翘绿瓦顶。',
              '朱柱六根分五开间，正中单门与浅色题额。窗带分三扇并加横格，数量按开间推定。','砖红、墨绿、浅赭、朱红','红砖、石阶、瓦、木色或金属窗棂','主阶总级数、瓦当文字、背立面、园林与题额原字形'),
'205489317':('圆形，无单一主轴','模型北侧，朝向待核',2,'hall','复建浅穹顶、矮顶冠、周边 20 段连续拱壳。',
              '环形高窗，按拱壳分段。下层弧窗有竖向分格，真实格数待核。','灰白、青灰','浅色壳面、玻璃、白色框料','地上地下合计两层，模型只表现地面主体。拱数、侧门、披檐、顶部小拱和接缝数量待核'),
'614119184':('南偏东约 13°','模型南偏东台阶',None,None,'主馆分区平顶、宽挑檐和采光顶。档案楼、信息楼分别保留地图轮廓。',
              '模型入口六组格窗，红色立柱分隔。实际中央透空网格更密。','红、米白、绿灰','砖饰面、浅色格栅、玻璃','主馆楼层、东侧外梯、入口平台级差和格栅分格。全馆面积含分馆'),
'southgate':('南北通行','南北双向',None,None,'五开间独立瓦顶，中心高、外侧低。','双排石柱，前后各六，柱头花苞。','浅石色、金色、深绿','仿古石饰面、琉璃瓦','校方手册约 20 米跨度未给测点。模型外柱中心距 27.74 米，须复测，勿把整体路面宽视作牌坊跨度'),
'bull':('模型牛首朝西','无',None,None,'无','无','古铜、深灰、赭黄','青铜、石材','校方手册写北门，公交文稿及洪泽湖照片支持湖岸。模型在路口以西估位。朝向、负轭、眼鼻、题石轮廓、平台长宽待核'),
'clock':('四面钟盘','不详',None,None,'收分塔身、顶针','四面独立刻度及指针','米白、铁灰','浅色外饰面、金属','钟塔绝对位置、针尖高度、基部收分及钟盘尺寸'),
'zijing':('东西向','两端接坡',None,None,'两侧有连续自行车棚。','无','浅灰、绿色、赭红','铺装、金属构件和遮阳棚','模型连同引坡 244 米，文献桥长 167 米的计量端点未核。桥墩与棚架数量估算'),
'205485830':('模型主入口朝西南','西南台阶与侧门',None,None,'阶梯礼堂与圆形采光屋盖、深挑檐','教六入口横向玻璃带，弧形楼翼有孔窗。','砖红、银灰、浅褐','砖饰面、金属、玻璃','丁颖礼堂位于教六，三层观众席并非整楼层数。单体导出保留所在建筑，内部座席与声学空间未建'),
'693383712':('模型入口朝北','北侧台阶',None,None,'八边形双层起翘檐，设小鼓座和翘角。','上层格栅，下层开敞。','绿瓦、赭石、浅灰','木色框架、石柱、瓦','地图仅标避雨设施，照片与相对方位支持华瑞亭推定，挂牌和入口方位须复核'),
}
LEVELS={'A':'多角度照片和可靠尺寸同时验证','B':'有地图轮廓并经多项实景参考比对，尺寸仍有估计','C':'位置、形态或尺寸的证据不足，含估算与未确认对象'}
NOTICE='地图数据 © OpenStreetMap contributors 与 Overture Maps Foundation，衍生地图数据库按 ODbL 1.0 提供。照片及正文许可另计，见 docs/reference-sources.json 和 references/photos.json。'
PLANTS={0:'常绿乔木',1:'紫荆类',2:'黄花风铃木类',3:'林地乔木',4:'小乔木',5:'树木园行列树',6:'校外绿化'}
TAGS=['ground','road','garden','water','trees']

def geo_xy(q):
    return [round(float(x),3) for x in q]

PATCHES=[(x,y,z,sh.from_geojson(g)) for x,y,z,g in jread(P/'shore_patches.json')] if (P/'shore_patches.json').exists() else []
def terrain(xy,Z):
    q=(np.asarray(xy)+[2176,1344])/16
    i,j=np.floor(q).astype(int).T
    x,y=(q-np.c_[i,j]).T
    values=np.where(x+y<1,Z[j,i]*(1-x-y)+Z[j,i+1]*x+Z[j+1,i]*y,
                    Z[j+1,i+1]*(x+y-1)+Z[j,i+1]*(1-y)+Z[j+1,i]*(1-x))
    a=np.asarray(xy)
    for cx,cy,h,water in PATCHES:
        s=(abs(a[:,0]-cx)<=16.001)&(abs(a[:,1]-cy)<=16.001)
        if s.any():
            weight=np.clip((sh.distance(sh.points(a[s]),water)-.4)/6,0.,1.)
            values[s]=h+(values[s]-h)*weight
    return values

def mesh_audit(meta,Z):
    meshes={};degenerate=0;triangles=0;wet=[]
    digest=hashlib.sha256()
    with (P/'scene.bin').open('rb') as stream:
        def read(n):
            data=stream.read(n)
            assert len(data)==n
            digest.update(data)
            return data
        header=json.loads(read(struct.unpack('<I',read(4))[0]))
        assert header['groups']==meta['groups'],'summary.json and scene.bin do not represent the same build'
        for i,g in enumerate(header['groups']):
            n=g['n']
            raw=read(40*n)
            xyz=np.frombuffer(raw,dtype='<f4',count=n*9).reshape(n,3,3)
            assert np.all(np.isfinite(xyz)),('Non-finite geometry',g['name'])
            bad=int(np.count_nonzero(np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)<=1e-7))
            degenerate+=bad
            triangles+=n
            if g['layer']=='water':
                colors=np.frombuffer(raw,dtype='<u4',count=n,offset=n*36)
                palette=[int.from_bytes(bytes.fromhex(c+'ff'),'little') for c in ('68bdc2','70bab7','62b5c0','52a7a5','4f9fa0')]
                wet.extend(np.ptp(xyz[np.isin(colors,palette),:,2],axis=1))
            if 'sid' not in g and 'key' not in g:continue
            key=g.get('sid') or 'mark:'+g['key']
            rgb=np.frombuffer(raw,dtype='<u4',count=n,offset=n*36)
            vals,counts=np.unique(rgb,return_counts=True)
            tones=['#'+int(vals[j]).to_bytes(4,'little')[:3].hex() for j in np.argsort(-counts)[:6]]
            pts=xyz.reshape(-1,3)
            rec={'group':i,'triangles':n,'degenerate_triangles':bad,
                 'bounds_local_m':[geo_xy(pts.min(axis=0)),geo_xy(pts.max(axis=0))],
                 'initial_palette_by_triangle_count':tones}
            if g['layer'] in ('buildings','icons'):
                rec['base_z_m']=g['z']
                rec['modeled_top_from_datum_m']=round(g['zmax']-g['z'],2)
                rec['minimum_vertex_offset_to_terrain_m']=round(float(np.min(pts[:,2]-terrain(pts[:,:2],Z))),3)
                if 'height_m' in g:
                    rec['top_minus_GIS_height_m']=round(g['zmax']-g['z']-g['height_m'],2)
            meshes[key]=rec
        assert not stream.read(1),'Unexpected trailing bytes'
    return meshes,dict(sha256=digest.hexdigest(),groups=len(meta['groups']),triangles=triangles,
        zero_or_tiny_area_after_rounding=degenerate,all_vertices_finite=True,
        water_surface_triangles=len(wet),maximum_water_triangle_relief_m=round(float(max(wet)),4))

def gis_audit(G,Z):
    import xml.etree.ElementTree as ET
    osm=ET.parse(P/'greater.osm')
    widths={w.get('id'):t.get('v') for w in osm.iter('way') for t in w.findall('tag') if t.get('k')=='width'}
    explicit=0
    for g,d in G['roads']:
        try:
            if abs(d['width_m']-float(widths.get(d['osm_id'])))<.001:explicit+=1
        except (ValueError,TypeError):pass
    lakes=[]
    for g,d in G['water']:
        q=sh.get_coordinates(g.segmentize(1.5));H=terrain(q,Z)
        lakes.append(dict(osm_id=d['osm_id'],name=d['name'] or None,kind=d['kind'],
            area_m2=round(g.area,2),shore_samples=len(q),smoothed_shore_z_m=geo_xy([H.min(),H.max()]),
            shore_relief_m=round(float(H.max()-H.min()),3),model_water_surface_z_m=round(float(np.median(H)+.25),3)))
    graph=nx.Graph()
    for x,y,u,v in jread(P/'paths.json'):graph.add_edge((x,y),(u,v),weight=dist((x,y),(u,v)))
    from viaduct import bridge_level
    tie=[]
    for s in (0,244):
        x=321.08+s;y=-589.81+.02794*s
        road=float(terrain([[x,y]],Z)[0]+.394)
        strip=np.array([[x-r*.02794,y+r] for r in np.linspace(-9.57,9.57,121)])
        tie.append(dict(local_m=geo_xy([x,y]),bridge_z_m=round(bridge_level(s),3),road_surface_reference_z_m=round(road,3),
                        cross_section_samples=121,max_cross_section_datum_error_m=round(float(np.max(abs(bridge_level(s)-.394-terrain(strip,Z)))),5),
                        theoretical_gap_m=round(bridge_level(s)-road,3)))
    return {'features':{k:len(v) for k,v in G.items()},
            'invalid':{k:sum(not g.is_valid or g.is_empty for g,d in v) for k,v in G.items()},
            'road_width_matching_OSM_numeric_tag':explicit,'water':lakes,
            'terrain':dict(spacing_m=16,shape=list(Z.shape),z_range_m=geo_xy([Z.min(),Z.max()])),
            'walk_network':dict(nodes=graph.number_of_nodes(),edges=graph.number_of_edges(),
                    components=nx.number_connected_components(graph),length_m=round(graph.size(weight='weight'),1)),
            'zijing_bridge_endpoints':tie}
def inventory(G,meta,meshes,calib):
    to_ll=Transformer.from_crs(32649,4326,always_xy=True)
    sites={d['key']:(g,d) for g,d in G['landmarks']}
    buildings={d['sid']:(g,d) for g,d in G['buildings']}
    entrances={d['osm_id']:d for g,d in G['entrances']}
    active={s:g for s,(g,d) in buildings.items() if not d.get('review') and d['kind']!='地下交通'}
    assert len(buildings)==len(G['buildings'])
    assert len(sites)==len(G['landmarks'])
    assert all(s in meshes for s in active)
    trees=jread(P/'trees.json')
    assert len(trees)==meta['trees']
    xy=np.array([t[:2] for t in trees])
    p=sh.points(xy)
    tindex=sh.STRtree(p)
    rindex=sh.STRtree([g for g,d in G['roads']])
    bindex=sh.STRtree(list(active.values()))
    by_id=list(active)
    photos=collections.defaultdict(list)
    for f in jread(REF/'photos.json'):photos[str(f['key'])].append(f)
    refer=collections.defaultdict(list)
    for s in jread(DOC/'reference-sources.json')['sources']:
        for k in s.get('keys',[]):refer[str(k)].append(s)
    known={d['osm_id']:s for s,(g,d) in buildings.items() if d['osm_id']}
    combined=[(s,g,d,d['osm_id'],sites.get(d['osm_id'],(None,{}))[1]) for s,(g,d) in buildings.items()]
    combined+=[('mark:'+k,g,d,k,d) for k,(g,d) in sites.items() if k not in known]
    records=[]
    overlap=[]
    all_conflicts=set()
    for sid,g,d,k,mark in combined:
        is_b='sid' in d
        center=g.centroid;x,y=center.x,center.y
        lon,lat=to_ll.transform(x+740899,y+2563289)
        address={'zone':d.get('zone'),'center_WGS84_lon_lat':[round(lon,8),round(lat,8)],
                 'center_local_m':geo_xy([x,y]),'center_UTM49N_m':geo_xy([740899+x,2563289+y])}
        if is_b:
            pairs=list(g.minimum_rotated_rectangle.exterior.coords)
            a,b=max(zip(pairs,pairs[1:]),key=lambda line:dist(*line))
            angle=round(degrees(atan2(b[0]-a[0],b[1]-a[1]))%180,2)
            address.update(footprint_area_m2=round(g.area,2),footprint_principal_axis_grid_deg=angle)
            footprint=sh.geometry.mapping(g)
        else:footprint=None
        eligible=sid in active
        overlap_ids=[]
        if eligible:
            for j in bindex.query(g,predicate='intersects'):
                s=by_id[j]
                if s==sid:continue
                area=g.intersection(active[s]).area
                if area>.25:
                    overlap_ids.append(s)
                    if s>sid:overlap.append([sid,s,round(area,2)])
        ids=sorted(tindex.query(g,predicate='dwithin',distance=20))
        inside=[]
        touching=[]
        if eligible:
            for j in ids:
                r=g.distance(p[j])
                if r<.001: inside.append(int(j));all_conflicts.add(int(j))
                if r<trees[j][4]:touching.append(int(j))
        plants=collections.Counter(PLANTS[trees[j][5]] for j in ids)
        links=sorted((g.distance(G['roads'][i][0]),int(i)) for i in rindex.query(g,predicate='dwithin',distance=35))
        if not links:
            nearest=int(rindex.nearest(g));links=[(g.distance(G['roads'][nearest][0]),nearest)]
        nearby=[dict(name=r['name'] or None,osm_id=r['osm_id'],class_OSM=r['kind'],width_m=r['width_m'],
                     centerline_distance_m=round(offset,2),bridge=r['bridge'])
                for offset,i in links[:6] for r in [G['roads'][i][1]]]
        refs=[dict(source_id=src['id'],url=src['url'],status=src['status']) for src in refer[k]]
        geo_ref=None
        if sid.startswith('osm:'):
            _,kind,n=sid.split(':');geo_ref=f'https://www.openstreetmap.org/{kind}/{n}'
        elif sid.startswith('overture:'):geo_ref='https://docs.overturemaps.org/attribution/'
        elif d.get('osm_id'):geo_ref='https://www.openstreetmap.org/way/'+d['osm_id']
        if geo_ref:refs.append(dict(source_id=sid,url=geo_ref,status='上游地图归档或署名，未在线重测'))
        if not refs:refs=[dict(source_id='upstream',url=base+'work/prepare.py',status='沿用上游场景标记')]
        shots=[dict(id=pic['id'],url=pic['url'],date=pic['date'],view=pic['view'],file='references/'+pic['file'],
                    camera_tag_lon_lat=[pic['lon'],pic['lat']] if pic['lon'] else None,
                    projection_solved=pic['id'] in calib) for pic in photos[k]]
        orientation,entry,floors,src,roof,windows,col,mat,unknown=KNOWN.get(k,
          (None,None,None,None,None,None,None,None,'现场轮廓、尺度、方向、外观及环境有待核验'))
        if k in entrances:entry=entrances[k]['direction']+'，依照片与道路推定'
        if d.get('review'):unknown=d['review']+'。'+unknown
        if d.get('name_src')=='模型编号':unknown+='，名称为模型编号'
        if d.get('height_src')=='类型估算':unknown+='，层数与高度均按用途或面积估计'
        if is_b and not roof and d.get('height_src')=='类型估算':
            roof='程序化屋面，局部有设备体或坡屋盖，实景待核'
            windows='依据边长与估计层数排列，非逐窗调查'
        geometry=meshes.get(sid)
        if geometry and is_b:
            x1,y1=geometry['bounds_local_m'][0][:2]
            x2,y2=geometry['bounds_local_m'][1][:2]
            west,south,east,north=g.bounds
            geometry['bbox_extension_W_S_E_N_m']=geo_xy([west-x1,south-y1,x2-east,y2-north])
        grade='B' if k in B_IDS else 'C'
        record={'sid':sid,'key':k or sid,'name':d['name'],'kind':d['kind'],'aliases':d.get('aliases') or None,
            'unit':d.get('units') or None,'name_basis':d.get('name_src') or '场景标记',
            'grade':grade,'grade_basis':LEVELS[grade],
            'location':address,'footprint_local_m':footprint,'geography_source':d.get('source') or '上游标记与本版索引',
            'model_orientation':orientation,'entrance_direction':entry,
            'documented_storeys':floors,'storeys_reference':src,'modeled_storeys':d.get('levels'),
            'height_input_m':d.get('height_m'),'height_basis':d.get('height_src'),
            'roof':roof,'window_arrangement':windows,'verified_window_count':None,
            'main_colors':col,'facade_material':mat,'description_from_scene':mark.get('description'),
            'mesh':geometry,'review':d.get('review'),'roads':nearby,'modeled_trees_within_20m':dict(plants),
            'map_QA':{'overlap_above_0_25m2':sorted(overlap_ids),'tree_centers_inside':inside,
                    'potential_crown_contacts_2D':touching,'building_checked':eligible},
            'photos':shots,'video_timestamps':[],'sources':refs,'pending':unknown,'attribution':NOTICE}
        if k in B_IDS:
            assert is_b and len([s for s in refer[k] if s['status']!='上游索引'])>=2 and shots
        records.append(record)
    conflicts={'overlap_pairs_gt_0_25m2':overlap,'trees_center_inside':sorted(all_conflicts),
               'stems_checked':len(trees),'footprints_checked':len(active),
               'possible_crown_pairs':sum(len(r['map_QA']['potential_crown_contacts_2D']) for r in records)}
    return records,conflicts

def statistics(records):
    def counts(key,items):
        return dict(collections.Counter(r[key] for r in items if r.get(key) is not None))
    b=[r for r in records if r['footprint_local_m']]
    g=[r for r in b if r['mesh']]
    def select(measure):
        return [r for r in g if r['kind']!='地下交通' and measure(r['mesh'])]
    above=select(lambda m:m['minimum_vertex_offset_to_terrain_m']>.32)
    out=select(lambda m:max(m['bbox_extension_W_S_E_N_m'])>3)
    delta=select(lambda m:abs(m['top_minus_GIS_height_m'])>2.5)
    return dict(records=len(records),building_records=len(b),independent_building_meshes=len(g),
        buildings_without_own_mesh=[r['sid'] for r in b if not r['mesh']],
        building_grades={k:counts('grade',b).get(k,0) for k in LEVELS},
        all_grades={k:counts('grade',records).get(k,0) for k in LEVELS},
        names=counts('name_basis',b),heights=counts('height_basis',b),sources=counts('geography_source',b),
        checks=dict(minimum_vertex_offset_over_0_32m=[r['sid'] for r in above],
                    horizontal_extent_beyond_3m=[r['sid'] for r in out],
                    top_diff_above_2_5m=[r['sid'] for r in delta]))

def run():
    G=pickle.load((P/'gis.pickle').open('rb'))
    meta=jread(P/'summary.json')
    Z=np.load(P/'terrain.npy')
    fits=calibrate(meta)
    meshes,test=mesh_audit(meta,Z)
    geo=gis_audit(G,Z)
    records,contacts=inventory(G,meta,meshes,{q['photo'] for q in fits})
    stats=statistics(records)
    index=[]
    for rec in records:
        name=rec['sid'].replace(':','_')+'.json'
        index.append({k:rec[k] for k in ['sid','key','name','grade','modeled_storeys','height_input_m','height_basis','review']}|
                     {'file':'references/buildings/'+name})
    assert len(index)==len({r['file'] for r in index})
    summary={'schema':'Digital SCAU 2.0 / 1','grades':LEVELS,
             'coordinates':'本地 XY 米为 EPSG:32649 减 [740899,2563289]，Z 为平滑并局部调平的相对量。经纬度标注为 WGS84，经度在前。',
             'notice':NOTICE,'scope':'建筑和地标同键时合并。无现场控制点，所有检查只评估地图、模型、参考照片的内部一致性。',
             'summary':stats,'scene':test,'GIS':geo,'contacts':contacts,'referenceCameras':fits,'records':index}
    if '--check' not in sys.argv:
        OUT.mkdir(parents=True,exist_ok=True)
        for rec,entry in zip(records,index):jwrite(ROOT/entry['file'],rec)
        with (OUT/'index.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(index[0]));writer.writeheader();writer.writerows(index)
        jwrite(DOC/'model-accuracy.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k in ('summary','scene','GIS')},ensure_ascii=False,indent=1))
    print('overlap pairs, stems inside, crown pairs',len(contacts['overlap_pairs_gt_0_25m2']),
          len(contacts['trees_center_inside']),contacts['possible_crown_pairs'])

if __name__=='__main__':
    run()
