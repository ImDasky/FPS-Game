from pathlib import Path
import os,sys,math
import bpy
from mathutils import Vector
P=Path(__file__).resolve().parents[1];D=P/'proof/visual';D.mkdir(exist_ok=True);args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.environ.get('BRICK_SAMPLES','60'));S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2
S.render.resolution_x=780;S.render.resolution_y=538;S.render.resolution_percentage=int(os.environ.get('BRICK_SIZE','100'));S.view_settings.exposure=-.12;S.world=bpy.data.worlds.new('soft neutral environment');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.70,.75,.83,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.43
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def base(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def finish(role):
 st='Clay' if role=='Body' else 'Glaze';m=base(role,(.27,.21,.15),.8);nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.46 if role=='Body' else .55
 for tail,port in [('Color','Base Color'),('Normal','Normal'),('Rough','Roughness')]:
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/'production/maps'/f'{st}_{tail}.png'),check_existing=True);t.image.colorspace_settings.name='sRGB' if tail=='Color' else 'Non-Color';t.extension='EXTEND'
  if tail=='Normal':
   n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.62 if role=='Body' else .70;nt.links.new(t.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal'])
  else:nt.links.new(t.outputs[0],b.inputs[port])
 return m
mat={k:finish(k) for k in ['Body','Glaze']};gray=base('pure clay',(.385,.385,.385),.78);wire=base('topology',(.34,.35,.38),.88)
n=wire.node_tree.nodes.new('ShaderNodeWireframe');n.inputs['Size'].default_value=.000065;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.61,.61,.61,1);mix.inputs[2].default_value=(.012,.015,.020,1);wire.node_tree.links.new(n.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
obs={}
for src,folder in [('real',P/'production/meshes'),('flat',P/'proof/flat-mesh')]:
 for role in ['Body','Glaze']:
  path=folder/f'Near_{role}.obj'
  if not path.exists():continue
  bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
  ob=bpy.context.selected_objects[0];ob.name=src+'_'+role;ob.data.materials.clear();ob.data.materials.append(mat[role]);obs[src,role]=ob
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.00013));o=bpy.context.object;o.data.materials.append(base('inspection floor',(.113,.126,.136),.78))
def light(name,loc,energy,size,col):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=col;aim(o,(0,0,.023));return o
key=light('raking courtyard window',(-.33,-.57,.43),21,.31,(1,.93,.84));fill=light('cut-face ambient',(.48,.18,.29),12,.32,(.88,.93,1));rim=light('storefront canopy daylight',(-.15,.48,.46),17,.27,(1,.95,.88))
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.clip_start=.001;cam.data.sensor_width=36
pose={'beauty':((.214,-.258,.138),(.006,-.001,.025),63),'reverse':((-.174,.210,.133),(-.001,0,.024),58),'fracture':((.196,-.049,.076),(.065,.0,.025),58),'missing-glaze':((.138,-.131,.06),(.053,-.020,.029),75),'neutral':((.21,-.24,.061),(.008,0,.025),58),'topology':((.183,-.238,.130),(.005,0,.022),56),'distant':((.75,-.64,.65),(.00,0,.025),47),'scale':((.203,-.273,.141),(.003,-.012,.02),57)}
pose['fracture-clay']=pose['fracture'];pose['flat-control']=pose['fracture'];pose['glaze-clay']=pose['missing-glaze'];pose['glaze-removed']=pose['missing-glaze'];pose['light-reverse']=pose['fracture']
for name in args or list(pose):
 if name not in pose:continue
 negative=name=='flat-control'
 if negative and ('flat','Body') not in obs:raise RuntimeError('Missing detached flat control')
 for (src,role),ob in obs.items():
  ob.hide_render=(src=='flat')!=negative or (name=='glaze-removed' and role=='Glaze')
  ob.data.materials[0]=wire if name=='topology' else gray if name in ['fracture-clay','flat-control','glaze-clay','glaze-removed','light-reverse'] else mat[role]
 key.location=(-.25,-.50,.19) if name in ['fracture','fracture-clay','flat-control'] else ((.25,.50,.19) if name=='light-reverse' else (-.33,-.57,.43));aim(key,(0,0,.023))
 scale=[]
 if name=='scale':
  for j in range(5):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.050+j*.01,-.041,.0025));ob=bpy.context.object;ob.dimensions=(.01,.006,.005);ob.data.materials.append(base('reference block '+str(j),(.54,)*3 if j%2==0 else (.025,)*3,.83));scale.append(ob)
 loc,tar,ln=pose[name];cam.location=loc;aim(cam,tar);cam.data.lens=ln;S.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
 for ob in scale:bpy.data.objects.remove(ob,do_unlink=True)
