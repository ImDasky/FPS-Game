from pathlib import Path
import bpy,json,hashlib
p=Path(__file__).resolve().parents[1];f=p/'source/D-MANHOLE_COVER-001-Editable.blend';bpy.ops.wm.open_mainfile(filepath=str(f));objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and ('Original Ring' in o.name or 'Original Round' in o.name)];assert len(objs)==2
mats={}
for kind in ['body','lug']:
 m=bpy.data.materials.new('G167 revised '+kind);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
 for role,target,col in [('base','Base Color','sRGB'),('roughness','Roughness','Non-Color'),('metallic','Metallic','Non-Color')]:
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/'production/metal-review'/f'{kind}-{role}.png'));t.image.colorspace_settings.name=col;l.new(t.outputs['Color'],bs.inputs[target])
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/'production/metal-review/original-grain-normal.png'));t.image.colorspace_settings.name='Non-Color';nm=n.new('ShaderNodeNormalMap');l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal']);mats[kind]=m
swaps=[]
for o in objs:
 for i,m in enumerate(o.data.materials):
  k='lug' if 'Turned' in m.name or 'walked' in m.name else 'body';swaps.append([o.name,m.name,k]);o.data.materials[i]=mats[k]
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(f));(p/'evidence/metal-material-roles.json').write_text(json.dumps({'roles':swaps,'raw_GLBS':{r.name:hashlib.sha256(r.read_bytes()).hexdigest() for r in (p/'production').glob('*.glb')},'scope':'only editable original metal role material slots changed; no mesh or host changes'},indent=2))
