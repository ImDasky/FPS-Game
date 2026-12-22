"""Blender 4.3 object and surface census. Deliberately independent of camera hit tests."""
import bpy,numpy as np,sys,json,hashlib,collections,re
from pathlib import Path
s=bpy.context.scene
def family(o):
    col=o.users_collection[0].name
    if col.startswith('Remedy / '):return re.sub(r'\.[0-9]+$', '', col.split(' / ')[1])
    if col.startswith('Window /'):return ['office trim','window','window','signs','upper glass'][int(col[9:11])-1]
    if col.startswith('Study /'):return ['switch','meter','concrete','window','room','reflection'][int(col[8:10])-1]
    n=o.name.lower()
    if '.skin.' in n:return 'masonry'
    if re.search(r"^(freight|service)\.([lrh]\.(back|boot)|mouth)",n):return 'lining'
    if re.search(r"^desk\.(enamel door|inspection slot|meter cupboard|serial|slot|flex)",n):return 'meter'
    if re.search(r"^freight\.(enamel|isolator|latch|plate|selector)",n):return 'switch'
    if n.startswith('profile / edge'):return 'roof' 
    for k,words in [
    ('structure','backing.|footing'),('services','service rail|stanchion'),
    ('vents','vent|grille|louvre'),('concrete','pier.00|^pier$'),
    ('lining','arrise|weld'),('context','^beam|locker|tie|neighbor|adjoining|shed|distant|^ribs|rolling steel|strake|side junction|fascia'),
    ('ground','slab|drain|subgrade|road bed|paving|wet stone|lane dash|deck'),
    ('roof','monitor|corrugated|eave|air slot|cooler|roof|shield|housing|extraction|upper casing|coping|lid|drip fold'),
    ('signs','lettering|border|enamel plate|placard|standoff'),
    ('barriers','safety post|reflector|post cap|base flange|pier guard|anchor'),
    ('lights','light spine|lens|cage|interior strip'),
    ('interior','tunnel|truss|cargo|runner|steel band|console|corner strap|ceiling|back wall|label'),
    ('services','cable|spot|switch|collar|hopper|pole|conduit|feed|utility|elbow|clamp|carrier|bracket|cleat|scupper|pipe|power line|downspout|flex|nut|hex|boot$|^desk.box'),
    ('upper glass','^wired glass|^mullion|^transom'),
    ('window','desk.wired|desk.mullion|desk.transom|office dark'),
    ('office trim','desk.window|desk.lintel|cast sill|desk.drip'),
    ('lining','core|lip|cap|washer|fasten|stud|head|boot|seal|rivet|port|tread|joint|sill|threshold|screw|flashing|face|guard|pack|infill|rear|.rub|plug|edge|base.'),
    ('interior','wired glass|mullion|transom')]:
        if re.search(words,n):return k
    return 'unrouted'
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def sig(slot):
    try:return [round(float(v),7) for v in slot.default_value]
    except Exception:return str(getattr(slot,'default_value',None))
images={im.name:hashlib.sha256(im.packed_file.data).hexdigest() if im.packed_file else None for im in bpy.data.images if im.type=='IMAGE'}
surface={}
def material(m):
    if m.name in surface:return surface[m.name]
    tree=m.node_tree;rows=[];deps=[];types=[]
    if tree:
        for n in tree.nodes:
            types.append(n.type);im=getattr(n,'image',None)
            nodespec=[n.type,n.name,[sig(i) for i in n.inputs],[(k,str(getattr(n,k))) for k in ('operation','blend_type','interpolation','extension','distribution','noise_dimensions') if hasattr(n,k)]]
            if im:deps.append(im.name);nodespec.extend([images.get(im.name),im.colorspace_settings.name])
            if hasattr(n,'color_ramp'):nodespec.append([(v.position,list(v.color)) for v in n.color_ramp.elements])
            rows.append(nodespec)
        rows.append(sorted([(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in tree.links]))
    else:rows.append(list(m.diffuse_color))
    kind='mapped' if deps else ('noise' if 'TEX_NOISE' in types else ('flat' if len(types)<=2 else 'other'))
    r=dict(shader=digest(rows),images=deps,kind=kind)
    surface[m.name]=r;return r
def buf(h,seq,prop,n,dtype):
    a=np.empty(len(seq)*n,dtype);seq.foreach_get(prop,a);h.update(a.tobytes())
rows={}
for o in sorted(s.objects,key=lambda o:o.name):
    if o.type not in ['MESH','FONT','CURVE'] or o.hide_render or all(c.hide_render for c in o.users_collection):continue
    h=hashlib.sha256();t=hashlib.sha256();d=o.data
    if o.type=='MESH':
        buf(h,d.vertices,'co',3,'f');buf(h,d.loops,'vertex_index',1,'i');buf(h,d.polygons,'loop_start',1,'i')
        buf(t,d.polygons,'material_index',1,'i')
        for layer in d.uv_layers:buf(t,layer.data,'uv',2,'f')
    elif o.type=='FONT':h.update(str([d.body,d.size,d.extrude,d.bevel_depth,d.space_character]).encode())
    else:h.update(d.name.encode())
    for mod in o.modifiers:h.update(str((mod.type,getattr(mod,'width',0),getattr(mod,'segments',0))).encode())
    mats=[m.name for m in d.materials if m];recs=[material(m) for m in d.materials if m]
    kinds=sorted(set(r['kind'] for r in recs))
    rows[o.name]=dict(family=family(o),collection=o.users_collection[0].name,shape=h.hexdigest(),placement=digest(np.round(np.asarray(o.matrix_world),6).tolist()),finish=digest([t.hexdigest()]+[r['shader'] for r in recs]),materials=mats,kinds=kinds,profile=o.get('profile',''),sheet=o.get('sheet_mapping',''),uv=len(d.uv_layers) if o.type=='MESH' else 0,role='direct' if o.visible_camera else 'secondary')
def control(names):
    h=hashlib.sha256()
    for n in sorted(names):
        o=s.objects[n];h.update(n.encode());buf(h,o.data.vertices,'co',3,'f');h.update(np.asarray(o.matrix_world,dtype='f').tobytes())
    return h.hexdigest()
skins=[o.name for o in s.objects if '.skin.' in o.name]
proxies=[o.name for c in s.collection.children if 'Collision proxies' in c.name for o in c.objects]
with open(bpy.data.filepath,'rb') as f:scene=hashlib.file_digest(f,'sha256').hexdigest()
out=dict(scene=scene,records=rows,materials=surface,images=images,controls=[len(skins),control(skins),len(proxies),control(proxies)])
Path(sys.argv[-1]).write_text(json.dumps(out,indent=1,ensure_ascii=False))
print('Inventory',len(rows),len(surface),collections.Counter(r['family'] for r in rows.values()))
