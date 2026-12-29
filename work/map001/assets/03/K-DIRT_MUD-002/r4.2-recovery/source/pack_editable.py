"""Create one portable editable Blender from Ashdown R4.2's actual recovered recipe and final three meshes; no render proxy or procedural shape substitute."""
import bpy,sys,hashlib,json
from pathlib import Path
r,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);p=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
M=bpy.data.materials.new('Ashdown R4.2: genuine bounded mineral deposition');M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];ns=M.node_tree.nodes;links=M.node_tree.links
def tex(f,space):t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/f));t.image.colorspace_settings.name=space;t.extension='EXTEND';t.image.pack();t.image.use_fake_user=True;return t
base=tex('Ashdown_ClayPhotograph.png','sRGB');normal=tex('Ashdown_MineralGL.png','Non-Color');orm=tex('Ashdown_ORM.png','Non-Color')
links.new(base.outputs['Color'],b.inputs['Base Color']);nm=ns.new('ShaderNodeNormalMap');links.new(normal.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs[0],b.inputs['Normal']);sep=ns.new('ShaderNodeSeparateColor');links.new(orm.outputs['Color'],sep.inputs[0]);links.new(sep.outputs['Green'],b.inputs['Roughness']);links.new(sep.outputs['Blue'],b.inputs['Metallic'])
for t in ['Ashdown_InstalledY16.png','Ashdown_SettledSiltMask.png']:im=bpy.data.images.load(str(p/t));im.colorspace_settings.name='Non-Color';im.pack();im.use_fake_user=True
for tier in ['Near','Far','Distant']:
 name='SM_URB_Ashdown_Sediment_'+tier
 bpy.ops.wm.obj_import(filepath=str(p/(name+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.name=name;o.data.name=name+' physical sediment grid';o.data.materials.clear();o.data.materials.append(M);o.hide_render=tier!='Near';o.hide_set(tier!='Near');o['native_triangle_count']=len(o.data.polygons);o['source_obj_sha256']=hashlib.sha256((p/(name+'.obj')).read_bytes()).hexdigest()
s['asset']='K-DIRT_MUD-002 | Ashdown R4.2 explicit new recovery; prior R3.x originals not contained';s['fit']='570 x 970 mm, wraps original optional D-SIDEWALK-005 soil insert; no gameplay collision.'
s['input_pin']='75c22cea19aaff3f0c4c82000ea74f8bcec9347a'
for f in [r/'source/build_recovery.py',r/'README.md',r/'evidence/new-recovery-source-and-construction.json']:
 text=bpy.data.texts.new(f.name);text.write(f.read_text());text.use_fake_user=True
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
