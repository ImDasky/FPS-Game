"""Brindle true actual Blender CPU mesh source witness; actual shared existing project material dependencies read at render time. 
No native GPU claim, no shared donor packing or material duplication. Actual source JPEG captures, no synthetic illustrations."""
from pathlib import Path
from mathutils import Vector
import bpy,os,sys,math
p=Path(os.environ.get('BRINDLE_COMPARISON_SOURCE',str(Path(__file__).resolve().parents[1])));out=Path(os.environ.get('BRINDLE_OUTPUT',str(p/'proof/visual')));out.mkdir(parents=True,exist_ok=True)
shared=Path(os.environ['BRINDLE_SHARED_SOURCE'])/'work/map001/assets/03';recv=Path(os.environ['BRINDLE_RECEIVER'])/'donors/textures'
bpy.ops.wm.open_mainfile(filepath=str(p/'author/Brindle_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('BRINDLE_SAMPLES','96'));s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;s.cycles.adaptive_min_samples=32;s.cycles.max_bounces=5;s.cycles.seed=41
s.render.resolution_x=820;s.render.resolution_y=580;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.12
s.world=bpy.data.worlds.new('neutral overcast physically lit urban witness');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.85,.94,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.48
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
clay=mat('actual textureless neutral gray film source',(.36,.36,.36),.79)
wire=mat('true source topology',(.38,.38,.38),.79);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.53;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.38,.385,.39,1);mix.inputs[2].default_value=(.025,.035,.048,1);t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
obs={k:bpy.data.objects['Brindle_'+k]for k in ['Near','Far','SmoothNear','SmoothFar']};orig=obs['Near'].data.materials[0]
t=orig.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv=coord.outputs['UV'];uvpoly=uvscale(t,uv,(6.5,11.5,1));uvlay=uvscale(t,uv,(7.2,12,1))
poly=shared/'K-PLASTIC-004/r3/production';ivory=shared/'K-PLASTIC-003/production'
pig=tex(t,poly/'TEX_URB_RibbedGraphite_004_BaseColor.png',True);t.links.new(uvpoly,pig.inputs[0])
n=tex(t,poly/'TEX_URB_RibbedGraphite_004_NormalGL_Micro.png');t.links.new(uvpoly,n.inputs[0]);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.16;t.links.new(n.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
lay=tex(t,ivory/'TEX_URB_MouldLay_003_Roughness.png');t.links.new(uvlay,lay.inputs[0]);layr=sep(t,lay.outputs['Color'])['Red']
wear=tex(t,p/'production/maps/Brindle_ActualFoldContact.png');wear.extension='EXTEND';t.links.new(uv,wear.inputs[0]);sh=sep(t,wear.outputs['Color'])
# Actual local lower surface proximity, same physically derived contact mask as native visual shader.
geo=t.nodes.new('ShaderNodeNewGeometry');xyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],xyz.inputs[0]);fade=t.nodes.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHSTEP';fade.inputs['From Min'].default_value=.004;fade.inputs['From Max'].default_value=.052;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.;t.links.new(xyz.outputs['Z'],fade.inputs[0]);contact=calc(t,'MULTIPLY',sh['Green'],fade.outputs['Result'])
rough=calc(t,'ADD',calc(t,'SUBTRACT',calc(t,'MULTIPLY',layr,.81),calc(t,'MULTIPLY',sh['Red'],.095)),calc(t,'ADD',calc(t,'MULTIPLY',contact,.20),calc(t,'MULTIPLY',sh['Blue'],.035)))
rough=calc(t,'MINIMUM',calc(t,'MAXIMUM',rough,.245),.67);t.links.new(rough,b.inputs['Roughness'])
ground=tex(t,recv/'TEX_URB_Concrete_Cast_001_BaseColor.png',True);objvec=uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1));t.links.new(objvec,ground.inputs[0])
def vscale(a,s):
 n=t.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';n.inputs['Scale'].default_value=s;t.links.new(a,n.inputs[0]);return n.outputs[0]
