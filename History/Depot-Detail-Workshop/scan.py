"""Freight-A visual coverage inventory. First intersections on a sparse grid, plus manual inclusions."""
import bpy,sys,hashlib,json,collections,math,numpy as np
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene
def mesh_digest(names):
    h=hashlib.sha256()
    for n in sorted(names):
        o=s.objects[n];a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get("co",a)
        h.update(n.encode()+a.tobytes()+np.asarray(o.matrix_world,dtype="f").tobytes())
    return h.hexdigest()
skins=[o.name for o in s.objects if '.skin.' in o.name]
proxies=[o.name for c in s.collection.children if 'Collision proxies' in c.name for o in c.objects]
assert len(skins)==12 and proxies
assert mesh_digest(skins)==s['pre_skin'] and mesh_digest(proxies)==s['pre_query']
with open(bpy.data.filepath,'rb') as f:source=hashlib.file_digest(f,'sha256').hexdigest()
report=dict(scene=source,brick_meshes=len(skins),proxy_meshes=len(proxies),positions_match=True,
    packed_images=sum(1 for im in bpy.data.images if im.packed_file),grid=[144,90],cameras={},owners={})
for o in s.objects:
    if o.hide_render or not o.visible_camera:o.hide_viewport=True
bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
def family(o):
    col=o.users_collection[0].name
    if col.startswith('Study /'):return ['switch','meter','concrete','window','room','reflection'][int(col[8:10])-1]
    n=o.name.lower()
    if '.skin.' in n:return 'masonry'
    for group,words in [
      ('ground','slab|drain|subgrade|road bed|paving|wet stone|lane dash|deck'),
      ('roof','monitor|corrugated|eave|air slot|cooler|roof|shield|housing|extraction|upper casing|coping|lid|drip fold'),
      ('signs','lettering|border|enamel plate|placard|standoff'),
      ('barriers','safety post|reflector|post cap|base flange|pier guard|anchor'),
      ('services','cable|spot|switch|collar|hopper|pole|conduit|feed|utility|elbow|clamp|carrier|bracket|cleat|scupper|pipe|power line|downspout|flex|nut|hex'),
      ('upper glass','wired glass|mullion|transom'),
      ('office trim','desk.window|desk.lintel|cast sill|desk.drip'),
      ('lights','light spine|lens|cage|interior strip'),
      ('interior','tunnel|truss|cargo|runner|steel band|console|corner strap|ceiling|back wall|label'),
      ('lining','core|lip|cap|washer|fasten|stud|head|boot|seal|rivet|port|tread|joint|sill|threshold|screw|flashing|face|guard|pack|infill|rear|.rub|plug|edge|base.'),
      ('context','locker|tie|neighbor|adjoining|shed|distant|ribs|rolling steel|strake|side junction|fascia')]:
        if any(w in n for w in words.split('|')):return group
    return 'inspect individually'
for n in ['QC switch','QC grip','QC meter','QC office','View / eye','View / yard','View / other','View / turn']:
    cam=s.objects[n];w=cam.matrix_world;start=w.translation
    F=cam.data.view_frame(scene=s);xl=min(v.x for v in F);xr=max(v.x for v in F);yl=min(v.y for v in F);yr=max(v.y for v in F)
    buckets=collections.Counter()
    for j in range(90):
        for i in range(144):
            local=Vector((xl+(xr-xl)*(i+.5)/144,yl+(yr-yl)*(j+.5)/90,F[0].z))
            yes,pt,no,ind,o,M=s.ray_cast(g,start,(w.to_3x3()@local).normalized(),distance=80)
            if not yes:buckets['background']+=1;continue
            label=family(o);buckets[label]+=1
            group=report['owners'].setdefault(label,dict())
            group[o.name]=group.get(o.name,0)+1
    report['cameras'][n]=dict(buckets.most_common())
print('Scanned',len(report['owners']),'groups',report['packed_images'],'maps')
(P/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
