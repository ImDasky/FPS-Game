"""Actual Godot-ready source mesh (Blender Cycles CPU), matched physical PBR/gray/flat controls, actual separate 2.5m period and optical sphere. Imported Godot +Z is Blender -Y. No GPU/native screenshot claim."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';B=r/'receiver';O=r/'previews'/'registered-actual';O.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX'
def mat(n,c,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m,b
def pbr(role):
 m,b=mat('Bramwell actual '+role,(.3,.3,.3),.8);n=m.node_tree.nodes;l=m.node_tree.links
 def t(f,cs):q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(f),check_existing=True);q.image.colorspace_settings.name=cs;q.extension='REPEAT';return q
 if role=='repair':
  c=P/'TEX_Bramwell_RepairAlbedo.png';nm=P/'TEX_Bramwell_RepairResidualNormalGL.png';orm=P/'TEX_Bramwell_RepairORM.png'
 else:
  c=P/'TEX_Bramwell_FloatedAlbedo.jpg';nm=P/'TEX_Bramwell_FloatedNormalGL.jpg';orm=P/'TEX_Bramwell_FloatedORM.png'
 l.new(t(c,'sRGB').outputs[0],b.inputs['Base Color']);nmap=n.new('ShaderNodeNormalMap');l.new(t(nm,'Non-Color').outputs[0],nmap.inputs['Color']);l.new(nmap.outputs[0],b.inputs['Normal']);sep=n.new('ShaderNodeSeparateColor');l.new(t(orm,'Non-Color').outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
repair=pbr('repair');floated=pbr('floated');clay,_=mat('True no-map neutral gray',(.40,.40,.40),.82);side,_=mat('Diagnostic side-only physical support',(.24,.23,.21),.84)
m,b=mat('Actual original K-CONCRETE-001 neutral receiver',(0.3,.3,.3),.8)
n=m.node_tree.nodes;l=m.node_tree.links
for k,target,cs in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(next(B.glob('*_'+k+'.png'))));q.image.colorspace_settings.name=cs
 if k=='NormalGL':nm=n.new('ShaderNodeNormalMap');l.new(q.outputs[0],nm.inputs['Color']);l.new(nm.outputs[0],b.inputs[target])
 else:l.new(q.outputs[0],b.inputs[target])
def quad(name,x0,y0,x1,y1,z,mat,uvx=1,uvy=1):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new(name='Exact physical tile')
 for i,q in enumerate([(0,1),(0,1-uvy),(uvx,1-uvy),(uvx,1)]):uv.data[i].uv=q
 o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);mesh.materials.append(mat);return o
def cube(name,loc,dims,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
bpy.ops.wm.obj_import(filepath=str(P/'SM_Bramwell_RepairContact_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(repair)
# Real original base stock surrounding the optional bounded 1.4m contact, at its original 1.4m period. No overlapping visible substrate under physical interior.
neighbors=[]
for i,j in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)]:
 x=i*1.4;t=-j*1.4
 neighbors.append(quad('Actual adjacent original base stock',x,t,x+1.4,t-1.4,0.,m))
bed=cube('Inspection support',(0.7,-.7,-.061),(1.4,1.4,.10),side)
negative=quad('True planar solid gray control',0,0,1.4,-1.4,0,clay);negative.hide_render=True
period=quad('Actual standalone 2.5m mortar period repeated twice',-1.8,1.,3.2,-1.5,0,floated,2,1);period.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.36,location=(.7,-.7,.37));sphere=bpy.context.object;sphere.data.materials.append(floated);sphere.hide_render=True
for p in sphere.data.polygons:p.use_smooth=True
s.world=bpy.data.worlds.new('Sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.69,.75,.85,1);ambient.inputs['Strength'].default_value=.35
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Low-angle sun',type='SUN');sd.color=(1,.93,.82);sd.energy=2.55;sd.angle=.025;sun=bpy.data.objects.new('shallow raking comparison',sd);s.collection.objects.link(sun);sun.location=(-2,1.2,1.04);aim(sun,(.7,-.7,0))
ca=bpy.data.cameras.new('Matched inspection camera');ca.clip_start=.025;cam=bpy.data.objects.new('Actual source inspection',ca);s.collection.objects.link(cam);s.camera=cam
spec=[
 ('01-player-height-actual-repair',(.11,1.15,1.64),(.72,-.73,0),36,(760,520),'repair','light'),
 ('02-matched-real-trowel-transition',(.12,-.52,.23),(.49,-.78,0),50,(690,465),'repair','light'),
 ('03-matched-neutral-clay',(.12,-.52,.23),(.49,-.78,0),50,(690,465),'gray','light'),
 ('04-matched-true-flat',(.12,-.52,.23),(.49,-.78,0),50,(690,465),'flat','light'),
 ('05-native-material-tile-indirect',(.5,1.65,1.55),(.75,-.55,0),36,(760,520),'period','cloud'),
 ('06-optical-sphere-mortar',(.68,.85,.73),(.70,-.70,.37),58,(600,600),'sphere','cloud'),
 ('07-real-patch-alternate-low-light',(1.42,-1.47,.79),(.75,-.77,0),45,(700,465),'repair','low')]
rows=[]
for name,loc,target,lens,pix,mode,light in spec:
 o.hide_render=mode in ['flat','period','sphere'];o.data.materials[0]=clay if mode=='gray'else repair
 for n in neighbors:n.hide_render=mode in ['period','sphere'];n.data.materials[0]=clay if mode in ['gray','flat']else m
 bed.hide_render=mode in ['period','sphere'];negative.hide_render=mode!='flat';period.hide_render=mode!='period';sphere.hide_render=mode!='sphere'
 if light=='light':sd.energy=2.55;sd.angle=.025;ambient.inputs['Strength'].default_value=.35
 elif light=='cloud':sd.energy=.3;sd.angle=.3;ambient.inputs['Strength'].default_value=.88
 else:sd.energy=.42;sd.angle=.05;ambient.inputs['Strength'].default_value=.19
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);p=O/(name+'.png');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera':loc,'target':target,'lens':lens,'style':mode,'light':light})
 (r/'evidence/actual-source-registered-render.json').write_text(json.dumps({'renderer':'Blender Cycles CPU using actual native-ready mesh/material and genuine original host maps. All gray views disable textures/normals. Camera fixed across matched comparison. Not Godot GPU.','views':rows},indent=2)+'\n')
