from osmread import *
from scau_sites import FEATURES,HALLS
import athletics,courts
import east_halls,academic_sites,nonglin,trial_farm
import numpy as np, gzip, sqlite3, json, re, pickle, math
from shapely.geometry import mapping,shape,box
from shapely.ops import transform
from collections import defaultdict
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import RectBivariateSpline
from shapely import STRtree
out=base.parent/'outputs'; gis=out/'GIS';gis.mkdir(exist_ok=True,parents=True)
ref=base/'reference'
def local(a,b,z=None):
    x,y=proj.transform(a,b)
    return np.round(np.array(x)-X,2),np.round(np.array(y)-Y,2)
def world(a,b,z=None):
    x,y=unproj.transform(np.array(a)+X,np.array(b)+Y)
    return np.round(x,8),np.round(y,8)
def keyval(s):
    return s.replace('华南农业大学','').replace('國立中山大學天文臺','国立中山大学天文台').replace(' ','').strip()
G=defaultdict(list)
def add(k,g,n,i,kind,**props):
    d=dict(name=n,kind=kind,osm_id=i,**props)
    G[k].append((g,d))
    return d
for j,g in enumerate(polys(camp)):
    name='五山主区' if g.centroid.x<500 else '泰山区' if g.centroid.y<0 else '启林区'
    add('boundary',g,name,'12384400','university')
manual={'614119172':('行政楼',11,43),'614119155':('5号楼 · 校史馆',3,15),'614119184':('图书馆总馆',4,19),'614119185':('图书馆信息楼',3,12),'614119183':('图书馆档案楼',5,19),'360701428':('国立中山大学天文台',3,16),'205503560':('华南农业博物馆',3,14),'205489317':('红满堂',1,14),'1492101744':('综合体育馆 · 竞赛馆',4,23.7),'1492101743':('综合体育馆 · 游泳馆',2,15),'1492101745':('综合体育馆 · 训练馆',2,15),'693481413':('惠泽亭',1,5),'693341430':('感恩亭',1,5),'360054041':('五山站 · 地下',1,5)}
sql=sqlite3.connect(ref/'campus-geography.gpkg');sql.row_factory=sqlite3.Row
matches={};counts=Counter()
for row in sql.execute('select * from buildings order by fid'):
    i=str(int(row['osm_id'])) if row['osm_id'] else ''
    sid=row['feature_id']
    if i:
        if row['osm_type']=='relation':
            t=R[i][1]; g=rel(i)
        else:
            p,t=W[i];g=Polygon(p).buffer(0)
    else:
        geo=row['geom']; skip=8+[0,32,48,48,64][(geo[3]>>1)&7]
        g=transform(local,shapely.from_wkb(geo[skip:])).buffer(0); t={}
    g=max(polys(g),key=lambda a:a.area)
    x,y=g.centroid.coords[0];a=g.area
    nm=keyval(t.get('name',''))
    num=t.get('addr:housenumber','')
    place=keyval(t.get('addr:place',''))
    nt='OSM 名称' if nm else ''
    if not nm and num and place:
        nm=place+num+'号楼';nt='OSM 地址'
    kind=t.get('building','yes'); ak=[]
    if num and not place:ak.append(num+'号楼')
    if kind=='dormitory' and not nm and num and y<-330 and x>600:nm='泰山宿舍区'+num+'号楼';nt='分区与门牌推定'
    if kind=='dormitory' or '公寓' in nm or '宿舍' in nm:cat='学生公寓'
    elif kind=='residential':cat='住宅'
    elif kind=='hospital':cat='医疗'
    elif '饭堂' in nm or i=='205495147':cat='餐饮'
    elif t.get('leisure')=='sports_hall':cat='体育'
    elif kind=='university' or '图书馆' in nm:cat='教学科研'
    else:cat='其他建筑'
    hs='类型估算'
    if i in manual:
        nm,lv,h=manual[i]; nt='校方与地图对照'
        hs='资料层数与形态估算'
        if i=='1492101744':hs='设计资料'
        if i in ['614119172','614119155','205503560','205489317','360701428']:cat='校园地标'
        if i=='360054041':cat='地下交通';hs='示意深度'
    elif t.get('height') or t.get('building:levels'):
        lv=int(t.get('building:levels',5));h=float(t.get('height',lv*3.5))
        hs='OSM 高度' if t.get('height') else 'OSM 层数换算'
    else:
        lv= 1 if a<100 else (6 if cat=='学生公寓' else 5 if cat=='住宅' else 2 if cat in ['餐饮','体育'] else 5 if cat=='教学科研' and a>1100 else 4 if cat=='教学科研' else 2 if a<300 else 3 if a<760 else 5)
        h=round(lv*(3.3 if cat in ['学生公寓','住宅'] else 3.7),1)
        if cat=='体育':h=15
        if i=='205495146':lv,h=6,23
    if not i and a<60:lv,h=1,3.4
    if i=='317102401':lv,h,hs=3,12,'校方层数换算'
    if i=='1492101743':h=15.5
    if i=='360207032':lv,h,hs=1,9,'建筑形态估算'
    if i=='1492101746':lv,h,hs=1,3.75,'体育馆平台示意'
    if nm=='DepartmentofArchitecture':nm='建筑系'
    if nm=='StaffDormitory':nm='职工宿舍'
    if nm in ['第一教学大楼','第二教学大楼','第三教学楼','第四教学大楼','第五教学大楼','第六教学大楼']:ak.extend(['教'+nm[1],'教'+str('〇一二三四五六'.index(nm[1]))])
    if '5号楼 ·' in nm:ak+=['五号楼','校史展览馆','物理天文教室']
    if i=='614119172':ak+=['办公楼','行政大楼']
    d=add('buildings',g,nm,i,cat,sid=sid,levels=lv,height_m=h,height_src=hs,name_src=nt,source=row['dataset'],area_m2=round(a,1),aliases=ak,zone='启林' if x>600 and y>-300 else '泰山' if x>450 and y<-300 else '华山' if x<-1030 else '六一' if -420<x<260 and y>380 else '主区')
    if i:matches[i]=(g,d)
