import bpy,sys,hashlib,json
from pathlib import Path
o=Path(sys.argv[-1]);records={}
for x in bpy.data.objects:
 if x.type=='MESH':
  assert len(x.data.uv_layers)==2 and all(m.material for m in x.material_slots);x.data.calc_loop_triangles();records[x.name]={'actual_vertices':len(x.data.vertices),'actual_triangles':len(x.data.loop_triangles),'material_count':len(x.data.materials)}
images={i.name:{'bytes':i.packed_file.size,'sha256':hashlib.sha256(bytes(i.packed_file.data)).hexdigest(),'size':list(i.size)}for i in bpy.data.images if i.packed_file}
assert len(records)==24 and len(images)==13;assert images['TEX_URB_Asphalt_Dry_001_HeightSource16.png']['sha256']=='0c673522c950ee4ef34dc472587f2396ffcee02b2fd5ba7e2a0f3d8a7169cab7';assert not bpy.data.libraries
assert sum(n.startswith('WrenwickAlley | Near')for n in records)==7 and sum(n.startswith('WrenwickMatchedAlleyFixture | Near')for n in records)==5
o.write_text(json.dumps({'whole_master_actual_meshes':records,'packed_original_images':images,'all_24_have_two_actual_UV_layers':True,'linked_blends':0},indent=2)+'\n');print('WRENWICK EXACT PACKED',len(records),len(images),'all UV2')
