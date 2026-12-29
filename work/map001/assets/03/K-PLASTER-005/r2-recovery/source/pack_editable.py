from pathlib import Path
import bpy,sys,hashlib
r,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:]);P=r/'production'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC'
M=bpy.data.materials.new('Heathwyn genuine finite clay');M.use_nodes=True;n=M.node_tree.nodes;l=M.node_tree.links;b=n['Principled BSDF']
def tx(fn,cs):
 v=n.new('ShaderNodeTexImage');v.image=bpy.data.images.load(str(P/fn));v.image.colorspace_settings.name=cs;v.image.pack();v.image.use_fake_user=True;v.extension='EXTEND';return v
bc=tx('TEX_Heathwyn_Clay.jpg','sRGB');l.new(bc.outputs[0],b.inputs['Base Color']);t=tx('TEX_Heathwyn_MicroNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(t.outputs[0],q.inputs['Color']);l.new(q.outputs[0],b.inputs['Normal']);o=tx('TEX_Heathwyn_ORM.png','Non-Color');z=n.new('ShaderNodeSeparateColor');l.new(o.outputs[0],z.inputs[0]);l.new(z.outputs['Green'],b.inputs['Roughness']);l.new(z.outputs['Blue'],b.inputs['Metallic'])
im=bpy.data.images.load(str(P/'TEX_Heathwyn_MetricDepth16.png'));im.colorspace_settings.name='Non-Color';im.pack();im.use_fake_user=True
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);ob=bpy.context.selected_objects[0];ob.name=f.stem;ob.data.materials.clear();ob.data.materials.append(M);ob['actual_native_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();ob['triangles']=len(ob.data.polygons)
 if '_Far' in f.stem:ob.hide_render=True;ob.hide_set(True)
s['asset']='K-PLASTER-005 new recovery R2 (not historical R1)';s['socket']='2 m × 1.749 m native A-INT-007 upper receiver only. No collision change.'
for f in [r/'source/make_combed_skin.py',r/'README.md',r/'evidence/official-photography.json',r/'evidence/calibrated-native-geometry.json']:t=bpy.data.texts.new(f.name);t.write(f.read_text());t.use_fake_user=True
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