i='4540665445'
g=east_halls.daoxiang_footprint()
assert g.is_valid and not g.is_empty
d=add('buildings',g,'稻香园饭堂',i,'餐饮',sid='osm:node:'+i,aliases=[],zone='启林',source='OSM 地点 · 轮廓推定',area_m2=round(g.area,1))
matches[i]=(g,d)
for i,(nm,lv,h,v,a,e,desc) in FEATURES.items():
    g,d=matches[i]
    d.update(name=nm,levels=lv,height_m=h,height_src='照片和形态估算',name_src='校方与地图对照')
    if i in HALLS:d.update(kind='餐饮',aliases=[nm[:-2],nm[:-2]+'食堂',nm[:-2]+'餐厅'])
for i in ['1492101743','1492101744','1492101745','1492101746']:
    g,d=matches[i]
    if i=='1492101746':d.update(name='综合体育馆 · 树伞广场',kind='体育',name_src='校方与地图对照')
    d['aliases'].extend(['奥冠体育','奥冠'+d['name'].split(' · ')[-1]])
builds=G['buildings']
tree=STRtree([g for g,d in builds])
for i,t in P.items():
    n=keyval(t.get('name',''))
    if not n or not any(v in n for v in ('学院','研究院','图书馆','实验中心','学系','学部','实验室','研究所','学系','讲习','教学动物医院','教师发展中心','印务中心','学中心','社区服务中心')):continue
    p=Point(N[i])
    if not camp.covers(p):continue
    j=tree.nearest(p);g,d=builds[j]
    if g.distance(p)>6 or d['osm_id']=='205503560':continue
    if not d['name'] or d['name_src']=='OSM 地址' and (n.endswith('学院') or n.endswith('中心')):
        if d['name']:d['aliases'].append(d['name'])
        d.update(name=n,name_src='OSM 附近地点匹配',kind='教学科研')
    elif n!=d['name'] and n not in d['aliases']:d['aliases'].append(n)
academic_sites.update(matches)
# 693383712 is explicitly a shelter in greater.osm. Its name remains a hypothesis.
matches['693383712'][1].update(name='稻香草海南亭 · 华瑞亭推定',kind='校园地标',
    levels=1,height_m=5.0,height_src='亭体估算',name_src='校方描述与地图位置推定',aliases=['华瑞亭'])
