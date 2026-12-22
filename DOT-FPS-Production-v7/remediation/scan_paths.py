"""Extract conservative world bounds from the evaluated, visible bay geometry."""
import hashlib, json, sys
from pathlib import Path
import bpy
from mathutils import Vector
P = Path(__file__).resolve().parent
with open(bpy.data.filepath,'rb') as f:
    source = hashlib.file_digest(f,'sha256').hexdigest()
layout = json.loads((P/'kit/lab/data/A.json').read_text())
s = bpy.context.scene
if s['layout'] != 'A':
    raise ValueError('The corridor study requires layout A')
g = bpy.context.evaluated_depsgraph_get()
bays = {}
for p in layout['rows']:
    if p['kind'] != 'gate':
        continue
    l, _, r, h = p['clear']
    bays[p['id']] = dict(x=[p['start'][0]+l, p['start'][0]+r], height=h, boxes=[])
# Include all directly visible meshes, curves and lettering in the same scope as inventory.py.
for o in sorted(s.objects, key=lambda x:x.name):
    if o.type not in {'MESH','FONT','CURVE'} or o.hide_render or not o.visible_camera:
        continue
    if all(c.hide_render for c in o.users_collection):
        continue
    ob = o.evaluated_get(g)
    pts = [ob.matrix_world @ Vector(co) * 1000 for co in ob.bound_box]
    (a,b),(c,d),(e,f) = [(round(min(axis),3),round(max(axis),3)) for axis in zip(*pts)]
    if d < -1500 or c > 5500 or f < 20 or e > 1800:
        continue
    for bay in bays.values():
        l,r = bay['x']
        if a <= r+1 and b >= l-1:
            bay['boxes'].append([o.name,a,b,c,d,e,f])
out = dict(scene=source, units='mm', y=[-1500,5500], z=[20,1800], bays=bays)
Path(sys.argv[-1]).write_text(json.dumps(out,indent=1))
for name,b in bays.items():
    print(name,b['x'],len(b['boxes']))
