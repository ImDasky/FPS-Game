"""Actual packed original Linton source and exact original Rowan floor native array export with verified actual material stock; neutral diagnostic stage separately labeled."""
from pathlib import Path
import sys,json,hashlib,bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();host=Path(args[1]).resolve();views=args[2:];s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH'];mats={o.name:o.data.materials[0]for o in obs};assert len(obs)==19 and sum(len(o.data.polygons)for o in obs)==7760
for o in obs:o.location+=Vector((1,-1,0))
source=json.loads((R/'proof/rowan_actual_visual_export.json').read_text());f=R/'rowan_actual_visual_receiver.obj';assert hashlib.sha256(f.read_bytes()).hexdigest()==source['derived_obj_sha256']
for a in source['prior_exact_material_bodies']:assert hashlib.sha256((host/a['filename']).read_bytes()).hexdigest()==a['sha256']
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m,b,m.node_tree
def tx(nt,n,cs):
 x=nt.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(host/n),check_existing=True);x.image.colorspace_settings.name=cs;return x
floor,bs,nt=mat('Original Rowan registered varnished parquet source',(.3,.2,.1),.63)
nt.links.new(tx(nt,'rectangular_parquet_diff_2k.jpg','sRGB').outputs[0],bs.inputs['Base Color'])
sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(tx(nt,'rectangular_parquet_arm_2k.jpg','Non-Color').outputs[0],sep.inputs[0]);nt.links.new(sep.outputs['Green'],bs.inputs['Roughness'])
nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.62;nt.links.new(tx(nt,'rectangular_parquet_nor_gl_2k.png','Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
# Native AO source remains verified; actual Cycles lighting is not native shader parity and is not double-darkened.
before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y');floors=[o for o in set(bpy.data.objects)-before if o.type=='MESH'];assert sum(len(o.data.polygons)for o in floors)==73508
for o in floors:o.data.materials.clear();o.data.materials.append(floor)
stage,_,_=mat('Separate neutral diagnostic plane',(.23,.24,.23),.84);bpy.ops.mesh.primitive_plane_add(size=150,location=(1,-1,-.0151));plane=bpy.context.object;plane.data.materials.append(stage)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,w,sx,sy,c,t):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.energy=w;d.size=sx;d.size_y=sy;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
world=bpy.data.worlds.new('Neutral daylight room studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.36;s.world=world
key=area('Broad soft window',(-.45,-2.51,2.4),245,1.7,1.6,(1,.95,.89),(1,-1,.45))
fill=area('Room wall bounce',(2.8,-1.2,1.35),90,1.2,1.6,(.88,.95,1),(1,-1,.47))
back=area('Soft back reflection',(1.4,.48,1.95),145,1.2,1.3,(.98,.99,1),(1,-1,.5))
clay,_,_=mat('Actual geometry only clay',(.34,.36,.37),.66);wire,_,_=mat('Genuine source wire witness',(.02,.022,.024),.5)
cam=bpy.data.cameras.new('Actual table camera');co=bpy.data.objects.new('Actual table camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.005
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=144;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={
 'rowan-actual-beauty':((1.92,-2.4,1.20),(1,-1,.415),47,670,610),
 'rowan-actual-foot-contact':((1.54,-1.62,.29),(1.27,-1.14,.105),55,630,460),
 'beauty':((1.92,-2.4,1.20),(1,-1,.415),47,670,610),
 'alternate':((.14,.40,.96),(1,-1,.38),46,620,580),
 'neutral':((.99,-2.63,.91),(1,-1,.38),45,620,560),
 'clay':((1.73,-2.20,1.02),(1,-1,.39),43,620,580),
 'topology':((1.66,-2.13,.82),(1,-1,.39),42,620,580),
 'first-person':((1.5,-1.93,1.65),(1,-1,.50),38,640,620),
 'scale':((1.7,-3.,1.50),(1.18,-1,.55),44,650,650)}
poses['under-seat']=((.89,-1.59,.36),(1.28,-1.15,.701),41,610,470)
poses['top-layer-edge']=((1.61,-1.71,.89),(1.34,-1.24,.737),49,610,455)
rs=[];w,_,_=mat('Separate measured metre rod',(.58,.58,.56),.76);d,_,_=mat('10cm diagnostic markers',(.07,.07,.07),.71)
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(1.65,-1,.05+i*.1));o=bpy.context.object;o.dimensions=(.018,.018,.10);o.data.materials.append(w if i%2==0 else d);o.hide_render=True;rs.append(o)
for k in views:
 actual=k.startswith('rowan-')
 for f in floors:f.hide_render=not actual
 plane.location.z=-.0151 if actual else -.0002
 for o in obs:
  for m in list(o.modifiers):
   if m.name=='Actual topology':o.modifiers.remove(m)
  o.data.materials[0]=clay if k in ('clay','topology')else mats[o.name]
  if k=='topology':
   if wire.name not in o.data.materials:o.data.materials.append(wire)
   m=o.modifiers.new('Actual topology','WIREFRAME');m.thickness=.00047;m.use_replace=False;m.use_even_offset=True;m.material_offset=1
 for o in rs:o.hide_render=k!='scale'
 if k in ('clay','topology'):key.location=(-.6,-2.2,.9);aim(key,(1,-1,.49));key.data.size=.8;fill.data.energy=35
 else:key.location=(-.45,-2.51,2.4);aim(key,(1,-1,.45));key.data.size=1.7;fill.data.energy=90
 s.cycles.samples=132 if actual else 144
 p,t,l,wid,hei=poses[k];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=wid;s.render.resolution_y=hei
 (R/'previews').mkdir(exist_ok=True);s.render.filepath=str(R/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('LINTON_ACTUAL_SOURCE_RENDER',k,flush=True)
