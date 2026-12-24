"""Actual Cycles CPU proof for an original asset; same OBJ and PNGs as native receiver.
No scenes from another game, image generation or painted-over substitute evidence.
"""
from pathlib import Path
from mathutils import Vector
import bpy,math,hashlib,json,sys,os
D=Path(__file__).resolve().parents[1];P=D/'production';O=D/'previews';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.seed=602;s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.008;s.cycles.samples=128;s.render.threads_mode='FIXED';s.render.threads=3
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_x=752;s.render.resolution_y=508;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Overcast studio');world.use_nodes=True;s.world=world;bk=world.node_tree.nodes.get('Background');bk.inputs[0].default_value=(.71,.79,.91,1);bk.inputs[1].default_value=.24
def simple(name,col,rough=.72):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
def obj(f,n):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name=n;return o
def many(files,name):
 os=[obj(f,name+str(i)) for i,f in enumerate(files)]
 bpy.ops.object.select_all(action='DESELECT')
 for o in os:o.select_set(True)
 bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
real=many(sorted((P/'meshes').glob('*Near_*.obj')),'Two real spun plies per yarn - native warp + fill')
negative=many(sorted((D/'proof').glob('Unturned_*.obj')),'Same 62 physical plies without corner turn');negative.hide_render=True
stock=simple('Original native 512 atlas',(.50,.53,.46));nt=stock.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.48;bs.inputs['Specular IOR Level'].default_value=.24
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
key=light('Broad side daylight',(-.18,-.12,.15),1.7,.12,(1,.89,.78));fill=light('Cool bounce',(.105,.13,.14),.65,.14,(.70,.82,1));rim=light('Shoulder contour',(.084,.148,.105),.49,.072,(1,.97,.91))
camdat=bpy.data.cameras.new('Measured camera');cam=bpy.data.objects.new('Camera',camdat);s.collection.objects.link(cam);s.camera=cam;cam.data.clip_start=.0005;cam.data.clip_end=20
poses={
'beauty':((-.070,-.117,.088),(-.004,0,.0055),.086,'finish'),
'weave_close':((-.026,-.073,.066),(-.008,.002,.0028),.040,'finish'),
'torn_close':((.073,-.078,.043),(.018,-.001,.007),.040,'finish'),
'clay':((.014,-.112,.061),(-.007,0,.0055),.088,'clay'),
'unturned':((.014,-.112,.061),(-.007,0,.0055),.088,'negative'),
'alternate':((.096,.105,.050),(-.005,0,.006),.085,'finish'),
'neutral':((.008,-.011,.154),(-.005,0,.004),.087,'neutral'),
'wire':((-.018,-.06,.095),(-.005,0,.005),.085,'wire'),
'eye_scale':((-.045,-.45,1.55),(-.006,0,.004),None,'finish')}
args=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else list(poses)
for name in args:
 loc,t,width,mode=poses[name];cam.location=loc;point(cam,t);camdat.type='ORTHO' if width else 'PERSP'
 if width:camdat.ortho_scale=width
 else:camdat.angle=math.radians(65)
 real.hide_render=mode=='negative';negative.hide_render=mode!='negative';mat(real,clay if mode=='clay' else wire if mode=='wire' else stock);mat(negative,clay)
 key.data.energy=1.65 if mode in ('clay','negative') else (1.55 if mode=='neutral' else 1.72);fill.data.energy=.29 if mode in ('clay','negative') else (1.05 if mode=='neutral' else .65);rim.data.energy=.49
 s.cycles.samples=152 if mode in ('finish','neutral') else 104
 f=O/('webbing_'+name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
 out=D/'proof/cameras.json';r=json.loads(out.read_text()) if out.exists() else {};r[name]={'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source_obj_sha256':[hashlib.sha256(z.read_bytes()).hexdigest() for z in (sorted((D/'proof').glob('Unturned_*.obj')) if mode=='negative' else sorted((P/'meshes').glob('*Near_*.obj')))],'renderer':'Blender 4.3.2 Cycles CPU; not Godot framebuffer','position_blender_zup':list(loc),'target_blender_zup':list(t),'width_m':width,'mode':mode,'samples_max':s.cycles.samples};out.write_text(json.dumps(r,indent=2)+'\n')
