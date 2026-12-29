"""True Blender source physical CPU dielectric reference, explicit thin shadow-ray throughput approximation, not shader pixel parity or live Godot. 
Original shared project donor images read only at render-time; no new donor copies packed.
Actual physical flat controls and gray geometry witness available.
"""
from pathlib import Path
from mathutils import Vector
import bpy,sys,os,math,json
p=Path(__file__).resolve().parents[1];out=Path(os.environ.get('HARTHFEN_OUTPUT',str(p/'proof/visual')));out.mkdir(parents=True,exist_ok=True)
shared=Path(os.environ['HARTHFEN_SHARED_SOURCE'])/'work/map001/assets/04/F-GLASS_PILE-002/r4/production/maps'
recv=Path(os.environ['HARTHFEN_RECEIVER'])/'donors/textures'
data=json.loads((p/'proof/source-geometry.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(p/'author/Harthfen_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('HARTHFEN_SAMPLES','64'));s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025;s.cycles.adaptive_min_samples=48;s.cycles.max_bounces=10;s.cycles.transmission_bounces=8;s.cycles.transparent_max_bounces=8;s.cycles.glossy_bounces=5;s.cycles.seed=31
s.render.resolution_x=860;s.render.resolution_y=620;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.20
s.world=bpy.data.worlds.new('Daylight sky neutral studio environment');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.83,.90,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def tex(t,path,color=False):
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(path),check_existing=True);n.image.colorspace_settings.name='sRGB'if color else 'Non-Color';n.extension='EXTEND';return n
clay=mat('actual untextured neutral gray source witness',(.34,.34,.34),.78)
wire=mat('actual mesh topology view',(.38,.38,.38),.78);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.53;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.38,.385,.39,1);mix.inputs[2].default_value=(.023,.043,.055,1);t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
orig={}
for tier in ['Near','Far','FlatNear','FlatFar']:
 for n,q in data.items():
  o=bpy.data.objects[f'{tier}_{n}'];orig[o.name]=o.data.materials[0];o.hide_viewport=False
# Exact original shared authorized source material maps, loaded but never saved as duplicated source bytes.
for m in set(orig.values()):
 t=m.node_tree;b=t.nodes['Principled BSDF'];a=tex(t,shared/'Comber_Control.png');sep=t.nodes.new('ShaderNodeSeparateColor');t.links.new(a.outputs['Color'],sep.inputs['Color']);t.links.new(sep.outputs['Red'],b.inputs['Roughness'])
 n=tex(t,shared/'Comber_MicroNormalGL.png');nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.6;t.links.new(n.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
 # Standard explicit thin-Glazing shadow-ray approximation: direct lighting reaches the actual floor below.
 # Camera/glossy paths remain real transmission/refraction through true closed native geometry. No alpha card.
 lp=t.nodes.new('ShaderNodeLightPath');sh=t.nodes.new('ShaderNodeBsdfTransparent');sh.inputs['Color'].default_value=(.94,.98,.955,1)
 mix=t.nodes.new('ShaderNodeMixShader');t.links.new(lp.outputs['Is Shadow Ray'],mix.inputs[0]);t.links.new(b.outputs['BSDF'],mix.inputs[1]);t.links.new(sh.outputs['BSDF'],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs['Surface'])

# Original pinned street concrete PBR donor, no new library/source copy. Calibration plane only, not native map scene.
floor_mat=mat('Actual original D-SIDEWALK-003 shared concrete receiving surface',(.32,.32,.31),.77);t=floor_mat.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');sc=t.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/1.40;t.links.new(coord.outputs['Object'],sc.inputs[0])
for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 n=tex(t,recv/f'TEX_URB_Concrete_Cast_001_{ch}.png',ch=='BaseColor');n.extension='REPEAT';t.links.new(sc.outputs[0],n.inputs[0])
 if ch=='NormalGL':
  nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.57;t.links.new(n.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs[key])
 else:t.links.new(n.outputs['Color'],b.inputs[key])
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,0,-.000055));floor=bpy.context.object;floor.name='actual licensed concrete test plane';floor.data.materials.append(floor_mat)
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,size,power,color):
 bpy.ops.object.light_add(type='AREA',location=pos);q=bpy.context.object;q.name=name;q.data.shape='RECTANGLE';q.data.size=size[0];q.data.size_y=size[1];q.data.energy=power;q.data.color=color;look(q,target);return q
