"""Actual editable Sablewick meshes/registered stock and the original project sidewalk, not a concept render.
Cycles here re-expresses the Godot optical graph; it is not a claim of GPU parity or that a game map was assembled."""
from pathlib import Path
import sys,math,os,hashlib,json
import bpy
from mathutils import Vector
pkg,ref,rt,walk,output=map(Path,sys.argv[sys.argv.index('--')+1:]);mode=os.environ.get('SABLE_VIEW','eye');filepath=output/(mode+'.png')
assert hashlib.sha256(ref.read_bytes()).hexdigest()=='5360eb05cb6b6b59caa439c8fbed8889a33887d131c0e4755c4ab3951ec193b3'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.adaptive_threshold=.025;sc.cycles.samples=int(os.environ.get('SABLE_SAMPLES','64'));sc.cycles.use_denoising=False;sc.cycles.max_bounces=6
sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=880;sc.render.resolution_y=552;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Overcast street ambient');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.71,.81,.96,1);bg.inputs[1].default_value=.24
lib=ref.read_text();exec(lib[lib.index('def base('):lib.index("t=cer/'textures'")]);exec(lib[lib.index('clay,_=base'):lib.index("wall=empty('Original Alderwick")]);
conc=pbr('Actual K-CONCRETE-001',rt/'textures','TEX_URB_Concrete_Cast_001_');plaster=pbr('Actual K-PLASTER-001',rt/'textures','TEX_URB_Plaster_Painted_001_');bed,_=base('Matte body behind the 3.1 and 3.3mm authentic joints',(.098,.096,.078),0,.89)
def glaze(label,color,wear,rough,rel,coat):
 m,s=base(label,color,0.,rough);nt=m.node_tree
 def calc(op,a,b=None):
  n=nt.nodes.new('ShaderNodeMath');n.operation=op
  for i,q in enumerate((a,b)):
   if q is None:continue
   if hasattr(q,'node'):nt.links.new(q,n.inputs[i])
   else:n.inputs[i].default_value=q
  return n.outputs[0]
 cp=tx(m,pkg/'material/TEX_URB_Sablewick_FiredBody_005.jpg',True);roles=tx(m,pkg/'material/TEX_URB_Sablewick_OpticalRoles_005.png',False)
 lum=nt.nodes.new('ShaderNodeVectorMath');lum.operation='DOT_PRODUCT';nt.links.new(cp,lum.inputs[0]);lum.inputs[1].default_value=(.2126,.7152,.0722)
 v=calc('MINIMUM',1.30,calc('MAXIMUM',.73,calc('ADD',1.,calc('MULTIPLY',wear,calc('SUBTRACT',calc('SQRT',calc('DIVIDE',calc('MAXIMUM',.0001,lum.outputs['Value']),.06613)),1.)))))
 vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs[0].default_value=color;nt.links.new(v,vm.inputs['Scale']);nt.links.new(vm.outputs[0],s.inputs['Base Color'])
 sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(roles,sep.inputs[0]);nt.links.new(calc('ADD',rough,calc('MULTIPLY',.17,sep.outputs[1])),s.inputs['Roughness'])
 s.inputs['Coat Weight'].default_value=coat;nt.links.new(calc('ADD',.145,calc('MULTIPLY',.13,sep.outputs[1])),s.inputs['Coat Roughness']);s.inputs['Specular IOR Level'].default_value=.47
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=rel;nt.links.new(tx(m,pkg/'material/TEX_URB_Sablewick_ReliefNormalGL_005.png',False),nm.inputs['Color']);nt.links.new(nm.outputs[0],s.inputs['Normal'])
 if mode=='matte-control':s.inputs['Coat Weight'].default_value=0;nt.links.remove(s.inputs['Roughness'].links[0]);s.inputs['Roughness'].default_value=.83
 return m
