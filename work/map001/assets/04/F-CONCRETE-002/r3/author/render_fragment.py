"""Actual offline original actual-native surface photographs: relit Cycles CPU, no Godot framebuffer claims.
Control removes the registered coarse mineral relief only and uses identical camera, shape datum and lighting."""
import bpy,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];P=D/'production';O=D/'previews'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.seed=81;s.cycles.max_bounces=4;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.009;s.render.threads_mode='FIXED';s.render.threads=2
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_x=760;s.render.resolution_y=490;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Gray daylight');world.use_nodes=True;s.world=world;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.72,.79,.88,1);bg.inputs[1].default_value=.19
def mm(name,c,r=.7):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;return m
def mesh(p,n):
 bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name=n;return o
real=mesh(next((P/'meshes').glob('*Near.obj')),'Nosing original source');neg=mesh(D/'proof/NoCoarseRelief.obj','No coarse mineral relief control');neg.hide_render=True
clay=mm('Single gray, no normal texture',(.28,.28,.28),.78);mat=mm('Original material atlas',(.34,.33,.3));nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.38
for k,role in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(next((P/'textures').glob('*'+k+'.png'))));node.image.colorspace_settings.name='sRGB' if k=='BaseColor' else 'Non-Color'
 if k=='NormalGL':
  norm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(node.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
 else:nt.links.new(node.outputs['Color'],bs.inputs[role])
# Blender studio uses physically traced contact; native AO map is included separately, not multiplied into albedo.
wire=mm('Actual triangular wire overlay',(.4,.4,.4));wn=wire.node_tree;w=wn.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.65;mix=wn.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.52,.55,.50,1);mix.inputs[2].default_value=(.045,.05,.06,1);wn.links.new(w.outputs[0],mix.inputs[0]);wn.links.new(mix.outputs[0],wn.nodes.get('Principled BSDF').inputs['Base Color'])
def apply(o,m):o.data.materials.clear();o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.00002));floor=bpy.context.object;apply(floor,mm('Nonasset studio floor',(.075,.086,.092),.83))
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,p,pow,size,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=pow;d.shape='DISK';d.size=size;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;look(o,(0,0,.022));return o
key=light('Directional broad side',(-.255,-.142,.19),4.1,.14,(1,.92,.80));fill=light('North window fill',(.18,.18,.16),1.4,.20,(.73,.83,1));rim=light('Back edge',(.14,-.17,.095),.80,.13,(.83,.91,1))
cd=bpy.data.cameras.new('Scale locked');cam=bpy.data.objects.new('Camera',cd);s.collection.objects.link(cam);s.camera=cam;cd.clip_start=.001;cd.clip_end=10
views={'beauty':((.162,-.204,.159),(0,0,.022),.202,'mat'),'face_close':((.065,-.181,.084),(.014,-.023,.023),.111,'mat'),'clay':((.065,-.181,.084),(.014,-.023,.023),.111,'clay'),'no_coarse_control':((.065,-.181,.084),(.014,-.023,.023),.111,'negative'),'formed_front':((-.105,.176,.118),(-.004,.014,.025),.184,'mat'),'neutral':((.115,-.13,.228),(-.002,-.004,.023),.205,'neutral'),'wire':((.13,-.18,.17),(0,0,.022),.201,'wire'),'eye_scale':((.08,-.64,1.55),(0,0,.022),None,'mat')}
args=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else list(views)
for name in args:
 pos,target,width,mode=views[name];cam.location=pos;look(cam,target);cd.type='ORTHO' if width else 'PERSP'
 if width:cd.ortho_scale=width
 else:cd.angle=math.radians(70)
 real.hide_render=mode=='negative';neg.hide_render=mode!='negative';apply(neg,clay);apply(real,clay if mode=='clay' else wire if mode=='wire' else mat)
 key.data.energy=4.5 if mode in ('clay','negative') else (3.2 if mode=='neutral' else 4.1);fill.data.energy=.66 if mode in ('clay','negative') else (2.15 if mode=='neutral' else 1.4);s.cycles.samples=112 if mode in ('mat','neutral') else 92
 f=O/('precast_'+name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
 p=D/'proof/camera-ledger.json';r=json.loads(p.read_text()) if p.exists() else {};r[name]={'path':f.relative_to(D).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source_renderer':'Blender 4.3.2 Cycles CPU on exact emitted original OBJ; no actual Godot pixels','samples':s.cycles.samples,'mode':mode,'camera_m_blender_z_up':pos,'target_m_blender_z_up':target,'orthowidth_m':width};p.write_text(json.dumps(r,indent=2)+'\n')
