"""Actual Beryl geometry + finish maps, mounted above unaltered A-INT-005 pickup cup. CPU Cycles. Inspection scenery never shipped in lieu of meshes."""
import bpy,sys,math,json,hashlib,os
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; root=Path(args[0]).resolve();leafp=Path(args[1]).resolve();powderp=Path(args[2]).resolve();out=Path(args[3]).resolve();out.mkdir(parents=True,exist_ok=True)
stage=args[4] if len(args)>4 else 'all'
P=root/'production';sc=bpy.context.scene;bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def orient(ob,to):ob.rotation_euler=(Vector(to)-ob.location).to_track_quat('-Z','Y').to_euler()
def mat(name,color,rough,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m,b
def tx(m,p,cols):
 q=m.node_tree.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(p),check_existing=True);q.image.colorspace_settings.name=cols;q.interpolation='Linear';return q.outputs['Color']
def nrm(m,b,tex,st=1.):
 n=m.node_tree.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=st;m.node_tree.links.new(tex,n.inputs['Color']);m.node_tree.links.new(n.outputs[0],b.inputs['Normal'])
def alloy(negative=False):
 m,b=mat('Control: zero-metal tinted surface' if negative else 'Beryl, actual registered hand-finished brass',(.7,.48,.21),.35)
 l=m.node_tree.links;l.new(tx(m,P/'Beryl_AlloyBase.png','sRGB'),b.inputs['Base Color'])
 c=m.node_tree.nodes.new('ShaderNodeSeparateColor');l.new(tx(m,P/'Beryl_PackedORM.png','Non-Color'),c.inputs[0]);l.new(c.outputs['Green'],b.inputs['Roughness'])
 if not negative:l.new(c.outputs['Blue'],b.inputs['Metallic'])
 nrm(m,b,tx(m,P/'Beryl_GLMicro.png','Non-Color')); b.inputs['Anisotropic'].default_value=.24
 return m
def powder(darker=False):
 m,b=mat('Original service door powder variant '+str(darker),(.25,.25,.25),.8);l=m.node_tree.links
 base=tx(m,powderp/'TEX_Frame_Powder_BaseColor.png','sRGB')
 if darker:
  mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.51,.54,.52,1.);l.new(base,mix.inputs[1]);base=mix.outputs[0]
 l.new(base,b.inputs['Base Color']);c=m.node_tree.nodes.new('ShaderNodeSeparateColor');l.new(tx(m,powderp/'TEX_Frame_Powder_Roughness.png','Non-Color'),c.inputs[0]);l.new(c.outputs['Red'],b.inputs['Roughness']);nrm(m,b,tx(m,powderp/'TEX_Frame_Powder_NormalGL.png','Non-Color'),.085 if darker else .125);b.inputs['Specular IOR Level'].default_value=.52 if darker else .48;return m
def loadob(path,material,delta=None):
 bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(material)
 if delta:o.location=delta
 return o
Q=root/'variants/paired-heads/production'
def turn():
 m,b=mat('Beryl, four locally turned brass head charts',(.5,.35,.16),.36); l=m.node_tree.links
 l.new(tx(m,Q/'Beryl_R11_TurnedAlloy.png','sRGB'),b.inputs['Base Color']); c=m.node_tree.nodes.new('ShaderNodeSeparateColor');l.new(tx(m,Q/'Beryl_R11_TurnedORM.png','Non-Color'),c.inputs[0]);l.new(c.outputs['Green'],b.inputs['Roughness']);l.new(c.outputs['Blue'],b.inputs['Metallic']);nrm(m,b,tx(m,Q/'Beryl_R11_TurnedGL.png','Non-Color'))
 return m
