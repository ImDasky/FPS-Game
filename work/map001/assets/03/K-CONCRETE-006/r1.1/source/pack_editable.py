from pathlib import Path
import bpy,sys,hashlib,json
r=Path(sys.argv[-2]).resolve();dest=Path(sys.argv[-1]).resolve();P=r/'production';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
def mat(name,normal):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_fake_user=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.41
 def t(k,cs):
  x=n.new('ShaderNodeTexImage');p=P/('TEX_Bexley_CastAtlas_'+k+'.png');x.image=bpy.data.images.load(str(p),check_existing=True);x.image.colorspace_settings.name=cs;x.image.pack();x.image.use_fake_user=True;x.extension='EXTEND';return x
 l.new(t('Albedo','sRGB').outputs[0],b.inputs['Base Color']);nm=n.new('ShaderNodeNormalMap');l.new(t(normal,'Non-Color').outputs[0],nm.inputs['Color']);l.new(nm.outputs[0],b.inputs['Normal']);sp=n.new('ShaderNodeSeparateColor');l.new(t('ORM','Non-Color').outputs[0],sp.inputs[0]);l.new(sp.outputs['Green'],b.inputs['Roughness']);return m
physical=mat('Bexley physical paired aggregate-pore surfaces','ResidualNormalGL');mat('Bexley full normal shared finite atlas','NormalGL')
im=bpy.data.images.load(str(P/'TEX_Bexley_CastAtlas_PhysicalDepth16.png'));im.colorspace_settings.name='Non-Color';im.pack();im.use_fake_user=True
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.data.materials.clear();ob.data.materials.append(physical);ob.name=f.stem;k=int(f.stem.split('_')[3]);ob.location.x=k*.808;ob.hide_render='_Far' in f.stem;ob.hide_set(ob.hide_render);ob['source_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
for f in ['README.md','source/build_bexley.py','evidence/actual-physical-fine-cast.json','evidence/official-photography.json','evidence/actual-welded-face-and-return-topology.json']:
 t=bpy.data.texts.new(Path(f).name);t.write((r/f).read_text());t.use_fake_user=True
s['asset']='K-CONCRETE-006 Bexley R1.1 actual alternate lighter restrained paired fine cast panel surface material; no structural asset count'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
