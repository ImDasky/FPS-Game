"""Source companion frames: actual shipped mesh/atlas reopened on CPU; actual captured V7 receiving geometry only when explicitly requested; wrong geometric and finish controls otherwise kept out of native scene."""
from pathlib import Path
import bpy,sys,math,json,os,hashlib
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];A=R/'project/Map001/Props/B-AWNING-001';view=sys.argv[-1];quick=os.getenv('AWNING_QUICK')=='1';P=R/'proof'/('quick' if quick else 'plates');P.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
def material(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=r;return m
m=material('Native textile, edge return, dark powder coat and whole collar',(.28,.3,.31),.65);tr=m.node_tree;bs=tr.nodes.get('Principled BSDF')
for nm,tar in [('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness'),('Metallic','Metallic')]:
 t=tr.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(A/'textures'/('TalloCanvas_'+nm+'.png')));im.colorspace_settings.name='sRGB' if nm=='BaseColor'else'Non-Color';t.image=im
 if nm=='NormalGL':no=tr.nodes.new('ShaderNodeNormalMap');tr.links.new(t.outputs['Color'],no.inputs['Color']);tr.links.new(no.outputs['Normal'],bs.inputs[tar])
 else:tr.links.new(t.outputs['Color'],bs.inputs[tar])
tier='Far' if view=='lod' else 'Near';source=A/'meshes'/('SM_Tallo_Market_Canopy_'+tier+'.obj');start_sha=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.obj_import(filepath=str(source),forward_axis='NEGATIVE_Z',up_axis='Y');obj=next(o for o in bpy.context.selected_objects if o.type=='MESH');obj.data.materials.clear();obj.data.materials.append(m);assert len(obj.data.polygons)==json.loads((R/'proof/geometry.json').read_text())[tier]['tris']
def cube(n,at,size,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.name=n;o.dimensions=size;o.data.materials.append(mat);return o
scale=1.;clay=material('textureless accepted geometry check',(.39,.40,.376),.68);wall_m=material('studio wall; NOT the original map receiver',(.205,.196,.171),.83)
if view=='mounted':
 W=Path(os.getenv('FEN_CANOPY_RECEIVER_GLB',str(R.parents[2]/'recovery-arch/audit-only/V7/native-cold/map001/architecture/A-WALL-002/A-WALL-002-Near.glb')));import hashlib
 recv=json.loads((R/'proof/mount-dense.json').read_text());seat=recv['candidates'][0];assert seat['sampled_flush_under_2mm'] and W.is_file();bpy.ops.import_scene.gltf(filepath=str(W),import_pack_images=True);roots=[o for o in bpy.context.selected_objects if o.parent is None];assert len(roots)==1
 mount=(seat['nominal_xy_mm'][0]*.001,-seat['no_penetration_origin_z_mm']*.001,seat['nominal_xy_mm'][1]*.001);roots[0].location=tuple(-a for a in mount)
 native_basis=Matrix(seat['true_basis_[x_y_z_columns]']).transposed().to_4x4();obj.matrix_world=obj.matrix_world@native_basis
else:cube('Neutral rear surface, non-production fixture',(0,.031,-.01),(8.8,.062,7.2),wall_m)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=128 if view in ['beauty','mounted']else 72;sc.cycles.adaptive_threshold=.018 if view in ['beauty','mounted']else .027;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=850 if view in ['beauty','mounted']else 680;sc.render.resolution_y=610 if view in ['beauty','mounted']else 490;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Cool cloudy street bollard sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.72,.8,.86,1);bg.inputs['Strength'].default_value=.25
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,at,t,w,size,c):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size,d.size_y=size;d.energy=w;d.color=c;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=at;aim(o,t)
area('afternoon street sky',(-2.2,-2.15,3.6),(0,-.55,.23),605.,(1.0,2.5),(1,.92,.78));area('shopfront cast return',(2.1,-1.42,1.5),(.12,-.68,.12),283.,(.46,2.05),(.72,.88,1));area('street paving bounce',(-.8,-2.51,-1.1),(0,-.68,.23),133.,(1.86,1.14),(.85,.86,.79))
d=bpy.data.cameras.new('source inspection');cam=bpy.data.objects.new('in/out of installed seat',d);sc.collection.objects.link(cam);sc.camera=cam;d.sensor_width=36;d.clip_start=.012
def camat(x,t,l):cam.location=x;aim(cam,t);d.lens=l
camat((2.21,-4.04,1.34),(0,-.52,.26),53)
if view=='mounted':camat((1.40,-3.65,1.67-seat['nominal_xy_mm'][1]*.001),(-.03,-.52,.27),47)
elif view=='alternate':camat((-2.18,-3.38,-.28),(0,-.45,.21),46)
elif view=='neutral':camat((.41,-3.49,1.85),(0,-.51,.275),49)
elif view=='label':camat((.944,-1.765,.162),(.79,-1.03,.108),60)
elif view in ['close','flat-finish']:
 camat((.52,-.86,.598),(.398,-.648,.298),65)
 if view=='flat-finish':
  for nm in ['Normal','Roughness','Metallic']:
   sock=bs.inputs[nm]
   for ln in list(sock.links):tr.links.remove(ln)
  bs.inputs['Roughness'].default_value=.68;bs.inputs['Metallic'].default_value=0.
