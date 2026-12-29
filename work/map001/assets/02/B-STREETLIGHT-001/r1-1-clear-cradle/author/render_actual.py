"""Real source geometry and native stock maps only. cpu Cycles photographic proof. run with --background --python render_actual.py -- ROOT [pack|beauty|head|base|neutral|clay|first-eye|alternate]. Actual near OBJ world axis is Y-up, Blender 3D scene Z-up. No external concept raster, commercial game extraction or active electric product."""
import bpy,sys,math,json,os
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();p=r/'production';a=p/'Map001/Props/B-STREETLIGHT-001';roles=json.loads((r/'proof/finish-roles.json').read_text());geo=json.loads((r/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def make(n,c,ro=.6,me=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me;return m,b,t
def tex(n,path,c):
 q=n.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(p/path),check_existing=True);q.image.colorspace_settings.name='sRGB' if c else 'Non-Color';return q.outputs['Color']
materials={};solids={}
for role,d in roles.items():
 m,bs,n=make(d['description'],(.34,.34,.34),.5,d['metallic']);tx=d['maps'];base=tex(n,tx['BaseColor'],True);mul=n.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(*d['linear_tint'],1.);n.links.new(base,mul.inputs[1]);n.links.new(mul.outputs[0],bs.inputs['Base Color']);n.links.new(tex(n,tx['Roughness'],False),bs.inputs['Roughness']);nm=n.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=d['normal_strength'];n.links.new(tex(n,tx['NormalGL'],False),nm.inputs['Color']);n.links.new(nm.outputs[0],bs.inputs['Normal']);bs.inputs['Specular IOR Level'].default_value=d['specular_level'];bs.inputs['Transmission Weight'].default_value=d['studio_transmission'];bs.inputs['IOR'].default_value=1.51 if role=='optic' else 1.46
 if 'Metallic'in tx:n.links.new(tex(n,tx['Metallic'],False),bs.inputs['Metallic']);
 # Load AO to preserve source dependency as editable texture, but don't multiply a standalone scan into a real path traced GI contact.
 if 'AO'in tx:tex(n,tx['AO'],False)
 materials[role]=m;before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(a/'meshes'/f'SM_Thornmere_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');children=[z for z in set(bpy.data.objects)-before if z.type=='MESH'];solids[role]=children
 for o in children:o.data.materials.clear();o.data.materials.append(m)
tr=sum(len(b.data.polygons)for l in solids.values()for b in l);assert tr==geo['Near']['triangles'];common,_,_=make('Neutral clay proof | no normals or textures',(.33,.34,.34),.73);floor,_,_=make('Neutral untextured studio floor (not included in runtime)',(.205,.201,.183),.88);bpy.ops.mesh.primitive_plane_add(size=140,location=(0,0,-.0001));bpy.context.object.name='PROOF ONLY Floor';bpy.context.object.data.materials.append(floor)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Open cool daylight neutral');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.652,.713,.80,1);bg.inputs['Strength'].default_value=.42
cam=bpy.data.cameras.new('Thornmere registered optics');cam.clip_start=.014;co=bpy.data.objects.new('Actual source camera',cam);bpy.context.collection.objects.link(co);s.camera=co
def look(o,xyz):o.rotation_euler=(Vector(xyz)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,where,watts,width,height,col,aim):
 d=bpy.data.lights.new(name,'AREA');d.energy=watts;d.shape='RECTANGLE';d.size=width;d.size_y=height;d.color=col;o=bpy.data.objects.new('PROOF '+name,d);bpy.context.collection.objects.link(o);o.location=where;look(o,aim)
light('Diffuse aperture',(-3.35,-3.00,5.62),760,2.1,3.4,(1,.92,.81),(0,0,2.24));light('Cool street skylight',(2.8,2.23,4.16),540,1.4,4.65,(.79,.88,1),(0,0,2.45));light('Low front return',(1.9,-2.95,1.53),103,1.25,3.4,(1,.88,.77),(0,0,1.77))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=76;s.cycles.adaptive_threshold=.021;s.cycles.max_bounces=7;s.cycles.transmission_bounces=5;s.cycles.transparent_max_bounces=7;s.cycles.seed=4017;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';dst=r/'previews';dst.mkdir(exist_ok=True);poses={'beauty':((3.12,-5.95,1.65),(0,0,1.91),49,538,755),'alternate':((-4.72,4.65,2.18),(0,0,1.87),49,538,755),'head':((.72,-1.36,3.392),(0,0,3.479),65,740,550),'base':((.45,.75,.286),(.00,.015,.234),54,680,570),'neutral':((3.36,-5.91,2.42),(0,0,1.9),48,520,730),'clay':((.72,-1.36,3.392),(0,0,3.479),65,740,550),'first-eye':((.98,-2.41,1.63),(0,0,3.366),52,696,540)}
for pose in args[1:]:
 if pose=='pack':
  loc,t,l,w,h=poses['beauty'];co.location=loc;look(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(r/'Thornmere_Passage_ExternalCradle_R1-1.blend'),compress=True);continue
 loc,t,l,w,h=poses[pose];co.location=loc;look(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 for k,ls in solids.items():
  for o in ls:o.data.materials[0]=common if pose=='clay'else materials[k]
 s.render.filepath=str(dst/(pose+'.png'));bpy.ops.render.render(write_still=True);print('THORNMERE_REAL',pose,flush=True)
