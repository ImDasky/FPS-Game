"""Actual Blender CPU source original authored slate hopsack, true shallow drape, actual turned-under hem and physically frayed torn edge; original registered shared source maps, no concept images or native GPU claim."""
from pathlib import Path
from mathutils import Vector
import bpy,os,sys
p=Path(__file__).resolve().parents[1];out=Path(os.environ.get('TERNWICK_OUTPUT',str(p/'proof/visual')));out.mkdir(parents=True,exist_ok=True)
linen=Path(os.environ['TERNWICK_SHARED_SOURCE'])/'work/map001/assets/02/C-CHAIR-003/r1-native/production/Map001/Props/C-CHAIR-003/textures';recv=Path(os.environ['TERNWICK_RECEIVER'])/'donors/textures'
bpy.ops.wm.open_mainfile(filepath=str(p/'author/Ternwick_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('TERNWICK_SAMPLES','80'));s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.033;s.cycles.adaptive_min_samples=24;s.cycles.max_bounces=6;s.cycles.seed=39
s.render.resolution_x=820;s.render.resolution_y=570;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.12
s.world=bpy.data.worlds.new('neutral overcast outdoor source');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.86,.92,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.42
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
def mix(t,f,a,b):
 q=t.nodes.new('ShaderNodeMixRGB')
 for i,v in enumerate((f,a,b)):
  if isinstance(v,(int,float,tuple)):q.inputs[i].default_value=v
  else:t.links.new(v,q.inputs[i])
 return q.outputs[0]
gray=mat('actual true gray cloth without maps',(.37,.37,.37),.78);wire=mat('actual source topology',(.38,.38,.38),.78);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.50;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.38,.39,.40,1);mx.inputs[2].default_value=(.025,.03,.04,1);t.links.new(w.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
obs={k:bpy.data.objects['Ternwick_'+k]for k in ('Near','Far','SmoothNear','SmoothFar')};m=obs['Near'].data.materials[0];t=m.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv=coord.outputs['UV']
maps={}
for key in ('BaseColor','Roughness','NormalGL'):
 x=tex(t,linen/f'Idra_Hopsack_{key}.png',key=='BaseColor');t.links.new(uvscale(t,uv,(180/66,130/66,1)),x.inputs[0]);maps[key]=x.outputs['Color']
geo=t.nodes.new('ShaderNodeNewGeometry');xyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],xyz.inputs[0]);contact=calc(t,'SUBTRACT',1.,smooth(t,xyz.outputs['Z'],.0006,.0048));dust=tex(t,recv/'TEX_URB_Concrete_Cast_001_BaseColor.png',True);t.links.new(uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1)),dust.inputs[0])
bc=mix(t,calc(t,'MULTIPLY',contact,.19),maps['BaseColor'],mix(t,.55,dust.outputs[0],(.09,.13,.12,1)));t.links.new(bc,b.inputs['Base Color'])
rough=sep(t,maps['Roughness'])['Red'];rr=calc(t,'ADD',rough,calc(t,'MULTIPLY',contact,.035));rr=calc(t,'MINIMUM',calc(t,'MAXIMUM',rr,.66),.94);t.links.new(rr,b.inputs['Roughness'])
nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.55;t.links.new(maps['NormalGL'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal']);b.inputs['Metallic'].default_value=0;b.inputs['Specular IOR Level'].default_value=.28;b.inputs['Sheen Weight'].default_value=.12;b.inputs['Sheen Roughness'].default_value=.76
# Exact existing original concrete source on detached physical visual receiving plane.
fmat=mat('actual Concrete040 source receiving plane',(.32,.32,.31),.77);t=fmat.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv0=uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1))
for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 n=tex(t,recv/f'TEX_URB_Concrete_Cast_001_{ch}.png',ch=='BaseColor');t.links.new(uv0,n.inputs[0])
 if ch=='NormalGL':
  nn=t.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.56;t.links.new(n.outputs['Color'],nn.inputs['Color']);t.links.new(nn.outputs['Normal'],b.inputs[key])
 else:t.links.new(n.outputs['Color'],b.inputs[key])
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,0,-.000025));floor=bpy.context.object;floor.data.materials.append(fmat)
def look(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,target,size,power,color):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=n;o.data.shape='RECTANGLE';o.data.size=size[0];o.data.size_y=size[1];o.data.energy=power;o.data.color=color;look(o,target);return o
bpy.ops.object.light_add(type='SUN',location=(-.61,.42,.30));sun=bpy.context.object;sun.data.energy=1.62;sun.data.angle=.11;sun.data.color=(1,.95,.88);look(sun,(0,0,.003))
key=area('real broad daylight window',(-.10,.13,.46),(0,0,.003),(.31,.27),6.,(.90,.96,1));fill=area('real soft neutral side strip',(.23,-.14,.23),(0,0,.003),(.19,.21),1.9,(1,.95,.89))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.0005;cam.data.clip_end=20;s.camera=cam
bars=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.05+(i+.5)*.01,.076,.0012));o=bpy.context.object;o.scale=(.01,.007,.0024);o.data.materials.append(mat('10mm physical scale '+str(i),(.88,.88,.88)if i%2==0 else(.027,.027,.027),.78));bars.append(o)
views={'beauty':((.17,.19,.16),(0,0,.004),57),'alternate':((-.18,-.16,.12),(0,0,.004),56),'neutral':((.17,.19,.16),(0,0,.004),57),'clay':((.17,.19,.16),(0,0,.004),57),'flat-gray-control':((.17,.19,.16),(0,0,.004),57),'topology':((.02,.09,.22),(0,0,.003),54),'scale':((.04,.23,.16),(0,.024,.005),52),'hem-close':((.025,.099,.023),(0,.047,.0028),83),'hem-gray':((.025,.099,.023),(0,.047,.0028),83),'fray-close':((.030,-.096,.024),(.030,-.050,.004),88),'fray-gray':((.030,-.096,.024),(.030,-.050,.004),88)}
for label in(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else views):
 pos,aim,lens=views[label];cam.location=pos;cam.data.lens=lens;look(cam,aim)
 gr=label in ('clay','flat-gray-control','topology','scale','hem-gray','fray-gray');tier='SmoothNear'if label=='flat-gray-control'else'Near'
 for k,o in obs.items():o.hide_viewport=False;o.hide_render=k!=tier;o.data.materials.clear();o.data.materials.append(wire if label=='topology'else gray if gr else m)
 for o in bars:o.hide_render=label!='scale'
 floor.data.materials[0]=gray if gr else fmat
 if gr:sun.location=(-.84,.34,.17);sun.data.energy=2.05;sun.data.color=(1,1,1);key.hide_render=True;fill.hide_render=True
 elif label=='neutral':sun.location=(.22,.64,.37);sun.data.energy=1.52;sun.data.color=(1,1,1);key.hide_render=False;fill.hide_render=True
 else:sun.location=(-.61,.42,.30);sun.data.energy=1.62;sun.data.color=(1,.95,.88);key.hide_render=False;fill.hide_render=False
 look(sun,(0,0,.003));s.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True);print('TERNWICK_FRAME',label,flush=True)
