import bpy,sys,hashlib,json
from pathlib import Path
r=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def mat(name,color,normal,orm):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.38
 def tex(f,cs):
  x=n.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(P/f));x.image.colorspace_settings.name=cs;x.image.pack();x.image.use_fake_user=True;return x
 c=tex(color,'sRGB');l.new(c.outputs[0],bs.inputs['Base Color']);nm=tex(normal,'Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],bs.inputs['Normal']);ao=tex(orm,'Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(ao.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],bs.inputs['Roughness']);m.use_fake_user=True;return m
repair=mat('Bramwell bounded prepared repair','TEX_Bramwell_RepairAlbedo.png','TEX_Bramwell_RepairResidualNormalGL.png','TEX_Bramwell_RepairORM.png')
mat('Bramwell standalone true 1.0m floated cement','TEX_Bramwell_FloatedAlbedo.jpg','TEX_Bramwell_FloatedNormalGL.jpg','TEX_Bramwell_FloatedORM.png')
for name in ['TEX_Bramwell_ApplicationMask.png','TEX_Bramwell_RepairMetricHeight16.png','TEX_Bramwell_TrueHeight16.png']:
 i=bpy.data.images.load(str(P/name));i.colorspace_settings.name='Non-Color';i.pack();i.use_fake_user=True
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(repair);o.name=f.stem;o.hide_render='_Far' in f.stem;o.hide_set(o.hide_render);o['source_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
for p in [r/'README.md',r/'source/build_bramwell.py',r/'evidence/physical-repair-construction.json',r/'evidence/official-photography.json',r/'evidence/receiving-existing-cast-source.json']:
 t=bpy.data.texts.new(p.name);t.write(p.read_text());t.use_fake_user=True
s['asset']='K-CONCRETE-005 Bramwell R2 actual revised light floated repair finish | true dual material modes; actual 1.4m contact witness'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
