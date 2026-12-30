"""Editable original Canal Walk actual single-post marker. Unique generated maps packed, registered existing stock external."""
from pathlib import Path
import os,json,sys,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('CANAL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-002'
roles=json.loads((R/'proof/finishes-and-graphic-provenance.json').read_text())['roles'];g=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);imgs={}
def tx(nt,n,c):
 a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(P/n),check_existing=True);a.image.colorspace_settings.name=c;imgs[a.image.name]=n;return a
count=0;tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('CanalWalk | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 r=nt.nodes.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Roughness'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 if 'metalmap'in q:nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_CanalWalk_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 for q in set(bpy.data.objects)-old:
  if q.type=='MESH':q.data.materials.clear();q.data.materials.append(m);tri+=len(q.data.polygons);count+=1
assert tri==sum(x['triangles']for x in g['Near'])and count==20
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original fictional Canal Walk static district marker, inert environment art.'
for x in bpy.data.images:
 if x.name not in imgs:continue
 p=imgs[x.name]
 if p.startswith('Map001/Props/B-STREET_SIGN-002/'):x.pack()
 x.filepath='//production/'+p
bpy.ops.wm.save_as_mainfile(filepath=str(P.parent/'Canal_Walk_Original_Editable_R1.blend'),compress=True,relative_remap=False)
print('CANALWALK_EDITABLE',count,tri,sum(x.packed_file is not None for x in bpy.data.images),len(imgs),flush=True)