matches['205495150'][1].update(name='泰山运动场主席台',kind='体育',levels=1,height_m=15.8,height_src='照片和形态估算',name_src='校方与地图对照',aliases=['泰山看台','东区主席台'])
for b,rec in builds:
    if rec['sid'] in {'overture:f87a8ee6-47b4-4da3-be30-27700d3f4617','overture:fbd1057b-2aa3-43d7-baf4-01dfb48addb8'}:
        rec['review']='西侧看台附属轮廓，合并至看台模型'
matches['613936879'][1]['aliases']+=['春晖园','燕山莘园','六一莘园']
for j,(g,d) in enumerate(builds):
    if not d['name']:d.update(name=d['zone']+'建筑 '+str(j+1).zfill(3),name_src='模型编号')
    if d['name'] in ('启林建筑 635','启林建筑 638','启林建筑 639'):
        d['review']='照片显示门前空场，暂不拉伸'
    d['aliases']=' / '.join(dict.fromkeys(d['aliases']))
    counts[d['name_src']]+=1
print('names',counts,Counter(d['height_src'] for g,d in builds))
print('check',[(d['name'],facts(g)) for g,d in builds if d['name_src'].startswith('OSM 附')])
waternames={'205382430':'鄱阳湖 · 西','4273052':'鄱阳湖 · 东','205382433':'昭阳湖','205382434':'行政楼东侧水面','205382432':'宁荫湖 · 东','205382435':'宁荫湖 · 西'}
for i,(p,t) in W.items():
    if len(p)<4 or p[0]!=p[-1] or t.get('building'):continue
    g=Polygon(p).buffer(0)
    if not camp.contains(g.representative_point()):continue
    nat=t.get('natural');lei=t.get('leisure');lu=t.get('landuse');s=t.get('sport','')
    nm=keyval(t.get('name',''))
    if nat=='water' or lei=='swimming_pool':
        add('water',g,waternames.get(i,nm),i,'pool' if lei=='swimming_pool' else 'lake');continue
    k='wood' if nat=='wood' or lu=='forest' else 'grass' if lu in ['grass','meadow'] or lei in ['park','garden'] else 'farmland' if lu in ['orchard','farmyard','farmland'] else 'track' if lei=='track' else 'pitch' if lei=='pitch' else 'plaza' if t.get('amenity')=='parking' or t.get('area')=='yes' and t.get('highway')=='pedestrian' else ''
    if k:add('landscape',g,nm,i,k,sport=s)
add('landscape',rel('12562302'),'树木园','12562302','wood',sport='')
add('water',rel('4273052'),waternames['4273052'],'4273052','lake')
zone=camp.buffer(32,quad_segs=4)
def lines(g):
    if g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    if hasattr(g,'geoms'):return [p for z in g.geoms for p in lines(z)]
    return []
for i,(p,t) in W.items():
    if i=='205482909':
        add('roads',LineString(p),'南门外环岛',i,'tertiary_link',width_m=7.4,bridge=False);continue
    if i in ('871061297','871775482','256585675'):
        add('roads',LineString(p),'启林连接道',i,'residential',width_m=8.0,bridge=False);continue
    k=t.get('highway')
    if not k or k.startswith(('motorway','trunk','construction')) or t.get('tunnel')=='yes' or t.get('area')=='yes':continue
    line=LineString(p)
    if not zone.intersects(line):continue
    wid={'tertiary':9,'primary':10,'residential':8.2,'service':5,'unclassified':7,'living_street':5.4,'footway':2.7,'cycleway':3,'path':2.3,'pedestrian':4,'steps':2.8}.get(k,6)
    try:wid=max(1.5,min(14,float(t.get('width',wid))))
    except:pass
    area=camp if not t.get('bridge') and not t.get('name') in ('岳洲路','汇景北路','蒙古路') else camp.buffer(335 if t.get('name')=='紫荆桥' else 42)
    for gl in lines(line.intersection(area)):
        if gl.length>0.45:add('roads',gl,t.get('name',''),i,k,width_m=wid,bridge=bool(t.get('bridge')))
