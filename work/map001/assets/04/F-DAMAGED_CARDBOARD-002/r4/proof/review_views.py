# Blender 4.3 CPU actual OBJ/PBR photographic, control and neutral inspections. Originals only.
import bpy,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1]; D=P/'proof'/os.environ.get('CARTON_OUTPUT','review'); D.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.device='CPU';S.cycles.samples=int(os.environ.get('CARTON_SAMPLES','56'));S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.view_settings.exposure=-.22
S.render.resolution_x=868;S.render.resolution_y=620;S.render.resolution_percentage=int(os.environ.get('CARTON_SIZE','100'));S.render.image_settings.file_format='PNG'
S.world=bpy.data.worlds.new('quiet studio sky');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.73,.85,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def mat(name,col,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
def paper(k):
 m=mat(k,(.58,.45,.3),.78);nodes=m.node_tree.nodes;links=m.node_tree.links;b=nodes.get('Principled BSDF');typ='PressedInner' if k=='Inner' else k if k=='Outer' else 'Inner'
 for suffix,port in [('Color','Base Color'),('Rough','Roughness'),('Normal','Normal')]:
  t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/'production'/'maps'/f'{typ}_{suffix}.png'),check_existing=True);t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
  if suffix=='Normal':
   n=nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;links.new(t.outputs['Color'],n.inputs['Color']);links.new(n.outputs[0],b.inputs[port])
  elif suffix=='Color' and k in ('Core','Tape'):
   n=nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;n.inputs[2].default_value=(.62,.55,.44,1) if k=='Core' else (.87,.74,.57,1);links.new(t.outputs[0],n.inputs[1]);links.new(n.outputs[0],b.inputs[port])
  else:links.new(t.outputs['Color'],b.inputs[port])
 return m
clay=mat('plain_rough_clay',(.43,.43,.43),.76); wire=mat('trace_faces',(.55,.57,.6),.75)
nodes=wire.node_tree.nodes;links=wire.node_tree.links
w=nodes.new('ShaderNodeWireframe');w.inputs['Size'].default_value=.00018;r=nodes.new('ShaderNodeMixRGB');r.inputs[1].default_value=(.63,.63,.62,1);r.inputs[2].default_value=(.016,.019,.024,1);links.new(w.outputs[0],r.inputs[0]);links.new(r.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
mats={k:paper(k) for k in ('Outer','Inner','Core','Tape')}
obs={}
for k,m in mats.items():
 bpy.ops.wm.obj_import(filepath=str(P/'production'/'meshes'/f'Near_{k}.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.name=k;ob.data.materials.clear();ob.data.materials.append(m);obs[k]=ob
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0006));bpy.context.object.data.materials.append(mat('slate studio floor',(.12,.135,.145),.74))
def area(name,loc,energy,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,.12));return o
key=area('large left window',(-1.02,-.74,1.49),62,.90,(1,.92,.84));fill=area('soft lift',(.8,.23,.8),28,.85,(.84,.90,1));rim=area('top bounce',(-.15,1.32,.83),32,.68,(1,.91,.78))
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.sensor_width=36;cam.data.clip_start=.005
views={'beauty':((.57,-.70,.46),(0,0,.105),51),'alternate':((-.54,.64,.38),(0,0,.105),48),'neutral':((.50,-.86,.325),(0,0,.105),51),'clay-rake':((.56,-.65,.34),(.002,0,.115),48),'edge':((.15,-.42,.083),(.102,-.209,.113),68),'reverse':((.15,-.42,.083),(.102,-.209,.113),68),'flat-control':((.15,-.42,.083),(.102,-.209,.113),68),'topology':((.59,-.74,.48),(0,0,.106),50),'inside':((-.16,-.22,.82),(0,0,.06),48),'scale':((.61,-.80,.45),(0,0,.10),49)}
# Use actual coordinates of the front sheared tip, not a generic sample target on the lid face.
edge=((.106,-.327,.026),(.064,-.178,.073),65)
views.update({'edge':edge,'edge-clay':edge,'flat-control':edge,'reverse':edge,
 'right-beauty':((.756,-.48,.285),(.010,.0,.111),49),
 'print-and-crush':((.165,-.56,.067),(-.012,-.115,.064),60),
 'first-person':((.70,-.88,1.55),(0.,0.,.091),46)})
for name in args or list(views):
 if name not in views:continue
 for k,ob in obs.items():ob.data.materials[0]=wire if name=='topology' else clay if name in ('clay-rake','reverse','flat-control','edge-clay') else mats[k]
 obs['Core'].hide_render=name=='flat-control'
 key.location=(-1.10,-.76,.36) if name in ('clay-rake','edge','flat-control','edge-clay') else ((1.10,-.76,.36) if name=='reverse' else (-1.02,-.74,1.49));aim(key,(0,0,.12));key.data.size=.31 if name in ('clay-rake','edge','reverse','flat-control','edge-clay') else .9
 loc,target,ln=views[name];cam.location=loc;aim(cam,target);cam.data.lens=ln
 scale=[]
 if name=='scale':
  # unambiguous five alternating 20mm reference blocks; only present in scale view
  for j in range(5):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.2+j*.02,-.258,.005));o=bpy.context.object;o.dimensions=(.02,.012,.01);o.data.materials.append(mat(f'scale {j}',(.58,)*3 if j%2==0 else (.04,)*3,.81));scale.append(o)
 S.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
 for o in scale:bpy.data.objects.remove(o,do_unlink=True)
