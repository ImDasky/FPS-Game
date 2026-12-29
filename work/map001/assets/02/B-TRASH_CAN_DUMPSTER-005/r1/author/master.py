from pathlib import Path
import sys,json,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=R/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-005'
roles=json.loads((R/'proof/finishes.json').read_text())['roles'];stats=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def tx(nt,file,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/file),check_existing=True);n.image.colorspace_settings.name=cs;return n
objects={};tri=0
for role,q in roles.items():
 m=bpy.data.materials.new('Branwick | '+role);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=q['metal']
 nt.links.new(tx(nt,q['base'],'sRGB').outputs[0],b.inputs['Base Color'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(tx(nt,q['normal'],'Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 x=nt.nodes.new('ShaderNodeMath');x.operation='MULTIPLY';x.inputs[1].default_value=q['roughscale'];nt.links.new(tx(nt,q['rough'],'Non-Color').outputs[0],x.inputs[0]);nt.links.new(x.outputs[0],b.inputs['Roughness'])
 if 'metalmap'in q: nt.links.new(tx(nt,q['metalmap'],'Non-Color').outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Branwick_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
 obs=[o for o in set(bpy.data.objects)-old if o.type=='MESH'];objects[role]=obs
 for o in obs:o.data.materials.clear();o.data.materials.append(m);tri+=len(o.data.polygons)
assert tri==sum(p['triangles'] for p in stats['Near'])
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Actual original passive cast rain cover receptacle; no gameplay or dynamics.';bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'Branwick_Square_Original_Editable_R1.blend'),compress=True)
print('BRANWICK_EDITABLE',tri,sum(map(len,objects.values())),sum(x.packed_file is not None for x in bpy.data.images),flush=True)
