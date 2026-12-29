"""Actual source Cycles CPU render of real Dunmere hollow thin-shell geometry. Camera/glossy paths trace true transmission; explicit thin-shadow approximation only. Shared registered donors loaded at rendering, not packed/duplicated. No Godot GPU or live map claim."""
from pathlib import Path
from mathutils import Vector
import bpy,os,sys,math
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';out=Path(os.environ.get('DUNMERE_OUTPUT',str(p/'proof/visual')));out.mkdir(parents=True,exist_ok=True)
shared=Path(os.environ['DUNMERE_SHARED_SOURCE'])/'work/map001/assets/03';recv=Path(os.environ['DUNMERE_RECEIVER'])/'donors/textures'
bpy.ops.wm.open_mainfile(filepath=str(base/'author/Dunmere_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('DUNMERE_SAMPLES','96'));s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.027;s.cycles.adaptive_min_samples=32;s.cycles.max_bounces=12;s.cycles.transmission_bounces=10;s.cycles.transparent_max_bounces=10;s.cycles.glossy_bounces=5;s.cycles.seed=42
s.render.resolution_x=820;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.18
s.world=bpy.data.worlds.new('neutral real overcast daylight source');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.88,.95,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def tex(t,path,color=False):
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(path),check_existing=True);n.image.colorspace_settings.name='sRGB'if color else'Non-Color';n.extension='REPEAT';return n
def calc(t,op,a,b=None):
 n=t.nodes.new('ShaderNodeMath');n.operation=op
 for i,q in enumerate([a,b]):
  if q is None:continue
  if isinstance(q,(float,int)):n.inputs[i].default_value=q
  else:t.links.new(q,n.inputs[i])
 return n.outputs[0]
def uvscale(t,coord,factors):
 q=t.nodes.new('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=factors;t.links.new(coord,q.inputs[0]);return q.outputs[0]
def sep(t,value):
 q=t.nodes.new('ShaderNodeSeparateColor');t.links.new(value,q.inputs[0]);return q.outputs
def smooth(t,value,a,b):
 q=t.nodes.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b;t.links.new(value,q.inputs[0]);return q.outputs['Result']
clay=mat('actual untextured neutral gray source witness',(.35,.35,.35),.76);wire=mat('actual source triangle topology',(.39,.39,.39),.79);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.38,.39,.4,1);mx.inputs[2].default_value=(.022,.035,.05,1);t.links.new(w.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
obs={k:bpy.data.objects['Dunmere_'+k]for k in ['Near','Far','SmoothNear','SmoothFar']};m=obs['Near'].data.materials[0];t=m.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv=coord.outputs['UV']
poly=shared/'K-PLASTIC-004/r3/production';ivory=shared/'K-PLASTIC-003/production'
normal=tex(t,poly/'TEX_URB_RibbedGraphite_004_NormalGL_Micro.png');t.links.new(uvscale(t,uv,(7.3,9.2,1)),normal.inputs[0]);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.065;t.links.new(normal.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
lay=tex(t,ivory/'TEX_URB_MouldLay_003_Roughness.png');t.links.new(uvscale(t,uv,(5.4,6.8,1)),lay.inputs[0]);lr=sep(t,lay.outputs['Color'])['Red']
shape=tex(t,base/'production/maps/Dunmere_ActualDentContact.png');shape.extension='EXTEND';t.links.new(uv,shape.inputs[0]);q=sep(t,shape.outputs['Color'])
geo=t.nodes.new('ShaderNodeNewGeometry');xyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],xyz.inputs[0]);contact=calc(t,'MULTIPLY',q['Green'],calc(t,'SUBTRACT',1.,smooth(t,xyz.outputs['Z'],.002,.018)))
rough=calc(t,'ADD',calc(t,'ADD',.065,calc(t,'MULTIPLY',lr,.115)),calc(t,'ADD',calc(t,'MULTIPLY',q['Blue'],.155),calc(t,'MULTIPLY',contact,.17)));t.links.new(rough,b.inputs['Roughness'])
uvxyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv,uvxyz.inputs[0]);band=calc(t,'MULTIPLY',smooth(t,uvxyz.outputs['X'],.898,.912),calc(t,'SUBTRACT',1.,smooth(t,uvxyz.outputs['X'],.936,.946)))
color=t.nodes.new('ShaderNodeMixRGB');color.inputs[1].default_value=(.98,.995,.985,1);color.inputs[2].default_value=(.24,.48,.43,1);t.links.new(calc(t,'MULTIPLY',band,.54),color.inputs[0])
dust=tex(t,recv/'TEX_URB_Concrete_Cast_001_BaseColor.png',True);t.links.new(uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1)),dust.inputs[0]);mix=t.nodes.new('ShaderNodeMixRGB');t.links.new(calc(t,'MULTIPLY',contact,.14),mix.inputs[0]);t.links.new(color.outputs[0],mix.inputs[1]);t.links.new(dust.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],b.inputs['Base Color'])
# Genuine material optical path through duplicated physical wall interfaces, explicitly separate from native alpha shader.
b.inputs['Metallic'].default_value=0;b.inputs['IOR'].default_value=1.47;b.inputs['Transmission Weight'].default_value=.995
lp=t.nodes.new('ShaderNodeLightPath');sh=t.nodes.new('ShaderNodeBsdfTransparent');sh.inputs['Color'].default_value=(.97,.99,.98,1)
mix=t.nodes.new('ShaderNodeMixShader');t.links.new(lp.outputs['Is Shadow Ray'],mix.inputs[0]);t.links.new(b.outputs['BSDF'],mix.inputs[1]);t.links.new(sh.outputs['BSDF'],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs['Surface'])
# Actual original shared sidewalk concrete on detached visual witness plane.
fmat=mat('actual original project Concrete040 detached receiver',(.32,.32,.31),.77);t=fmat.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv0=uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1))
for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 q=tex(t,recv/f'TEX_URB_Concrete_Cast_001_{ch}.png',ch=='BaseColor');t.links.new(uv0,q.inputs[0])
 if ch=='NormalGL':
  nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.55;t.links.new(q.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs[key])
 else:t.links.new(q.outputs['Color'],b.inputs[key])
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,0,-.00003));floor=bpy.context.object;floor.data.materials.append(fmat)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,target,size,power,color):
 bpy.ops.object.light_add(type='AREA',location=pos);q=bpy.context.object;q.name=n;q.data.shape='RECTANGLE';q.data.size=size[0];q.data.size_y=size[1];q.data.energy=power;q.data.color=color;look(q,target);return q
