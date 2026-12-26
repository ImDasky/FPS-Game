"""Blender CPU visual inspection of actual Farrow Godot exported triangle arrays and imported PBR textures, not game screenshots."""
from pathlib import Path
import os,sys,json,hashlib,math,bpy,numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; native,p,output,helper=map(lambda x:Path(x).resolve(),args[:4]);selected=set(args[4].split(',')) if len(args)>4 else None
sys.path.insert(0,str(helper.parent));from verified_corner_normals import assign
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
note=json.loads((native/'native.json').read_text());assert note['pass']
# Retain shot provenance for both versions; same photo rig and exposure.

output.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=56;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.012;S.cycles.seed=33029;S.cycles.use_denoising=False
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.view_settings.view_transform='AgX';S.view_settings.look='None';S.render.image_settings.color_mode='RGB';S.render.image_settings.file_format='PNG';S.render.resolution_percentage=82;S.render.film_transparent=False
world=bpy.data.worlds.new('soft skylight');world.use_nodes=True;S.world=world;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.82,.87,1.,1);bg.inputs[1].default_value=.28
def linRGB(rgb):
 s=np.asarray(rgb)/255;return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4).tolist()
def mat(name,col,ruff,spec=.36):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ruff;b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=spec;return m,b
def working(nm,normal,rough=True):
 m,b=mat(nm,linRGB([158,153,140]),.80);ln=m.node_tree.links.new
 for fn,k in [('Farrow_BaseColor.png','base'),('Farrow_AO_Rough_Wear.png','roles'),('Farrow_'+normal+'.png','normal')]:
  vc=next(x for x in note['fields'] if Path(x['path']).name==fn);assert h(p/fn)==vc['sha']
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/fn),check_existing=True);t.image.colorspace_settings.name='sRGB' if k=='base' else 'Non-Color';t.interpolation='Linear';t.extension='REPEAT'
  if k=='base':ln(t.outputs['Color'],b.inputs['Base Color'])
  elif k=='roles' and rough:
   sep=m.node_tree.nodes.new('ShaderNodeSeparateColor');ln(t.outputs['Color'],sep.inputs[0]);ln(sep.outputs['Green'],b.inputs['Roughness'])
  elif k=='normal':
   n=m.node_tree.nodes.new('ShaderNodeNormalMap');n.space='TANGENT';n.uv_map='native normalized metric UV';n.inputs['Strength'].default_value=1.;ln(t.outputs['Color'],n.inputs['Color']);ln(n.outputs[0],b.inputs['Normal'])
 return m
physical=working('sanded trowel skim / physical','NormalPhysical');flat=working('sanded trowel skim / far','NormalFlat');fixed=working('deliberately uniform roughness','NormalPhysical',False);clay=mat('neutral clay inspect, no texture',(.36,.365,.37),.72)[0];bulk=mat('raw end of skim',linRGB([147,140,123]),.87)[0];floor_mat=mat('studio surround',(.14,.15,.16),.81)[0]
coord=lambda x:np.column_stack((x[:,0],-x[:,2],x[:,1]))
imgs={};ns=[]
for tag in ['near','far']:
 f=native/(tag+'.json');nr=next(x for x in note['meshes'] if x['mode']==(0 if tag=='near' else 1));assert h(f)==nr['sha256']
 obs=[]
 for i,a in enumerate(json.loads(f.read_text())):
  pos=coord(np.array(a['p']));norm=coord(np.array(a['n']));ix=np.array(a['indices'])[:,[0,2,1]];uv=np.array(a['uv']);uv[:,1]=1-uv[:,1]
  me=bpy.data.meshes.new(tag+' surface '+str(i));me.from_pydata(pos,[],ix);me.update();ns.append(assign(me,norm,tag+str(i),.1));u=me.uv_layers.new(name='native normalized metric UV');uvs=np.array([uv[loop.vertex_index] for loop in me.loops]);u.data.foreach_set('uv',uvs.flatten())
  ob=bpy.data.objects.new(tag+str(i),me);S.collection.objects.link(ob);me.materials.append((physical if tag=='near' else flat) if i==0 else bulk);obs.append(ob)
 imgs[tag]=obs
(output/'true-native-corners.json').write_text(json.dumps(ns,indent=2)+'\n')
# Real copies of the same already-constructed mesh: two by two chart without duplication in native library.
repeat=[]
for dx,dz in [(.384,0.),(0.,-.384),(.384,-.384)]:
 for ob in imgs['near']:
  cp=ob.copy();cp.data=ob.data;cp.location=(dx,0,dz);S.collection.objects.link(cp);repeat.append(cp)
