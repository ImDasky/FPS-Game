"""Polish the editable .blend; point it at shared production textures via a standard staged host, without packing duplicate donors.
Run only AFTER make_loggia.py. Construction modifiers remain native and editable. Runtime/visual truth is the exported OBJ with exact near/far UVs.
"""
from pathlib import Path
from mathutils import Vector
import sys,bpy,json,hashlib
p=Path(sys.argv[sys.argv.index('--')+1]).resolve();h=Path(sys.argv[-1]).resolve()
fp=p/'source/Inset_Loggia_4m_002.blend';bpy.ops.wm.open_mainfile(filepath=str(fp))
base=h/'textures';powder='assets/map001/architecture/A-DOOR_FRAME-002/material'
def material(name,pfx,normal,ao,root):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 for label,space in [('BaseColor','sRGB'),('NormalGL','Non-Color'),('Roughness','Non-Color')]+([('AO','Non-Color')] if ao else []):
  rel=root+'/'+pfx+'_'+label+'.png';path=h/rel;assert path.is_file(),rel
  img=bpy.data.images.load(str(path),check_existing=True);img.name=pfx+' '+label;img.colorspace_settings.name=space;img.filepath='//../'+rel
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.name=label;tex.label='Shared, exact donor '+label
 a=nt.nodes['BaseColor'].outputs['Color']
 if ao:
  mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.12;nt.links.new(a,mul.inputs[1]);nt.links.new(nt.nodes['AO'].outputs['Color'],mul.inputs[2]);a=mul.outputs[0]
 nt.links.new(a,b.inputs['Base Color']);nt.links.new(nt.nodes['Roughness'].outputs['Color'],b.inputs['Roughness']);nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=normal;nt.links.new(nt.nodes['NormalGL'].outputs['Color'],nn.inputs['Color']);nt.links.new(nn.outputs[0],b.inputs['Normal'])
 return m
pl=material('K-PLASTER-001 | painted mineral', 'TEX_URB_Plaster_Painted_001',1,True,'textures');c=material('K-CONCRETE-001 | cast architectural concrete','TEX_URB_Concrete_Cast_001',1,True,'textures')
finish=material('Shared green-grey folded satin powder','TEX_Frame_Powder',.125,False,powder)
se=bpy.data.materials.new('Received graphite seal');se.diffuse_color=(.023,.025,.024,1);se.use_nodes=True;b=se.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.023,.025,.024,1);b.inputs['Roughness'].default_value=.72
mx={'Apron':c,'CastDeck':c,'Caps':c,'Plaster':pl,'Fins':finish,'Seals':se}
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 g=o['role'];me=o.data;o.data.materials.clear();o.data.materials.append(mx[g]);uv=me.uv_layers.active or me.uv_layers.new(name='Metric UV')
 phase=o['tile_phase'];tile=2. if g=='Plaster' else .18 if g=='Fins' else 1.4
 for f in me.polygons:
  n=Vector([round(c,4) for c in f.normal]).normalized();ref=Vector((1,0,0)) if abs(n.x)<.78 else Vector((0,1,0));u=(ref-n*ref.dot(n)).normalized();v=n.cross(u)
  if abs(n.z)<.05:v=Vector((0,0,1));u=v.cross(n).normalized()
  elif abs(n.z)>.995:u=Vector((1,0,0));v=Vector((0,1 if n.z>0 else -1,0))
  for li in f.loop_indices:
   q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((.213+phase*.1871)%1+q.dot(u)/tile,(.391+phase*.0967)%1+q.dot(v)/tile)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene['Asset ID']='A-BALCONY-002'
bpy.context.scene['Usage']='This editable model uses external canonical shared donor images: place .blend in <receiving Godot host>/Editable with neighboring linked textures; see RECEIVING.md. Native runtime meshes have their own final corner UVs & normals. No missing or substituted image is a quality pass.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True,relative_remap=False)
print('EDITABLE_SOURCE',len(bpy.context.scene.objects),len([im for im in bpy.data.images if im.filepath]),'images linked, not duplicated')