bpy.ops.object.light_add(type='SUN',location=(-.7,.5,.35));sun=bpy.context.object;sun.data.energy=1.55;sun.data.angle=.060;sun.data.color=(1,.93,.85);look(sun,(0,0,0))
key=area('Broad actual reflected window light',(.24,-.43,.40),(0,0,0),(.17,.20),3.5,(.88,.95,1))
rim=area('Opposite neutral soft reflected card',(-.4,.25,.31),(0,0,0),(.16,.24),2.5,(1,.94,.85))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.001;cam.data.clip_end=40;cam.data.sensor_width=36;s.camera=cam
# Physical 100mm scale chain test-only (not part of asset). Actual opaque background checker test-only.
bars=[]
for j in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.05+(j+.5)*.01,-.081,.0012));ob=bpy.context.object;ob.scale=(.01,.008,.0024);ob.data.materials.append(mat('scale-'+str(j),(.88,.88,.88)if j%2==0 else(.025,.025,.025),.85));bars.append(ob)
witness=[]
for j in range(14):
 bpy.ops.mesh.primitive_plane_add(size=1,location=(-.102+j*.014,0,-.000035));ob=bpy.context.object;ob.scale=(.0068,.23,1);ob.data.materials.append(mat('test-only background strip '+str(j),(.90,.90,.90)if j%2==0 else(.07,.07,.07),.84));witness.append(ob)
views={'beauty':((-.13,.31,.155),(-.009,0,.0014),52),'alternate':((.16,-.285,.15),(-.012,0,.0014),53),'neutral':((-.13,.31,.155),(-.009,0,.0014),52),'clay':((-.13,.31,.155),(-.009,0,.0014),52),'topology':((-.055,.12,.32),(-.01,0,.0014),43),'top':((-.045,.10,.331),(-.01,0,.0014),47),'far':((-.13,.31,.155),(-.009,0,.0014),52),'grazing-edge':((-.083,.152,.021),(-.025,.013,.0018),89),'grazing-gray':((-.083,.152,.021),(-.025,.013,.0018),89),'grazing-flat-negative':((-.083,.152,.021),(-.025,.013,.0018),89),'scale':((-.145,.275,.19),(-.012,-.018,.002),48),'optical-check':((-.027,.185,.09),(-.014,.005,.0018),63),'optical-floor-only':((-.027,.185,.09),(-.014,.005,.0018),63),'player-ground':((-.37,.54,1.60),(-.006,0,.002),42)}
for label in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else views):
 pos,target,lens=views[label];cam.location=pos;cam.data.lens=lens;look(cam,target)
 gray=label in ('clay','topology','grazing-gray','grazing-flat-negative')
 tier='FlatNear'if label=='grazing-flat-negative'else'Far'if label=='far'else'Near'
 for n in data:
  for k in ['Near','Far','FlatNear','FlatFar']:
   ob=bpy.data.objects[f'{k}_{n}'];ob.hide_render=k!=tier or label=='optical-floor-only';ob.data.materials.clear();ob.data.materials.append(wire if label=='topology'else clay if gray else orig[ob.name])
 for ob in bars:ob.hide_render=label!='scale'
 for ob in witness:ob.hide_render=label not in ('optical-check','optical-floor-only')
 floor.data.materials[0]=clay if gray else floor_mat
 if gray:
  sun.location=(.84,.2,.24);sun.data.energy=2.1;sun.data.color=(1,1,1);key.hide_render=True;rim.hide_render=True
 elif label=='neutral':
  sun.location=(.24,-.56,.42);sun.data.energy=1.8;sun.data.color=(1,1,1);key.hide_render=False;rim.hide_render=True
 elif label in ('optical-check','optical-floor-only'):
  sun.location=(-.54,.2,.5);sun.data.energy=1.2;sun.data.color=(1,1,1);key.hide_render=False;rim.hide_render=True
 else:
  sun.location=(-.70,.5,.35);sun.data.energy=1.55;sun.data.color=(1,.93,.85);key.hide_render=False;rim.hide_render=False
 look(sun,(0,0,0));s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True);print('HARTHFEN_FRAME',label,flush=True)
