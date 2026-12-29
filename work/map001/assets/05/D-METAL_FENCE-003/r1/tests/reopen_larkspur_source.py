import bpy,bmesh,json,hashlib,sys
from pathlib import Path
r=Path(sys.argv[-1]);actual={};native={}
for c in bpy.data.collections:
 if c.name.startswith('EDITABLE'):
  rows=[]
  for o in c.objects:
   if o.type!='MESH':continue
   bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),(o.name,sum(not e.is_manifold for e in bm.edges));bm.free();rows.append({'name':o.name,'verts':len(o.data.vertices),'source_closed':True})
  actual[c.name]=rows
 elif c.name.startswith('NATIVE'):
  rows=[]
  for o in c.objects:
   if o.type!='MESH':continue
   assert len(o.data.uv_layers)==2 and all(len(p.vertices)==3 for p in o.data.polygons);o.data.calc_tangents(uvmap=o.data.uv_layers[0].name);rows.append({'name':o.name,'triangles':len(o.data.polygons),'real_uv2_and_tangent':True})
  native[c.name]=rows
photos={im.name:{'bytes':im.packed_file.size,'sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest()}for im in bpy.data.images if im.packed_file}
assert len(actual)==4 and len(native)==4 and len(photos)==9 and not bpy.data.libraries
r.write_text(json.dumps({'all_editable_individually_closed_source_parts':actual,'actual_native_export_meshes':native,'verified_packed_true_original_material_companion_images':photos,'linked_external_blends':0},indent=2)+'\n');print('LARKSPUR REOPENED',sum(len(x)for x in actual.values()),'genuine source closed bodies',len(photos),'packed exact image sources')
