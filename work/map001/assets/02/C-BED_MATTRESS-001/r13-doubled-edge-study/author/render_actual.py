"""Mere actual Near production OBJ + exact Sella supplier wood and original four yarn fields. Blender Cycles CPU review only. Not native Godot pixels or a real apartment placement."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]);frames=args[1:];a=r/'production/Map001/Props/C-BED_MATTRESS-001';woodsource=r/'production/Map001/Props/C-TABLE-003/textures';bpy.ops.wm.read_factory_settings(use_empty=True)
def make(n,base,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*base,1);bs.inputs['Roughness'].default_value=rough;return m,bs,m.node_tree
def tx(nt,p,cs,co=None):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p.resolve()),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';t.interpolation='Linear'
 if co is not None:nt.links.new(co,t.inputs[0])
 return t.outputs['Color']
def mathn(nt,op,x,y=None,z=None):
 nd=nt.nodes.new('ShaderNodeMath');nd.operation=op
 for i,o in enumerate([x,y,z]):
  if o is None:continue
  if isinstance(o,(int,float)):nd.inputs[i].default_value=o
  else:nt.links.new(o,nd.inputs[i])
 return nd.outputs[0]
def normal(nt,n,bs,strength):
 s=nt.nodes.new('ShaderNodeNormalMap');s.inputs['Strength'].default_value=strength;nt.links.new(n,s.inputs['Color']);nt.links.new(s.outputs[0],bs.inputs['Normal'])
wood,bs,nt=make('Actual existing Wood092 Sella clear finish',(.4,.28,.13),.55);nt.links.new(tx(nt,woodsource/'Wood092_Color.png','sRGB'),bs.inputs['Base Color']);nt.links.new(mathn(nt,'MULTIPLY_ADD',tx(nt,woodsource/'Wood092_Roughness.png','Non-Color'),.82,.09),bs.inputs['Roughness']);normal(nt,tx(nt,woodsource/'Wood092_NormalGL.png','Non-Color'),bs,.72)
cut,bs,nt=make('Original Sella end grain, mapped to genuine cut faces',(.35,.22,.13),.548);nt.links.new(tx(nt,woodsource/'Sella_original_endcut.png','sRGB'),bs.inputs['Base Color']);clay,_,_=make('Neutral textureless geometry',(.39,.39,.39),.74)
def fabric(role,idx,strength,mult):
 m,ps,nt=make('Mere '+role,(.4,.2,.1),.84);ln=nt.links;uv=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');ln.new(uv.outputs['UV'],sep.inputs[0]);x=mathn(nt,'FRACT',sep.outputs['X']);v=mathn(nt,'FRACT',mathn(nt,'SUBTRACT',1,sep.outputs['Y']));v=mathn(nt,'ADD',mathn(nt,'MULTIPLY',v,1.-2/768.),1/768.);v=mathn(nt,'SUBTRACT',1,mathn(nt,'MULTIPLY',mathn(nt,'ADD',idx,v),.25));vec=nt.nodes.new('ShaderNodeCombineXYZ');ln.new(x,vec.inputs[0]);ln.new(v,vec.inputs[1]);co=vec.outputs[0];tex=a/'textures'
 c=tx(nt,tex/'Mere_WovenRoles_BaseColor.png','sRGB',co)
 if mult!=1.:
  mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;mx.inputs[2].default_value=(mult,mult,mult,1);ln.new(c,mx.inputs[1]);c=mx.outputs[0]
 ln.new(c,ps.inputs['Base Color']);sep=nt.nodes.new('ShaderNodeSeparateColor');ln.new(tx(nt,tex/'Mere_WovenRoles_ARH.png','Non-Color',co),sep.inputs[0]);ln.new(sep.outputs['Green'],ps.inputs['Roughness']);normal(nt,tx(nt,tex/'Mere_WovenRoles_NormalGL.png','Non-Color',co),ps,strength);return m
rooms={'wood':[wood,cut]}
for k,ix,st,mul in [('ticking',0,.56,1.),('welt',1,.63,1.),('linen',2,.61,1.),('blanket',3,.76,1.),('felt',1,.45,.085)]:rooms[k]=[fabric(k,ix,st,mul)]
parts={};tri=0
for role,mats in rooms.items():
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str((a/'meshes'/f'SM_Mere_{role}_Near.obj').resolve()),forward_axis='NEGATIVE_Z',up_axis='Y');objs=[o for o in set(bpy.data.objects)-before if o.type=='MESH'];assert objs
 for o in objs:
  o.data.materials.clear()
  for m in mats:o.data.materials.append(m)
  if role=='wood':
   uv=o.data.uv_layers.active.data
   for f in o.data.polygons:f.material_index=int(abs(1-uv[f.loop_indices[0]].uv.y)>90.)
  tri+=len(o.data.polygons)
 parts[role]=objs
assert tri==44440,tri
def aim(o,coord):o.rotation_euler=(Vector(coord)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,e,sz,col,target=(0,0,.43)):
 l=bpy.data.lights.new(n,'AREA');l.shape='DISK';l.energy=e;l.size=sz;l.color=col;o=bpy.data.objects.new(n,l);bpy.context.collection.objects.link(o);o.location=pos;aim(o,target)
area('Large neutral left window',(-2.8,-.7,2.65),420,2.7,(1,.94,.87));area('Cool back bounce',(1.25,1.7,2.5),212,2.4,(.83,.91,1));area('Soft rim through shade',(-.3,2.6,1.3),65,1.9,(1,.95,.89))
ground,_,_=make('Neutral plane (not part of bed)',(.145,.152,.15),.86);bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.00004));bpy.context.object.data.materials.append(ground)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Diffuse studio ambience');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.64,.67,.70,1);bg.inputs[1].default_value=.25
cam=bpy.data.cameras.new('Actual mesh review');cam.clip_start=.005;camera=bpy.data.objects.new('Review camera',cam);bpy.context.collection.objects.link(camera);s.camera=camera
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=92;s.cycles.adaptive_threshold=.017;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=900;s.render.resolution_y=660;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
views={'full-room-scale':((-1.98,-2.44,1.53),(0,-.04,.34),41),'beauty':((-1.88,-2.18,1.48),(0,-.02,.34),44),'alternate':((1.85,.70,.93),(0,.0,.36),43),'close-blanket':((-.70,-1.35,.74),(-.28,-.72,.40),50),'crest':((-.98,1.51,1.03),(-.23,.90,.62),57),'clay':((-1.88,-2.18,1.48),(0,-.02,.34),44),'eye-1p55m':((1.56,-1.77,1.55),(0,-.04,.34),46)}
for lab in frames:
 p,t,l=views[lab];camera.location=p;aim(camera,t);cam.lens=l
 for role,os in parts.items():
  for o in os:
   for i in range(len(rooms[role])):o.data.materials[i]=clay if lab=='clay'else rooms[role][i]
 s.render.filepath=str((r/'previews'/(lab+'.png')).resolve());bpy.ops.render.render(write_still=True);print('ACTUAL_MERE_SOURCE_FRAME',lab,tri,flush=True)
