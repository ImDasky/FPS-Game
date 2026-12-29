"""Editable original actual geometry and material graph. Shared stock stays relative and external."""
from pathlib import Path
import sys,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=R/'production';A=P/'Map001/Props/B-STREETLIGHT-003'
roles=json.loads((R/'proof/finishes.json').read_text())['roles'];stats=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
image_paths={}
def tx(nt,file,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file),check_existing=True);n.image.colorspace_settings.name=cs;image_paths[n.image.name]=file;return n
obs={};tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Brookmere | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 x=nt.nodes.new('ShaderNodeMath');x.operation='MULTIPLY';x.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],x.inputs[0]);nt.links.new(x.outputs[0],b.inputs['Roughness'])
 if 'metalmap'in q:nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Brookmere_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 o=[a for a in set(bpy.data.objects)-old if a.type=='MESH'];obs[role]=o
 for k in o:k.data.materials.clear();k.data.materials.append(m);tri+=len(k.data.polygons)
assert tri==sum(p['triangles']for p in stats['Near'])
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original passive wall fixture asset; no functioning light, dynamics or real hardware construction design.'
out=R/'Brookmere_Lane_Original_Editable_R1.blend'
# No duplicate shared stock packed or added to source archive. Exact existing body recovery via registered-stock.json.
for image in bpy.data.images:
 if image.name not in image_paths:continue
 path=image_paths[image.name]
 if path.startswith('Map001/Props/B-STREETLIGHT-003/'):
  image.pack()
 image.filepath='//production/'+path
# relative_remap=False prevents moving the deliberately authored relative project links when saving.
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('BROOKMERE_EDITABLE',tri,sum(map(len,obs.values())),sum(x.packed_file is not None for x in bpy.data.images),len(image_paths),flush=True)
