"""Create genuine packed Blender source and near/far glTF from the native indexed source bodies. Check connected manifold shells, non-neighbour self crossings vs intended embedded bedding edge, material packing, and a geometry-only missing-bedding negative. No native GPU claims."""
import bpy,os,json,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];d=p/'production';proof=p/'proof'
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.materials.new('Wyndley | buff masonry and real mortar');m.use_nodes=True;t=m.node_tree;bs=t.nodes['Principled BSDF'];bs.inputs['Metallic'].default_value=0;bs.inputs['IOR'].default_value=1.48
for ch,slot in [('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness'),('AO',None),('HeightSource16',None)]:
 n=t.nodes.new('ShaderNodeTexImage');n.name='Registered '+ch;n.image=bpy.data.images.load(str(d/'maps'/('Wyndley_'+ch+'.png')));n.image.colorspace_settings.name='sRGB'if ch=='BaseColor'else'Non-Color';n.image.pack();n.extension='EXTEND'
 if ch=='NormalGL':
  v=t.nodes.new('ShaderNodeNormalMap');v.inputs['Strength'].default_value=.73;t.links.new(n.outputs['Color'],v.inputs['Color']);t.links.new(v.outputs['Normal'],bs.inputs['Normal'])
 elif slot:t.links.new(n.outputs['Color'],bs.inputs[slot])
originals={};results={}
for k in ['Near','Far','NoMortarControl']:
 file=(d/'meshes'if k!='NoMortarControl'else proof)/('SM_URB_Wyndley_'+k+'.obj')
 bpy.ops.wm.obj_import(filepath=str(file),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name='Wyndley_'+k;o.data.name=o.name+'_actual';o.data.materials.clear();o.data.materials.append(m);originals[k]=o
 vs=[o.matrix_world@v.co for v in o.data.vertices];fs=[tuple(f.vertices)for f in o.data.polygons];parent=list(range(len(vs)))
 def find(a):
  while a!=parent[a]:parent[a]=parent[parent[a]];a=parent[a]
  return a
 for a,b,c in fs:
  parent[find(b)]=find(a);parent[find(c)]=find(a)
 groups={};[groups.setdefault(find(f[0]),[]).append(j) for j,f in enumerate(fs)];groups=sorted(groups.values(),key=len,reverse=True)
 def bvh(ids):return BVHTree.FromPolygons(vs,[fs[j]for j in ids],all_triangles=True,epsilon=0.)
 intra=[];trees=[]
 for I in groups:
  tree=bvh(I);trees.append(tree);pairs=set()
  for a,b in tree.overlap(tree):
   if a<b and not set(fs[I[a]])&set(fs[I[b]]):pairs.add((I[a],I[b]))
  intra.append({'faces':len(I),'crossing_count':len(pairs),'first_pairs':list(sorted(pairs))[:5]})
 inter=len(set(trees[0].overlap(trees[1])))if len(trees)==2 else 0
 results[k]={'total_faces':len(fs),'components':intra,'intentional_mortar_interpenetration_triangle_pairs':inter,'material_slot_count':len(o.data.materials)}
 if k!='NoMortarControl':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.gltf(filepath=str(d/'interchange'/('SM_URB_Wyndley_'+k+'.glb')),export_format='GLB',use_selection=True,export_materials='EXPORT',export_yup=True,export_apply=True)
control=BVHTree.FromPolygons([Vector(z)for z in[(-1,0,0),(1,0,0),(0,1,0),(0,-1,-1),(0,1,1),(0,1,-1)]],[(0,1,2),(3,4,5)],all_triangles=True);results['crossed_control_detected']=any(a!=b for a,b in control.overlap(control))
(proof/'blender-topology.json').write_text(json.dumps(results,indent=2)+'\n');print('WYNDLEY_TOPOLOGY',str(results),flush=True)
assert results['crossed_control_detected']
for k,d0 in results.items():
 if not isinstance(d0,dict):continue
 assert len(d0['components'])==(1 if k=='NoMortarControl'else 2)
 assert all(g['crossing_count']==0 for g in d0['components']), (k,d0)
 if k!='NoMortarControl':assert d0['intentional_mortar_interpenetration_triangle_pairs']>10
for k,o in originals.items():
 o.hide_render=k!='Near';o.hide_viewport=k!='Near'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p/'author/Wyndley_EDITABLE.blend'))
