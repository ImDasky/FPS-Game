"""Original actual packed editable Linton master from emitted native Near geometry, with exact registered source material assignments."""
from pathlib import Path
import sys,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=R/'production';A=P/'Map001/Props/C-TABLE-006'
roles=json.loads((R/'proof/finishes.json').read_text())['roles'];g=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def tx(nt,f,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/f),check_existing=True);n.image.colorspace_settings.name=cs;return n
obs={};tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Linton | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],mul.inputs[0]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 if 'metalmap'in q:nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 if 'ao'in q:tx(nt,q['ao'],'Non-Color') # source AO retained, no double-baked darkening in ray-traced source preview.
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Linton_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');ob=[o for o in set(bpy.data.objects)-old if o.type=='MESH'];obs[role]=ob
 for o in ob:o.data.materials.clear();o.data.materials.append(m);tri+=len(o.data.polygons)
assert tri==sum(a['triangles']for a in g['Near'])
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original static breakroom layered table with continuous external sled support geometry. No real structural ratings or gameplay.'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'Linton_Breakroom_Actual_Used_Laminate_R1-1.blend'),compress=True)
print('LINTON_EDITABLE',tri,sum(map(len,obs.values())),sum(i.packed_file is not None for i in bpy.data.images),flush=True)
