"""Actual Hedgemill source render, no painted-over/generative image. Blender Cycles CPU, not Godot GPU.
Subprocess -- build-material CrushedPET|FlattenedTin builds the exact original author RGB nodes in temporary files; -- render renders exact native OBJ source and original native receiver export. See README and camera ledger. Temporary material files contain no delivered additional mesh/texture.
"""
from pathlib import Path
from mathutils import Vector,Matrix
import bpy,sys,os,hashlib,json,math
P=Path(__file__).resolve().parents[1]; C=Path(os.environ['HEDGEMILL_EXACT_CHECKOUT']); E=Path(os.environ['HEDGEMILL_EDITABLE_CHECKOUT']); R=Path(os.environ['HEDGEMILL_RECEIVER_DIR']); X=Path(os.environ['HEDGEMILL_RENDER_CACHE']); X.mkdir(parents=True,exist_ok=True); out=P/'proof/visual';args=sys.argv[sys.argv.index('--')+1:]
pins=json.loads((P/'author/dependency-pins.json').read_text()); idx={r['path']:r for r in pins['component_files']}; plan=json.loads((P/'author/layout.json').read_text()); items=plan['components']; pivot=plan['test_receiver_pivot_m'];
def chk(p,s):
 assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==s,(p,s)
for row in idx.values():chk(C/row['path'],row['sha256'])
for row in pins['exact_receiver_files']:chk(R/row['fixture'],row['sha256'])
source=[('CrushedPET','F-CAN_BOTTLE-005','r11','Dunmere','d1b3e52a8a361106673b5a5df6484deb98886ff8777cbebc88b91ed57d0014a1','# Actual original shared sidewalk concrete'),('FlattenedTin','F-CAN_BOTTLE-006','r1','Alderkin','561a6851a228bfefb6fe4df2be0a97d79d6e78e4a63479f18932ce7945182971','# Actual original Concrete040 receiving plane')]
if args[0]=='build-material':
 role,asset,revision,title,sha,marker=next(q for q in source if q[0]==args[1]); parent=Path('work/map001/assets/04')/asset
 master=E/parent/'r1/author'/f'{title}_EDITABLE.blend';chk(master,sha)
 script=E/parent/revision/'author/render.py';chk(script,idx[str(parent/revision/'author/render.py')]['sha256']);t=script.read_text();assert t.count(marker)==1
 for k in ['DUNMERE','ALDERKIN']:
  os.environ[k+'_SHARED_SOURCE']=str(C);os.environ[k+'_RECEIVER']=str(R);os.environ[k+'_OUTPUT']=str(X)
 # Execute only the already pinned donor's authored RGB material setup, not its lights, floor, camera or diagnostics.
 env={'__file__':str(script),'__name__':'__main__'};exec(compile(t.split(marker)[0],str(script),'exec'),env)
 m=env['m'];m.name='HedgemillSource_'+role
 for im in bpy.data.images:
  if im.source=='FILE' and im.filepath:im.filepath=bpy.path.abspath(im.filepath)
 bpy.data.libraries.write(str(X/(role+'.blend')),{m},path_remap='ABSOLUTE',fake_user=True)
 print('EXACT_DONOR_MATERIAL',role,flush=True)