# point of interest catalogue with map-specific view distance and azimuth
sites=[
('614119172','行政楼',238,13,'2009 年建成的 11 层办公楼，红墙与绿瓦呼应校园早期建筑。南面是一片开阔的草坪。'),
('614119155','5号楼 · 校史馆',171,-76,'三层红砖建筑，向西开口的两翼围合出入口庭院。沿台阶上行，正面是有出檐的柱廊。'),
('205489317','红满堂',108,24,'1958 年建成，2009 年在原址按原貌重建。薄壳屋盖由浅穹顶和一圈连续的小拱壳组成。'),
('614119184','图书馆总馆',245,34,'总馆在行政楼以北、宁荫湖以南。主楼四层，信息楼三层，后座五层。'),
('1492101744','综合体育馆',305,-21,'南门以东，游泳馆、竞赛馆和训练馆由西向东排开。暖金色折面外墙取意于稻穗。'),
('205503560','华南农业博物馆',146,10,'位于红满堂对面的 16 号楼。红砖楼体内有两座天井，平面呈横向的“日”字。'),
('360701428','天文台',122,16,'原国立中山大学天文台。两座圆顶观测室是这座灰色小楼最醒目的特征。'),
('957193796','第五教学大楼',275,22,'启林区教学地标，附近设有图书馆启林分馆。'),
('205495146','第四教学大楼',275,-8,'泰山片区弧形展开的教学楼。相邻钟楼采用示意位置和造型。'),
('614119192','第一教学大楼',165,0,''),('362332924','第二教学大楼',166,0,''),('205503549','第三教学楼',191,0,''),('205485830','第六教学大楼',203,0,''),('205485826','田家炳体育馆',197,0,''),('360207032','华农酸奶文化馆',99,0,'')]
sites=[s for s in sites if s[0] not in FEATURES and s[0]!='1492101744' and s[0] not in academic_sites.DATA]+list(academic_sites.markers(matches))
sites=[(i,n,v,a,des) for i,(n,l,h,v,a,e,des) in FEATURES.items()]+[('1492101744','奥冠 · 综合体育馆',460,156,'沿紫荆路由西向东依次是游泳馆、竞赛馆和训练馆。金色折板幕墙下设步行骑楼，树伞广场位于前两馆之间。')]+sites
marks=[]
for i,n,v,a,story in sites:
    g,d=matches[i];x,y=g.centroid.coords[0];marks.append((i,n,x,y,v,a,d['kind'],story))
for i,n,x,y,v,a,k,story in [
    ('southgate','南门牌坊',-123.78,-653.21,45,4,'校门','茶山牌坊位于综合体育馆西侧。前后两排石柱形成五个开间，柱顶和云板依据不同时期的照片简化。'),
    ('westgate','西南门',-676.47,-594.95,116,20,'校门','邻近地铁五山站，沿主路向北可到洪泽湖和红满堂。'),
    ('clock','泰山钟楼',656,-660,103,46,'地标','教四西侧的高塔，钟盘和塔身比例按照片估算。'),
    ('bull','力耕不息 · 铜牛',-614,-388,12,24,'地标','又名拓荒牛。依据校巴说明和照片机位估放于鄱阳路北侧。校方手册另称北门，须现场确认。'),
    ('bell','钟亭',-1011.84,-208.43,78,20,'地标','绿瓦黄脊的六角亭，位于老建筑群旁。'),
    ('lawn','稻香草海',-485,-415,334,10,'草坪','行政楼南面的草地。以紫荆和黄花风铃木点缀周边步道。'),
    ('poyang','鄱阳湖',-399,-540,299,-12,'湖泊','儒园和儒亭分布在湖畔。'),
    ('ningyin','宁荫湖',-514,168,323,-26,'湖泊','图书馆北面的弯月形湖泊，步道和小桥连通两岸。'),
    ('hongze','洪泽湖',-741,-333,232,23,'湖泊','位于老建筑群南侧，惠泽亭临水而立。'),
    ('zhaoyang','昭阳湖',149,222,244,21,'湖泊','农学院与园艺学院附近的湖泊。地图另有“邵阳湖”的写法。'),
    ('xihu','西湖',-1194,219,229,-16,'湖泊','又称星湖，位于华山宿舍区。'),
    ('arboretum','树木园',223,-360,533,-26,'园林','历经多年培育的植物教学园地。树冠以示意群落表现。'),
    ('nursery','实验苗圃',236,-75,402,15,'园林','树木行列按地图苗圃范围布置。'),
    ('huashan','华山运动场',-1387,157,265,15,'运动场',''),('liuyi','六一区运动场',-293,511,279,-12,'运动场',''),('taishan','泰山区运动场',626,-464,269,15,'运动场',''),('qilin','启林南运动场',1069,60,273,13,'运动场','')]:
    if i=='southgate':x,y=-123.78,-653.21
    marks.append((i,n,x,y,v,a,k,story))
