"""Actual editable original source generated from native oriented OBJ meshes; no shared textures packed or duplicated.
Interop GLBs inherit scalar dielectric approximation, Godot uses exact existing shared optical shader/maps. 
Physical Cycles review links shared actual texture maps at render time, not as duplicate source data.
"""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];D=p/'production';proof=p/'proof';src=json.loads((proof/'source-geometry.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(family):
 m=bpy.data.materials.new('Harthfen shared project '+family+' glazing reference (physical CPU dielectric)');m.use_nodes=True;t=m.node_tree;bs=t.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.970,.992,.981,1)if family=='clear'else(.916,.982,.943,1);bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.078;bs.inputs['IOR'].default_value=1.51;bs.inputs['Transmission Weight'].default_value=1
 # Author visual optical parameters refer to shared project clear/green glass family. No measured spectral claim.
 v=t.nodes.new('ShaderNodeVolumeAbsorption');v.inputs['Color'].default_value=(.79,.94,.86,1)if family=='clear'else(.54,.86,.69,1);v.inputs['Density'].default_value=9 if family=='clear'else 38;t.links.new(v.outputs['Volume'],t.nodes['Material Output'].inputs['Volume'])
 return m
mats={k:material(k)for k in ['clear','green']};obj={};audit={}
for tier in ['Near','Far','FlatNear','FlatFar']:
 obj[tier]={};audit[tier]={};trees={}
 for n,q in src.items():
  f=(D/'meshes'if not tier.startswith('Flat')else proof/'controls')/f'{tier}_{n}.obj'
  bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
  o=bpy.context.selected_objects[0];o.name=f'{tier}_{n}';o.data.name=o.name+'_actual';o.data.materials.clear();o.data.materials.append(mats[q['family']]);obj[tier][n]=o
  vs=[o.matrix_world@v.co for v in o.data.vertices];fs=[tuple(f.vertices)for f in o.data.polygons];tree=BVHTree.FromPolygons(vs,fs,all_triangles=True,epsilon=0)
  crossings=set((a,b)for a,b in tree.overlap(tree)if a<b and not set(fs[a])&set(fs[b]))
  assert not crossings,(tier,n,sorted(crossings)[:10])
  inter=sum(len(tree.overlap(t))for t in trees.values());assert inter==0,(tier,n,inter)
  trees[n]=tree
  audit[tier][n]={'verts':len(vs),'triangles':len(fs),'actual_nonadjacent_self_crossings':len(crossings),'actual_other_shard_crossings':inter,'material_slots':len(o.data.materials)}
  if not tier.startswith('Flat'):
   bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   bpy.ops.export_scene.gltf(filepath=str(D/'interchange'/f'{tier}_{n}.glb'),export_format='GLB',use_selection=True,export_materials='EXPORT',export_yup=True,export_apply=True)
ctrl=BVHTree.FromPolygons([Vector(z)for z in[(-1,0,0),(1,0,0),(0,1,0),(0,-1,-1),(0,1,1),(0,1,-1)]],[(0,1,2),(3,4,5)],all_triangles=True)
assert any(a!=b for a,b in ctrl.overlap(ctrl));audit['deliberate_crossed_triangle_control_detected']=True
(proof/'blender-topology.json').write_text(json.dumps(audit,indent=2)+'\n')
for tier,parts in obj.items():
 for o in parts.values():o.hide_render=tier!='Near';o.hide_viewport=tier!='Near'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p/'author/Harthfen_EDITABLE.blend'))
print('HARTHFEN_TOPOLOGY_ACTUAL',json.dumps(audit))
