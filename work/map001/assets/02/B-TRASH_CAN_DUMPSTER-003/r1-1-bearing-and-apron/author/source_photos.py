"""Build an editable prop-only Blender master from the exact game geometry; scene witnesses are rendered afterwards on CPU. No imagery substituted."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]).resolve();P=root/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-003'
q=json.loads((root/'proof/surface-register.json').read_text());counts=json.loads((root/'proof/physical-geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col=(.36,.36,.36),rough=.54,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m,b,nt
def tx(nt,path,cs):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/path),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
mats={};objects={};tri=0
for role,settings in q['roles'].items():
 m,b,nt=mat('Quenby Yard: '+role,metal=settings['metal']);mats[role]=m
 c=tx(nt,settings['base'],'sRGB');nt.links.new(c.outputs['Color'],b.inputs['Base Color'])
 n=tx(nt,settings['normal'],'Non-Color');nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=settings['normalscale'];nt.links.new(n.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
 r=tx(nt,settings['rough'],'Non-Color');mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=settings['roughscale'];nt.links.new(r.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],b.inputs['Roughness'])
 if 'metalmap'in settings:
  t=tx(nt,settings['metalmap'],'Non-Color');nt.links.new(t.outputs[0],b.inputs['Metallic'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Quenby_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');obs=sorted((o for o in set(bpy.data.objects)-old if o.type=='MESH'),key=lambda o:o.name)
 for o in obs:
  o.data.materials.clear();o.data.materials.append(m);o['role']=role;o['asset_id']='B-TRASH_CAN_DUMPSTER-003';tri+=len(o.data.polygons)
 objects[role]=obs
assert tri==sum(r['triangles'] for r in counts['Near']),tri
s=bpy.context.scene;s.unit_settings.system='METRIC';s['source']='Actual near engine meshes, separate original components, metre-native. Far OBJ and native static collision are separate canonical sources.';s['scope']='Closed, passive commercial-bin game prop'
if 'pack'in args[1:]:
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Quenby_Yard_Bearing_Cradle_and_Undercut_Apron_R1-1.blend'),compress=True)
 print('QUENBY_PACKED',tri,sum(len(z) for z in objects.values()),sum(i.packed_file is not None for i in bpy.data.images),flush=True)
if not set(args[1:])-{'pack'}:sys.exit()
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,energy,size,sizey,col,tar):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.shape='RECTANGLE';d.size=size;d.size_y=sizey;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=pos;aim(o,tar);return o
def floor_light():
 w=bpy.data.worlds.new('Overcast service-yard light');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.68,.74,.79,1);w.node_tree.nodes['Background'].inputs[1].default_value=.32
 floor,_,_=mat('Diagnostic mineral-grey stage; not inventory',(.195,.208,.21),.77);bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.00015));o=bpy.context.object;o.name='Diagnostic contact ground (not delivered)';o.data.materials.append(floor)
 area('Broad building-sky reflection',(-1.40,-1.40,2.55),210,2.1,1.50,(.86,.93,1),(0,0,.55));area('Warm side wall bounce',(1.55,.50,1.8),140,1.15,1.65,(1,.91,.78),(0,0,.55));area('Narrow overhead glazing',(-.55,.92,2.25),100,.65,1.75,(.90,.96,1),(0,0,.76))
floor_light()
clay,_,_=mat('True no-texture neutral clay',(.3,.34,.36),.64)
topo,bw,tw=mat('Actual input mesh wire overlay',(.30,.34,.35),.66);wire=tw.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.61;mix=tw.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.40,.43,.43,1);mix.inputs[2].default_value=(.035,.04,.042,1);tw.links.new(wire.outputs[0],mix.inputs[0]);tw.links.new(mix.outputs[0],bw.inputs['Base Color'])
# Height witness at 0.1m increments is a separate diagnostic item, turned off except for scale.
im,b,nt=mat('Scale reference one metre',(.46,.49,.49),.5);dark,_,_=mat('Scale increments',(.035,.045,.048),.48);rig=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.47,-.02,.05+i*.1));o=bpy.context.object;o.name='100 mm reference segment '+str(i+1);o.dimensions=(.026,.026,.10);o.data.materials.append(im if i%2==0 else dark);o.hide_render=True;rig.append(o)
c=bpy.data.cameras.new('Matched source inspection');cam=bpy.data.objects.new('Quenby source lens',c);s.collection.objects.link(cam);s.camera=cam;c.clip_start=.008
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.max_bounces=5;s.cycles.seed=33007;s.cycles.use_denoising=False;s.cycles.samples=88;s.cycles.adaptive_threshold=.013
s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((1.13,-1.62,1.22),(0,-.018,.48),52,600,640),'alternate':((-.90,1.32,1.14),(0,.018,.52),49,500,525),'neutral':((.12,-1.64,.86),(0,0,.485),46,450,500),'clay':((1.13,-1.62,1.22),(0,-.018,.48),52,480,510),'topology':((.93,-1.23,.97),(0,-.015,.52),47,500,535),'scale':((1.08,-1.78,1.05),(.10,-.01,.50),50,480,500),'wheel':((.53,.60,.31),(.238,.213,.13),53,495,425),'grip':((-.49,.65,1.14),(0,.29,.946),53,500,405),'first-person':((.81,-1.04,1.58),(0,-.02,.57),39,530,550)}
pr=root/'previews';pr.mkdir(exist_ok=True)
for k in args[1:]:
 if k=='pack':continue
 for role,obs in objects.items():
  for ob in obs:ob.data.materials[0]=clay if k=='clay' else (topo if k=='topology' else mats[role])
 for o in rig:o.hide_render=(k!='scale')
 loc,tar,lens,w,h=poses[k];cam.location=loc;aim(cam,tar);c.lens=lens;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.filepath=str(pr/(k+'.png'));bpy.ops.render.render(write_still=True);print('QUENBY_ACTUAL_SOURCE_PHOTO',k,tri,flush=True)
