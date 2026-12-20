from pathlib import Path
__file__=str(Path(__file__).with_name('model.py'))
exec(Path(__file__).read_text(encoding='utf8').split('# Sample a smoothed terrain.')[0])
seen=set();nt=0
for g,d in B:
    i=d['osm_id'];m=Mesh()
    if i in academic_sites.DATA:
        assert any(fn(m,i,g) for fn in (study12.build,study36.build,study45.build,faculty.build)),i
        seen.add(i)
    elif i in ['205491391','205495147','613936879']:
        assert any(fn(m,i,list(g.exterior.coords)) for fn in (east_halls.build,west_halls.build))
    else:continue
    a=np.array(m.v);assert np.isfinite(a).all()
    print(d['name'],len(m.c),a.min(axis=0).round(1),a.max(axis=0).round(1))
    nt+=len(m.c)
assert seen==set(academic_sites.DATA)
print(nt)
