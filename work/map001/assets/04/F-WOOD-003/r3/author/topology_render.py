"""Actual delivered OBJ and PBR atlases in Blender Cycles CPU. Not Godot pixels."""
import bpy,sys,os,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1];HOST=Path(os.environ['WOOD_HOST']);OUT=P/'proof/topology-clear';OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('WOOD_SAMPLES','44'));s.cycles.use_denoising=False;s.render.resolution_x=720;s.render.resolution_y=468;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Outdoor broad sky');world.use_nodes=True;s.world=world;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.83,.91,1);bg.inputs[1].default_value=.42
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;return m
def bind(m,files,scale):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');uv=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,scale,1);nt.links.new(uv.outputs['UV'],mp.inputs[0])
 for name,path in files:
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True);t.image.colorspace_settings.name='sRGB'if name=='Base Color'else'Non-Color';nt.links.new(mp.outputs[0],t.inputs[0])
  if name=='Normal':
   n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.78 if scale==1 else .52;nt.links.new(t.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],bs.inputs['Normal'])
  else:nt.links.new(t.outputs[0],bs.inputs[name])
wood=mat('Avenwood native material channels',(.48,.26,.10),.8);bind(wood,[(x,P/'production/maps'/f'Avenwood_{y}.png')for x,y in [('Base Color','Color'),('Roughness','Roughness'),('Normal','NormalGL')]],1)
clay=mat('true gray no material detail',(.41,.41,.41),.75);wire=mat('actual triangle topology',(.5,.5,.5),.73);nt=wire.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.inputs['Size'].default_value=.00034;m=nt.nodes.new('ShaderNodeMixRGB');m.inputs[1].default_value=(.68,.66,.61,1);m.inputs[2].default_value=(.024,.024,.025,1);nt.links.new(w.outputs[0],m.inputs[0]);nt.links.new(m.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
o={}
for t in ['Near','Far']:
 bpy.ops.wm.obj_import(filepath=str(P/'production/meshes'/f'SM_Avenwood_{t}.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.name=t;ob.data.materials.clear();ob.data.materials.append(wood);o[t]=ob
bpy.ops.mesh.primitive_plane_add(size=1.5,location=(0,0,-.000045));floor=bpy.context.object;fm=mat('actual Concrete040 receiver reference on planar studio floor',(.36,.36,.34),.85);bind(fm,[(x,HOST/'donors/textures'/f'TEX_URB_Concrete_Cast_001_{y}.png')for x,y in [('Base Color','BaseColor'),('Roughness','Roughness'),('Normal','NormalGL')]],1.5);floor.data.materials.append(fm)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,tar,power,size,col):
 bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object;l.name=n;l.data.energy=power;l.data.size=size;l.data.color=col;aim(l,tar)
area('Raking window opening',(-.1,-.25,.14),(0,0,.01),5.0,.25,(1,.94,.86));area('Open sky soft fill',(.22,.15,.4),(.0,0,.01),1.3,.38,(.84,.91,1))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.0009;cam.data.sensor_width=36
center=(0,0,.009)
poses={'beauty':((.19,-.32,.23),center,46),'alternate':((-.217,.25,.31),center,51),'neutral':((-.028,.10,.43),center,53),'clay':((.21,-.31,.13),center,45),'wrong-flat':((.21,-.31,.13),center,45),'wireframe':((.19,-.32,.23),center,46),'scale':((-.022,.06,.49),center,50),'far':((.19,-.32,.23),center,46),'fracture':((.245,-.09,.095),(.079,.01,.024),60)}
light_color={x.name:tuple(x.data.color)for x in s.objects if x.type=='LIGHT'}
args=sys.argv[sys.argv.index('--')+1:]if'--'in sys.argv else []
for label in args or poses:
 if label not in poses:continue
 for x in s.objects:
  if x.type=='LIGHT':x.data.color=light_color[x.name]
 o['Near'].hide_render=label=='far';o['Far'].hide_render=label!='far'
 for ob in o.values():
  ob.data.materials[0]=clay if label in ['clay','wrong-flat']else wire if label=='wireframe'else wood;ob.scale.z=1.
  if label=='wrong-flat':
   bpy.context.view_layer.update()
   inv=ob.matrix_world.inverted()
   for q in ob.data.vertices:
    a=ob.matrix_world@q.co;a.z*=.025;q.co=inv@a
 if label in ['clay','wrong-flat']:
  obj=o['Near'];pts=[obj.matrix_world@q.co for q in obj.data.vertices];dims=[float(max(p[i]for p in pts)-min(p[i]for p in pts))for i in range(3)];(OUT/(label+'-world-dims.json')).write_text(json.dumps({'scope':'Blender actual transformed vertices in WORLD X,Y,Z; Z is up, wrong control is 2.5% world Z only.','dims_m':dims},indent=2)+'\n')
 floor.data.materials[0]=clay if label in ['clay','wrong-flat','wireframe']else fm
 bars=[]
 if label=='scale':
  for i in range(25):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.12+.01*i,-.080,.001))
   z=bpy.context.object;z.dimensions=(.01,.006,.002);z.data.materials.append(mat('metric '+str(i),(.7,)*3 if i%2==0 else (.035,)*3,.8));bars.append(z)
 if label=='neutral':
  for ll in [o for o in s.objects if o.type=='LIGHT']:ll.data.color=(1,1,1)
 cam.location,p,cam.data.lens=poses[label];aim(cam,p);s.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True);print('REAL_ASSET_FRAME',label,flush=True)
 for x in bars:bpy.data.objects.remove(x,do_unlink=True)
