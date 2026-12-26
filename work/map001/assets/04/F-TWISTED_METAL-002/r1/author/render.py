"""Actual Blender source views of the delivered native OBJ and same PBR PNGs. No concept images."""
from pathlib import Path
import sys,os,bpy
from mathutils import Vector
P=Path(__file__).resolve().parents[1];R=P/'proof'/os.environ.get('HALDEN_OUTPUT','visual');R.mkdir(exist_ok=True);args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('HALDEN_SAMPLES','40'));s.cycles.max_bounces=4;s.cycles.use_denoising=False;s.world=bpy.data.worlds.new('overcast city light');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.81,.86,.92,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.40;s.render.resolution_x=800;s.render.resolution_y=515;s.render.resolution_percentage=int(os.environ.get('HALDEN_SIZE','100'))
def mat(name,rgb,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough;return m
m=mat('actual Halden mixed paint and kerf',(.11,.16,.19),.6);tree=m.node_tree;b=tree.nodes['Principled BSDF']
for ch in ('BaseColor','NormalGL','ORM'):
 t=tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/'production/maps'/f'TEX_Halden_{ch}.png'));t.image.colorspace_settings.name='sRGB'if ch=='BaseColor'else'Non-Color';t.extension='EXTEND'
 if ch=='BaseColor':tree.links.new(t.outputs[0],b.inputs['Base Color'])
 elif ch=='NormalGL':
  nm=tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.62;tree.links.new(t.outputs[0],nm.inputs['Color']);tree.links.new(nm.outputs[0],b.inputs['Normal'])
 else:
  sp=tree.nodes.new('ShaderNodeSeparateColor');tree.links.new(t.outputs[0],sp.inputs[0]);tree.links.new(sp.outputs[1],b.inputs['Roughness']);tree.links.new(sp.outputs[2],b.inputs['Metallic'])
gray=mat('pure gray no normal or roughness map',(.36,.36,.36),.76);wire=mat('structural wires',(.48,.48,.48),.82);w=wire.node_tree.nodes.new('ShaderNodeWireframe');w.inputs[0].default_value=.00018;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.68,.68,.68,1);mix.inputs[2].default_value=(.025,.03,.04,1);wire.node_tree.links.new(w.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def aim(o,tar):o.rotation_euler=(Vector(tar)-o.location).to_track_quat('-Z','Y').to_euler()
def lt(name,xyz,power,siz,col):
 bpy.ops.object.light_add(type='AREA',location=xyz);o=bpy.context.object;o.name=name;o.data.shape='DISK';o.data.size=siz;o.data.energy=power;o.data.color=col;aim(o,(0,0,.022));return o
key=lt('skylight',(-.23,-.53,.65),32,.48,(1,.96,.90));fill=lt('shop window bounce',(.47,.32,.28),10,.43,(.80,.89,1));rim=lt('rear glazing',(-.31,.57,.28),18,.34,(1,.97,.88))
objs={}
for k,folder in [('actual',P/'production/mesh'),('flat',P/'proof/flat-control')]:
 f=folder/'SM_Halden_Near.obj';bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name=k;o.data.materials.clear();o.data.materials.append(m);objs[k]=o
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.0001));floor=bpy.context.object;floor.data.materials.append(mat('neutral matte inspection plinth',(.18,.19,.195),.83))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.0008;cam.data.sensor_width=36
poses={'beauty':((.212,-.435,.312),(-.008,0,.015),58),'alternate':((-.261,.397,.277),(-.010,0,.012),56),'neutral':((.038,-.125,.497),(-.010,0,.012),53),'rolled-return':((.062,-.237,.083),(-.028,-.054,.009),81),'pierced-eye':((-.131,.062,.114),(-.084,.009,.004),66),'topology':((.146,-.450,.295),(-.008,0,.015),59),'scale':((.160,-.450,.370),(-.004,.012,.012),56),'reverse-stock':((.23,.32,-.089),(.035,0,.019),54)}
poses['clay']=poses['beauty'];poses['flat-control']=poses['beauty'];poses['hem-clay']=poses['rolled-return'];poses['hem-flat']=poses['rolled-return']
calibrated=os.environ.get('HALDEN_CALIBRATED','1')=='1'
if calibrated:
 rim.data.energy=3.5;rim.location=(-.42,.10,.52);aim(rim,(.0,0,.015));fill.data.energy=7.;key.data.energy=20.;key.data.size=.32;s.view_settings.exposure=-.25
for k in args or poses:
 if k not in poses:continue
 neg=k in ('flat-control','hem-flat');floor.hide_render=(k=='reverse-stock')
 for name,o in objs.items():o.hide_render=(name=='flat')!=neg;o.data.materials[0]=wire if k=='topology' else gray if k in ('clay','flat-control','hem-clay','hem-flat')else m
 key.location=(-.21,-.46,.18) if k in ('rolled-return','clay','flat-control','hem-clay','hem-flat') else ((-.41,-.13,.51) if calibrated else (-.23,-.53,.65));aim(key,(-.025,0,.01))
 scale=[]
 if k=='scale':
  for j in range(10):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.13+j*.01,-.079,.001));o=bpy.context.object;o.dimensions=(.01,.005,.002);o.data.materials.append(mat('10mm marker '+str(j),(.70,)*3 if j%2==0 else (.025,)*3,.8));scale.append(o)
 loc,tgt,fl=poses[k];cam.location=loc;aim(cam,tgt);cam.data.lens=fl;s.render.filepath=str(R/(k+'.png'));bpy.ops.render.render(write_still=True)
 for o in scale:bpy.data.objects.remove(o,do_unlink=True)