bpy.ops.mesh.primitive_plane_add(size=5,location=(.192,.001,-.384));floor=bpy.context.object;floor.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=40,radius=.082,location=(.192,-.024,-.192));sphere=bpy.context.object;sphere.data.uv_layers.active.name='native normalized metric UV'
for uv in sphere.data.uv_layers.active.data:uv.uv=(uv.uv.x*.082*2*math.pi/.384,uv.uv.y*.082*math.pi/.384)
for pl in sphere.data.polygons:pl.use_smooth=True
sphere.data.materials.append(flat)
def light(name,xyz,color):
 data=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,data);S.collection.objects.link(ob);ob.location=xyz;data.shape='RECTANGLE';data.color=color;return ob
key=light('low window key',(-.36,-.1,.22),(1.,.963,.88));fill=light('diffuse sky',(.55,-.54,.38),(.82,.90,1.))
def aim(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def lset(kind,target=(.192,0,-.192)):
 if kind=='rake':key.location=(-.38,-.092,-.135);key.data.energy=38;key.data.size=.16;key.data.size_y=.32;fill.data.energy=1.1;bg.inputs[1].default_value=.11
 elif kind=='reverse':key.location=(.78,-.091,-.30);key.data.energy=40;key.data.size=.18;key.data.size_y=.31;fill.data.energy=1.2;bg.inputs[1].default_value=.12
 elif kind=='low':key.location=(.62,-.15,.12);key.data.energy=8;key.data.size=.38;key.data.size_y=.4;fill.data.energy=1.2;bg.inputs[1].default_value=.09
 else:key.location=(-.33,-.42,.38);key.data.energy=20;key.data.size=.4;key.data.size_y=.45;fill.data.energy=4;bg.inputs[1].default_value=.20
 fill.data.size=.62;fill.data.size_y=.47;aim(key,target);aim(fill,target)
def variant(mode='near',gray=False,uniform=False,tiles=False,show_floor=False):
 for tag,obs in imgs.items():
  for j,o in enumerate(obs):
   o.hide_render=tag!=mode;o.data.materials[0]=clay if gray else bulk if j else fixed if uniform else physical if tag=='near' else flat
 for o in repeat:o.hide_render=not tiles
 sphere.hide_render=mode!='sphere';floor.hide_render=not show_floor
cam=bpy.data.cameras.new('player-distance and material inspection optics');co=bpy.data.objects.new('camera',cam);S.collection.objects.link(co);S.camera=co;cam.type='ORTHO';cam.clip_start=.00004;cam.clip_end=6
def setcam(xyz,t,width,dim=(720,500)):
 co.location=xyz;aim(co,t);cam.ortho_scale=width;S.render.resolution_x,S.render.resolution_y=dim
ledger=json.loads((output/'actual-shots.json').read_text()) if (output/'actual-shots.json').exists() else {}
def shot(key,note_s):
 if selected is not None and key not in selected:return
 path=output/(key+'.png');S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 ledger[key]={'sha256':h(path),'bytes':path.stat().st_size,'scope':'Actual Blender 4.3.2 Cycles CPU source inspection from native Godot exported triangle array, not a game screenshot.','what':note_s,'seed':S.cycles.seed,'samples_cap':S.cycles.samples,'camera':list(co.location),'camera_q':list(co.rotation_euler.to_quaternion()),'width_m':cam.ortho_scale,'key_light':list(keylight.location),'field_pins':[x['sha'] for x in note['fields']]};(output/'actual-shots.json').write_text(json.dumps(ledger,indent=2)+'\n')
keylight=key
variant(show_floor=True);lset('neutral');setcam((.52,-.70,.11),(.192,0,-.191),.676);shot('01-panel-neutral','Complete physical panel and cut rim in neutral light; 384 mm across.')
variant();lset('rake');setcam((.335,-.40,-.04),(.183,0,-.19),.278);shot('02-blade-rake','278 mm inspection of broad floated shoulders, close source optics and native physical wall.')
variant(gray=True);shot('03-clay-physical','Same exact camera and lighting. Constant gray without pigment, normals or roughness texture.')
variant('far',gray=True);shot('04-clay-flat-control','Same exact camera and lighting. Flat geometry, constant gray; no drawn float marks.')
variant();lset('reverse');setcam((.292,-.207,-.113),(.098,0,-.103),.106);shot('05-skim-close','106 mm view of exposed sanded skim loss, opposite raking light. No fabricated chip geometry.')
variant(uniform=True);shot('06-forced-roughness','Matched source with only roughness forced to constant .80 across compressed beds.')
variant(tiles=True);lset('neutral',(.384,0,-.384));setcam((.52,-1.15,-.18),(.378,0,-.374),.850,(760,560));shot('07-tile-span','4 adjacent copies of actual near mesh; true repeated material at .768m horizontal and vertical, no concealment.')
variant('sphere');lset('neutral');setcam((.29,-.54,-.02),(.192,-.024,-.192),.210);shot('08-optical-sphere','Flat-scale full-profile normal on an inspection sphere; no macro geometry claim for sphere.')
variant();lset('low');setcam((-.12,-.66,-.10),(.192,0,-.192),.393);shot('09-low-opposite','Whole wall distance in lower indoor illumination.')
