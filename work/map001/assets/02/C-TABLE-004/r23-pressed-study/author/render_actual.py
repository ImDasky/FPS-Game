"""Render original R2 native OBJ + authored PNGs. Blender CPU test, not a Godot screenshot; studio floor/rulers are contextual overlays only."""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector,Matrix
r=Path(sys.argv[sys.argv.index('--')+1]);frames=sys.argv[sys.argv.index('--')+2:];a=r/'production/Map001/Props/C-TABLE-004';q=r/'previews';q.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
roles=['tray','frame','zinc','rubber'];C=lambda p:Vector((p[0],-p[2],p[1]));slots={};objects={}
def simple(n,c,rou=.65):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rou;return m
def n_op(mt,kind,op):n=mt.nodes.new(kind);n.operation=op;return n
for ix,role in enumerate(roles):
 m=bpy.data.materials.new('Tressa original '+role);m.use_nodes=True;nt=m.node_tree;ln=nt.links;ps=nt.nodes.get('Principled BSDF');ps.inputs['Metallic'].default_value=[0,0,.83,0][ix]
 uv=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');ln.new(uv.outputs['UV'],sep.inputs[0])
 def mathnode(op,left,right=None):
  nd=n_op(nt,'ShaderNodeMath',op)
  for i,x in enumerate([left,right]):
   if x is None:continue
   if isinstance(x,(float,int)):nd.inputs[i].default_value=x
   else:ln.new(x,nd.inputs[i])
  return nd.outputs[0]
 x=mathnode('FRACT',sep.outputs['X']);v=mathnode('FRACT',mathnode('SUBTRACT',1,sep.outputs['Y']));v=mathnode('ADD',mathnode('MULTIPLY',v,1-2/512.),1/512.);v=mathnode('SUBTRACT',1,mathnode('MULTIPLY',mathnode('ADD',ix,v),.25));co=nt.nodes.new('ShaderNodeCombineXYZ');ln.new(x,co.inputs[0]);ln.new(v,co.inputs[1])
 for nm,socket in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str((a/'textures'/f'Tressa_FinishRoles_{nm}.png').resolve()),check_existing=True);tx.image.colorspace_settings.name='sRGB'if nm=='BaseColor'else'Non-Color';tx.interpolation='Linear';tx.extension='REPEAT';ln.new(co.outputs[0],tx.inputs[0]);vout=tx.outputs['Color']
  if nm=='NormalGL':
   nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=[.72,.82,.65,.78][ix];ln.new(vout,nn.inputs['Color']);vout=nn.outputs['Normal']
  ln.new(vout,ps.inputs[socket])
 slots[role]=m;old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str((a/'meshes'/f'SM_Tressa_R2_{role}_Near.obj').resolve()),forward_axis='NEGATIVE_Z',up_axis='Y')
 os=[o for o in set(bpy.data.objects)-old if o.type=='MESH'];assert os
 for o in os:o.data.materials.clear();o.data.materials.append(m)
 objects[role]=os
assert sum(len(o.data.polygons)for os in objects.values()for o in os)==int(json.loads((r/'proof/source-geometry.json').read_text())['tiers'][0]['triangles'])
clay=simple('Ash-grey textureless clay',(.36,.38,.40));back=simple('Neutral studio tray',(.21,.195,.18));bar=simple('Ruler matte charcoal',(.07,.07,.07));accent=simple('Ruler contrast marker',(.52,.47,.38))
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,energy,size,target=(0,0,.27),color=(1,1,1)):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.shape='DISK';d.color=color;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=pos;aim(o,target)
area('Large northwest studio window',(-.82,-.6,1.55),155,.85,color=(1.,.93,.84));area('Soft ceiling bounce',(.8,.6,1.42),94,1.12,color=(.82,.92,1.));area('Quiet rim light',(.05,1.15,.65),33,.48,color=(1.,.97,.90))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.00003));ground=bpy.context.active_object;ground.data.materials.append(back)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Quiet studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.6,.62,.64,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.27
cam=bpy.data.cameras.new('Inspection camera');cam.clip_start=.005;camera=bpy.data.objects.new('Inspection camera',cam);bpy.context.collection.objects.link(camera);s.camera=camera
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.samples=72;s.cycles.adaptive_threshold=.018;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=760;s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
def cube(n,coord,size,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=coord);o=bpy.context.active_object;o.name=n;o.dimensions=size;o.data.materials.append(m);o.hide_render=True;return o
rulers=[cube('0 to 500 mm, inspection rod',(-.325,.06,.25),(.009,.009,.50),bar)]
for i in range(11):rulers.append(cube('50 mm interval '+str(i),(-.322,.055,i*.05+.001),(.016 if i%2==0 else .010,.005,.003),accent))
wiremat=bpy.data.materials.new('Real source topology');wiremat.use_nodes=True;nt=wiremat.node_tree;ps=nt.nodes.get('Principled BSDF');wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.64;mx=nt.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.33,.38,.42,1);mx.inputs[2].default_value=(.005,.012,.017,1);nt.links.new(wire.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],ps.inputs['Base Color']);ps.inputs['Roughness'].default_value=.72
# Camera positions use Blender Z-up. Beauty is a whole-table inspection; actual player-height extra frame is distinct.
views={'beauty':((.87,-1.12,.81),(0,0,.255),60),'alternate':((-.93,.86,.51),(0,0,.25),61),'rim-and-saddle':((.42,-.48,.36),(.107,-.067,.48),72),'clay':((.87,-1.12,.81),(0,0,.255),60),'wire':((-.87,-1.08,.72),(0,0,.245),58),'scale':((.74,-1.12,.66),(-.04,.0,.235),54),'eye-1p55m':((1.02,-1.21,1.55),(0,0,.25),69)}
for label in frames:
 pos,target,lens=views[label];camera.location=pos;aim(camera,target);cam.lens=lens
 for role,os in objects.items():
  for o in os:o.data.materials[0]=clay if label=='clay'else wiremat if label=='wire'else slots[role]
 for o in rulers:o.hide_render=label!='scale'
 s.render.filepath=str((q/(label+'.png')).resolve());bpy.ops.render.render(write_still=True);print('ACTUAL_SOURCE_FRAME',label,flush=True)
