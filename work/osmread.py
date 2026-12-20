from pathlib import Path
import xml.etree.ElementTree as ET
from collections import Counter
from shapely.geometry import Point, LineString, Polygon, MultiPolygon,GeometryCollection
from shapely.ops import unary_union,polygonize
import shapely
from pyproj import Transformer
base=Path(__file__).resolve().parent
source=ET.parse(base/'greater.osm')
proj=Transformer.from_crs(4326,32649,always_xy=True)
unproj=Transformer.from_crs(32649,4326,always_xy=True)
X,Y=map(round,proj.transform(113.353,23.161))
def xy(a,b):
    x,y=proj.transform(float(a),float(b))
    return (round(x-X,2),round(y-Y,2))
def tags(a):return {t.get('k'):t.get('v') for t in a.findall('tag')}
N={a.get('id'):xy(a.get('lon'),a.get('lat')) for a in source.findall('node')}
P={a.get('id'):tags(a) for a in source.findall('node') if len(a)}
W={a.get('id'):([N[x.get('ref')] for x in a.findall('nd')],tags(a)) for a in source.findall('way')}
R={a.get('id'):([(x.get('role'),x.get('ref')) for x in a.findall('member') if x.get('type')=='way'],tags(a)) for a in source.findall('relation')}
def rel(i):
    m,t=R[i]
    def get(k):
        return unary_union(list(polygonize([LineString(W[j][0]) for role,j in m if role==k and j in W])))
    return get('outer').difference(get('inner')).buffer(0)
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [p for a in g.geoms for p in polys(a)]
    return []
def facts(g):return ' '.join(str(round(n)) for n in [g.centroid.x,g.centroid.y,g.area])
camp=rel("12384400")
if __name__=='__main__':
    print(source.getroot().attrib,X,Y)
    print(R["12384400"])
    print("missing:",[j for role,j in R['12384400'][0] if j not in W])
    print(camp.bounds, [(p.bounds,round(p.area)) for p in polys(camp)])
    print('rels')
    for i,(m,t) in R.items():
        if t.get('type')=='multipolygon' and rel(i).intersects(camp) and (t.get('building') or t.get('name') or t.get('natural')):
            print(i,facts(rel(i)),t.get('name'),t.get('building'),t.get('addr:housenumber'),t.get('natural'))
    for i,(p,t) in W.items():
        g=Polygon(p).buffer(0) if len(p)>3 and p[0]==p[-1] else LineString(p)
        if camp.covers(g.centroid) and (t.get('name') or (t.get('natural')=='water' or t.get('leisure')=='track')) and not t.get('highway'):
            print(i,facts(g),t.get('name'),t.get('building','-'),t.get('building:levels','-'),t.get('natural',''),t.get('leisure',''))
    for i,t in P.items():
        if camp.buffer(20).covers(Point(N[i])) and t.get('name') and not t.get('highway'):
            print('n'+i,N[i],t.get('name'))