elif view in ['clay','flat-web','hem','sealed-hem','braces','blocked-brace','wire','scale']:
 obj.data.materials.clear();obj.data.materials.append(clay)
 if view in ['clay','flat-web']:
  camat((-.71,-2.11,.884),(-.05,-.48,.315),46);obj.data.normals_split_custom_set([(0.,0.,0.)]*len(obj.data.loops))
 if view=='flat-web':
  # Review-only wrong control: only remove the sheet-field deflection. Keep actual mesh identity,
  # nose/valance, frame, fabric laps, rods and support geometry. Vertex indices reopened/altered by source part.
  vv=[];active=False;ids=set()
  for ln in (A/'meshes'/('SM_Tallo_Market_Canopy_'+tier+'.obj')).read_text().splitlines():
   if ln.startswith('v '):vv.append([float(t)for t in ln.split()[1:]])
   elif ln.startswith('# part '):active=ln.startswith('# part canopy_')
   elif active and ln.startswith('f '):ids.update(int(t.split('/')[0])-1 for t in ln.split()[1:])
  import importlib.util
  sp=importlib.util.spec_from_file_location('webdef',str(R/'author/mesh.py'));g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
  # Deduplicated Blender meshes can reorder OBJ positions; exact local coordinate lookup, not guessed import indexes.
  src={tuple(round(q,6)for q in vv[i]) for i in ids};hits=0
  for v in obj.data.vertices:
   x,y,z=v.co;key=(round(x,6),round(y,6),round(z,6))
   if key in src:
    q=g.physical_sag(x*1000,z*1000)*.001;v.co.y+=q;hits+=q>.0001
  assert hits>500;obj.data.update()
 if view in ['hem','sealed-hem']:
  camat((.525,-1.44,.118),(.399,-1.032,.106),61)
  if view=='sealed-hem':cube('wrongly sealed valance slit, review only',(.400,-1.030,.100),(.012,.006,.127),clay)
 if view in ['braces','blocked-brace']:
  camat((1.76,-1.24,-.27),(1.162,-.418,.334),48)
  if view=='blocked-brace':cube('wrong solid decorative brace',(1.167,-.392,.32),(.024,.60,.117),clay)
 if view=='scale':
  camat((1.31,-4.02,1.06),(.011,-.5,.24),48);dark=material('scale marks',(.019,.028,.026),.68);cube('linear QA scale',(1.338,-.05,.28),(.034,.012,.50),clay)
  for i in range(11):cube('10cm marker',(1.338,-.057,.03+.05*i),(.029 if i%2==0 else .014,.003,.004),dark)
 if view=='wire':
  wire=obj.copy();wire.data=obj.data.copy();sc.collection.objects.link(wire);wire.data.materials.clear();wire.data.materials.append(material('true mesh edges',(.027,.034,.030),.64));wire.modifiers.new('Actual wire','WIREFRAME').thickness=.00045
elif view=='lod':camat((2.21,-5.41,.94),(0,-.5,.24),42)
if quick:sc.cycles.samples=6;sc.render.resolution_percentage=48
sc.render.filepath=str(P/(view+'.png'));bpy.ops.render.render(write_still=True)
import hashlib
assert start_sha==hashlib.sha256(source.read_bytes()).hexdigest(), 'Source changed in flight; do not use frame as final evidence.';im=P/(view+'.png');(P/(view+'.pin.json')).write_text(json.dumps({'source_obj_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'view':view,'source_tier':tier,'image_sha256':hashlib.sha256(im.read_bytes()).hexdigest(),'width_height':[int(sc.render.resolution_x*sc.render.resolution_percentage/100.),int(sc.render.resolution_y*sc.render.resolution_percentage/100.)],'samples':sc.cycles.samples},sort_keys=True)+'\n')
