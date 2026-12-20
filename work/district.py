"""Calm outer massing and OSM transport context. Model coordinates are metres."""
import json,math
from collections import Counter
import shapely as sh
from shapely.geometry import shape,Point,Polygon,LineString,box
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree

def footprint(camp):
    return box(-2000,-1200,2000,1200)

def extend(G,W,camp,local,lines,ref,add):
    extent=footprint(camp);inner=extent.buffer(-4)
    add('frame',extent,'五山校园沙盘','','模型范围',width_m=4000,height_ns_m=2400)
    for i,(xy,t) in W.items():
        if len(xy)<4 or xy[0]!=xy[-1] or t.get('building'):continue
        nat=t.get('natural',''); land=t.get('landuse','');lei=t.get('leisure','')
        kind='lake' if nat=='water' else 'wood' if nat=='wood' or land=='forest' else 'grass' if land in ['meadow','grass','orchard','farmland'] or lei in ['park','garden'] else 'pitch' if lei in ['pitch','track'] else None
        if not kind:continue
        g=Polygon(xy).buffer(0)
        if g.is_empty or not g.intersects(extent) or camp.contains(g.representative_point()):continue
        for item in sh.get_parts(g.intersection(extent).difference(camp)):
            if item.geom_type=='Polygon' and item.area>45:add('outerland',item,t.get('name',''),i,kind)
    B=G['buildings']; interior=[p for p,d in B]
    index=STRtree(interior);accepted=[]
    campusids={d['sid'] for g,d in B}
    oldroads={d['osm_id'] for g,d in G['roads']}
    big=[];civic=[];cmap={}
    for i,(xy,t) in W.items():
        h=t.get('highway');n=t.get('name','')
        if not h or t.get('area')=='yes' or t.get('tunnel')=='yes' or h in ('construction','proposed','raceway'):continue
        g=LineString(xy)
        if not extent.intersects(g):continue
        viaduct=t.get('bridge','') in ['viaduct','yes']
        deck=h in ['motorway','motorway_link','trunk','trunk_link'] or n=='华南东侧路' or (h.startswith('tertiary') and g.intersects(box(208,-850,604,-408))) or n=='紫荆桥'
        if h=='cycleway' and i=='205488214':deck=True
        if h in ['footway','cycleway','steps','pedestrian','path','track'] and not deck:continue
        if not deck and i in oldroads and n!='汇景北路':
            if i in ('871061297','871775482','256585675'):continue
            g=g.difference(camp.buffer(43 if t.get('bridge') or n in ('岳洲路','蒙古路') else 0))
            if g.is_empty:continue
        if not deck and n!='汇景北路':g=g.difference(camp)
        lanes=int(t.get('lanes','1').split(';')[0]) if t.get('lanes','').isdigit() else (2 if h in ['primary','tertiary','secondary','residential'] else 1)
        w={'motorway':lanes*3.25+1.25,'motorway_link':lanes*3.2+1,'tertiary_link':4.6,'trunk':11,'primary':10,'secondary':9,'tertiary':7.0,'residential':6,'service':4,'living_street':4,'cycleway':3.6}.get(h,4)
        if n=='紫荆桥':w=9.5
        if n=='华南东侧路':w=6.8
        if h=='motorway' and lanes>4:w=lanes*3.15+1.6
        if n=='汇景北路':w=7.4
        if i=='205482909':continue
        for z in lines(g.intersection(extent.buffer(-1.8))):
            if z.length<2:continue
            kind='motorway' if h in ['motorway','trunk'] else 'ramp' if h.endswith('link') else 'zijing' if n=='紫荆桥' else 'artery' if deck else 'street'
            item=(z,dict(name=n,kind=kind,osm_id=i,width_m=w,lanes=lanes,bridge=viaduct,layer=int(t.get('layer') or '0'),ref=t.get('ref',''),highway=h))
            if deck:big.append(item)
            else:civic.append(item)
            if deck or n=='汇景北路':cmap[i]=kind
    G['transport']=big
    G['streets']=civic
    # Replace clipped fragments with full OSM ways in the transport and street layers.
    G['roads']=[(g,d) for g,d in G['roads'] if d['osm_id'] not in cmap]
    surface=[g.buffer(d['width_m']*.5,quad_segs=2) for g,d in big+civic if not d['bridge'] or d['kind']=='motorway']
    surface.extend(g for g,d in G['outerland'] if d['kind'] in ('lake','pitch'))
    routeix=STRtree(surface)
    rejected=Counter()
    def save(g,i,n,sid,h,source):
        if sid in campusids:return
        if g.is_empty or g.geom_type!='Polygon' or g.area<23 or not inner.contains(g) or camp.contains(g.centroid) or g.intersection(camp).area>.15*g.area:return
        if g.area>18000:return
        if any(g.intersection(interior[j]).area>1.0 for j in index.query(g)):
            rejected['campus']+=1;return
        if sum(g.intersection(surface[j]).area for j in routeix.query(g))>.065*g.area:
            rejected['road']+=1;return
        if source=='Overture Maps':
            if any(g.intersection(osms[j]).area>2 for j in osm_index.query(g)):
                rejected['duplicate']+=1;return
        a=g.area
        height=h or (4 if a<90 else 7.4 if a<235 else 11 if a<470 else 15.5 if a<820 else 18.5 if a<1600 else 21)
        if '住宅' in n or '公寓' in n:height=h or 20
        add('neighborhood',g,n,i,'周边体块',sid=sid,source=source,height_m=height,height_src='OSM 高度或楼层' if h else '按面积估算',area_m2=round(g.area,2))
        accepted.append(g)
    for i,(xy,t) in W.items():
        if not t.get('building') or t.get('building') in ['roof','no','construction'] or t.get('layer')=='-1' or xy[0]!=xy[-1] or len(xy)<4:continue
        p=Polygon(xy).buffer(0);h=None
        try:
            if t.get('height'):h=float(t['height'].replace('m',''))
            elif t.get('building:levels'):h=round(float(t['building:levels'])*3.2,1)
        except:pass
        save(p,i,t.get('name',''),'osm:way:'+i,h,'OpenStreetMap')
    osms=list(accepted);osm_index=STRtree(osms)
    for f in json.loads((ref/'outer.geojson').read_text(encoding='utf8'))['features']:
        if 'overture:'+f['id'] in campusids or any(s.get('dataset')=='OpenStreetMap' for s in f['properties'].get('sources',[])):continue
        g=transform(local,shape(f['geometry'])).buffer(0)
        save(g,'','','overture:'+f['id'],None,'Overture Maps')
    # Remove duplicate parts (roof polygons contained within already mapped buildings).
    overlap=STRtree(accepted);clean=[]
    for j,(g,d) in enumerate(G['neighborhood']):
        previous=[accepted[k] for k in overlap.query(g) if k<j and accepted[k].intersects(g)]
        if previous:
            rem=g.difference(unary_union(previous))
            if rem.area<.8*g.area:continue
            g=max(sh.get_parts(rem),key=lambda p:p.area)
            d['area_m2']=round(g.area,2)
        clean.append((g,d))
    G['neighborhood']=clean
    print('context',len(clean),rejected,'streets',len(civic),'transport',len(big))
    add('landmarks',Point(444,-586.6),'紫荆桥','188244779','跨线桥',key='zijing',description='从树木园南侧跨过华南快速，向东通往泰山。桥面两侧设有带遮阳棚的自行车道。',view_m=332,azimuth=29)
    add('landmarks',Point(560.1,73.1),'华南快速高架段','123630289','城市高架',key='s4',description='在主区与启林之间，华南快速以双向桥面跨过校区接驳道。匝道和桥墩按地图关系示意。',view_m=520,azimuth=-43)
    add('landmarks',Point(207,-425),'树木园林荫径','854849162','园林',key='canopy',description='树木园中有竹柏夹道、树冠交错的林荫路。这里沿公开地图中的园路示意植被层次。',view_m=126,azimuth=12)
    add('landmarks',Point(-449,-412),'行政楼前紫荆林','','花林',key='bauhinia',description='行政楼南侧的紫荆林是校园春季赏花点之一。粉白花冠沿草坪和步道展开。',view_m=218,azimuth=-15)