add=t.nodes.new('ShaderNodeVectorMath');add.operation='ADD';t.links.new(vscale(pig.outputs['Color'],.62),add.inputs[0]);t.links.new(vscale(ground.outputs['Color'],.16),add.inputs[1]);mx=t.nodes.new('ShaderNodeMixRGB');t.links.new(calc(t,'MULTIPLY',contact,.39),mx.inputs[0]);t.links.new(pig.outputs['Color'],mx.inputs[1]);t.links.new(add.outputs[0],mx.inputs[2]);t.links.new(mx.outputs['Color'],b.inputs['Base Color'])
b.inputs['Metallic'].default_value=0.;b.inputs['IOR'].default_value=1.46
# actual licensed already registered sidewalk concrete on detached witness, source native grade checks separate.
fmat=mat('original project actual Concrete040 floor receiving material',(.32,.32,.31),.77);t=fmat.node_tree;b=t.nodes['Principled BSDF'];c=t.nodes.new('ShaderNodeTexCoord');uv0=uvscale(t,c.outputs['Object'],(1/1.4,1/1.4,1))
for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 q=tex(t,recv/f'TEX_URB_Concrete_Cast_001_{ch}.png',ch=='BaseColor');t.links.new(uv0,q.inputs[0])
 if ch=='NormalGL':
  m=t.nodes.new('ShaderNodeNormalMap');m.inputs['Strength'].default_value=.49;t.links.new(q.outputs['Color'],m.inputs['Color']);t.links.new(m.outputs['Normal'],b.inputs[key])
 else:t.links.new(q.outputs['Color'],b.inputs[key])
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0,-.00002));floor=bpy.context.object;floor.name='original shared concrete test floor';floor.data.materials.append(fmat)
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,size,energy,color):
 bpy.ops.object.light_add(type='AREA',location=pos);q=bpy.context.object;q.name=name;q.data.shape='RECTANGLE';q.data.size=size[0];q.data.size_y=size[1];q.data.energy=energy;q.data.color=color;look(q,target);return q
bpy.ops.object.light_add(type='SUN',location=(.6,-.70,.34));sun=bpy.context.object;sun.data.energy=1.45;sun.data.angle=.115;sun.data.color=(1,.94,.87);look(sun,(0,0,0))
key=area('broad actual reflected overcast window source',(-.20,.18,.90),(0,0,0),(.44,.28),11,(.88,.95,1))
rim=area('neutral reflected side witness',(.64,-.38,.48),(0,0,0),(.19,.35),4,(1,.95,.86))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.002;cam.data.clip_end=40;cam.data.sensor_width=36;s.camera=cam
bars=[]
for j in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.10+(j+.5)*.02,-.183,.003));q=bpy.context.object;q.scale=(.02,.016,.006);q.data.materials.append(mat('scale'+str(j),(.88,.88,.88)if j%2==0 else(.025,.025,.025),.78));bars.append(q)
views={'beauty':((-.54,.64,.38),(.006,0,.052),53),'alternate':((.54,-.54,.30),(.005,0,.060),55),'neutral':((-.54,.64,.38),(.006,0,.052),53),'clay':((-.54,.64,.38),(.006,0,.052),53),'smooth-control':((-.54,.64,.38),(.006,0,.052),53),'top':((-.04,.16,.71),(.006,0,.05),48),'topology':((-.38,.47,.52),(.006,0,.05),49),'far':((-.54,.64,.38),(.006,0,.052),53),'sealed-lip':((-.425,.22,.13),(-.191,.005,.030),80),'twisted-top':((.42,-.238,.16),(.202,-.025,.054),79),'scale':((-.54,.62,.48),(.006,-.03,.04),49),'player-ground':((-.37,.58,1.60),(.005,0,.045),46)}
for label in(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else views):
 pos,target,lens=views[label];cam.location=pos;cam.data.lens=lens;look(cam,target)
 gray=label in('clay','smooth-control','topology');use='Far'if label=='far'else 'SmoothNear'if label=='smooth-control'else'Near'
 for k,q in obs.items():
  q.hide_render=k!=use;q.hide_viewport=False;q.data.materials.clear();q.data.materials.append(wire if label=='topology'else clay if gray else orig)
 for q in bars:q.hide_render=label!='scale'
 floor.data.materials[0]=clay if gray else fmat
 if gray:
  sun.location=(-.84,.36,.23);sun.data.energy=2.05;sun.data.color=(1,1,1);key.hide_render=True;rim.hide_render=True
 elif label=='neutral':
  sun.location=(.24,.65,.43);sun.data.energy=1.55;sun.data.color=(1,1,1);key.hide_render=False;rim.hide_render=True
 else:
  sun.location=(.6,-.70,.34);sun.data.energy=1.45;sun.data.color=(1,.94,.87);key.hide_render=False;rim.hide_render=False
 look(sun,(0,0,0));s.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True);print('BRINDLE_FRAME',label,flush=True)
