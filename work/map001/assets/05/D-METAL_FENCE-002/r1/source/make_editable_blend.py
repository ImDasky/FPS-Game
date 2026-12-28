"""Editable and truly self-contained Blender source for the original native meshes. The two game tiers, genuine optical texture bytes and modular pivots are reopened/verified."""
from pathlib import Path
import sys,argparse,hashlib,json,math
import bpy
p=argparse.ArgumentParser();p.add_argument('--production',type=Path,required=True);p.add_argument('--host',type=Path,required=True);p.add_argument('--out',type=Path,required=True);k=p.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;ss=bpy.data.collections;pc=k.host/'assets/map001/architecture/A-DOOR_FRAME-002/material';z=k.host/'textures';materials={};images={}
for key,di,stem,roles,strength in [('Powder',pc,'TEX_Frame_Powder_',['BaseColor','Roughness','NormalGL'],.125),('Zinc',z,'TEX_URB_Zinc_Weathered_001_',['BaseColor','Roughness','NormalGL','Metallic','AO'],1.)]:
 m=bpy.data.materials.new('Original '+key);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');nt.nodes.get('Material Output').location=(680,0);bs.location=(380,0)
 for i,role in enumerate(roles):
  file=di/(stem+role+'.png');im=bpy.data.images.load(str(file.resolve()),check_existing=True);im.colorspace_settings.name='sRGB'if role=='BaseColor'else'Non-Color';im.pack();images[im.name]=hashlib.sha256(file.read_bytes()).hexdigest();tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.label='Native '+role;tx.location=(-380,310-i*250)
  if role=='NormalGL':
   norm=nt.nodes.new('ShaderNodeNormalMap');norm.location=(40,-150);norm.inputs['Strength'].default_value=strength;nt.links.new(tx.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
  elif role=='AO':tx.label='Actual source AO, not baked into studio pigment'
  else:nt.links.new(tx.outputs['Color'],bs.inputs[{'BaseColor':'Base Color','Roughness':'Roughness','Metallic':'Metallic'}[role]])
 if key=='Powder':bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.48
 materials[key]=m
registry=json.loads((k.production/'geometry-register.json').read_text())
for tier in ['Near','Far']:
 c=ss.new('Editable originals / '+tier);sc.collection.children.link(c);prev=set(bpy.data.objects);fn=k.production/('LydfordCourt-'+tier+'.glb');hh=hashlib.sha256(fn.read_bytes()).hexdigest();assert registry['tiers'][tier]['sha256']==hh
 bpy.ops.import_scene.gltf(filepath=str(fn.resolve()),import_pack_images=False);obs=[a for a in bpy.data.objects if a not in prev];geo=[ob for ob in obs if ob.type=='MESH'];assert len(geo)==23,(len(geo),[ob.name for ob in obs])
 for ob in geo:
  n=ob.name.split('.')[0];role=n[:6]if n.startswith('Blade')else n;world=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=world
  for cl in list(ob.users_collection):cl.objects.unlink(ob)
  c.objects.link(ob);ob.name=n+' | '+tier;ob['SourceMeshRole']=role;ob['SourceInstance']=n;ob['Tier']=tier;ob['NativeGLB_SHA256']=hh
  mat=materials['Zinc' if role=='Studs' else'Powder'];ob.material_slots[0].material=mat;assert len(ob.data.uv_layers)==2;ob.data.uv_layers[0].name='Native optical UV';ob.data.uv_layers[1].name='Baked light-map UV2';ob.data.calc_loop_triangles()
  assert registry['tiers'][tier]['individual_roles'][role]['triangles']==len(ob.data.loop_triangles)
  if tier=='Far':ob.hide_render=True;ob.hide_set(True)
  ob.data.name=role+' | '+tier
 for ob in obs:
  if ob.type!='MESH':bpy.data.objects.remove(ob,do_unlink=True)
 assert len({o.data.as_pointer()for o in geo})==7
for im in bpy.data.images:
 if im.name not in images:continue
 form='//textures/'+im.name;im.filepath_raw=form
 for one in im.packed_files:one.filepath=form
c=ss.new('Authoring pivots');sc.collection.children.link(c)
for n,x in [('Post owned by this module',0.),('Next post or separate terminal',2.)]:
 ob=bpy.data.objects.new(n,None);c.objects.link(ob);ob.empty_display_type='ARROWS';ob.empty_display_size=.14;ob.location=(x,0,0)
text=bpy.data.texts.new('READ ME — Lydford Court');text.write('D-METAL_FENCE-002. Original urban game art, not a real barrier design. Units metres, two-metre panel. Eighteen fixed slats use two linked handed folding dies. Two formed backrails are a single mesh; upright post and rain cap are hollow; all four sole bores and all separate zinc pins are present on both levels. The next span owns the shared post.\nProduction Godot GLBs, material bindings, native collision and source are authoritative. UV1 is the actual baked surface UV; UV2 is a separate chart field. Far visible at 12 m in Godot (hidden in this near source view). Existing original game powder and weathered zinc source maps give the optical stock; not represented as third-party scanned fence. Only own fixed static game art.\n');text.write(json.dumps(images,indent=2));sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;bpy.ops.wm.save_as_mainfile(filepath=str(k.out.resolve()),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(k.out.resolve()));checked={}
for im in bpy.data.images:
 if im.name not in images:continue
 assert im.packed_file and all(x.filepath.startswith('//textures/')for x in im.packed_files)and im.filepath_raw.startswith('//textures/');checked[im.name]=hashlib.sha256(im.packed_file.data).hexdigest();assert checked[im.name]==images[im.name]
assert len(checked)==8;counts={}
for tier in ['Near','Far']:
 obs=[o for o in bpy.data.objects if o.type=='MESH'and o.get('Tier')==tier];nt=0
 for o in obs:
  o.data.calc_loop_triangles();nt+=len(o.data.loop_triangles);assert len(o.data.uv_layers)==2 and o.material_slots[0].material.use_nodes
 assert len(obs)==23 and len({o.data.as_pointer()for o in obs})==7 and nt==registry['tiers'][tier]['real_triangles_in_assembly'];counts[tier]=[len(obs),7,nt]
rep={'physical_file':k.out.name,'file_sha256':hashlib.sha256(k.out.read_bytes()).hexdigest(),'file_bytes':k.out.stat().st_size,'reopened_actual_source':counts,'eight_original_packed_pngs':checked,'external_linked_blends':len(bpy.data.libraries),'source_scope':'Two genuine linked/individually editable LOD families open without physical donor paths. Godot native collision and materials remain authoritative.'};k.out.with_suffix('.reopen.json').write_text(json.dumps(rep,indent=2)+'\n');print('GENUINE_LYDFORD_BLEND',rep,flush=True)
