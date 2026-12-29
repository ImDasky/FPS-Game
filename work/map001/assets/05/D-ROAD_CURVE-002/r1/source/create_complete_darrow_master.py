"""Build a single editable Darrow assembly with real linked mesh datablocks per repeated bay family, both LODs, six actual material roles and twelve original packed scan images. The assembled author centerline is fixed to the native transform register, not an artist's eye approximation."""
from pathlib import Path
import bpy,numpy as np,math,argparse,sys,hashlib,json,ast,re,struct
from mathutils import Matrix
p=argparse.ArgumentParser()
for key in ['production','foundation','signed-world-author','out']:p.add_argument('--'+key,required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=ast.parse(a.signed_world_author.read_text());snippet=next(ast.literal_eval(st.value)for st in source.body if isinstance(st,ast.Assign)and any(isinstance(v,ast.Name)and v.id=='patch'for v in st.targets));assert snippet.count("bpy.data.images['Concrete040 '+channel]")==1;snippet=snippet.replace("bpy.data.images['Concrete040 '+channel]","stock_images[channel]").replace("1/1.4,'Real 1.4 m scan field'","world_scale,'World-registered photographic field'").replace("fm('MULTIPLY',xx,.65)","fm('MULTIPLY',xx,normal_strength)").replace("fm('MULTIPLY',yy,.65)","fm('MULTIPLY',yy,normal_strength)");bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;reg=json.loads((a.production/'Darrow-original-source-register.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();bodies={};materials={};stems={'Asphalt':'MAT_URB_Asphalt033','AsphaltDetail':'MAT_URB_AsphaltDetail','Limestone':'MAT_URB_Curb_Limestone','CurbJoint':'MAT_URB_Curb_Joint','CastSlab':'MAT_URB_Sidewalk_ConcreteShared','WalkJoint':'MAT_URB_Sidewalk_Joint'};pins=reg['tiers']['Near']['Positive']['external_original_image_pins'];assert len(pins)==12
for role,fn in stems.items():
 m=bpy.data.materials.new('Darrow authored '+role);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];txt=(a.foundation/(fn+'.tres')).read_text();listed=re.findall(r'path="res://textures/([^"]+)" id="([0-9]+)"',txt);stock_images={}
 for png,n in listed:
  k={'1':'BaseColor','2':'NormalGL','3':'Roughness','4':'AO'}[n];src=a.foundation/'textures'/png;assert sha(src)==pins[png]
  if png not in bodies:
   im=bpy.data.images.load(str(src.resolve()),check_existing=False);im.name='Darrow stock :: '+png;im.colorspace_settings.name='sRGB'if k=='BaseColor'else'Non-Color';im.pack();im.filepath_raw='//../textures/'+png
   for pk in im.packed_files:pk.filepath=im.filepath_raw
   bodies[png]=im
  stock_images[k]=bodies[png]
 scale=re.search(r'uv1_scale = Vector3\(([^,]+)',txt);world_scale=float(scale.group(1));normal_strength=float(re.search(r'normal_scale = ([.0-9]+)',txt).group(1));assert len(stock_images)==4
 if 'uv1_world_triplanar = true'in txt:
  env=dict(bpy=bpy,nt=nt,m=m,bs=bs,stock_images=stock_images,world_scale=world_scale,normal_strength=normal_strength);exec(compile(snippet,'retained_signed_world_stock','exec'),env);m.name='Darrow PBR :: '+role;bs=nt.nodes['Principled BSDF'];m['world_position_factor']=world_scale;m['equivalence_scope']='Original image sources and metric; native game independently bound, optical target hardware not asserted.'
 else:
  sourceUV=nt.nodes.new('ShaderNodeTexCoord');tx={}
  for k,im in stock_images.items():
   tx[k]=nt.nodes.new('ShaderNodeTexImage');tx[k].image=im;tx[k].extension='EXTEND';nt.links.new(sourceUV.outputs['UV'],tx[k].inputs['Vector'])
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.18;nt.links.new(tx['BaseColor'].outputs[0],mix.inputs[1]);nt.links.new(tx['AO'].outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs['Base Color']);nt.links.new(tx['Roughness'].outputs[0],bs.inputs['Roughness']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=normal_strength;nt.links.new(tx['NormalGL'].outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
 tint=re.search(r'albedo_color = Color\(([^)]+)',txt)
 if tint:
  before=bs.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=tuple(map(float,tint.group(1).split(',')));nt.links.new(before,mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
 m['GodotMaterial']=fn+'.tres';materials[role]=m
store={};roles={'Road':['Asphalt','AsphaltDetail'],'InnerWalk':['CastSlab','WalkJoint'],'OuterWalk':['CastSlab','WalkJoint'],'InnerCurb':['Limestone','CurbJoint'],'OuterCurb':['Limestone','CurbJoint']}
for tier in ['Near','Far']:
 for name,sub in reg['tiers'][tier].items():
  file=a.production/sub['name'];assert sha(file)==sub['sha256'];raw=file.read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);real_slots={node['name']:[g['materials'][pr['material']]['name']for pr in g['meshes'][node['mesh']]['primitives']]for node in g['nodes']};old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(file.resolve()),import_pack_images=False);new=[o for o in bpy.data.objects if o not in old];ob=[o for o in new if o.type=='MESH'];assert len(ob)==5
  for o in ob:
   ident=o.name.split('.')[0];assert ident in roles;mesh=o.data;assert len(mesh.materials)==len(real_slots[ident]);mesh.name='Darrow '+name+' '+tier+' '+ident;mesh.materials.clear()
   for mat in real_slots[ident]:mesh.materials.append(materials[mat])
   mesh.calc_loop_triangles();assert len(mesh.loop_triangles)==sub['roles'][ident]['triangles'];store[tier,name,ident]=(mesh,o.matrix_world.copy())
  for o in new:bpy.data.objects.remove(o,do_unlink=True)
for tier in ['Near','Far']:
 coll=bpy.data.collections.new('Production '+tier);sc.collection.children.link(coll);coll.hide_render=tier=='Far';coll.hide_viewport=tier=='Far'
 for i,(family,station,(cx,cz,q))in enumerate(reg['five_instance_sequence']):
  loc=Matrix.Translation((cx,-cz,0))@Matrix.Rotation(-q,4,'Z')
  for role in roles:
   mesh,import_basis=store[tier,family,role];o=bpy.data.objects.new('Darrow '+tier+' bay'+str(i+1)+' '+role,mesh);coll.objects.link(o);o.matrix_world=loc@import_basis;o['Native_LOD']=tier;o['ProfileKind']=family;o['OriginalRole']=role;o['GridStationM']=station
for im in list(bpy.data.images):
 if im not in bodies.values():bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True);sc['Map001_ID']='D-ROAD_CURVE-002';sc['GameUnitMeters']=1;sc['WorldScannedStockCount']=len(bodies);bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(a.out.resolve()));imgs={x.name.split(' :: ')[1]:hashlib.sha256(x.packed_file.data).hexdigest()for x in bpy.data.images if x.packed_file};assert imgs==pins and not len(bpy.data.libraries);objs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(objs)==50 and len({o.data.as_pointer()for o in objs})==30
measure={}
for tier in ('Near','Far'):
 o=[x for x in objs if x.get('Native_LOD')==tier];tr=[]
 for x in o:x.data.calc_loop_triangles();tr.append(len(x.data.loop_triangles))
 measure[tier]={'placements':len(o),'sum_instance_triangles':sum(tr),'unique_meshes':len({x.data.as_pointer()for x in o})}
rep={'id':'D-ROAD_CURVE-002 Darrow Crescent','actual_self_contained_full_source_bytes':a.out.stat().st_size,'sha256':sha(a.out),'actual_reopened':True,'all_real_stock_maps':imgs,'topological_mesh_and_transform_layout':measure,'externally_linked_blend_count':len(bpy.data.libraries),'scope':'Editable authoring plus actual native GLB inputs, no Godot import/optical acceptance inferred.'};a.out.with_suffix('.reopen.json').write_text(json.dumps(rep,indent=2)+'\n');print('DARROW_MASTER',rep['actual_self_contained_full_source_bytes'],rep['sha256'],measure,flush=True)
