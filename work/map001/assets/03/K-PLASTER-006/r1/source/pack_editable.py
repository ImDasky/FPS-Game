"""Editable true registered source assembly with external map paths co-packaged once. No duplicate packed copies, exact native mesh geometry and source context preserved."""
import bpy,sys,hashlib,json,math,os
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
m=bpy.data.materials.new('Rosewick physical source-authored contemporary mineral dry-dash');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.45
maps={}
def image(name,cs):
 im=bpy.data.images.load(str(P/name),check_existing=True);im.colorspace_settings.name=cs;im.use_fake_user=True;maps[name]=im;return im
def tex(name,cs):
 x=n.new('ShaderNodeTexImage');x.image=image(name,cs);return x
c=tex('pebble_cemented_floor_diff_1k.jpg','sRGB');l.new(c.outputs[0],bs.inputs['Base Color']);nm=tex('TEX_Rosewick_ResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],bs.inputs['Normal']);orm=tex('pebble_cemented_floor_arm_1k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],bs.inputs['Roughness'])
image('pebble_cemented_floor_nor_gl_1k.jpg','Non-Color');image('pebble_cemented_floor_disp_1k.png','Non-Color');image('TEX_Rosewick_AuthoredWallHeight16.png','Non-Color')
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.56;o.data.materials.clear();o.data.materials.append(m);o.name=f.stem;o.hide_render='_Far'in f.stem;o.hide_set(o.hide_render);o['source_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();bpy.context.view_layer.update();bb=[o.matrix_world@Vector(c) for c in o.bound_box];span=[max(x[i]for x in bb)-min(x[i]for x in bb)for i in range(3)];assert span[0]>.389 and span[2]>.389 and span[1]<.01,(o.name,span)
for p in [r/'README.md',r/'source/build_rosewick_dry_dash.py',r/'evidence/true-physical-material.json',r/'evidence/official-photography.json']:
 t=bpy.data.texts.new(p.name);t.write(p.read_text());t.use_fake_user=True
for name,im in maps.items():
 im.filepath='//'+os.path.relpath(P/name,dest.parent);assert not im.packed_file
s['asset']='K-PLASTER-006 Rosewick actual 1.56m dry-dash mineral source';s['external_map_pack']='Four actual original map stock ordinary Git protected, new authored residual/height and native geometry preserved separately. Original and authored files referenced only, not duplicate packed map data.';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
