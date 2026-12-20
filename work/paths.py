"""Build an undirected campus walking network using only shared OSM node IDs."""
from osmread import *
from collections import defaultdict
from itertools import pairwise
import json
import math
import networkx as nx

WALK = {'footway', 'steps', 'path', 'pedestrian', 'cycleway', 'track', 'service',
        'living_street', 'residential', 'unclassified', 'tertiary', 'tertiary_link',
        'secondary', 'secondary_link'}
# Two existing Zijing Bridge ways and the three links to Qilin via the underpass.
LINKS = {'188244779','853584765','871061297','871775482','256585675'}
ENDPOINTS = {
    '行政楼': (-487, -314), '泰山教学楼': (736, -711), '启林': (717, 275),
    '五号楼': (-908, -146), '南门': (-124, -653)
}
def allowed(t):
    return t.get('foot', t.get('access', 'yes')) in {'yes', 'permissive', 'designated', 'official'}

def walkable(t):
    kind = t.get('highway')
    if kind not in WALK or not allowed(t) or t.get('area') == 'yes':
        return False
    if t.get('motorroad') == 'yes' or t.get('oneway:foot') in ('yes', '-1'):
        return False
    if not t.get('foot') and (kind == 'cycleway' or t.get('sidewalk') == 'no'):
        return False
    return True

def graph():
    limit = camp.buffer(10)
    shapely.prepare(limit)
    shapely.prepare(camp)
    near = {i for i, n in N.items() if limit.covers(Point(n))}
    inside = {i for i in near if camp.covers(Point(N[i]))}
    blocked = {i for i,t in P.items() if not allowed(t)
               or t.get('barrier') in {'wall','fence','rock','pillar','block'}}
    g = nx.Graph()
    gates = defaultdict(list)
    for way in source.findall('way'):
        wid = way.get('id')
        if not walkable(W[wid][1]):
            continue
        for a,b in pairwise(nd.get('ref') for nd in way.findall('nd')):
            if N[a] == N[b] or (wid not in LINKS and (a not in near or b not in near)):
                continue
            attrs = dict(wid=wid, length=math.dist(N[a],N[b]))
            if a in blocked or b in blocked:
                if b in blocked:
                    a,b = b,a
                # An approach to a restricted campus gate can end at it, never pass through.
                if b in inside and b not in blocked and P[a].get('access') == 'permit':
                    gates[a].append((b, attrs))
                continue
            g.add_edge(a,b,**attrs)
    for gate, links in gates.items():
        if len(links) == 1:
            b,attrs = links[0]
            g.add_edge(gate,b,**attrs)
    assert all(g.degree(n) <= 1 for n in blocked & set(g))
    print('Candidate graph component sizes', sorted(map(len, nx.connected_components(g)),reverse=True)[:10])
    g = g.subgraph(max(nx.connected_components(g),key=len)).copy()
    assert LINKS.issubset({d['wid'] for _,_,d in g.edges(data=True)})
    return g

def densify(g):
    # Interpolate along original segments, without connecting crossings.
    assert len({N[i] for i in g}) == len(g), 'Projected node collision'
    h = nx.Graph()
    h.add_nodes_from(N[i] for i in g)
    for i,j,attrs in g.edges(data=True):
        a,b = N[i],N[j]
        n = math.ceil(attrs['length']/15)
        prev = a
        for k in range(1,n+1):
            p = b if k == n else tuple(round(a[d]+(b[d]-a[d])*k/n,3) for d in range(2))
            if k < n:
                assert p not in h, 'Synthetic junction'
            d = math.dist(prev,p)
            assert 0 < d < 25
            h.add_edge(prev,p,length=d,wid=attrs['wid'])
            prev = p
    assert nx.is_connected(h)
    return h

def report(h):
    print('Nodes',len(h),'Edges',h.size(),'Max edge',max(a['length'] for _,_,a in h.edges(data=True)))
    s = min(h,key=lambda p: math.dist(p,ENDPOINTS['行政楼']))
    for name,xy in ENDPOINTS.items():
        t = min(h,key=lambda p: math.dist(p,xy))
        cost, path = nx.single_source_dijkstra(h,s,t,weight='length')
        road_ids = list(dict.fromkeys(h[a][b]['wid'] for a,b in pairwise(path)))
        labels = [W[i][1]['name'] for i in road_ids if W[i][1].get('name')]
        print(name,'nearest',t,'offset',round(math.dist(t,xy),1),'distance',round(cost,1),
              list(dict.fromkeys(labels)))
        outside = [i for i in road_ids if LineString(W[i][0]).difference(camp).length > 5]
        if outside:
            print('Beyond campus',[(i,W[i][1].get('name'),W[i][1].get('highway')) for i in outside])

if __name__ == '__main__':
    h = densify(graph())
    report(h)
    edges = sorted([*min(a,b),*max(a,b)] for a,b in h.edges())
    (base/'paths.json').write_text(json.dumps(edges,separators=(',',':')),encoding='utf-8')
