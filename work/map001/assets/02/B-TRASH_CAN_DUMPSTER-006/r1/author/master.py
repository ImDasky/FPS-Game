"""Editable actual original source. Shared stock remains external exact paths in the existing native host."""
from pathlib import Path
import os,sys,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006'
roles=json.loads((R/'proof/finishes.json').read_text())['roles'];stats=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
image_paths={}
def tx(nt,f,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/f),check_existing=True);n.image.colorspace_settings.name=cs;image_paths[n.image.name]=f;return n
obs={};tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Kinsley | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 x=nt.nodes.new('ShaderNodeMath');x.operation='MULTIPLY';x.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],x.inputs[0]);nt.links.new(x.outputs[0],b.inputs['Roughness'])
 if 'metalmap'in q:nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Kinsley_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 o=[p for p in set(bpy.data.objects)-old if p.type=='MESH'];obs[role]=o
 for p in o:p.data.materials.clear();p.data.materials.append(m);tri+=len(p.data.polygons)
assert tri==sum(q['triangles']for q in stats['Near'])
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original closed actual D-shaped perforated receptacle, no actual mechanism/gameplay.'
for im in bpy.data.images:
 if im.name not in image_paths:continue
 p=image_paths[im.name]
 if p.startswith('Map001/Props/B-TRASH_CAN_DUMPSTER-006/'):im.pack()
 im.filepath='//production/'+p
out=P.parent/'Kinsley_Mews_Original_Editable_R1.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('KINSLEY_ACTUAL_EDITABLE',tri,sum(map(len,obs.values())),sum(q.packed_file is not None for q in bpy.data.images),len(image_paths),flush=True)
