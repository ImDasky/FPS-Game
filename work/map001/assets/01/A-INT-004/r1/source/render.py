"""Offline Blender Cycles CPU inspection directly from exported Godot vertex/normal/UV readbacks.
Run blender -b -noaudio -t 2 --python-exit-code 1 --python render.py -- CHECKS EXACT_DONOR_HOST OUTPUT.
Images are not native graphical Godot frames."""
from pathlib import Path
import sys,math,json,hashlib
import bpy
from mathutils import Vector
raw,host,out=map(Path,sys.argv[sys.argv.index('--')+1:][:3]);out.mkdir(exist_ok=True,parents=True)
def coord(p):return (p[0],-p[2],p[1])
def vec(p):return Vector(coord(p))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.010;s.cycles.max_bounces=6;s.cycles.seed=4004
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=960;s.render.resolution_y=700;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.view_settings.view_transform='AgX';s.view_settings.exposure=0.1
world=bpy.data.worlds.new('Window daylight into neutral gallery');world.use_nodes=True;wbg=world.node_tree.nodes['Background'];wbg.inputs[0].default_value=(.36,.42,.54,1);wbg.inputs[1].default_value=.29;s.world=world
def plain(name,c,rough=.67):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m
def scan(name,prefix):
 m=plain(name,(.43,.42,.39));bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['IOR'].default_value=1.48
 n=m.node_tree.nodes;links=m.node_tree.links
 d={}
 for k in ['BaseColor','NormalGL','Roughness','AO']:
  p=host/'textures'/(prefix+k+'.png');im=bpy.data.images.load(str(p.resolve()),check_existing=True);im.colorspace_settings.name='sRGB' if k=='BaseColor' else 'Non-Color';nd=n.new('ShaderNodeTexImage');nd.name=k;nd.image=im;d[k]=nd
 links.new(d['BaseColor'].outputs[0],bs.inputs['Base Color']);links.new(d['Roughness'].outputs[0],bs.inputs['Roughness'])
 norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=1.;links.new(d['NormalGL'].outputs[0],norm.inputs['Color']);links.new(norm.outputs[0],bs.inputs['Normal'])
 # AO texture included for compatibility/inspection. Cycles traces occlusion; do NOT multiply it into diffuse.
 return m
plaster=scan('Original K-PLASTER-001 / Poly Haven Painted Plaster Wall', 'TEX_URB_Plaster_Painted_001_');cast=scan('Original K-CONCRETE-001 / Concrete040','TEX_URB_Concrete_Cast_001_');hidden=plain('Inconspicuous primed hidden channels',(.15,.155,.16));clay=plain('No texture / gray clay',(.41,.41,.41),.75)
actual=[];normal_receipt={}
for f in sorted(raw.glob('*.geometry.json')):
 key=f.name.split('.')[0]
 if key=='Niche-Far':continue
 d=json.loads(f.read_text());ps=[coord(p) for p in d['vertices']];ns=[coord(v) for v in d['normals']];us=[(v[0],1.-v[1]) for v in d['uv']];ind=d['indices'];faces=[(ind[i],ind[i+2],ind[i+1]) for i in range(0,len(ind),3)]
 me=bpy.data.meshes.new(key);me.from_pydata(ps,[],faces);me.update();ob=bpy.data.objects.new(key,me);s.collection.objects.link(ob);layer=me.uv_layers.new(name='Native developed plaster')
 for poly in me.polygons:poly.use_smooth=True
 for lp in me.loops:layer.data[lp.index].uv=us[lp.vertex_index]
 # Final topology and smooth flags first, THEN original source corner normals.
 me.normals_split_custom_set([ns[lp.vertex_index] for lp in me.loops]);me.update()
 actual_d=[]
 for lp in me.loops:
  a=me.corner_normals[lp.index].vector;b=Vector(ns[lp.vertex_index]);actual_d.append(math.degrees(math.atan2(a.cross(b).length,a.dot(b))))
 sr=sorted(actual_d);normal_receipt[key]={'loops':len(sr),'p95_degrees':sr[int(.95*(len(sr)-1))],'max_degrees':sr[-1],'over2deg':sum(x>2 for x in sr)}
 assert normal_receipt[key]['p95_degrees']<.16,(key,normal_receipt[key])
 mat=cast if 'Concrete' in d['material'] else plaster if 'Plaster' in d['material'] else hidden
 me.materials.append(mat);actual.append((ob,mat))
def objmesh(name,p,faces,mat):
 me=bpy.data.meshes.new(name);me.from_pydata([coord(x) for x in p],[],faces);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(mat);return o
