"""One corrected editable R2 cell, external exact relative R1 maps. Save into canonical sibling r21/editable; no shared map duplication."""
import bpy,sys,hashlib,json,math
from pathlib import Path
r=Path(sys.argv[-3]).resolve();R1=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';D=R1/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
m=bpy.data.materials.new('Tallowick R2.1 optimized actual physical brick image references');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.45;maps={}
def image(name,cs):
 im=bpy.data.images.load(str(D/name),check_existing=True);im.colorspace_settings.name=cs;im.use_fake_user=True;maps[name]=im;return im
def tex(name,cs):x=n.new('ShaderNodeTexImage');x.image=image(name,cs);return x
c=tex('brown_brick_02_diff_2k.jpg','sRGB');l.new(c.outputs[0],bs.inputs['Base Color']);nm=tex('TEX_Tallowick_ResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],bs.inputs['Normal']);orm=tex('brown_brick_02_arm_2k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],bs.inputs['Roughness'])
image('brown_brick_02_nor_gl_2k.jpg','Non-Color');image('brown_brick_02_disp_2k.png','Non-Color')
f=P/'SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj';bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.;o.data.materials.clear();o.data.materials.append(m);o.name=f.stem;o['source_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();bpy.context.view_layer.update();assert o.dimensions.z>.499 and o.dimensions.y<.005,(o.name,o.dimensions)
for p in [r/'README.md',r/'source/build_tallowick_r21_optimized.py',r/'evidence/actual-localized-optimized-lip-topology.json']:
 t=bpy.data.texts.new(p.name);t.write(p.read_text());t.use_fake_user=True
for name,im in maps.items():im.filepath='//../../r1/production/'+name;assert not im.packed_file
s['asset']='K-BRICK-002 localized cell 1,1';s['external_required']='Extract exact R1 source archive into sibling r1, R2.1 delta into r21. No duplicate shared maps.';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
