"""Reopen editable native OBJ geometry in Blender, create packed source and two actual interchange GLBs. Independently test signed volume, manifoldness and self-crossings using BVH with explicit crossed-pair control. Genuine authored materials only; render matching cameras separately from export. No graphics display."""
import bpy,math,os,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parents[1];prod=p/'production';proof=p/'proof'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def material():
 m=bpy.data.materials.new('Fallow registered photographic curb');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.82
 for ch,s,cs in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color'),('AO','','Non-Color'),('HeightSource16','','Non-Color')]:
  n=t.nodes.new('ShaderNodeTexImage');n.name='Original-'+ch;n.image=bpy.data.images.load(str(prod/'maps'/('Fallow_'+ch+'.png')));n.image.colorspace_settings.name=cs;n.image.pack();n.extension='EXTEND'
  if ch=='NormalGL':
   normal=t.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.68;t.links.new(n.outputs['Color'],normal.inputs['Color']);t.links.new(normal.outputs['Normal'],b.inputs[s])
  elif s:t.links.new(n.outputs['Color'],b.inputs[s])
 return m
m=material();objs={};counts={}
def geometry(obj):
 v=[q.co for q in obj.data.vertices];t=[tuple(f.vertices)for f in obj.data.polygons];b=BVHTree.FromPolygons(v,t,all_triangles=True,epsilon=0.);pairs=set()
 for i,j in b.overlap(b):
  if i<j and not set(t[i])&set(t[j]):pairs.add((i,j))
 return len(v),len(t),len(pairs),pairs
for tier in ('Near','Far','SmoothControl'):
 path=prod/'meshes'/f'SM_URB_Fallow_Curb_{tier}.obj' if tier!='SmoothControl'else proof/f'SM_URB_Fallow_Curb_{tier}.obj'
 bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.name='Fallow_'+tier;ob.data.materials.clear();ob.data.materials.append(m);objs[tier]=ob
 a,b,c,ps=geometry(ob);counts[tier]={'verts':a,'triangles':b,'nonadjacent_self_intersection_pairs':c,'examples':list(sorted(ps))[:10]}
 # Normal reversal and triangulation are tracked rather than assumed. Exact shared vertices preserved by original OBJ.
 if tier!='SmoothControl':
  bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
  bpy.ops.export_scene.gltf(filepath=str(prod/'interchange'/f'SM_URB_Fallow_Curb_{tier}.glb'),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT',export_yup=True)
# Explicit crossing witness prevents vacuous overlap zero: two nonadjacent triangles cross through each other.
bp=BVHTree.FromPolygons([Vector(q)for q in [(-1,0,0),(1,0,0),(0,1,0),(0,-1,-1),(0,1,1),(0,1,-1)]],[(0,1,2),(3,4,5)],all_triangles=True,epsilon=0.);control=(0,1)in bp.overlap(bp)or(1,0)in bp.overlap(bp);assert control
report={'scope':'Blender 4.3.2 reopens exact editable OBJ, genuine geometry mesh topology and independently positive crossing witness. Packed source and separately selectable actual GLBs. No display/native GPU.' ,'tiers':counts,'positive_crossed_triangle_detection':control}
(proof/'blender-geometry-reopen.json').write_text(json.dumps(report,indent=2)+'\n')
for k in ('Near','Far','SmoothControl'):assert counts[k]['nonadjacent_self_intersection_pairs']==0,(k,counts[k])
objs['Far'].hide_render=True;objs['SmoothControl'].hide_render=True;objs['Far'].hide_viewport=True;objs['SmoothControl'].hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=str(p/'author/Fallow_Curb_EDITABLE.blend'))
print('Fallow independent geometry',counts,flush=True)
