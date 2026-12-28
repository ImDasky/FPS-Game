"""Real editable, assembled three-port street source, built from verified original native meshes. The six four-meter kerb/footpath pairs and four short leads are real linked mesh instances in the .blend. Nothing relies on an outer linked .blend."""
from pathlib import Path
import argparse,sys,math,json,hashlib,bpy
from mathutils import Matrix
ap=argparse.ArgumentParser()
for k in ['production','foundation','donor','out']:ap.add_argument('--'+k,required=True,type=Path)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);sys.path.insert(0,str(Path(__file__).resolve().parent));from layout import FULL,SHORT,PORTS
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(a.donor)=='d7f1b9799089f92a31612e5c2ef41a73f313a38d3635a55607e9566c0fc469d6'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;wanted=['Map001 '+p for p in ['Asphalt','Limestone','CurbJoint','CastSlab','WalkJoint']]
with bpy.data.libraries.load(str(a.donor.resolve()),link=False)as (source,dest):
 assert set(wanted)<=set(source.materials);dest.materials=wanted
materials={'Asphalt':bpy.data.materials['Map001 Asphalt'],'Limestone':bpy.data.materials['Map001 Limestone'],'Kerf':bpy.data.materials['Map001 CurbJoint'],'Footpath':bpy.data.materials['Map001 CastSlab'],'FootJoint':bpy.data.materials['Map001 WalkJoint']}
orig_pins={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file};assert len(orig_pins)==12
core=json.loads((a.production/'geometry-register.json').read_bytes());leads=json.loads((a.production/'adapter-register.json').read_bytes());counts={};assets={};counts_shared={}
def fetch(p,role_info,tag):
 assert sha(p)==role_info['sha256'];before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p.resolve()),import_pack_images=False);new=[o for o in bpy.data.objects if o not in before];objs=[o for o in new if o.type=='MESH'];source=[]
 for o in objs:
  name=o.name.split('.')[0];m=o.data;local=o.matrix_world.copy();d=role_info['roles'][name];rg=d['material'];m.materials.clear();m.materials.append(materials[rg]);m.name=tag+' editable '+name;assert len(m.uv_layers)==2;source.append((name,m,local));m.calc_loop_triangles();assert len(m.loop_triangles)==d['triangles']
 for o in new:bpy.data.objects.remove(o,do_unlink=True)
 return source
def historic(p,role,tag,pin):
 assert sha(p)==pin;before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p.resolve()),import_pack_images=False);new=[o for o in bpy.data.objects if o not in before];objs=[o for o in new if o.type=='MESH'];assert len(objs)==1
 o=objs[0];m=o.data;local=o.matrix_world.copy();m.materials.clear()
 for ma in (['Limestone','Kerf']if role=='Curb'else['Footpath','FootJoint']):m.materials.append(materials[ma])
 m.name=tag+' original shared '+role;m.calc_loop_triangles();s=[(role,m,local)]
 for x in new:bpy.data.objects.remove(x,do_unlink=True)
 return s
def place(t,c,proto,kind,marker,x=0.,forward=0.,angle=0.):
 par=Matrix.Translation((x,forward,0))@Matrix.Rotation(angle,4,'Z')
 for name,mesh,local in proto:
  n=marker+' '+name+' | '+t;ob=bpy.data.objects.new(n,mesh);c.objects.link(ob);ob.matrix_world=par@local;ob['Native_LOD']=t;ob['Map001_ID']='D-INTERSECTION-001';ob['role']=kind;ob['source_mesh_role']=name;ob['turn_or_port']=marker
  if t=='Far':ob.hide_set(True);ob.hide_render=True
  mesh.calc_loop_triangles();counts[n]=len(mesh.loop_triangles)
pins={'D-CURB-001-Near.glb':'90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d','D-CURB-001-Far.glb':'6e24ed9f51ead7c26187c18f67013d031be60261a2c8a11cd4d1d2b490f0cd4a','D-SIDEWALK-001-Near.glb':'412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66','D-SIDEWALK-001-Far.glb':'b910a0ce5a396cbe7cde9d10caa74a661e115c63825852fb8f23ca10a838ab75'}
for t in ['Near','Far']:
 c=bpy.data.collections.new('Calver assembled | '+t);sc.collection.children.link(c)
 group=fetch(a.production/('CalverYard-'+t+'.glb'),core['tiers'][t],'Calver '+t);place(t,c,group,'source-turn','Core')
 adapter=fetch(a.production/('CalverLead15-'+t+'.glb'),leads['tiers'][t],'1.5m '+t)
 for site,x,forward,y in SHORT:place(t,c,adapter,'linked-15m','Lead'+site,x,forward,y)
 for role,pref in [('Curb','D-CURB-001'),('Walk','D-SIDEWALK-001')]:
  fn=pref+'-'+t+'.glb';obj=historic(a.foundation/fn,role,'4m '+t,pins[fn])
  for site,x,forward,y in FULL:place(t,c,obj,'linked-original-4m','Stem'+site,x,forward,y)
 counts_shared[t]=len(group)+len(adapter)+2
for n,x,t,y in PORTS:
 o=bpy.data.objects.new(n+' port centre',None);sc.collection.objects.link(o);o.location=(x,t,0);o.rotation_euler[2]=y;o.empty_display_type='ARROWS';o.empty_display_size=.4;o.hide_render=True
for im in bpy.data.images:
 if im.name not in orig_pins:continue
 logical='//textures/'+im.name;im.filepath_raw=logical
 for pp in im.packed_files:pp.filepath=logical
text=bpy.data.texts.new('Calver source and usage');text.write('D-INTERSECTION-001. Original three-port Calver Yard game-street assembly. 16m main bay, 8m branch to side, three 8m carriageway ports + 2m original pedestrian strips. Two original constant-radius kerb returns, single concave asphalt footprint with physically displaced local repair and no unintended fourth arm. 4 short leads and 6 dual 4m straight runs instance the same native mesh data. Two editable LODs; Far hidden by default. Not a real civil-engineering specification. User verification and actual game/GPU performance remain independent.\n'+json.dumps({'unique_source_meshes_per_tier':counts_shared,'input_maps':orig_pins}))
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1;bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(a.out.resolve()))
actual={};n_unique={}
for o in bpy.data.objects:
 if o.type=='MESH':
  o.data.calc_loop_triangles();actual[o.name]=len(o.data.loop_triangles);assert len(o.data.uv_layers)>=1 and all(sl.material and sl.material.use_nodes for sl in o.material_slots);n_unique.setdefault(o.get('Native_LOD'),set()).add(o.data.name)
got={im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images if im.packed_file};assert actual==counts and got==orig_pins and len(bpy.data.libraries)==0 and {t:len(z)for t,z in n_unique.items()}==counts_shared
rep={'id':'D-INTERSECTION-001 R1','sha256':sha(a.out),'bytes':a.out.stat().st_size,'reopened_physical_placed_mesh_instances':len(actual),'unique_source_meshes_per_tier':counts_shared,'true_instance_triangle_totals':{t:sum(v for k,v in actual.items()if k.endswith(' | '+t))for t in ['Near','Far']},'role_triangle_counts':actual,'verified_original_packed_materials':got,'external_linked_libraries':0,'hides_far_at_authoring':True};a.out.with_suffix('.reopen.json').write_text(json.dumps(rep,indent=2)+'\n');print('CALVER_REOPENED',len(actual),counts_shared,rep['true_instance_triangle_totals'],rep['bytes'],rep['sha256'],flush=True)