# Detached neutral test-bay floor only; not a baseline asset or new map geometry.
floor=objmesh('Context floor, inspection studio only',[(-6.,0.,-3.),(-6.,0.,5.),(7.,0.,5.),(7.,0.,-3.)],[(0,1,2,3)],cast);ly=floor.data.uv_layers.new(name='1.4m cast repeat')
for l in floor.data.loops:
 v=floor.data.vertices[l.vertex_index].co;ly.data[l.index].uv=(v.x/1.4,v.y/1.4)
# One unapologetically flat wrong control. Entire front plane, NOT a pasted 2D concept of niche.
flat=objmesh('Matched wrong flat plaster foil',[(0,0,.1503),(2,0,.1503),(2,3,.1503),(0,3,.1503)],[(0,1,2,3)],plaster);uv=flat.data.uv_layers.new(name='Same front scan phase')
for l in flat.data.loops:
 v=flat.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5*v.x+.287,.5*v.z-.173)
flat.hide_render=True
calA=plain('Inspection scale light band',(.72,.75,.75));calB=plain('Inspection scale dark band',(.085,.094,.10))
rods=[]
for i in range(16):
 h=.1 if i<15 else .05;p=(.28,i*.10+h/2,.235);bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.014,depth=h,location=coord(p));o=bpy.context.object;o.name='Inspection rod to eye height 1.55m';o.data.materials.append(calB if i%2==0 else calA);o.hide_render=True;rods.append(o)
wire=plain('Actual surface tessellation',(.21,.23,.25))
nw=wire.node_tree.nodes.new('ShaderNodeWireframe');nw.use_pixel_size=True;nw.inputs[0].default_value=.85;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.69,.71,.72,1);mix.inputs[2].default_value=(.035,.085,.12,1);wire.node_tree.links.new(nw.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def lamp(name,loc,aim,energy,size,sy,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.color=col;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=vec(loc);o.rotation_euler=(vec(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=lamp('Window opening, lateral daylight',(-2.8,2.87,1.04),(.96,1.33,.04),720,1.30,1.95,(1.,.90,.77));fill=lamp('Opposite room indirect',(2.55,2.23,2.89),(.9,1.32,.07),95,2.85,2.8,(.76,.84,1.))
camera=bpy.data.cameras.new('Player-eye camera');co=bpy.data.objects.new('Player-eye camera',camera);s.collection.objects.link(co);s.camera=co;camera.sensor_width=36;camera.clip_start=.012;camera.clip_end=100
def cam(pos,aim,lens):
 co.location=vec(pos);co.rotation_euler=(vec(aim)-co.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens
views=[
 ('01-installed-gallery-eye','real',(1.75,1.57,2.63),(.75,1.44,.085),36),
 ('02-rolled-jamb-and-apex','real',(1.83,1.81,.98),(1.24,1.79,.053),38),
 ('03-reverse-inner-sill','real',(.35,1.37,.97),(.85,1.09,.07),41),
 ('04-neutral-front-inspection','neutral',(1.00,1.52,2.38),(1.,1.49,.082),41),
 ('05-grazing-gray-actual','clay',(1.86,1.68,.79),(1.18,1.46,.075),33),
 ('06-grazing-gray-flat-negative','flat',(1.86,1.68,.79),(1.18,1.46,.075),33),
 ('07-original-topology-near','wire',(1.71,1.52,2.10),(1.04,1.48,.08),36),
 ('08-eye-height-reference-and-joins','scale',(1.9,1.55,3.65),(.45,1.48,.08),32),
 ('09-joined-neighbors-reverse','real',(-.59,1.58,2.13),(.94,1.45,.05),32)]
if len(sys.argv[sys.argv.index('--')+1:])>3: sel=sys.argv[sys.argv.index('--')+4];views=[v for v in views if v[0][:2] in sel.split(',')]
(out/'managed-original-normal-transfer.json').write_text(json.dumps(normal_receipt,indent=2)+'\n')
for fname,mode,pos,aim,lens in views:
 cam(pos,aim,lens);flat.hide_render=(mode!='flat')
 for ob,mat in actual:ob.data.materials[0]=(clay if mode in ('clay','flat') else wire if mode=='wire' and ob.name.startswith('Niche') else mat)
 flat.data.materials[0]=clay if mode=='flat' else plaster;floor.data.materials[0]=clay if mode in ('clay','flat') else cast
 for ob in rods:ob.hide_render=mode!='scale'
 if mode=='neutral':
  key.data.color=(1,1,1);key.data.energy=490;key.data.size=2.25;fill.data.energy=165
 else:key.data.color=(1.,.90,.77);key.data.energy=720;key.data.size=1.30;fill.data.energy=95
 s.render.filepath=str((out/(fname+'.png')).resolve());bpy.ops.render.render(write_still=True)
 print('ACTUAL_NATIVE_SOURCE_VIEW',fname,flush=True)
