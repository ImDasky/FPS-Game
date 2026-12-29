"""Independently open original and revised actual Blender source; compare all actual mesh arrays and actual material images."""
from pathlib import Path
import sys,hashlib,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def scene(path):
 bpy.ops.wm.open_mainfile(filepath=str(R/path))
 meshes={}
 for q in bpy.data.objects:
  if q.type!='MESH':continue
  m=q.data
  meshes[q.name]=digest({'v':[list(v.co)for v in m.vertices],'f':[list(p.vertices)for p in m.polygons],'uv':{l.name:[list(x.uv)for x in l.data]for l in m.uv_layers},'matrix':[list(a)for a in q.matrix_world],'mat':[x.name for x in m.materials]})
 mats={}
 for q in bpy.data.materials:
  if not q.name.startswith('Brookmere | '):continue
  n=q.node_tree
  mats[q.name]={
   'images':{a.name:{'file':a.image.filepath,'sha256':hashlib.sha256(Path(bpy.path.abspath(a.image.filepath)).read_bytes()).hexdigest(),'color_space':a.image.colorspace_settings.name,'packed':a.image.packed_file is not None}for a in n.nodes if a.type=='TEX_IMAGE'},
   'non_image_nodes':{a.name:{'type':a.type,'inputs':{i.name:str(i.default_value)for i in a.inputs if hasattr(i,'default_value') and not i.is_linked}}for a in n.nodes if a.type!='TEX_IMAGE'},
   'links':sorted([(a.from_node.name,a.from_socket.name,a.to_node.name,a.to_socket.name)for a in n.links])}
 return meshes,mats
a,b=scene('Brookmere_Lane_Original_Editable_R1.blend');c,d=scene('Brookmere_Lane_Actual_CastPaint_R1-1.blend')
assert a==c
changes=[]
for k,m in b.items():
 if k!='Brookmere | cast':assert m==d[k],k
 else:
  assert m['links']==d[k]['links'] and m['non_image_nodes']==d[k]['non_image_nodes']
  for n,q in m['images'].items():
   if q!=d[k]['images'][n]:
    assert q['file'].endswith('Brookmere_WeatheredSatinCast_Registered_Roughness.png')and d[k]['images'][n]['file'].endswith('Brookmere_CastPaint_DirectionalBiasCorrected_Roughness.png')
    changes.append({'before':q,'after':d[k]['images'][n]})
assert len(changes)==1
out={'actual_mesh_object_digests_equal':len(a),'all_actual_mesh_positions_faces_uv_transforms_material_assignments_equal':True,'other_actual_material_graphs_equal':3,'single_actual_cast_roughness_texture_replaced':changes}
(R/'r11-proof/actual-blend-material-only-parity.json').write_text(json.dumps(out,indent=2)+'\n')
print('BROOKMERE_R11_BLENDER_SCOPE',len(a),'actual mesh objects',len(changes),'cast texture changed',flush=True)
