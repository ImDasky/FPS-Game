"""Actual source-mesh/PBR Cycles capture, not concept art, a target GPU test, or real plumbing."""
from pathlib import Path
import bpy,math,os,sys,json
from mathutils import Vector
base=Path(__file__).resolve().parents[1];a=base/'project/Map001/Props/C-BATHROOM_FIXTURE-001';view=sys.argv[-1];quick=os.getenv('BASIN_QUICK')=='1';out=base/'proof'/('quick' if quick else 'plates');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);tier='Far' if view=='lod' else 'Near';bpy.ops.wm.obj_import(filepath=str(a/'meshes'/('SM_Fen_Washbasin_'+tier+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y');obj=next(x for x in bpy.context.scene.objects if x.type=='MESH');assert len(obj.data.polygons)==json.loads((base/'proof/geometry.json').read_text())[tier]['tris']
def newmat(k,col,r):
 m=bpy.data.materials.new(k);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;return m
m=newmat('Fen vitreous fixture, satin spout, raw heel and passive shaded outlet',(1,1,1),1.);n=m.node_tree;b=n.nodes.get('Principled BSDF')
for name,target in [('BaseColor','Base Color'),('Metallic','Metallic'),('NormalGL','Normal'),('Roughness','Roughness')]:
 im=bpy.data.images.load(str(a/'textures'/('FenBasin_'+name+'.png')));im.colorspace_settings.name='sRGB' if name=='BaseColor' else 'Non-Color';tx=n.nodes.new('ShaderNodeTexImage');tx.image=im
 if name=='NormalGL':
  no=n.nodes.new('ShaderNodeNormalMap');n.links.new(tx.outputs['Color'],no.inputs['Color']);n.links.new(no.outputs['Normal'],b.inputs[target])
 else:n.links.new(tx.outputs['Color'],b.inputs[target])
obj.data.materials.clear();obj.data.materials.append(m)
wallmat=newmat('Quiet grazing light on neutral studio wall',(.113,.147,.144),.86);floor=newmat('Neutral room floor',(.095,.106,.10),.78)
bpy.ops.mesh.primitive_plane_add(size=5.,location=(0,.0003,.39),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(wallmat)
bpy.ops.mesh.primitive_plane_add(size=5.,location=(0,-.60,-.66));bpy.context.object.data.materials.append(floor)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=160 if view=='beauty' else (112 if view in ['overflow','false-overflow','material-close','matte-control','drain','false-drain'] else 72);sc.cycles.adaptive_threshold=.013 if view=='beauty' else .022;sc.cycles.max_bounces=6;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=840 if view=='beauty' else 650;sc.render.resolution_y=690 if view=='beauty' else 540;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Studio room daylight');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.66,.73,.77,1);bg.inputs['Strength'].default_value=.20
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(k,location,target,w,wh,color):
 d=bpy.data.lights.new(k,'AREA');d.shape='RECTANGLE';d.size,d.size_y=wh;d.energy=w;d.color=color;o=bpy.data.objects.new(k,d);sc.collection.objects.link(o);o.location=location;aim(o,target)
area('high soft side window',(-.58,-.35,.84),(0,-.12,.11),30.,(.42,.72),(1,.956,.89));area('cool raised side return',(.61,.02,.61),(.03,-.15,.12),20.,(.16,.52),(.82,.91,1));area('front lower fill',(.14,-.91,.22),(0,-.10,.12),10.0,(.56,.35),(.96,.96,.95));area('distant narrow rail reflection',(-.45,-.60,.15),(.05,-.13,.16),4.2,(.08,.55),(.90,.92,1))
cc=bpy.data.cameras.new('Actual asset inspection camera');cam=bpy.data.objects.new('Asset inspection',cc);sc.collection.objects.link(cam);sc.camera=cam;cc.sensor_width=36;cc.clip_start=.002
def place(l,t,k):cam.location=l;aim(cam,t);cc.lens=k
place((.456,-.760,.552),(.004,-.174,.142),50.8)
if view=='alternate':place((-.49,-.70,.371),(-.01,-.158,.142),53)
elif view=='neutral':place((.054,-.744,.637),(0,-.17,.136),55)
elif view=='underside':place((.366,-.644,-.038),(0,-.150,.124),55)
elif view in ['material-close','matte-control']:
 place((.248,-.33,.368),(.073,-.094,.20),77)
 if view=='matte-control':
  for v in ['Metallic','Roughness','Normal']:
   for e in list(b.inputs[v].links):n.links.remove(e)
  b.inputs['Metallic'].default_value=0.;b.inputs['Roughness'].default_value=.78
elif view in ['drain','false-drain']:
 place((.055,-.340,.407),(-.028,-.162,.064),88)
 if view=='false-drain':
  wrong=newmat('Proof-only filled chrome disk',(.52,.52,.48),.32);wrong.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.9
  bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=.0146,depth=.0008,location=(-.0285,-.1595,.06275));bpy.context.object.data.materials.append(wrong)
elif view in ['clay','wire','scale','overflow','false-overflow']:
 clay=newmat('Textureless clay, no source texture and no normal',(.38,.385,.374),.61);obj.data.materials.clear();obj.data.materials.append(clay);place((-.332,-.625,.381),(-.005,-.174,.129),49)
 if view in ['overflow','false-overflow']:
  place((.036,-.353,.249),(-.017,-.085,.132),77)
  if view=='false-overflow':
   import importlib.util
   spec=importlib.util.spec_from_file_location('original_shell_author',base/'author'/'mesh.py');src=importlib.util.module_from_spec(spec);spec.loader.exec_module(src)
   # Capture-only false restoration of the smooth wet wall between the exact modeled slot boundaries.
   vs=[];ff=[];us=13;ts=11
   for j in range(ts):
    t=.706+.178*j/(ts-1)
    for i in range(us):
     angle=1.5*math.pi+.387*(i/(us-1)-.5);p=src.bown(angle,t);vs.append((p[0]*.001,-(p[2]+.09)*.001,(p[1]+.05)*.001))
   for j in range(ts-1):
    for i in range(us-1):
     k=j*us+i;ff.append((k,k+1,k+us+1,k+us))
   mesh=bpy.data.meshes.new('Deliberately capped overflow, control only');mesh.from_pydata(vs,[],ff);control=bpy.data.objects.new('Blocked for review only',mesh);sc.collection.objects.link(control);mesh.materials.append(clay)
   for p in mesh.polygons:p.use_smooth=True
 if view=='wire':
  wire=obj.copy();wire.data=obj.data.copy();sc.collection.objects.link(wire);wi=newmat('Topology line',(.026,.038,.032),.74);wire.data.materials.clear();wire.data.materials.append(wi);wire.modifiers.new('Actual mesh topology','WIREFRAME').thickness=.00015
 if view=='scale':
  place((.211,-.886,.495),(0,-.165,.133),51);ink=newmat('Metric reference marks',(.035,.035,.033),.73)
  def cub(l,d,m):bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.dimensions=d;o.data.materials.append(m)
  cub((.269,-.070,.130),(.013,.011,.2),clay)
  for i in range(21):cub((.269,-.076,.03+i*.01),(.011 if i%5==0 else .006,.0008,.0013),ink)
elif view=='lod':place((.35,-1.0,.54),(0,-.15,.14),44)
if quick:sc.cycles.samples=6;sc.render.resolution_percentage=48
sc.render.filepath=str(out/(view+'.png'));bpy.ops.render.render(write_still=True)
