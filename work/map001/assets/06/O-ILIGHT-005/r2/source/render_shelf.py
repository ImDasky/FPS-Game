"""Blender CPU source study of actual emitted native mesh bytes and original shared PBR data. Mounted test uses actual cold Godot-evaluated A-INT-003 meshes; equivalent lamp is not Godot pixel evidence."""
from pathlib import Path
import bpy,numpy as np,os,json,hashlib,math
from mathutils import Vector,Matrix
r=Path(__file__).resolve().parents[1];maps=r.parents[1];s=r/'production';pr=r/'previews';quick=os.getenv('SHELF_STUDY')=='1';stage=os.getenv('SHELF_STAGE','both');pr.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def linear(k):return k/12.92 if k<=.04045 else ((k+.055)/1.055)**2.4
def co(rgb):return tuple(linear(k)for k in rgb)+(1.,)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=26 if quick else 112;sc.cycles.use_denoising=False;sc.cycles.adaptive_threshold=.046 if quick else .019;sc.cycles.max_bounces=5
sc.render.resolution_x=790;sc.render.resolution_y=474;sc.render.resolution_percentage=52 if quick else 100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('neutral source bench');sc.world.use_nodes=True;background=sc.world.node_tree.nodes.get('Background');background.inputs[0].default_value=(.54,.57,.62,1);background.inputs[1].default_value=.34
def mat(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=co(color);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
def textured(name,paths,scale,strength,ao):
 m=mat(name,(.5,.5,.5),0,.49);nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF');uv=nodes.new('ShaderNodeTexCoord').outputs['UV'];mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(*scale,1);links.new(uv,mapping.inputs[0]);nrm=nodes.new('ShaderNodeNormalMap');nrm.inputs['Strength'].default_value=strength
 def sample(p,non):
  no=nodes.new('ShaderNodeTexImage');i=bpy.data.images.load(str(p),check_existing=True);i.colorspace_settings.name='Non-Color'if non else'sRGB';no.image=i;links.new(mapping.outputs[0],no.inputs['Vector']);return no.outputs['Color']
 col=sample(paths['base'],False);links.new(sample(paths['rough'],True),bs.inputs['Roughness']);links.new(sample(paths['norm'],True),nrm.inputs['Color']);links.new(nrm.outputs['Normal'],bs.inputs['Normal'])
 if ao:
  mx=nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.42;links.new(col,mx.inputs[1]);links.new(sample(paths['ao'],True),mx.inputs[2]);col=mx.outputs[0]
 links.new(col,bs.inputs['Base Color']);return m
powder=maps/'recovery-arch/A-DOOR_FRAME-002/source/native/material';ivory=maps/'recovery-materials/K-PLASTIC-003/production';don=maps/'recovery-arch/A-INT-003/fixture/frozen-reopen'
getmap=lambda stem:dict(base=Path(str(stem)+'_BaseColor.png'),rough=Path(str(stem)+'_Roughness.png'),norm=Path(str(stem)+'_NormalGL.png'),ao=Path(str(stem)+'_AO.png'))
materials=[textured('Original shared 64mm powder',getmap(powder/'TEX_Frame_Powder'),(1.,1.),.125,False),textured('Service ivory molded ends',getmap(ivory/'TEX_URB_MouldLay_003'),(15.625,20.833333333),.25,False),mat('Recessed resilient seats',(.095,.101,.1),0,.81),mat('Pressed optical diffuser',(.835,.824,.769),0,.36),mat('Retained satin spring',(.42,.425,.413),.78,.39)]
bs=materials[3].node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=co((.84,.805,.687));bs.inputs['Emission Strength'].default_value=.46
clay=mat('Single neutral optical chassis clay',(.55,.55,.55),0,.5)
def import_obj(p,mat_):
 bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');ob=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert len(ob)>=1
 for o in ob:o.data.materials.clear();o.data.materials.append(mat_)
 return ob
models=[]
for i,f in enumerate(sorted((s/'meshes').glob('Near_*.obj'))):
 for o in import_obj(f,materials[i]):models.append((o,i))
def aim(o,c):o.rotation_euler=(Vector(c)-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('actual source camera',bpy.data.cameras.new('Player scope'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.003;cam.data.lens=48;cam.data.sensor_width=36
def camera(loc,target):cam.location=Vector(loc);aim(cam,target)
def area(name,loc,target,sz,e,col):
 l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.size=sz;l.energy=e;l.color=col;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;aim(o,target);return o
key=area('broad strip witness',(-.38,-.51,.31),(0,0,-.016),.53,8.5,(1,.94,.86));fill=area('perspective fill',(.31,-.27,-.38),(0,0,-.016),.40,3.7,(.84,.91,1.))
fr=[]
def snap(n):
 p=pr/((('study-' if quick else '')+n)+'.png');sc.render.filepath=str(p);bpy.ops.render.render(write_still=True);fr.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p),'camera_loc_blender':list(cam.location),'source':'actual native OBJ + actual existing PBR texture data in Blender CPU AgX. Not Godot GPU pixels','max_samples':sc.cycles.samples})
if stage in ['both','art']:
 camera((.29,-.73,-.63),(0,0,-.017));snap('01-under-front')
 camera((-.452,-.263,-.281),(-.258,0,-.019));snap('02-return-and-optic')
 if not quick:
  camera((.27,.77,-.47),(0,0,-.015));snap('03-from-rear')
  for o,i in models:o.data.materials[0]=clay
  camera((-.406,-.224,-.116),(-.232,0,-.020));snap('04-clay-fold-and-prisms')
  for o,i in models:o.data.materials[0]=materials[i]
  # Topology is drawn directly from the actual selected native low-metre mesh, not inferred from normals.
  wire=mat('Source topology on neutral clay',(.61,.62,.63),0,.52);nodes=wire.node_tree.nodes;links=wire.node_tree.links;wf=nodes.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs['Size'].default_value=.62;mix=nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.41,.43,.45,1);mix.inputs[2].default_value=(.009,.011,.014,1);links.new(wf.outputs[0],mix.inputs[0]);links.new(mix.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
  for o,i in models:o.data.materials[0]=wire
  camera((-.426,-.174,-.147),(-.266,0,-.021));snap('08-actual-topology')
  for o,i in models:o.data.materials[0]=materials[i]
if stage in ['both','installed']:
 wall=r/'fixture/evaluated-wall';assert (wall/'NicheLiner.obj').exists(),'run actual cold native donor audit first'
 plaster=textured('Original V1 painted plaster',getmap(don/'textures/TEX_URB_Plaster_Painted_001'),(1.,1.),1.,True);concrete=textured('Original V1 cast sill',getmap(don/'textures/TEX_URB_Concrete_Cast_001'),(1.,1.),1.,True);hidden=mat('unexposed folded channels',(.13,.14,.14),.3,.6)
 for p in sorted(wall.glob('*.obj')):import_obj(p,plaster if p.stem not in ['CastSill','EndChannels']else concrete if p.stem=='CastSill'else hidden)
 yy=1.8293+(.105-.055)*(.0007/.073);angle=-math.atan(.0007/.073);X=Matrix.Translation((1.04,-.105,yy))@Matrix.Rotation(angle,4,'X')
 for o,i in models:o.matrix_world=X@o.matrix_world
 key.location=(.24,-1.15,2.18);aim(key,(1.04,-.06,1.46));key.data.size=1.08;key.data.energy=7.;fill.location=(1.9,-.78,1.20);aim(fill,(1.04,-.0,1.55));fill.data.size=.68;fill.data.energy=.83;background.inputs[1].default_value=.058
 mode=os.getenv('SHELF_WASH_MODE','linear'); rig=[];dx=X.to_3x3()@Vector((0,.21643,-.97630))
 def source(x,typ,power):
  l=bpy.data.lights.new('Controlled equivalent local '+typ,typ);ob=bpy.data.objects.new('Same local bias source '+str(x),l);sc.collection.objects.link(ob);ob.location=X@Vector((x,.0023,-.037));aim(ob,ob.location+dx);l.color=(1,.88,.72);l.energy=power
  if typ=='SPOT':l.spot_size=math.radians(108);l.spot_blend=.65;l.shadow_soft_size=.012
  else:l.shape='RECTANGLE';l.size=.565;l.size_y=.014
  rig.append((l,power));return l
 if mode=='spot1':source(0,'SPOT',1.26)
 elif mode=='paired':source(-.147,'SPOT',.63);source(.147,'SPOT',.63)
 else:source(0,'AREA',1.26)
 cam.data.lens=42;camera((1.32,-1.80,1.265),(1.04,-.083,1.491));snap('05-'+mode+'-real-alcove-local-wash')
 if os.getenv('SHELF_ON_ONLY')!='1':
  for l,pow_ in rig:l.energy=0.
  snap('06-'+mode+'-same-alcove-local-light-off')
  if not quick:
   for l,pow_ in rig:l.energy=pow_
   cam.data.lens=46;camera((1.30,-.561,1.485),(1.08,-.093,1.759));snap('07-'+mode+'-real-mounted-close')
(r/'evidence'/((('study-'if quick else'')+'frames-'+stage+(('-'+os.getenv('SHELF_WASH_MODE','linear')) if stage!='art'else ''))+'.json')).write_text(json.dumps(fr,indent=2)+'\n')
