"""Real Blender CPU renders of the actual shipped folded crate panel files (+ negative when requested)."""
from pathlib import Path
import sys,os,bpy
from mathutils import Vector
P=Path(__file__).resolve().parents[1];R=P/'proof'/os.environ.get('MALLOW_OUT','visual');R.mkdir(exist_ok=True);argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('MALLOW_SAMPLES','40'));s.cycles.max_bounces=3;s.cycles.use_denoising=False;s.world=bpy.data.worlds.new('street daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.83,.87,.94,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.40;s.render.resolution_x=810;s.render.resolution_y=540;s.render.resolution_percentage=int(os.environ.get('MALLOW_PCT','100'));s.view_settings.exposure=-.25
def mat(name,col,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;return m
def finish(k):
 role='Face' if k=='Face' else 'Reverse';m=mat('real captured '+k,(.35,.27,.17),.84);nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.29
 for comp in ['Color','ORM','Normal']:
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/'production/maps'/f'{role}_{comp}.png'),check_existing=True);t.image.colorspace_settings.name='sRGB'if comp=='Color'else'Non-Color';t.extension='EXTEND'
  if comp=='Color':
   if k not in ('Core','Adhesive'):nt.links.new(t.outputs[0],b.inputs['Base Color'])
   else:
    mlt=nt.nodes.new('ShaderNodeMixRGB');mlt.blend_type='MULTIPLY';mlt.inputs[0].default_value=1;mlt.inputs[2].default_value=(*((.79,.70,.56)if k=='Core'else(.69,.50,.31)),1);nt.links.new(t.outputs[0],mlt.inputs[1]);nt.links.new(mlt.outputs[0],b.inputs['Base Color'])
  if comp=='Normal':
   n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.60;nt.links.new(t.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal'])
  if comp=='ORM':
   sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],sep.inputs[0]);nt.links.new(sep.outputs[1],b.inputs['Roughness']);nt.links.new(sep.outputs[2],b.inputs['Metallic'])
 return m
roles=('Face','Reverse','Core','Adhesive');mats={k:finish(k)for k in roles};gray=mat('textureless no normals',(.35,)*3,.8);wire=mat('topology inspect',(.55,)*3,.85);n=wire.node_tree.nodes.new('ShaderNodeWireframe');n.inputs[0].default_value=.00018;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.60,.60,.60,1);mix.inputs[2].default_value=(.012,.018,.024,1);wire.node_tree.links.new(n.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
objs={}
for name,folder in [('actual',P/'production/meshes'),('flat',P/'proof/unfolded-control')]:
 for role in roles:
  f=folder/f'Near_{role}.obj'
  if not f.exists():continue
  bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);ob=bpy.context.selected_objects[0];ob.name=name+role;ob.data.materials.clear();ob.data.materials.append(mats[role]);objs[name,role]=ob
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,xyz,en,sz,col):
 bpy.ops.object.light_add(type='AREA',location=xyz);o=bpy.context.object;o.name=n;o.data.shape='DISK';o.data.size=sz;o.data.energy=en;o.data.color=col;aim(o,(0,0,.01));return o
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.00008));floor=bpy.context.object;floor.data.materials.append(mat('matte gray inspection plane',(.19,.20,.205),.82))
key=light('courtyard edge daylight',(-.44,-.25,.51),23,.44,(1,.94,.85));fill=light('street skylight',(.39,.32,.45),12,.50,(.84,.90,1));rim=light('aperture reveal',(-.18,.49,.23),7,.30,(1,.96,.87))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.0005;cam.data.sensor_width=36
poses={'beauty':((.225,-.49,.46),(-.002,.007,.008),53),'alternate':((-.20,.56,.41),(-.009,0,.005),52),'neutral':((.008,-.13,.68),(0,0,.004),52),'torn-flute':((-.142,.247,.075),(-.132,.092,.005),70),'handle':((.108,-.173,.158),(.013,-.035,.007),66),'lap':((.165,-.197,.065),(.078,-.077,.007),74),'scale':((.19,-.55,.46),(-.008,.006,.02),51),'topology':((.20,-.51,.49),(-.002,0,.004),52),'under':((.15,.41,-.19),(-.006,0,.004),48)}
poses['clay']=poses['beauty'];poses['unfolded']=poses['beauty'];poses['torn-clay']=poses['torn-flute'];poses['hole-clay']=poses['handle']
for lab in argv or poses:
 if lab not in poses:continue
 if lab=='unfolded' and ('flat','Face') not in objs:raise RuntimeError('Generate physical unfolded control before this render.')
 for (name,role),ob in objs.items():
  ob.hide_render=(name=='flat')!=(lab=='unfolded');ob.data.materials[0]=wire if lab=='topology'else gray if lab in ('unfolded','clay','torn-clay','hole-clay')else mats[role]
 floor.hide_render=lab=='under';blocks=[]
 if lab=='scale':
  for j in range(10):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.178+j*.01,-.126,.001));ob=bpy.context.object;ob.dimensions=(.01,.005,.002);ob.data.materials.append(mat('centimeter '+str(j),(.68,)*3 if j%2==0 else (.02,)*3,.9));blocks.append(ob)
 loc,tgt,mm=poses[lab];cam.location=loc;aim(cam,tgt);cam.data.lens=mm;s.render.filepath=str(R/(lab+'.png'));bpy.ops.render.render(write_still=True)
 for ob in blocks:bpy.data.objects.remove(ob,do_unlink=True)
