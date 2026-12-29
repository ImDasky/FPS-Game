"""Actual original source Blender 4.3.2 CPU physically lit PBR, real licensed existing aluminum crop source. No native GPU or live map claim. Actual untextured mesh and separate controls, no generated concept image."""
from pathlib import Path
from mathutils import Vector
import bpy,sys,os,math
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';out=Path(os.environ.get('ALDERKIN_OUTPUT',str(p/'proof/visual')));out.mkdir(parents=True,exist_ok=True)
metal=Path(os.environ['ALDERKIN_SHARED_SOURCE'])/'work/map001/assets/04/F-TWISTED_METAL-003/r2/author/stock';recv=Path(os.environ['ALDERKIN_RECEIVER'])/'donors/textures'
bpy.ops.wm.open_mainfile(filepath=str(base/'author/Alderkin_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('ALDERKIN_SAMPLES','80'));s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.036;s.cycles.adaptive_min_samples=24;s.cycles.max_bounces=6;s.cycles.seed=42
s.render.resolution_x=820;s.render.resolution_y=570;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.18
s.world=bpy.data.worlds.new('neutral overcast outdoor studio source');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.69,.77,.84,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.35
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def tex(t,path,color=False):
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(path),check_existing=True);n.image.colorspace_settings.name='sRGB'if color else 'Non-Color';n.extension='EXTEND';return n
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
def mixrgb(t,f,a,b):
 q=t.nodes.new('ShaderNodeMixRGB')
 for i,x in enumerate((f,a,b)):
  if isinstance(x,(float,int,tuple)):q.inputs[i].default_value=x
  else:t.links.new(x,q.inputs[i])
 return q.outputs[0]
clay=mat('actual original source gray physical relief',(.37,.37,.37),.76);wire=mat('actual source topology',(.38,.38,.38),.76);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.38,.39,.4,1);mx.inputs[2].default_value=(.024,.03,.041,1);t.links.new(w.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
obs={k:bpy.data.objects['Alderkin_'+k]for k in ('Near','Far','SmoothNear','SmoothFar','SeamlessNear')};m=obs['Near'].data.materials[0];t=m.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv=coord.outputs['UV'];xyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv,xyz.inputs[0]);src=t.nodes.new('ShaderNodeCombineXYZ')
t.links.new(calc(t,'MINIMUM',calc(t,'MAXIMUM',xyz.outputs['X'],.015),.985),src.inputs[0]);t.links.new(calc(t,'MINIMUM',calc(t,'MAXIMUM',calc(t,'FRACT',calc(t,'DIVIDE',calc(t,'SUBTRACT',xyz.outputs['Y'],.025),.49)),.015),.985),src.inputs[1])
stock={}
for ch in ('Color','Roughness','Metalness','NormalGL'):
 a=tex(t,metal/f'aluminum_0_{ch}.png',ch=='Color');t.links.new(src.outputs[0],a.inputs[0]);stock[ch]=a.outputs['Color']
