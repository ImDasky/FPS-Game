"""Actual editable original mesh master with the exact existing registered shared PBR references external, not stock copies."""
from pathlib import Path
import json,sys,hashlib,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=R/'production';A=P/'Map001/Props/B-PLANTER-004'
roles=json.loads((R/'proof/material-roles.json').read_text());reg=json.loads((R/'registered-stock.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
imgs={};count=0;tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Rookery Court | '+role);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=0.
 def tx(k,cs):
  p=P/q['paths'][k];assert hashlib.sha256(p.read_bytes()).hexdigest()==reg[p.name]['sha256']
  t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True);t.image.colorspace_settings.name=cs;imgs[t.image.name]=q['paths'][k];return t
 c=tx('base','sRGB');mix=n.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(*q['tint_linear'],1.);n.links.new(c.outputs['Color'],mix.inputs[1]);n.links.new(mix.outputs[0],b.inputs['Base Color'])
 n.links.new(tx('rough','Non-Color').outputs[0],b.inputs['Roughness'])
 nm=n.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normal_strength'];n.links.new(tx('normal','Non-Color').outputs[0],nm.inputs['Color']);n.links.new(nm.outputs[0],b.inputs['Normal'])
 # AO donor stays in editable node graph; Godot uses it in ambient occlusion. CPU renderer already calculates ray-traced occlusion.
 ao=tx('ao','Non-Color');ao.label='Exact native AO source (linked in Godot separately)'
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_RookeryCourt_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 for o in set(bpy.data.objects)-before:
  if o.type=='MESH':o.data.materials.clear();o.data.materials.append(m);tri+=len(o.data.polygons);count+=1
assert count==33 and tri==19348
for im in bpy.data.images:
 if im.name in imgs:im.filepath='//production/'+imgs[im.name];assert im.packed_file is None
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Rookery Court inert masonry unplanted ornamental empty ring. Exact shared PBR externally referenced, no stock copy.'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Rookery_Court_Original_Editable_R2.blend'),compress=True,relative_remap=False)
print('ROOKERY_R2_EDITABLE',count,tri,'external shared maps',len(imgs))