br=alloy();turned=turn();zero=alloy(True);cl,_=mat('Inspection matte clay',(.38,.38,.38),.78);fade,_=mat('Neutral sample card',(.16,.16,.16),.80)
leaf=loadob(leafp/'SM_URB_FoldedServiceLeaf_005.obj',powder(),(-.9235,-.0092,-.900));cup=loadob(leafp/'SM_URB_PressedPickupCup_005.obj',powder(True),(-.9235,-.0092,-.900))
# Original Godot receiver Z=-.0092 becomes Blender Y=.0092; move receiver so it contacts the real plate's zero back face.
face=loadob(P/'SM_URB_Beryl_Escutcheon_Near.obj',br);heads=loadob(P/'SM_URB_Beryl_Heads_Near.obj',br)
heads11=loadob(Q/'SM_URB_Beryl_Heads_Near_R11.obj',turned);heads11.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.066);sp=bpy.context.object;sp.data.materials.append(br);bpy.ops.object.shade_smooth();sp.hide_render=True
# Set up directly sampled finite flat comparison plane; documentary geometry never delivered as fixture.
mesh=bpy.data.meshes.new('metric flat sample');mesh.from_pydata([(-.034,0,-.09),(.034,0,-.09),(.034,0,.09),(-.034,0,.09)],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new(); coords=[(0,0),(1,0),(1,1),(0,1)]
for l in mesh.loops:uv.data[l.index].uv=coords[l.vertex_index]
flat=bpy.data.objects.new('Finite sample card',mesh);sc.collection.objects.link(flat);flat.data.materials.append(br);flat.hide_render=True
def light(name,energy,pos,target,w,h,color):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.energy=energy;d.size=w;d.size_y=h;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;orient(o,target);return o
key=light('Tall neutral softbox',3.65,(-.11,-.23,.10),(0,0,0),.095,.32,(1,.985,.965))
edge=light('Cool service-window strip',1.50,(.175,-.16,.03),(0,0,0),.055,.30,(.88,.93,1.))
top=light('Overhead',3.8,(-.02,-.025,.34),(0,0,0),.36,.21,(.97,.98,1.))
fill=light('Low return card',.52,(-.12,-.22,-.12),(0,0,0),.16,.055,(.93,.96,1.))
# Movable negative fill is physical, not a baked diagonal tint.
mes=bpy.data.meshes.new('Negative reflector');mes.from_pydata([(-.041,0,-.14),(.041,0,-.14),(.041,0,.14),(-.041,0,.14)],[],[(0,1,2,3)]);mes.update();neg=bpy.data.objects.new('Physical black flag',mes);sc.collection.objects.link(neg);neg.data.materials.append(mat('Black flag',(.005,.005,.005),.95)[0]);neg.visible_camera=False
world=bpy.data.worlds.new('Neutral controlled room');world.use_nodes=True;wd=world.node_tree.nodes['Background'];wd.inputs[0].default_value=(.70,.74,.80,1);wd.inputs[1].default_value=.29;sc.world=world
camd=bpy.data.cameras.new('Fixed inspection camera');camd.clip_start=.004;camd.clip_end=8;cam=bpy.data.objects.new('Fixed inspection camera',camd);sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.cycles.samples=int(os.environ.get('BERYL_SAMPLES','100'));sc.cycles.adaptive_threshold=float(os.environ.get('BERYL_ADAPT','.009'));sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=3;sc.cycles.sample_clamp_indirect=2.5;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('BERYL_CPU','7'));sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.resolution_percentage=int(os.environ.get('BERYL_PERCENT','100'));sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.15;sc.render.film_transparent=False
idxfile=out/'source-cameras-and-frames.json';index=json.loads(idxfile.read_text())['frames'] if idxfile.exists() else []
def make(tag,camera,toward,lens,size,mode='metal',side='left',props=True):
 for o in [face,heads]:o.hide_render=mode in ('sphere','flat');o.data.materials[0]=zero if mode=='nonmetal' else cl if mode=='clay' else br
 # Only the crown UVs and material differ; plate body, material, existing folded leaf, camera/illumination held fixed.
 paired=mode=='paired';heads11.hide_render=not paired
 if paired:heads.hide_render=True
 leaf.hide_render=cup.hide_render=not props;sp.hide_render=mode!='sphere';flat.hide_render=mode!='flat'
 if mode=='sphere':
  sp.location=(0,.004,-.002);sp.rotation_euler=(math.radians(90),0,math.radians(-35))
 key.location=(-.11 if side=='left' else .165,-.23,.1);orient(key,(0,0,0));neg.location=(.077 if side=='left' else -.084,-.178,-.01);neg.rotation_euler=(0,0,-.30 if side=='left' else .38)
 style=os.environ.get('BERYL_STUDIO','public')
 if style in ('public','low','ambient'):
  key.location=(.002 if side=='left' else -.104,-.27,.09);key.data.size=.085;key.data.size_y=.25;key.data.energy=1.04;orient(key,(0,0,0))
  neg.location=(-.085 if side=='left' else .032,-.182,-.007);neg.scale.x=.995;neg.rotation_euler=(0,0,-.10 if side=='left' else .18)
  edge.data.energy=.43;top.data.energy=.83;fill.data.energy=.12;wd.inputs[1].default_value=.17;sc.view_settings.exposure=-.70
  if style=='low':wd.inputs[1].default_value=.11;key.data.energy=.62;edge.data.energy=.23;top.data.energy=.47;sc.view_settings.exposure=-1.05
  if style=='ambient':wd.inputs[1].default_value=.4;key.data.energy=.34;edge.data.energy=.22;top.data.energy=.30;sc.view_settings.exposure=-.12

 cam.location=camera;orient(cam,toward);camd.lens=lens;sc.render.resolution_x,sc.render.resolution_y=size;sc.render.filepath=str(out/(tag+'.png'))
 bpy.ops.render.render(write_still=True)
 p=Path(sc.render.filepath);index[:]=[r for r in index if r['file']!=p.name];index.append({'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera_m':list(camera),'target_m':list(toward),'lens_mm':lens,'raster':size,'mode':mode,'lighting':side,'studio':style,'exposure_ev':sc.view_settings.exposure,'light_powers_W':[key.data.energy,edge.data.energy,top.data.energy,fill.data.energy],'world_strength':wd.inputs[1].default_value,'key_location':list(key.location),'flag_location':list(neg.location),'genuine_original_receiver':props})
 idxfile.write_text(json.dumps({'renderer':bpy.app.version_string+' CPU Cycles using real editable Beryl OBJ/PBR source, actual registered A-INT-005 leaf/cup and original powder finish for mounted views. Not native Godot GPU or a finished map.','sample_sphere':'Finite chart is shown on sphere once for optical response. Material is intended for one bound chart per actual fixture, not seamless walls.','frames':index},indent=2)+'\n')
 print('BERYL SAVED',tag,flush=True)
v=(.091,-.360,.036);tar=(0,0,-.004)
ex=(.087,-.158,.0); aim=(.024,-.002,.068)
allframes=[
 ('01-original-brushed-crown',ex,aim,63,(560,400),'metal','left',True),
 ('02-independent-turned-crown',ex,aim,63,(560,400),'paired','left',True),
 ('03-paired-neutral-public',v,tar,64,(594,684),'paired','left',True),
 ('04-paired-in-service-cabinet',(.198,-.62,.057),(0,0,-.098),52,(550,682),'paired','left',True),
 ('05-paired-reflector-moved',v,tar,64,(594,684),'paired','right',True)]
for i,x in enumerate(allframes):
 if stage=='all' or str(i+1) in stage.split(','):make(*x)