sh=tex(t,base/'production/maps/Alderkin_ActualDeformContact.png');t.links.new(uv,sh.inputs[0]);q=sep(t,sh.outputs['Color'])
geo=t.nodes.new('ShaderNodeNewGeometry');g=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],g.inputs[0]);contact=calc(t,'MULTIPLY',q['Green'],calc(t,'SUBTRACT',1.,smooth(t,g.outputs['Z'],.001,.008)))
rim=smooth(t,xyz.outputs['Y'],.965,.976);innerfloor=calc(t,'MULTIPLY',calc(t,'MULTIPLY',smooth(t,xyz.outputs['Y'],.515,.545),calc(t,'SUBTRACT',1.,smooth(t,xyz.outputs['Y'],.660,.705))),calc(t,'SUBTRACT',1.,smooth(t,g.outputs['Z'],.001,.006)));rough=sep(t,stock['Roughness'])['Red'];metalness=sep(t,stock['Metalness'])['Red']
rough=calc(t,'SUBTRACT',calc(t,'ADD',calc(t,'ADD',.235,calc(t,'MULTIPLY',rough,.47)),calc(t,'ADD',calc(t,'MULTIPLY',q['Red'],.18),calc(t,'ADD',calc(t,'MULTIPLY',contact,.20),calc(t,'MULTIPLY',innerfloor,.17)))),calc(t,'ADD',calc(t,'MULTIPLY',q['Blue'],.07),calc(t,'MULTIPLY',rim,.205)))
rough=calc(t,'MINIMUM',calc(t,'MAXIMUM',rough,.19),.78);t.links.new(rough,b.inputs['Roughness']);t.links.new(calc(t,'MAXIMUM',calc(t,'SUBTRACT',calc(t,'ADD',.92,calc(t,'MULTIPLY',metalness,.08)),calc(t,'ADD',calc(t,'MULTIPLY',contact,.42),calc(t,'ADD',calc(t,'MULTIPLY',innerfloor,.34),calc(t,'MULTIPLY',q['Red'],.12)))),0),b.inputs['Metallic'])
dust=tex(t,recv/'TEX_URB_Concrete_Cast_001_BaseColor.png',True);t.links.new(uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1)),dust.inputs[0])
scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.78;t.links.new(stock['Color'],scale.inputs[0]);bc=mixrgb(t,calc(t,'ADD',.07,calc(t,'MULTIPLY',rim,.28)),scale.outputs[0],(.57,.60,.61,1));matdust=mixrgb(t,.35,dust.outputs['Color'],(.12,.14,.13,1));bc=mixrgb(t,calc(t,'MINIMUM',calc(t,'ADD',calc(t,'MULTIPLY',contact,.24),calc(t,'MULTIPLY',innerfloor,.24)),.42),bc,matdust);t.links.new(bc,b.inputs['Base Color'])
nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.17;t.links.new(stock['NormalGL'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
# Actual original Concrete040 receiving plane, separate from actual native source placement tests.
fmat=mat('actual original project Concrete040 detached receiver',(.32,.32,.31),.77);t=fmat.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');uv0=uvscale(t,coord.outputs['Object'],(1/1.4,1/1.4,1))
for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 n=tex(t,recv/f'TEX_URB_Concrete_Cast_001_{ch}.png',ch=='BaseColor');n.extension='REPEAT';t.links.new(uv0,n.inputs[0])
 if ch=='NormalGL':
  nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.56;t.links.new(n.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs[key])
 else:t.links.new(n.outputs['Color'],b.inputs[key])
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,0,-.00003));floor=bpy.context.object;floor.data.materials.append(fmat)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,target,size,power,color):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=n;o.data.shape='RECTANGLE';o.data.size=size[0];o.data.size_y=size[1];o.data.energy=power;o.data.color=color;look(o,target);return o
bpy.ops.object.light_add(type='SUN',location=(-.65,.41,.30));sun=bpy.context.object;sun.data.energy=1.65;sun.data.angle=.11;sun.data.color=(1,.93,.87);look(sun,(0,0,.011))
key=area('actual reflected narrow rectangular daylight',(-.07,.10,.23),(0,0,.014),(.13,.06),3.0,(.90,.96,1))
rimlight=area('actual opposite soft strip',(.16,-.10,.18),(0,0,.015),(.08,.12),1.10,(1,.95,.88))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.0005;cam.data.clip_end=20;cam.data.sensor_width=36;s.camera=cam
bars=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.05+(i+.5)*.01,.060,.001));o=bpy.context.object;o.scale=(.01,.006,.002);o.data.materials.append(mat('10mm physical reference '+str(i),(.9,.9,.9)if i%2==0 else(.023,.023,.023),.78));bars.append(o)
views={'beauty':((.13,.155,.145),(0,0,.011),58),'alternate':((-.15,-.10,.125),(0,0,.011),58),'neutral':((.13,.155,.145),(0,0,.011),58),'clay':((.13,.155,.145),(0,0,.011),58),'clean-gray-control':((.13,.155,.145),(0,0,.011),58),'topology':((.035,.12,.19),(0,0,.011),53),'scale':((.05,.21,.14),(0,.020,.010),51),'seam-gray':((.123,.10,.052),(.047,.029,.011),89),'seam-only-negative':((.123,.10,.052),(.047,.029,.011),89),'seam-pbr':((.123,.10,.052),(.047,.029,.011),89),'rim-close':((-.015,.112,.084),(.005,.032,.020),75),'rim-gray':((-.015,.112,.084),(.005,.032,.020),75)}
for label in(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else views):
 pos,target,lens=views[label];cam.location=pos;cam.data.lens=lens;look(cam,target)
 gray=label in ('clay','clean-gray-control','topology','scale','seam-gray','seam-only-negative','rim-gray');tier='SeamlessNear'if label=='seam-only-negative'else'SmoothNear'if label=='clean-gray-control'else'Near'
 for k,o in obs.items():o.hide_viewport=False;o.hide_render=k!=tier;o.data.materials.clear();o.data.materials.append(wire if label=='topology'else clay if gray else m)
 for o in bars:o.hide_render=label!='scale'
 floor.data.materials[0]=clay if gray else fmat
 if gray:sun.location=(-.80,.34,.19);sun.data.energy=2.15;sun.data.color=(1,1,1);key.hide_render=True;rimlight.hide_render=True
 elif label=='neutral':sun.location=(.24,.64,.42);sun.data.energy=1.55;sun.data.color=(1,1,1);key.hide_render=False;rimlight.hide_render=True
 else:sun.location=(-.65,.41,.30);sun.data.energy=1.65;sun.data.color=(1,.94,.88);key.hide_render=False;rimlight.hide_render=False
 look(sun,(0,0,.012));s.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True);print('ALDERKIN_FRAME',label,flush=True)
