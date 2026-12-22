"""Verify saved Blender coordinates against the supporting triangles. Export map polygons."""
import bpy, sys,json,gzip
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from contact import coordinates,area
import numpy as np
s=bpy.context.scene
rows=json.loads((P/'records/contact.json').read_text())
assert len(rows)==19 and len(set(r['level_mm'] for r in rows))==6
assert sum(o.name.startswith('Paving ') for o in s.objects)==190
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert len([i for i in bpy.data.images if i.packed_file])>=5
def polygons(o):
    a=coordinates(o)
    return a, np.array([list(p.vertices) for p in o.data.polygons])
maps=[]
worst=0
count=0
zeros=0
for r in rows:
    old=s.objects[r['original']]
    new=s.objects['Contact / '+old.name]
    floor=s.objects[r['panel']]
    assert old.hide_render and old.hide_viewport and not new.hide_render and not new.hide_viewport
    a,quads=polygons(old)
    p,ids=polygons(new)
    assert len(quads)==r['old_quads'] and len(ids)==r['triangles']
    assert abs(p[:,2]-r['level_mm']).max()<.00001
    ar=area(p[ids])
    zeros+=int((ar<=0).sum())
    assert abs(ar.sum()-r['new_mm2'])<1
    tree=BVHTree.FromObject(floor,bpy.context.evaluated_depsgraph_get())
    for x,y,z in p[ids].mean(1):
        hit=tree.ray_cast(Vector((x/1000,y/1000,.10)),Vector((0,0,-1)))[0]
        assert hit is not None,(floor.name,x,y)
        worst=max(worst,hit.z*1000-z)
        count+=1
    maps.append([r['level_mm'],a[quads,:2].round(4).tolist(),p[ids,:2].round(4).tolist()])
j=s.objects['Contact / submerged joints']
v,ix=polygons(j)
assert not j.hide_render
for q in v[ix]:
    x,y,_=q.mean(0)
    assert min(abs(x-1200*round(x/1200)),abs(y-1100*round(y/1100)))<.001
for z in np.unique(v[:,2]):
    maps.append([round(z,2),[],v[ix[v[ix[:,0],2]==z],:2].round(4).tolist()])
report=dict(test='Reopened Blender scene',centroid_probes=count,max_above_water_mm=worst,
    collapsed_or_reversed=zeros,wet_seams=len(ix),packed_maps=sum(bool(i.packed_file) for i in bpy.data.images))
print(report)
assert worst<.002 and zeros==0
(P/'records/verified.json').write_text(json.dumps(report,indent=2))
with gzip.open(P/'records/polygons.json.gz','wt') as f:json.dump(maps,f,separators=(',',':'))
