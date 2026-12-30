"""Actual independent editable plaque, new unique images packed and existing exact material bodies external."""
from pathlib import Path
import os,sys,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('HAVEN_NATIVE_PROJECT',str(R/'production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-005'
roles=json.loads((R/'proof/finishes-and-graphic-provenance.json').read_text())['roles'];g=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);images={}
def tx(nt,n,c):
 a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(P/n),check_existing=True);a.image.colorspace_settings.name=c;images[a.image.name]=n;return a
count=0;tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Havencross | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 r=nt.nodes.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Roughness'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 if 'metalmap'in q:nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Havencross_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 for o in set(bpy.data.objects)-old:
  if o.type=='MESH':o.data.materials.clear();o.data.materials.append(m);tri+=len(o.data.polygons);count+=1
assert tri==sum(x['triangles']for x in g['Near'])and count==12
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original fictional two-sided projected district blade, static nonfunctional decor.'
for x in bpy.data.images:
 if x.name not in images:continue
 p=images[x.name]
 if p.startswith('Map001/Props/B-STREET_SIGN-005/') and not p.endswith('Havencross_Original_Two_Sided_Glazed_Print.png'):x.pack()
 x.filepath='//production/'+p
bpy.ops.wm.save_as_mainfile(filepath=str(P.parent/'Havencross_Original_Editable_R2.blend'),compress=True,relative_remap=False)
print('HAVENCROSS_R2_EDITABLE',count,tri,sum(x.packed_file is not None for x in bpy.data.images),len(images),flush=True)