sage=glaze('Signed physical response: aged bottle sage',(.14,.265,.207),.36,.162,.19,.58);ivory=glaze('Signed physical response: warm pressed ivory',(.54,.59,.475),.22,.14,.125,.64)
roles={'GlazedField':sage,'FormedListel':ivory,'SettingBed':bed,'WallGround':conc,'CastToe':conc,'UpperPlaster':plaster}
fac=empty('Actual original Near tier; no geometric substitution');hashes={}
for name,mat in roles.items():
 f=pkg/'native'/('SM_URB_Sablewick'+name+'_005.obj');o=obj(f,mat,fac);hashes[name]=hashlib.sha256(f.read_bytes()).hexdigest()
# Receiver origin: exported sidewalk along -Z, upright +Y; rotate exactly 90deg onto frontage. No invented scenery.
before=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(walk.resolve()));ww=list(set(sc.objects)-before);r=empty('D-SIDEWALK-001 original rotated receiver at grade');r.rotation_euler[2]=-math.pi/2;r.location=xyz((0.,-.1,.05))
for o in ww:
 if o.parent is None:o.parent=r
 if o.type=='MESH':
  if len(o.data.materials)==0:o.data.materials.append(conc);o.data.materials.append(bed)
  else:
   for i in range(len(o.data.materials)):o.data.materials[i]=bed if i else conc
  if mode in ('clay','reverse','wire'):
   for i in range(len(o.data.materials)):o.data.materials[i]=clay if mode!='wire' else wire
for x in [-4,4]:
 for o in ww:
  if o.type=='MESH':
   copy=o.copy();sc.collection.objects.link(copy);copy.parent=r;copy.location+=Vector((0.,x,0.))
def aim(o,t):o.rotation_euler=(Vector(xyz(t))-o.location).to_track_quat('-Z','Y').to_euler()
def area(label,loc,target,pwr,sx,sy,c):
 d=bpy.data.lights.new(label,'AREA');d.energy=pwr;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=c;o=bpy.data.objects.new(label,d);sc.collection.objects.link(o);o.location=xyz(loc);aim(o,target)
area('Soft open sky reflection, natural horizontal strip',(2.6,3.25,2.),(3.4,.75,.24),190.,3.25,1.5,(.83,.91,1.))
area('Indirect warm opposite masonry',(.1,2.,2.60),(3.,.6,.24),42.,2.1,2.5,(1.,.81,.64))
sd=bpy.data.lights.new('Low sun actual cast edges','SUN');sd.energy=1.38;sd.angle=math.radians(2.0);sd.color=(1.,.878,.73);so=bpy.data.objects.new('Unoccluded late daylight',sd);sc.collection.objects.link(so);so.location=xyz((-.7,2.6,1.45) if mode!='reverse' else (6.4,2.1,1.25));aim(so,(3.6,.82,.24))
cam=bpy.data.objects.new('First person proof',bpy.data.cameras.new('Metric proof lens'));sc.collection.objects.link(cam);sc.camera=cam
if mode in ('detail','clay','reverse','wire','matte-control'):loc=(4.39,1.43,.69);tar=(3.83,1.00,.248);lens=41.
elif mode=='assembly':loc=(4.80,1.59,2.65);tar=(2.68,1.08,.20);lens=32.
else:loc=(4.72,1.55,1.00);tar=(3.65,.82,.249);lens=35.
cam.location=xyz(loc);aim(cam,tar);cam.data.lens=lens;cam.data.clip_start=.01;sc.cycles.seed=117;sc.render.filepath=str(filepath.resolve());output.mkdir(exist_ok=True,parents=True);bpy.ops.render.render(write_still=True)
filepath.with_suffix('.json').write_text(json.dumps({'asset':'A-WALL-005 Sablewick R4, geometry/UV0 shared with prospective import-only R4.1','mode':mode,'source_sha256':hashes,'actual_sidewalk_sha256':hashlib.sha256(walk.read_bytes()).hexdigest(),'renderer':'Blender Cycles CPU. Blender graph follows the native enamel response; actual Godot headless geometry/contacts tested separately. No GPU, full-map or visual-equivalence claim.','camera_godot_m':loc,'target_godot_m':tar,'lens_mm':lens,'samples':sc.cycles.samples,'file_sha256':hashlib.sha256(filepath.read_bytes()).hexdigest()},indent=2)+'\n')