for i,n,x,y,v,a,k,story in marks:
    add('landmarks',Point(x,y),n,i if i.isdigit() else '',k,key=i,description=story,view_m=v,azimuth=a)
import district,garden_icons
for site in (*garden_icons.SITES,nonglin.SITE,trial_farm.SITE):
    add('landmarks',Point(site['x'],site['y']),site['name'],'',site['kind'],key=site['key'],description=site['description'],view_m=site['view_m'],azimuth=site['azimuth'])
for g,d in G['landmarks']:
    if d['key'] in FEATURES:d['pitch']=FEATURES[d['key']][5]
    if d['key'] in academic_sites.DATA:
        r=academic_sites.DATA[d['key']]
        d.update(pitch=r[5],units=r[7],section='教学楼' if d['key'] in academic_sites.COURSES else '院楼')
    if d['key'] in athletics.FIELDS:
        site=athletics.FIELDS[d['key']]
        d.update(name=site[1],azimuth=site[-4],pitch=site[-3],view_m=site[-2],description=site[-1])
    if d['key']=='nonglin':d.update(pitch=11)
    if d['key']=='qilinfield':d.update(pitch=34)
    if d['key']=='360207032':
        d.update(view_m=92,azimuth=12,description='由乙组膳堂改造。三段式庑殿顶下是红砖墙，馆前有六组本草花境和水稻展示田。')
district.extend(G,W,camp,local,lines,ref,add)
for layer in ('landscape','outerland'):
    for g,d in G[layer]:
        if d['osm_id'] in trial_farm.FIELDS:
            d.update(name='启林北试验田' if d['osm_id']=='400487940' else '北侧农田',kind='farmland')
# Model stair axis, continued to the first mapped street. These lines are not surveyed paths.
for name,bid,street,startpt,endpt,direction in [
 ('农学院','400487945','188244797',(45.93,251.1),(56.57,251.27),'东'),
 ('生命科学学院','1005782929','188244769',(156.30,94.99),(155.93,113.80),'北偏西侧')]:
    lane=next(g for g,r in G['roads'] if r['osm_id']==street)
    link=lane.interpolate(lane.project(Point(*endpt)))
    approach=LineString([startpt,endpt,link.coords[0]])
    assert all(not g.intersects(approach) for g,r in G['buildings'] if r['osm_id']!=bid)
    add('entrances',approach,name+'入口',bid,'approach',direction=direction,road_id=street,source='照片与道路推定，非实测')
G['courts']=courts.layout(G)
for key,x,y,t in athletics.frames(G):
    site=athletics.FIELDS[key]
    add('courts',athletics.stand_area(key,x,y,t),site[1]+'看台','205495150' if key=='taishan' else '','stand',sport='stand',source='校方实景及平面图，示意范围')
for g,d in G['landscape']:
    if d['kind']=='track' or d.get('sport')=='soccer':
        G['courts'].append((g,dict(d,sport='track' if d['kind']=='track' else 'soccer',source='OpenStreetMap')))
print('count',[(k,len(ls)) for k,ls in G.items()])
for k,ls in G.items():
    j={'type':'FeatureCollection','name':k,'attribution':'© OpenStreetMap contributors, Overture Maps Foundation. ODbL 1.0','features':[{'type':'Feature','geometry':mapping(transform(world,g)),'properties':d} for g,d in ls]}
    (gis/(k+'.geojson')).write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')),encoding='utf8')
pickle.dump(dict(G),open(base/'gis.pickle','wb'))
