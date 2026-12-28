"""Editable original and four-stone revised source. Nine actual meshes in three groups; actual 16-bit depth, margin, normal, AO/roughness, and albedo preserved as packed original file bytes, no bakes substituted."""
from pathlib import Path
import bpy,sys,json,math,hashlib
from mathutils import Matrix
args=sys.argv[sys.argv.index('--')+1:];r,target,report=map(lambda s:Path(s).resolve(),args[:3]);orig=r.parents[1];target.parent.mkdir(exist_ok=True,parents=True);report.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;primary=bpy.data.collections.new('Oriel R1.1 | editable installed four stone-facing modules');sc.collection.children.link(primary)
base={'script':'genuine imported editable native-source objects, not image cards. Meter scale, +Y Godot is Blender +Z. Blender context only, no rendered-evidence or final approval claim.','meshes':[],'maps':[]};roles=['CutStock','MicroGL','ORM','TrueFaceZ16','DraftedMargin']
for node,P in [('R1',orig/'production'),('A',r/'production/A'),('B',r/'production/B')]:
 mt=bpy.data.materials.new('Oriel '+node+' actual registered stone');mt.use_nodes=True;l=mt.node_tree.links;bs=mt.node_tree.nodes['Principled BSDF'];bs.inputs['Specular IOR Level'].default_value=.43;ims={}
 for i,k in enumerate(roles):
  path=P/('Oriel_'+k+'.png');im=bpy.data.images.load(str(path),check_existing=False);im.name=node+'|Oriel_'+k;im.colorspace_settings.name='sRGB' if k=='CutStock'else'Non-Color';im.use_fake_user=True;im['original_source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();im.pack();ims[k]=im
  base['maps'].append({'name':im.name,'bytes':path.stat().st_size,'sha256':im['original_source_sha256'],'role':k})
  n=mt.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;n.name=k;n.label=k;n.location=(-540,260-210*i)
  if k=='CutStock':l.new(n.outputs[0],bs.inputs['Base Color'])
  if k=='MicroGL':
   nm=mt.node_tree.nodes.new('ShaderNodeNormalMap');nm.location=(-230,40);l.new(n.outputs[0],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  if k=='ORM':
   sp=mt.node_tree.nodes.new('ShaderNodeSeparateColor');sp.location=(-230,-170);l.new(n.outputs[0],sp.inputs['Color']);l.new(sp.outputs['Green'],bs.inputs['Roughness'])
  if k=='TrueFaceZ16':n.label='Registered real geometry source Z: 16 + 12*U16/65535 mm; not a second bump layer'
 for tier in ['Near','Far','Distant']:
  p=P/('SM_URB_Oriel_DraftedStone_'+tier+'.obj');bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);ob=bpy.context.selected_objects[0];ob.name=node+' | '+tier+' | closed dual split stone';ob.data.materials.clear();ob.data.materials.append(mt);ob['asset_id']='K-STONE-003';ob['registered_obj_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
  for c in list(ob.users_collection):c.objects.unlink(ob)
  colname=node+' | '+tier+' source';c=bpy.data.collections.new(colname);primary.children.link(c);c.objects.link(ob);bpy.context.view_layer.update()
  if node=='B':ob.matrix_world=Matrix.Translation((1.60,0.,.240))@Matrix.Rotation(math.pi,4,'Y')@ob.matrix_world
  if node=='R1' or tier!='Near':c.hide_viewport=True;c.hide_render=True
  base['meshes'].append({'object':ob.name,'verts':len(ob.data.vertices),'triangles':len(ob.data.polygons),'registered_obj_sha256':ob['registered_obj_sha256']})
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.0
read=bpy.data.texts.new('README | editable Oriel actual source');read.write('One material inventory slot, not three. Unhidden A,B Near objects are the finite 1.6m revision: four unique real source solids; B is correctly staggered about the face normal. Original R1 rust-colored held art is preserved in its own hidden groups. Near/Far/Distant meshes and all 15 editable images are present. The grayscale height inputs are authoring sources; no duplicate shader displacement. Actual physical grooves and modeled shoulders must survive clay mode. Dedicated runtime validation and visual assessment are separate; this is not proof of a complete game, hardware rendering or acceptance.\n')
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);raw=target.read_bytes();base['blend_bytes']=len(raw);base['blend_sha256']=hashlib.sha256(raw).hexdigest();report.write_text(json.dumps(base,indent=2)+'\n');print('ORIEL_EDITABLE',len(raw),base['blend_sha256'])
