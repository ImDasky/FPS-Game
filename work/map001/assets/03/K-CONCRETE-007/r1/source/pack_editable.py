import bpy,sys,hashlib,json,math
from pathlib import Path
r=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
m=bpy.data.materials.new('Tavernell actual metric weathered concrete');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.45
def tex(name,cs):
 x=n.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(P/name));x.image.colorspace_settings.name=cs;x.image.pack();x.image.use_fake_user=True;return x
c=tex('TEX_Tavernell_CastPanelAlbedo.jpg','sRGB');l.new(c.outputs[0],bs.inputs['Base Color'])
nm=tex('TEX_Tavernell_ResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],bs.inputs['Normal'])
orm=tex('TEX_Tavernell_ORM.png','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],bs.inputs['Roughness'])
for name in ['TEX_Tavernell_FullNormalGL.jpg','TEX_Tavernell_SignedHeight16.png','TEX_Tavernell_SourceHeight16.png']:i=bpy.data.images.load(str(P/name));i.colorspace_settings.name='Non-Color';i.pack();i.use_fake_user=True
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=2.1023159;bpy.context.view_layer.update();assert o.dimensions.z>1.0 and o.dimensions.y<.06;o.data.materials.clear();o.data.materials.append(m);o.name=f.stem;o.hide_render='_Far' in f.stem;o.hide_set(o.hide_render);o['source_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
for p in [r/'README.md',r/'source/build_tavernell.py',r/'evidence/true-physical-material.json',r/'evidence/official-photography.json']:
 t=bpy.data.texts.new(p.name);t.write(p.read_text());t.use_fake_user=True
bpy.context.scene['asset']='K-CONCRETE-007 Tavernell weathered concrete and mortar original | 2.1023159m periodic physical tile'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
