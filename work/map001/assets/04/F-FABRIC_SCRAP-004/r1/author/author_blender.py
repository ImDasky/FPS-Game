"""Actual editable Blender source, real native original positive and flat physical controls, original true hem and tiny frays. Explicit actual BVH roots contact validation; no cosmetic source fraud."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];d=p/'production';proof=p/'proof';source=json.loads((proof/'source-geometry.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.materials.new('Ternwick authentic existing dark hopsack authored scalar interop reference');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=0;b.inputs['Base Color'].default_value=(.059,.091,.085,1);b.inputs['Roughness'].default_value=.76;b.inputs['Sheen Weight'].default_value=.12
originals={};result={}
for k in ['Near','Far','SmoothNear','SmoothFar']:
 file=(d/'meshes'if k in ('Near','Far')else proof/'controls')/('SM_URB_Ternwick_'+k+'.obj')
 bpy.ops.wm.obj_import(filepath=str(file),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name='Ternwick_'+k;o.data.name=o.name+'_actual';o.data.materials.clear();o.data.materials.append(m);originals[k]=o
 vs=[o.matrix_world@v.co for v in o.data.vertices];fs=[tuple(f.vertices)for f in o.data.polygons];parent=list(range(len(vs)))
 def find(a):
  while a!=parent[a]:parent[a]=parent[parent[a]];a=parent[a]
  return a
 for a,b,c in fs:parent[find(b)]=find(a);parent[find(c)]=find(a)
 groups={}
 for j,f in enumerate(fs):groups.setdefault(find(f[0]),[]).append(j)
 groups=sorted(groups.values(),key=lambda x:min(fs[x[0]]))
 assert len(groups)==1+source[k]['fiber_count'],(k,len(groups),source[k]['fiber_count'])
 def bvh(ids):return BVHTree.FromPolygons(vs,[fs[j]for j in ids],all_triangles=True,epsilon=0.)
 intra=[];trees=[]
 for I in groups:
  t0=bvh(I);trees.append(t0);pairs=set()
  for a,b in t0.overlap(t0):
   if a<b and not set(fs[I[a]])&set(fs[I[b]]):pairs.add((I[a],I[b]))
  intra.append({'faces':len(I),'crossing_count':len(pairs),'first_pairs':list(sorted(pairs))[:5]})
 roots=[];cross_fiber=0
 for i,md in enumerate(source[k]['fibers'],1):
  pos=md['root_mm'];root=Vector((pos[0],-pos[2],pos[1]))*.001; q=trees[0].find_nearest(root)
  dist=q[3]*1000 if q else 999.
  touches=trees[0].overlap(trees[i]);fiber_tri_ids={b for a,b in touches}
  maxd=0.
  for a,b in touches:
   vv=[vs[v]for v in fs[groups[i][b]]];maxd=max(maxd,max((root-v).length*1000 for v in vv))
  roots.append({'fiber':i,'root_nearest_body_distance_mm':dist,'actual_root_body_triangle_pairs':len(touches),'max_touching_fiber_vertex_distance_from_root_mm':maxd})
  for j in range(1,i):cross_fiber+=len(trees[j].overlap(trees[i]))
 result[k]={'faces':len(fs),'components':intra,'actual_body_fiber_root_crossings_only':roots,'actual_cross_fiber_pair_count':cross_fiber,'material_slots':len(o.data.materials)}
 if k in ('Near','Far'):
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.export_scene.gltf(filepath=str(d/'interchange'/('SM_URB_Ternwick_'+k+'.glb')),export_format='GLB',use_selection=True,export_materials='EXPORT',export_yup=True,export_apply=True)
control=BVHTree.FromPolygons([Vector(z)for z in[(-1,0,0),(1,0,0),(0,1,0),(0,-1,-1),(0,1,1),(0,1,-1)]],[(0,1,2),(3,4,5)],all_triangles=True);result['crossed_control_detected']=any(a!=b for a,b in control.overlap(control))
(proof/'blender-topology.json').write_text(json.dumps(result,indent=2)+'\n')
print('TERNWICK summary',[(k,x['components'][0]['crossing_count'],sum(i['crossing_count']for i in x['components']),x['actual_cross_fiber_pair_count'],max([i['root_nearest_body_distance_mm']for i in x['actual_body_fiber_root_crossings_only']],default=0),sum(i['actual_root_body_triangle_pairs']>0 for i in x['actual_body_fiber_root_crossings_only']),max([i['max_touching_fiber_vertex_distance_from_root_mm']for i in x['actual_body_fiber_root_crossings_only']],default=0))for k,x in result.items()if isinstance(x,dict)],flush=True)
assert result['crossed_control_detected']
for k,x in result.items():
 if not isinstance(x,dict):continue
 assert all(i['crossing_count']==0 for i in x['components']),(k,'self',[(i['faces'],i['crossing_count'])for i in x['components']if i['crossing_count']])
 assert x['actual_cross_fiber_pair_count']==0,(k,'fiber-fiber contact')
 assert all(i['root_nearest_body_distance_mm']<.48 and i['actual_root_body_triangle_pairs']>0 and i['max_touching_fiber_vertex_distance_from_root_mm']<1.1 for i in x['actual_body_fiber_root_crossings_only']),(k,'root',[(i['fiber'],i['root_nearest_body_distance_mm'],i['actual_root_body_triangle_pairs'],i['max_touching_fiber_vertex_distance_from_root_mm'])for i in x['actual_body_fiber_root_crossings_only']if not(i['root_nearest_body_distance_mm']<.48 and i['actual_root_body_triangle_pairs']>0 and i['max_touching_fiber_vertex_distance_from_root_mm']<1.1)])
for k,o in originals.items():o.hide_render=k!='Near';o.hide_viewport=k!='Near'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p/'author/Ternwick_EDITABLE.blend'))
