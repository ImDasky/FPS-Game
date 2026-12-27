"""Direct true source rendering of R3 Souter and an actual A-INT-005 receiving cabinet behind the unglazed opening.
Cycles CPU; not Godot-screen/GPU proof. Read shared original mesh/photograph loader; its source identity is pinned.
HOP_VIEW eye/grazing/return/clay/missed/flat/neutral/wire/no-receiver. Fixture around insert is not a new asset."""
from pathlib import Path
import sys,os,hashlib,math,json
import bpy
from mathutils import Vector
r,don,cab,helper,out=map(Path,sys.argv[sys.argv.index('--')+1:]);mode=os.environ.get('HOP_VIEW','eye');out.parent.mkdir(parents=True,exist_ok=True)
s=helper.read_text();assert hashlib.sha256(helper.read_bytes()).hexdigest()=='5360eb05cb6b6b59caa439c8fbed8889a33887d131c0e4755c4ab3951ec193b3'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('SAMPLES','42'));sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.028;sc.cycles.max_bounces=6
sc.world=bpy.data.worlds.new('Ambient daylight');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.70,.77,.83,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.21
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('RENDER_THREADS','2'));sc.render.resolution_x=int(os.environ.get('HOP_W','780'));sc.render.resolution_y=int(os.environ.get('HOP_H','530'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.04
exec(s[s.index('def base('):s.index("t=cer/'textures'")]);df=don/'textures';mcoat=don/'assets/map001/architecture/A-DOOR_FRAME-002/material'
plaster=pbr('Actual K-PLASTER-001',df,'TEX_URB_Plaster_Painted_001_');conc=pbr('Actual K-CONCRETE-001 Concrete040',df,'TEX_URB_Concrete_Cast_001_');coat=pbr('Original registered service green-grey',mcoat,'TEX_Frame_Powder_',True,0);coat.node_tree.nodes.get('Normal Map').inputs['Strength'].default_value=.125
buf,b=base('Original elastic graphite buffer',(.023,.025,.024),0,.72);b.inputs['Specular IOR Level'].default_value=.33
metal,_=base('Prior service cabinet pin',(.40,.44,.44),.85,.29)
exec(s[s.index('clay,_=base'):s.index("wall=empty('Original Alderwick")])
form=empty('Original Souter R3');guest=empty('Real original A-INT-005 receiving cabinet');guest.location=xyz((-.93,-1.03,-1.16));hinge=empty('Actual cabinet pivot in documented -72 degree inspection pose');hinge.parent=guest;hinge.location=xyz((1.2445,1.008,.262));hinge.rotation_euler[2]=math.radians(-72);src={}
for f in sorted((r/'native').glob('*.obj')):
 if '_LOD1' in f.stem:continue
 n=f.stem.removeprefix('SM_URB_Souter').removesuffix('_002');o=obj(f,conc if n=='SplayedPrecast' else buf if n=='TwinGlazingSeals' else coat,form);src[n]=hashlib.sha256(f.read_bytes()).hexdigest()
 if mode=='missed' and n=='CopedOpenTransom':o.scale.x=.98;o.location.x=.016
if mode!='no-receiver':
 for f in sorted(cab.glob('*.obj')):
  if '_LOD1' in f.stem or 'OpenInspection' in f.stem:continue
  n=f.stem.removeprefix('SM_URB_').removesuffix('_005');mov=n in ('FoldedServiceLeaf','PressedPickupCup','HungThreeKnuckleLeaves','TwoRearHatStiffeners');o=obj(f,plaster if 'Blind' in n else metal if ('Pins' in n or 'PickupCup' in n) else coat,hinge if mov else guest)
def box(n,lo,hi,mat):
 # Simple diagnostic wall pieces with genuine UVs; no optical surface crosses the aperture.
 V=[xyz((lo[0] if not x else hi[0],lo[1] if not y else hi[1],lo[2] if not z else hi[2])) for z in (0,1) for y in (0,1) for x in (0,1)]
 I=[(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)];me=bpy.data.meshes.new(n);me.from_pydata(V,[],I);me.update();uv=me.uv_layers.new(name='Metric')
 for p in me.polygons:
  ax=max(range(3),key=lambda i:abs(p.normal[i]))
  for k in p.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co;uv.data[k].uv=(v.x/2,v.z/2) if ax==1 else (v.x/2,v.y/2) if ax==2 else (v.y/2,v.z/2)
 ob=bpy.data.objects.new(n,me);sc.collection.objects.link(ob);ob.data.materials.append(clay if mode in ('clay','flat') else mat)
for n,lo,hi in [('Left rough pier',(-.9,-.65,0),(0,2.35,.30)),('Right rough pier',(1.6,-.65,0),(2.5,2.35,.30)),('Upper rough lintel',(0,.8,0),(1.6,2.35,.30)),('Foot of surrounding wall',(0,-.65,0),(1.6,0,.30)),('Exterior inspection floor',(-3,-.68,0),(4,-.65,2.8)),('Lower interior receiving floor',(-3,-1.06,-2.7),(4,-1.03,0))]:
 box(n,lo,hi,plaster if 'floor' not in n else conc)
if mode=='flat':
 for o in form.children:o.hide_render=True
 box('Explicit wrong solid face: no physical opening',(-.007,-.008,.318),(1.607,.806,.323),clay)
def aim(o,t):o.rotation_euler=(Vector(xyz(t))-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,tgt,en,sz,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=en;d.shape='DISK';d.size=sz;d.color=col;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=xyz(loc);aim(o,tgt)
if mode=='neutral':
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.52;area('Neutral broad exterior',(1.1,2.0,2.4),(.8,.4,.12),150,2.3,(1,1,1))
else:
 area('Exterior diffuse window',(-.72,1.97,1.80),(.78,.4,.18),96,1.5,(.90,.95,1));area('Stone bounce',(2.29,.82,1.13),(.9,.3,.12),18,1.15,(1,.88,.77))
 sd=bpy.data.lights.new('Grazing overcast sun','SUN');sd.energy=1.35;sd.angle=math.radians(5.4);o=bpy.data.objects.new('Grazing sun',sd);sc.collection.objects.link(o);o.location=xyz((-.80,2.60,1.49));aim(o,(.80,.30,.15))
area('Interior independent soft bounced light',(.05,1.02,-.23),(.75,.42,-1.16),62,1.1,(1,.92,.80))
cam=bpy.data.objects.new('Actual first-person camera',bpy.data.cameras.new('New source proof'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.008
if mode in ('return','missed'):cam.location=xyz((1.13,.55,.48));aim(cam,(1.397,.409,.115));cam.data.lens=43
elif mode in ('grazing','clay','flat'):cam.location=xyz((.29,.86,.85));aim(cam,(.80,.36,.145));cam.data.lens=35
else:cam.location=xyz((1.14,.90,1.99));aim(cam,(.80,.40,.16));cam.data.lens=35
sc.cycles.seed=97;sc.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
out.with_suffix('.json').write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 Souter R3, explicitly NEW, not historical R2','mode':mode,'renderer':'Blender 4.3 Cycles CPU; not native Godot pixels or game/GPU evidence','scope':'Actual four modeled production components, exact existing CC0 maps and original A-INT-005 receiving cabinet; four nonasset backing strips form an open 0.30m host. No fake glazing or reflective planes.','new_source_SHA256':src,'cabinet_original_pivot_m':[1.2445,1.008,.262],'cabinet_static_pose_y_degrees':-72,'exterior_interior_floor_levels_m':[-.65,-1.03],'camera_xyz_blender':list(cam.location),'samples':sc.cycles.samples,'image_sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
