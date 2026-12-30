"""Original fictional merchant words as editable closed native raised geometry. Actual installed licensed DejaVu outlines. Blender source geometry only, no render, no external font binary distribution."""
import bpy,bmesh,os,json,hashlib,collections
from pathlib import Path
fontpath=Path(os.environ['SIGN_FONT_SOURCE']);raw=fontpath.read_bytes();assert hashlib.sha256(raw).hexdigest()=='21f02ebcea75529d3ed9d26e089cd1b9c59a4b784119ba3a96e9bc83cf755ec7';font=bpy.data.fonts.load(str(fontpath))
out={}
for tier in ['Near','Far']:
 out[tier]={}
 for word in ['MERE','BAKES','FRESH','LOAVES']:
  c=bpy.data.curves.new('Original_'+word,type='FONT');c.body=word;c.font=font;c.size=1.;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.020;c.bevel_depth=.004 if tier=='Near'else .001;c.bevel_resolution=0;c.resolution_u=3 if tier=='Near'else 2;c.fill_mode='BOTH'
  ob=bpy.data.objects.new(word+'_'+tier,c);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
  bpy.ops.object.convert(target='MESH');mesh=ob.data;bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
  bmesh.ops.dissolve_limit(bm,angle_limit=0.00001,use_dissolve_boundaries=False,verts=list(bm.verts),edges=list(bm.edges),delimit={'NORMAL'});bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY');bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update();bm.faces.ensure_lookup_table()
  v=[[float(q.co.x),float(q.co.y),float(q.co.z)]for q in bm.verts];f=[[q.index for q in face.verts]for face in bm.faces];bad=[e for e in bm.edges if not e.is_manifold];zero=[f for f in bm.faces if f.calc_area()<=1e-10];assert not zero,(word,tier,len(zero))
  # Individual glyph shells may have true holes (Euler 0) by original letter shape; every edge still must be manifold.
  e2=collections.defaultdict(list);adj=collections.defaultdict(set)
  for t in f:
   for a,b in zip(t,t[1:]+t[:1]):e2[tuple(sorted((a,b)))].append(a<b);adj[a].add(b);adj[b].add(a)
  assert all(len(t)==3 and len(set(t))==3 for t in f) and not bad and all(len(a)==2 and a[0]!=a[1]for a in e2.values()),(word,tier,len(bad))
  remaining=set(adj);components=[]
  while remaining:
   first=remaining.pop();stack=[first];seen={first}
   while stack:
    a=stack.pop()
    for b in adj[a]:
     if b not in seen:seen.add(b);remaining.discard(b);stack.append(b)
   components.append(sorted(seen))
  assert len(components)==len(word),(word,tier,len(components))
  out[tier][word]={'vertices':v,'triangles':f,'actual_closed_oriented_edges':len(e2),'actual_letter_component_vertex_groups':components,'actual_component_count':len(components)}
  bm.free();bpy.data.objects.remove(ob,do_unlink=True)
p=Path(os.environ['SIGN_FONT_GEOMETRY']);p.write_text(json.dumps({'scope':'Actual original fictional merchant outline typography as closed physical source geometry; installed licensed font no binary redistribution, no render.','font_sha256':hashlib.sha256(raw).hexdigest(),'word_meshes':out},separators=(',',':'))+'\n')
print('Actual original font geometry',[(tier,[(word,len(q['vertices']),len(q['triangles']),q['actual_component_count'])for word,q in v.items()])for tier,v in out.items()])
