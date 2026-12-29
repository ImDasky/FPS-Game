"""Editable, exact external-linked Blender source of the frozen game meshes: both LODs, all five construction layers, original UVs and 12 scans. No network."""
from pathlib import Path
import os
import sys,argparse,hashlib,json,math,struct
import bpy
p=argparse.ArgumentParser();p.add_argument('--production',required=True,type=Path);p.add_argument('--foundation',required=True,type=Path);p.add_argument('--out',required=True,type=Path);k=p.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.parent.mkdir(exist_ok=True,parents=True);(k.out.parent/'textures').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;stems={'Asphalt':['Asphalt033_2K-PNG_',['Color','NormalGL','Roughness','AmbientOcclusion'],.4,.75],'Limestone':['TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness','AO'],None,.65],'Concrete':['TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO'],1/1.4,.65]};materials={};imagepins={}
for name,typ,fac in [('Asphalt','Asphalt',(1,1,1)),('AsphaltDetail','Asphalt',(1,1,1)),('Limestone','Limestone',(1,1,1)),('CastSlab','Concrete',(1,1,1)),('CurbJoint','Concrete',(.76,.70,.64)),('WalkJoint','Concrete',(.76,.70,.64))]:
 stem,keys,rate,strength=stems[typ];m=bpy.data.materials.new('Map001 '+name);m.use_nodes=True;nt=m.node_tree;nodes=nt.nodes;bs=nodes.get('Principled BSDF');outs=[]
 for i,key in enumerate(keys):
  path=k.foundation/'textures'/(stem+key+'.png');tx=nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(path.resolve()),check_existing=True);im.colorspace_settings.name='sRGB' if i==0 else'Non-Color';tx.image=im;imagepins[im.name]=hashlib.sha256(path.read_bytes()).hexdigest()
  if rate:
   geo=nodes.get('Geometry')or nodes.new('ShaderNodeNewGeometry');mul=nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(rate,rate,rate);nt.links.new(geo.outputs['Position'],mul.inputs[0]);nt.links.new(mul.outputs[0],tx.inputs[0]);tx.projection='BOX';tx.projection_blend=.15
  else:tx.extension='EXTEND'
  tx.label='Native source '+key;outs.append(tx.outputs['Color'])
 col=outs[0]
 if fac!=(1,1,1):
  ab=nodes.new('ShaderNodeMixRGB');ab.blend_type='MULTIPLY';ab.inputs[0].default_value=1.;ab.inputs[2].default_value=(*fac,1.);nt.links.new(col,ab.inputs[1]);col=ab.outputs[0]
 nt.links.new(col,bs.inputs['Base Color']);norm=nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=strength;nt.links.new(outs[1],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal']);nt.links.new(outs[2],bs.inputs['Roughness']);bs.inputs['Metallic'].default_value=0
 # Cycles derives occlusion from actual geometry; unaltered AO channel remains editable, not needlessly baked onto pigment.
 materials[name]=m
h=k.foundation/'textures'/'TEX_URB_Asphalt_Dry_001_HeightSource16.png'
im=bpy.data.images.load(str(h.resolve()),check_existing=True);im.colorspace_settings.name='Non-Color';im.use_fake_user=True;imagepins[im.name]=hashlib.sha256(h.read_bytes()).hexdigest()
byrole={'StreetAsphalt':['Asphalt'],'NorthCurb':['Limestone','CurbJoint'],'SouthCurb':['Limestone','CurbJoint'],'NorthWalk':['CastSlab','WalkJoint'],'SouthWalk':['CastSlab','WalkJoint']};tri={}
for tier in ['Near','Far']:
 c=bpy.data.collections.new('Editable road forming / '+tier);sc.collection.children.link(c);before=set(bpy.data.objects);src=k.production/('RedmarshOblique-'+tier+'.glb');bpy.ops.import_scene.gltf(filepath=str(src.resolve()),import_pack_images=False);objs=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
 assert len(objs)==5,[o.name for o in objs];rr={}
 for o in objs:
  role=o.name.split('.')[0];assert role in byrole,(o.name,role)
  for cl in list(o.users_collection):cl.objects.unlink(o)
  c.objects.link(o);o.name=role+' | '+tier;o.data.name=role+' proper mesh | '+tier
  assert len(o.data.materials)==(1 if role=='StreetAsphalt'else 2)
  for i in range(len(o.data.materials)):o.data.materials[i]=materials[byrole[role][i]]
  assert len(o.data.uv_layers)==2;o.data.uv_layers[0].name='Native surface UV';o.data.uv_layers[1].name='Metric light map (authored islands)';o.data.calc_loop_triangles();rr[role]=len(o.data.loop_triangles)
  if tier=='Far':o.hide_render=True;o.hide_set(True)
  o['Asset_ID']='D-INTERSECTION-004';o['Godot_Source_SHA256']=hashlib.sha256(src.read_bytes()).hexdigest()
 tri[tier]=rr
for nm,loc,angle in [('Main Entry grid snap',(4,0,0),0),('Main Exit grid snap',(4.,16.,0),0),('Oblique full-width side port',(14.,9.,0),-math.radians(70))]:
 ob=bpy.data.objects.new(nm,None);sc.collection.objects.link(ob);ob.empty_display_type='ARROWS';ob.empty_display_size=.27;ob.location=loc;ob.rotation_euler[2]=angle;ob.hide_render=True
tx=bpy.data.texts.new('READ ME — Redmarsh Oblique T');tx.write('Original authored Map001 roadway. Godot is the game engine; one editable source file accompanies both GLBs. Original offset full-width skew T 70 degree east branch, true analytic rounded stock material curbs and new physically photo-height road. Four unchanged original west curb+walk bays and three original stock terminal frames are existing native prefab instances, intentionally no duplicated stock geometry in this editable unique core. Road source retains original grade at exact three port contacts. All context stock donor dependencies separately referenced. Near and Far are independently editable; Far hidden in this view. Existing licensed scanned materials externally referenced by exact shared hashes; use staging helper. Curb & walkway adapters required by this bend are part of this one baseline assembly. No real-world engineering or traffic design. Godot reference material roles/configuration remain authoritative; this Blender optical adapter is for source authoring and inspection.\n');tx.write(json.dumps({'actual_input_mesh_triangles':tri,'external_shared_images':imagepins},indent=2))
# Remove authoring-machine filesystem locations from the shareable file; the 13 exact PNGs (12 runtime and registered asphalt source height) remain external and hash-pinned.
for im in bpy.data.images:
 if im.name not in imagepins:continue
 logical='//textures/'+im.name;target=k.out.parent/'textures'/im.name;src=k.foundation/'textures'/im.name
 if not target.exists():os.link(src,target)
 assert hashlib.sha256(target.read_bytes()).hexdigest()==imagepins[im.name];im.filepath_raw=logical
 assert im.packed_file is None
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;bpy.ops.wm.save_as_mainfile(filepath=str(k.out.resolve()),compress=True,relative_remap=False)
# Reopen physical bytes, including every material dependency, with all external file identities verified.
bpy.ops.wm.open_mainfile(filepath=str(k.out.resolve()));checked={};rg={}
for im in bpy.data.images:
 if im.name not in imagepins:continue
 assert im.packed_file is None and im.filepath_raw.startswith('//textures/');hh=hashlib.sha256((k.out.parent/'textures'/im.name).read_bytes()).hexdigest();assert hh==imagepins[im.name];checked[im.name]=hh
assert len(checked)==13
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 role,tier=ob.name.split(' | ');ob.data.calc_loop_triangles();n=len(ob.data.loop_triangles);assert n==tri[tier][role];assert len(ob.data.uv_layers)==2 and all(sl.material and sl.material.use_nodes for sl in ob.material_slots);rg.setdefault(tier,{})[role]=n
assert sum(len(v)for v in rg.values())==10
report={'blend_name':k.out.name,'physical_bytes':k.out.stat().st_size,'sha256':hashlib.sha256(k.out.read_bytes()).hexdigest(),'reopened_actual_meshes':rg,'verified_exact_external_shared_PNGs':checked,'linked_blends':len(bpy.data.libraries),'space':'Blender editable view, two native Godot GLBs authoritative for shipping; all 13 exact original external PNG bytes independently pinned and relinked; no duplicated shared texture payloads.'}
k.out.with_suffix('.reopen.json').write_text(json.dumps(report,indent=2)+'\n');print('TRUE_LINKED_EDITABLE_SOURCE',report['physical_bytes'],report['sha256'],len(checked),flush=True)