bpy.ops.object.light_add(type='SUN',location=(-.7,.5,.31));sun=bpy.context.object;sun.data.energy=1.25;sun.data.angle=.12;sun.data.color=(1,.94,.87);look(sun,(0,0,.02))
key=area('physically reflected wide overhead window',(-.14,.08,.52),(0,0,.02),(.30,.22),6.,(.90,.95,1))
rim=area('actual side neutral strip',(.24,-.28,.23),(0,0,.02),(.12,.23),2.4,(1,.97,.90))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.0007;cam.data.clip_end=40;cam.data.sensor_width=36;s.camera=cam
bars=[];stripes=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.10+(i+.5)*.02,-.061,.002));o=bpy.context.object;o.scale=(.02,.010,.004);o.data.materials.append(mat('scale'+str(i),(.88,.88,.88)if i%2==0 else(.025,.025,.025),.8));bars.append(o)
for i in range(14):
 bpy.ops.mesh.primitive_plane_add(size=1,location=(-.129+i*.02,0,-.00002));o=bpy.context.object;o.scale=(.0099,.18,1);o.data.materials.append(mat('actual background optical strip'+str(i),(.88,.88,.88)if i%2==0 else(.035,.035,.035),.86));stripes.append(o)
views={'beauty':((.30,.30,.225),(0,0,.018),62),'alternate':((-.31,-.285,.18),(0,0,.018),61),'clay':((.30,.30,.225),(0,0,.018),62),'clean-gray-control':((.30,.30,.225),(0,0,.018),62),'neutral':((.30,.30,.225),(0,0,.018),62),'topology':((-.055,.10,.41),(0,0,.018),54),'mouth-close':((.195,-.055,.073),(.125,0,.025),65),'mouth-gray':((.195,-.055,.073),(.125,0,.025),65),'scale':((.30,.35,.25),(0,-.022,.016),56),'far':((.30,.30,.225),(0,0,.018),62),'top':((.055,.12,.40),(0,0,.018),54),'optical-check':((.04,.23,.15),(0,0,.019),44),'optical-floor-only':((.04,.23,.15),(0,0,.019),44),'player-ground':((-.41,.59,1.60),(0,0,.018),46)}
for label in (sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else views):
 pos,target,lens=views[label];cam.location=pos;cam.data.lens=lens;look(cam,target)
 gray=label in('clay','clean-gray-control','topology','mouth-gray');tier='Far'if label=='far'else'SmoothNear'if label=='clean-gray-control'else'Near'
 for k,o in obs.items():
  o.hide_viewport=False;o.hide_render=k!=tier or label=='optical-floor-only';o.data.materials.clear();o.data.materials.append(wire if label=='topology'else clay if gray else m)
 for o in bars:o.hide_render=label!='scale'
 for o in stripes:o.hide_render=label not in ('optical-check','optical-floor-only')
 floor.data.materials[0]=clay if gray else fmat
 if gray:sun.location=(-.66,.34,.17);sun.data.energy=2.15;sun.data.color=(1,1,1);key.hide_render=True;rim.hide_render=True
 elif label=='neutral':sun.location=(.24,.66,.51);sun.data.energy=1.55;sun.data.color=(1,1,1);key.hide_render=False;rim.hide_render=True
 else:sun.location=(-.7,.5,.31);sun.data.energy=1.25;sun.data.color=(1,.96,.89);key.hide_render=False;rim.hide_render=False
 look(sun,(0,0,.02));s.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True);print('DUNMERE_FRAME',label,flush=True)
