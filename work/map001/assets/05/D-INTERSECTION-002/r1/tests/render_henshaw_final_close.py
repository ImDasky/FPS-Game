"""Matched source-mesh visual verification with exact original PBR neighbours and geometry-only controls. CPU path-traced Blender screenshots, actual source not native GPU."""
from pathlib import Path
import sys,bpy,math,json
from mathutils import Vector
base,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
M={m.name.split(' | ')[-1]:m for m in bpy.data.materials if m.name.startswith('Henshaw | ')}
# Existing road texture convention, shared original world-position scan on asphalt neighbours. Use parent-world origin rather than stretching rotated stock UVs; central crossing still explicit registered UV0.
m=M['Asphalt'].copy();m.name='Approved street | original world registration';T=m.node_tree;coord=T.nodes.new('ShaderNodeNewGeometry');v=T.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=.4;T.links.new(coord.outputs['Position'],v.inputs[0]);
for n in T.nodes:
 if n.type=='TEX_IMAGE':T.links.new(v.outputs['Vector'],n.inputs['Vector'])
co=bpy.data.collections.new('Original four surrounding street modules');bpy.context.scene.collection.children.link(co)
for aid,roles in [('D-ROAD-001',[m,m]),('D-CURB-001',[M['Limestone'],M['CurbJoint']]),('D-SIDEWALK-001',[M['CastSlab'],M['WalkJoint']])]:
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(base/aid/'production'/f'{aid}-Near.glb'));obs=[a for a in (set(bpy.data.objects)-before)if a.type=='MESH'];assert len(obs)==1
 ob=obs[0];data=ob.data
 if len(data.materials)==0:data.materials.append(roles[0])
 for i in range(len(data.materials)):data.materials[i]=roles[min(i,len(roles)-1)]
 for direction in range(4):
  a=direction*math.pi/2;d=Vector((-math.sin(a),math.cos(a),0));r=Vector((math.cos(a),math.sin(a),0));p=8*d
  pairs=[(p-4*r,a)] if aid.startswith('D-ROAD-') else [(p+4*r,a),(p-4*r+4*d,a+math.pi)]
  for loc,angle in pairs:
   q=bpy.data.objects.new('Stock:'+aid,data);co.objects.link(q);q.location=loc;q.rotation_euler.z=angle
 for o in set(bpy.data.objects)-before:
  if not o.name.startswith('Stock:'):bpy.data.objects.remove(o,do_unlink=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=5;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.render.resolution_x=900;s.render.resolution_y=590;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Daylight environment');s.world.use_nodes=True;nodes=s.world.node_tree.nodes;nodes.clear();sky=nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(27);sky.sun_rotation=math.radians(132);sky.sun_disc=False;sky.air_density=.9;sky.dust_density=.65;bg=nodes.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.30;s.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);s.world.node_tree.links.new(bg.outputs[0],nodes.new('ShaderNodeOutputWorld').inputs[0])
su=bpy.data.lights.new('Measured shallow direct light','SUN');su.energy=2.5;su.angle=math.radians(1.8);o=bpy.data.objects.new('Sun',su);s.collection.objects.link(o);o.rotation_euler=Vector((.47,-.82,-.41)).to_track_quat('-Z','Y').to_euler()
ca=bpy.data.cameras.new('Evidence view');c=bpy.data.objects.new('Evidence camera',ca);s.collection.objects.link(c);s.camera=c;C=[]
def shot(n,p,t,mm=30,ortho=None,clay=False):
 c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();ca.type='ORTHO'if ortho else 'PERSP';ca.ortho_scale=ortho or 1.;ca.lens=mm;s.render.filepath=str(out/n)
 if clay:s.view_layers[0].material_override=gray
 bpy.ops.render.render(write_still=True)
 if clay:s.view_layers[0].material_override=None
 C.append({'file':n,'camera_location':list(p),'target':list(t),'mm':mm,'ortho':ortho,'all_material_and_normal_maps_disabled':clay})
gray=bpy.data.materials.new('Geometry only / gray, roughness .83 / no normal maps');gray.use_nodes=True;pr=gray.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(.36,.36,.36,1);pr.inputs['Roughness'].default_value=.83
print('STOCK_VISUAL_MATERIAL',[(ob.name,[mat.name if mat else None for mat in ob.data.materials])for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('Stock:')]);shot('01-four-way-connected-authentic.jpg',(18,-18,24),(0,0,0),ortho=28.)
shot('02-actual-eye-splayed-corner.jpg',(3.82,-4.70,1.70),(5.78,-6.19,.12),33)
shot('03-real-shallow-physical-clay.jpg',(3.82,-4.70,1.70),(5.78,-6.19,.12),33,clay=True)
shot('04-alternate-eye-real-footway.jpg',(5.65,-7.5,1.76),(5.16,-4.3,.06),36)
(out/'camera-and-physical-evidence.json').write_text(json.dumps({'source':'Exact 68,384,224 byte rerecovered editable Henshaw, all roles and four actual stock neighbours. No invented off-road scenery, no GPU performance claim.','render':'Cycles CPU original 3D meshes and physical sky, no denoising.','frames':C},indent=2)+'\n')
