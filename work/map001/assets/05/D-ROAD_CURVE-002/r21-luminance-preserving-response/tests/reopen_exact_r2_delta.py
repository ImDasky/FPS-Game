"""Independent reopened actual R2 source; source SHA, actual vertex/topology/UV/normals/transforms and every changed material parameter and original external photo bytes."""
from pathlib import Path
import sys,json,hashlib,bpy,numpy as np
r=Path(sys.argv[sys.argv.index('--')+1]);source=Path(bpy.data.filepath);proof=json.loads((r/'evidence/actual-editable-R2-source-proof.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest()==proof['whole_R2_actual_editable_sha256']
geo={}
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 m=ob.data;m.calc_loop_triangles();h=hashlib.sha256()
 for coll,key,dim,dt in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'loop_start',1,np.int32),(m.polygons,'loop_total',1,np.int32),(m.polygons,'material_index',1,np.int32),(m.loop_triangles,'vertices',3,np.int32)]:
  a=np.zeros(len(coll)*dim,dtype=dt);coll.foreach_get(key,a);h.update(a.tobytes())
 for uv in m.uv_layers:
  h.update(uv.name.encode());a=np.zeros(len(uv.data)*2,dtype=np.float32);uv.data.foreach_get('uv',a);h.update(a.tobytes())
 a=np.zeros(len(m.corner_normals)*3,dtype=np.float32);m.corner_normals.foreach_get('vector',a);h.update(a.tobytes());h.update(np.array(ob.matrix_world,dtype=np.float64).tobytes());geo[ob.name]={'sha256':h.hexdigest(),'triangles':len(m.loop_triangles),'uv_layer_count':len(m.uv_layers)}
assert geo==proof['actual_original_geometry_topology_UV_normals_and_transforms_identical']
for n,h in proof['exact_external_original_photo_hashes'].items():
 im=bpy.data.images.get(n);assert im and im.filepath_raw=='//textures/'+n and not im.packed_file
 p=source.parent/'textures'/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==h;im.reload();assert min(im.size)>0
mat={}
for role,q in proof['actual_material_parameter_changes'].items():
 m=bpy.data.materials['Map001 '+role];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');nu=next(n for n in nt.nodes if n.type=='NORMAL_MAP');c=list(bs.inputs['Base Color'].links[0].from_node.inputs[2].default_value)[:3]
 assert c==q['actual_linear_color_multipliers'] and nu.inputs['Strength'].default_value==q['actual_original_normal_scale'] and bs.inputs['Specular IOR Level'].default_value==q['actual_specular'];mat[role]=q
receipt={'reopened_whole_actual_source_sha256':proof['whole_R2_actual_editable_sha256'],'actual_geometry_roles':len(geo),'all_original_exact_photo_resources_reloaded':len(proof['exact_external_original_photo_hashes']),'actual_material_parameter_roles':len(mat),'actual_geometry_topology_UV_normals_source_signature_equal_retained_R1':True}
out=Path(sys.argv[sys.argv.index('--')+2]);out.write_text(json.dumps(receipt,indent=2)+'\n');print('ACTUAL REOPENED EXACT R2',receipt)