else:
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=1107;s.cycles.samples=int(os.environ.get('HEDGEMILL_SAMPLES','84'));s.cycles.max_bounces=12;s.cycles.transmission_bounces=10;s.cycles.glossy_bounces=5;s.cycles.transparent_max_bounces=12;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.021
 s.render.resolution_x=900;s.render.resolution_y=606;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.exposure=-.10
 world=bpy.data.worlds.new('overcast north sky');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.75,.84,.95,1);bg.inputs['Strength'].default_value=.43
 def simple(name,c,rough=.72):
  m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m
 def assign(o,m):o.data.materials.clear();o.data.materials.append(m)
 def texture(m,path,role,scale=.65,repeat=True):
  t=m.node_tree;b=t.nodes.get('Principled BSDF');q=t.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(path),check_existing=True);q.image.colorspace_settings.name='sRGB'if role=='Base Color'else 'Non-Color';q.extension='REPEAT'if repeat else'EXTEND'
  if role=='Normal':
   n=t.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=scale;t.links.new(q.outputs['Color'],n.inputs['Color']);t.links.new(n.outputs['Normal'],b.inputs['Normal'])
  elif role=='AO':return q.outputs['Color']
  else:t.links.new(q.outputs['Color'],b.inputs[role]);return q.outputs['Color']
 def gd(v):return Vector((v[0],-v[2],v[1]))
 def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 obj={};materials={}
 for role,*_ in source:
  with bpy.data.libraries.load(str(X/(role+'.blend')),link=False)as(d,i):i.materials=['HedgemillSource_'+role]
  materials[role]=i.materials[0]
 ticket=simple('Original F-PAPER_LITTER-004 R4 transfer print',(.6,.57,.46));tb=ticket.node_tree.nodes['Principled BSDF'];tb.inputs['IOR'].default_value=1.46;tb.inputs['Specular IOR Level'].default_value=.24
 for ch,k in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:texture(ticket,C/'work/map001/assets/04/F-PAPER_LITTER-004/r4/production/textures'/('TEX_URB_TransferStub_004_'+ch+'.png'),k,1.)
 materials['TransitTransfer']=ticket
 for r in items:
  fname=C/'work/map001/assets'/r['mesh_dir']/(r['mesh_prefix']+'Near.obj');bpy.ops.wm.obj_import(filepath=str(fname),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name=r['name'];obj[r['name']]=o
  assert len(o.data.polygons)==r['triangles'][0],(fname,len(o.data.polygons))
  o.matrix_world=Matrix.Translation(gd(r['local_position_m']))@Matrix.Rotation(math.radians(r['yaw_deg']),4,'Z')@o.matrix_world
  assign(o,materials[r['name']]);print('EXACT_NATIVE_NEAR',r['name'],len(o.data.polygons),flush=True)
 receiver=json.loads(Path(os.environ['HEDGEMILL_EXPORT_PATH']).read_text());report=json.loads((P/'proof/canonical-receiver.json').read_text());chk(Path(os.environ['HEDGEMILL_EXPORT_PATH']),report['exact_receiver_mesh_export_sha256']);grounds=[];gm=[]
 for r in receiver:
  k=r['surface'];v=[tuple(gd(a)-gd(pivot))for a in r['v']];ix=r['idx'];# Godot clockwise -> Blender CCW; basis conversion preserves handedness.
  faces=[(ix[i],ix[i+2],ix[i+1])for i in range(0,len(ix),3)];m=bpy.data.meshes.new('D-SIDEWALK-003 actual surface '+str(k));m.from_pydata(v,[],faces);m.update();o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);grounds.append(o)
  uv=m.uv_layers.new(name='Original metric UV').data
  for lp in m.loops:
   su,sv=r['uv'][lp.vertex_index];uv[lp.index].uv=(su,1-sv)
  for poly in m.polygons:poly.use_smooth=1
  m.normals_split_custom_set_from_vertices([gd(n)for n in r['n']]);mat=simple(['Concrete040 registered original','Limestone atlas registered original','Bedding joint original'][k],(.44,.43,.41));gm.append(mat);swap='TEX_URB_Curb_Limestone_001_'if k==1 else'TEX_URB_Concrete_Cast_001_'
  dc=texture(mat,R/'donors/textures'/(swap+('Base'if k==1 else'BaseColor')+'.png'),'Base Color',repeat=k!=1);texture(mat,R/'donors/textures'/(swap+'NormalGL.png'),'Normal',.65,k!=1);texture(mat,R/'donors/textures'/(swap+'Roughness.png'),'Roughness',repeat=k!=1);ao=texture(mat,R/'donors/textures'/(swap+'AO.png'),'AO',repeat=k!=1)
  nt=mat.node_tree;mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.55;nt.links.new(dc,mult.inputs[1]);nt.links.new(ao,mult.inputs[2]);basecol=mult.outputs[0]
  if k==2:
   tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.76,.70,.64,1);nt.links.new(basecol,tint.inputs[1]);basecol=tint.outputs[0]
  nt.links.new(basecol,nt.nodes['Principled BSDF'].inputs['Base Color']);assign(o,mat)
 clay=simple('actual textureless neutral clay',(.32,.32,.32),.80);wire=simple('true native topology',(.4,.43,.46));t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.50;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.39,.43,.46,1);mix.inputs[2].default_value=(.023,.029,.034,1);t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
 def light(name,p,targ,size,power,color):
  bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.name=name;o.data.shape='RECTANGLE';o.data.size=size[0];o.data.size_y=size[1];o.data.energy=power;o.data.color=color;look(o,targ);return o
 bpy.ops.object.light_add(type='SUN',location=(-1.1,.24,.55));sun=bpy.context.object;sun.data.energy=1.65;sun.data.angle=.16;sun.data.color=(1.,.91,.78);look(sun,(0,0,0));key=light('shopfront soft reflection',(-.28,.45,.52),(0,0,.01),(.40,.36),9.0,(.78,.87,1));back=light('opposite strip reflection',(.25,-.30,.26),(0,0,.016),(.105,.31),3.5,(1.,.96,.90))
 bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.001;cam.data.clip_end=30;cam.data.sensor_width=36
 bars=[];ws=simple('diagnostic rule light',(.84,.84,.84));bs=simple('diagnostic rule dark',(.025,.03,.035));
 for i in range(10):
  bpy.ops.mesh.primitive_cube_add(size=1,location=(-.190+(i+.5)*.010,-.165,.001));o=bpy.context.object;o.name='proof only 10mm tick '+str(i);o.dimensions=(.010,.009,.002);assign(o,ws if i%2==0 else bs);bars.append(o)
 poses={'beauty':((-.39,-.59,.55),(-.041,-.017,.014),45),'alternate':((.22,.46,.24),(-.052,-.005,.018),31),'neutral':((-.39,-.59,.55),(-.041,-.017,.014),45),'clay':((-.39,-.59,.55),(-.041,-.017,.014),45),'wire':((-.03,-.06,.69),(-.05,-.015,.012),35),'scale':((-.14,-.16,.65),(-.056,-.019,.015),39),'eye-height':((-.42,-.52,1.60),(-.03,-.014,.013),35)}
 ledger={}
 for label,(pos,targ,lens) in poses.items():
  if len(args)>1 and label not in args[1:]:continue
  gray=label in ('clay','wire');cam.location=pos;cam.data.lens=lens;look(cam,targ)
  for k,o in obj.items():assign(o,(wire if label=='wire'else clay)if gray else materials[k]);o.hide_render=False
  for i,o in enumerate(grounds):assign(o,clay if gray else gm[i])
  for o in bars:o.hide_render=label!='scale'
  sun.location=(-1.15,.21,.28)if gray else ((.2,.56,.86)if label=='neutral'else (-1.1,.24,.55));look(sun,(0,0,.015));sun.data.color=(1,1,1)if label in('clay','wire','neutral')else(1.,.91,.78);sun.data.energy=1.9 if gray else 1.5;bg.inputs['Strength'].default_value=.26 if gray else(.65 if label=='neutral'else .44);key.hide_render=gray;back.hide_render=gray or label=='neutral'
  path=out/(label+'.jpg');s.render.filepath=str(path);bpy.ops.render.render(write_still=True);ledger[label]={'image':'proof/visual/'+path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'camera_z_up_m':pos,'target_z_up_m':targ,'lens_mm':lens,'resolution':[s.render.resolution_x,s.render.resolution_y],'actual_receiver':'D-SIDEWALK-003 original imported array mesh; 3 surfaces; grade pivot [1.646,.100,-1.563] subtracted','source':'original production OBJ instances and placement; reference-grade Cycles coating/transmission approximations, not native Godot graphical/physical performance evidence','samples_max':s.cycles.samples,'textureless':gray,'ten_10mm_3D_scale_segments':label=='scale'};print('HEDGEMILL_ACTUAL_FRAME',label,flush=True)
  ledgerfile=P/'proof/camera-ledger.json';current=json.loads(ledgerfile.read_text())if ledgerfile.exists()else{};current.update(ledger);ledgerfile.write_text(json.dumps(current,indent=2)+'\n')
