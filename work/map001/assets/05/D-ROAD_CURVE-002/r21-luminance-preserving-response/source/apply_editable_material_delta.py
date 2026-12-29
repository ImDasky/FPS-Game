"""Actual editable source-only material edit, original verified R1 source, both original near/far geometry and external photo dependencies unchanged."""
from pathlib import Path
import bpy,hashlib,json,sys,numpy as np
r,out=map(Path,sys.argv[sys.argv.index('--')+1:]);source=Path(bpy.data.filepath);profile=json.loads((r/'source/material-profile.json').read_text());expect='613f6cb80ed65646bb5cc885befdf146fdc285d710a9a3b5d2545db15359aa26'
assert hashlib.sha256(source.read_bytes()).hexdigest()==expect
def geometry_sig():
 ret={}
 for ob in bpy.data.objects:
  if ob.type!='MESH':continue
  m=ob.data;m.calc_loop_triangles();h=hashlib.sha256()
  # Vertex positions, actual topology, winding, loop vertex IDs, polygon surface slots and all UVs.
  for coll,key,dim,dt in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'loop_start',1,np.int32),(m.polygons,'loop_total',1,np.int32),(m.polygons,'material_index',1,np.int32),(m.loop_triangles,'vertices',3,np.int32)]:
   a=np.zeros(len(coll)*dim,dtype=dt);coll.foreach_get(key,a);h.update(a.tobytes())
  for uv in m.uv_layers:
   h.update(uv.name.encode());a=np.zeros(len(uv.data)*2,dtype=np.float32);uv.data.foreach_get('uv',a);h.update(a.tobytes())
  a=np.zeros(len(m.corner_normals)*3,dtype=np.float32);m.corner_normals.foreach_get('vector',a);h.update(a.tobytes());h.update(np.array(ob.matrix_world,dtype=np.float64).tobytes())
  ret[ob.name]={'sha256':h.hexdigest(),'triangles':len(m.loop_triangles),'uv_layer_count':len(m.uv_layers)}
 return ret
def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
geometry=geometry_sig();assert len(geometry)==10
pins={}
for im in bpy.data.images:
 if im.filepath_raw.startswith('//textures/') and not im.packed_file:
  pp=source.parent/'textures'/im.name;assert pp.is_file();pins[im.name]=hashlib.sha256(pp.read_bytes()).hexdigest()
assert len(pins)==13
for role,q in profile['states']['R2'].items():
 mat=bpy.data.materials['Map001 '+role];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');col=bs.inputs['Base Color'];prev=col.links[0].from_node
 if prev.type=='MIX_RGB':
  mul=prev
 else:
  old=col.links[0].from_socket;mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.0;nt.links.new(old,mul.inputs[1]);nt.links.new(mul.outputs[0],col)
 mul.label='R2 original photo color balance (native sRGB tint converted to linear)'
 mul.inputs[2].default_value=(*[linear(x)for x in q['albedo_color']],1)
 norm=next(x for x in nt.nodes if x.type=='NORMAL_MAP');norm.inputs['Strength'].default_value=q['normal_scale'];bs.inputs['Specular IOR Level'].default_value=q['metallic_specular']
 # Roughness original map path and exact projection unchanged; scalar is still one.
 assert q['roughness']==1
assert geometry_sig()==geometry
out.parent.mkdir(parents=True,exist_ok=True)
for im in bpy.data.images:
 if im.name in pins:
  p=out.parent/'textures'/im.name;assert hashlib.sha256(p.read_bytes()).hexdigest()==pins[im.name];im.filepath_raw='//textures/'+im.name
bpy.data.texts.new('R2 local material delta').write(json.dumps(profile,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=False,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(out.resolve()));assert geometry_sig()==geometry
actual={}
for role,q in profile['states']['R2'].items():
 mat=bpy.data.materials['Map001 '+role];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');node=bs.inputs['Base Color'].links[0].from_node;normal=next(n for n in nt.nodes if n.type=='NORMAL_MAP');v=list(node.inputs[2].default_value)[:3]
 assert max(abs(a-linear(b))for a,b in zip(v,q['albedo_color']))<1e-6 and abs(normal.inputs['Strength'].default_value-q['normal_scale'])<1e-6 and abs(bs.inputs['Specular IOR Level'].default_value-q['metallic_specular'])<1e-6;actual[role]={'actual_linear_color_multipliers':v,'actual_original_normal_scale':normal.inputs['Strength'].default_value,'actual_specular':bs.inputs['Specular IOR Level'].default_value}
for im in bpy.data.images:
 if im.name in pins:im.reload();assert im.size[0]>0 and hashlib.sha256((out.parent/'textures'/im.name).read_bytes()).hexdigest()==pins[im.name]
rep={'whole_original_R1_source_sha256':expect,'whole_R2_actual_editable_bytes':out.stat().st_size,'whole_R2_actual_editable_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'actual_original_geometry_topology_UV_normals_and_transforms_identical':geometry,'actual_material_parameter_changes':actual,'exact_external_original_photo_hashes':pins,'original_geometry_changed':False}
(r/'evidence/actual-editable-R2-source-proof.json').write_text(json.dumps(rep,indent=2)+'\n');print('REAL R2 BLENDER',out.stat().st_size,rep['whole_R2_actual_editable_sha256'],len(geometry))
