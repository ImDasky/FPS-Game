"""Actual Cycles CPU proof for an original asset; same OBJ and PNGs as native receiver.
No scenes from another game, image generation or painted-over substitute evidence.
"""
from pathlib import Path
from mathutils import Vector
import bpy,math,hashlib,json,sys,os
D=Path(__file__).resolve().parents[1];P=D/'production';O=D/'previews';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.seed=602;s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.008;s.cycles.samples=128;s.render.threads_mode='FIXED';s.render.threads=3
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_x=832;s.render.resolution_y=550;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Overcast studio');world.use_nodes=True;s.world=world;bk=world.node_tree.nodes.get('Background');bk.inputs[0].default_value=(.71,.79,.91,1);bk.inputs[1].default_value=.24
def simple(name,col,rough=.72):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
def obj(f,n):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name=n;return o
real=obj(next((P/'meshes').glob('*Near.obj')),'Washhouse actual native master');negative=obj(D/'proof/UndentedControl.obj','No squeeze/no peeling negative');negative.hide_render=True
stock=simple('Original native 512 atlas',(.50,.53,.46));nt=stock.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.48;bs.inputs['Specular IOR Level'].default_value=.34
for role,key in [('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness')]:
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(next((P/'textures').glob('*'+role+'.png'))));tx.image.colorspace_settings.name='sRGB' if role=='BaseColor' else 'Non-Color'
 if role=='NormalGL':
  nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(tx.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs[key])
 else:nt.links.new(tx.outputs['Color'],bs.inputs[key])
clay=simple('Untextured gray; normal maps disabled',(.30,.30,.30),.76)
wire=simple('Topology',(.3,.3,.3));wn=wire.node_tree;w=wn.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.60;m=wn.nodes.new('ShaderNodeMixRGB');m.inputs[1].default_value=(.38,.45,.43,1);m.inputs[2].default_value=(.012,.013,.014,1);wn.links.new(w.outputs[0],m.inputs[0]);wn.links.new(m.outputs[0],wn.nodes.get('Principled BSDF').inputs['Base Color'])
def mat(o,m):o.data.materials.clear();o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=10,location=(0,0,-.00002));floor=bpy.context.object;mat(floor,simple('Nonproduction neutral ground',(.09,.105,.11),.83))
def point(o,q):o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,pwr,size,col):
 dd=bpy.data.lights.new(name,'AREA');dd.energy=pwr;dd.shape='DISK';dd.size=size;dd.color=col;o=bpy.data.objects.new(name,dd);s.collection.objects.link(o);o.location=loc;point(o,(0,0,.015));return o
key=light('Broad side daylight',(-.36,-.18,.26),4.6,.22,(1,.89,.78));fill=light('Cool bounce',(.21,.23,.20),2.0,.22,(.70,.82,1));rim=light('Shoulder contour',(.12,.27,.20),1.6,.12,(1,.97,.91))
camdat=bpy.data.cameras.new('Measured camera');cam=bpy.data.objects.new('Camera',camdat);s.collection.objects.link(cam);s.camera=cam;cam.data.clip_start=.0005;cam.data.clip_end=20
poses={
'beauty':((.108,-.269,.256),(0,0,.022),.238,'ink'),
'clay_heel':((-.142,-.251,.115),(-.010,0,.018),.223,'clay'),
'undented_control':((-.142,-.251,.115),(-.010,0,.018),.223,'negative'),
'heel_and_label_close':((-.087,-.165,.14),(-.034,-.002,.024),.125,'ink'),
'neck_and_rim_close':((.160,-.132,.112),(.067,.009,.028),.091,'ink'),
'alternate':((-.135,.175,.100),(-.008,0,.02),.243,'ink'),
'neutral':((0,-.055,.270),(0,0,.017),.232,'neutral'),
'wire':((.009,-.14,.23),(0,0,.02),.232,'wire'),
'eye_scale':((.08,-.58,1.55),(0,0,.02),None,'ink')}
for witness in ('strip_r2','strip_geometry_only','strip_r3'):
 poses[witness]=((.160,-.132,.112),(.067,.009,.028),.091,witness)
args=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else list(poses)
old=None;oldmat=None
if any(x.startswith('strip_') for x in args):
 rd=Path(os.environ.get('WASHHOUSE_R2',str(D.parent/'F-CAN_BOTTLE-002')))
 old=obj(next((rd/'production/meshes').glob('*Near.obj')),'Frozen R2 surface witness');old.hide_render=True
 oldmat=stock.copy();oldmat.name='Frozen R2 real resin response'
 for node in oldmat.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image:
   existing=node.image; basename=Path(existing.filepath).name;op=(rd/'production/textures'/basename).resolve()
   prior=bpy.data.images.load(str(op));prior.colorspace_settings.name=existing.colorspace_settings.name;node.image=prior
 strip=light('Independent glancing strip',(0.070,.185,.22),3.0,.22,(1,.98,.94));strip.data.shape='RECTANGLE';strip.data.size=.165;strip.data.size_y=.024;point(strip,(.059,0,.026));strip.hide_render=True
for name in args:
 loc,t,width,mode=poses[name];cam.location=loc;point(cam,t);camdat.type='ORTHO' if width else 'PERSP'
 if width:camdat.ortho_scale=width
 else:camdat.angle=math.radians(70)
 real.hide_render=mode in ('negative','strip_r2');negative.hide_render=mode!='negative';mat(real,clay if mode=='clay' else wire if mode=='wire' else oldmat if mode=='strip_geometry_only' else stock);mat(negative,clay)
 if old:old.hide_render=mode!='strip_r2';mat(old,oldmat);strip.hide_render=not mode.startswith('strip_')
 key.data.energy=5.1 if mode in ('clay','negative') else (3.6 if mode=='neutral' else 4.6);fill.data.energy=.60 if mode in ('clay','negative') else (2.8 if mode=='neutral' else 2.0);rim.data.energy=1.6
 s.cycles.samples=160 if mode in ('ink','neutral') else 96;s.render.resolution_percentage=100 if width and mode in ('ink','neutral') else 86
 if mode.startswith('strip_'):
  # Fixed real strip moves no camera, mesh pose, lens, exposure or color management.
  key.data.energy=1.25;fill.data.energy=.35;rim.data.energy=.25;bk.inputs[1].default_value=.16;s.cycles.samples=144;s.render.resolution_percentage=93
 else:bk.inputs[1].default_value=.24
 f=O/('washhouse_'+name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
 out=D/'proof/camera-ledger.json';r=json.loads(out.read_text()) if out.exists() else {};r[name]={'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'renderer':'Blender 4.3 CPU Cycles (not Godot framebuffer)','sample_max':s.cycles.samples,'camera_m_blender_zup':list(loc),'target_m_blender_zup':list(t),'orthowidth_m':width,'color_mode':mode,'render_obj':'proof/UndentedControl.obj' if mode=='negative' else 'R2-source:production/meshes/SM_URB_WashhouseRefill_002_Near.obj' if mode=='strip_r2' else 'production/meshes/SM_URB_WashhouseRefill_002_Near.obj','roughness_source':'R2-source' if mode in ('strip_r2','strip_geometry_only') else 'R3-source' if mode in ('strip_r3','ink','neutral') else 'disabled'};out.write_text(json.dumps(r,indent=2)+'\n')
