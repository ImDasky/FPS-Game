from pathlib import Path
import bpy,sys,json,hashlib
r=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
m=bpy.data.materials.new('Bramwell true1m photographed floated material R2.1');m.use_nodes=True;m.use_fake_user=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.38
def t(f,cs):
 x=n.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(P/f));x.image.colorspace_settings.name=cs;x.image.pack();x.image.use_fake_user=True;return x
l.new(t('TEX_Bramwell_R21_Albedo.png','sRGB').outputs[0],b.inputs['Base Color']);q=n.new('ShaderNodeNormalMap');l.new(t('TEX_Bramwell_R21_NormalGL.png','Non-Color').outputs[0],q.inputs['Color']);l.new(q.outputs[0],b.inputs['Normal']);split=n.new('ShaderNodeSeparateColor');l.new(t('TEX_Bramwell_R21_ORM.png','Non-Color').outputs[0],split.inputs[0]);l.new(split.outputs['Green'],b.inputs['Roughness'])
for f in ['TEX_Bramwell_R21_Height16.png','TEX_Bramwell_R21_SourceRepairMask.png']:
 t(f,'Non-Color')
# Real editable optical sample plane at exactly 1m. Diagnostic only, not a new mesh asset.
bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.name='1m optical inspection plane only';o.data.materials.append(m)
for f in ['README.md','source/repair_repeat_motifs.py','evidence/actual-localized-registered-photo-revision.json']:
 q=bpy.data.texts.new(Path(f).name);q.write((r/f).read_text());q.use_fake_user=True
s['asset']='K-CONCRETE-005 same-slot R2.1 standalone material; R2 native geometry remains frozen'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
