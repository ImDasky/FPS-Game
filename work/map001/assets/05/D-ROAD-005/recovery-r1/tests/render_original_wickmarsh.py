"""Real Cycles CPU of the actual new fully editable road master, shown with archived original adjoining road/kerb/walk assets (context only). Matching all-gray and original-flat controls use the same camera and light; not native GPU or new conceptual art."""
from pathlib import Path
import sys,bpy,math,json
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];foundation,out=map(Path,args[:2]);selection=args[2]if len(args)>2 else 'all';out.mkdir(exist_ok=True,parents=True);scene=bpy.context.scene
# Bring in editable donor objects from the literal archived connected street. Do not reuse donor photometry for our channel; that remains the packed original Wickmarsh material.
def near_stock(id):
 src=foundation/id/'source'/(id+'-Editable.blend')
 with bpy.data.libraries.load(str(src),link=False)as (a,b):
  if id=='D-ROAD-001':b.objects=['Road_Near']
  else:b.objects=[n for n in a.objects if not n.endswith('.001') and any(k in n for k in ('Solid curb unit','Recessed','Panel ','seated joint'))]
 return [m for m in b.objects if m is not None and m.type=='MESH']
stockroad=near_stock('D-ROAD-001');curb=near_stock('D-CURB-001');walk=near_stock('D-SIDEWALK-001')
def place(ob,trans,tag):
 cp=ob.copy();cp.data=ob.data;scene.collection.objects.link(cp);cp.name=tag+' | '+ob.name;cp.hide_render=False;cp.hide_set(False);cp.matrix_world=trans@ob.matrix_world;return cp
for off in [-8,-4,4,8]:
 for r in stockroad:place(r,Matrix.Translation((0,off,0)),'Original road context')
for off in [-8,-4,0,4,8]:
 for r in curb+walk:place(r,Matrix.Translation((0,4+off,0))@Matrix.Rotation(math.pi,4,'Z'),'Original street edge context')
control=[place(r,Matrix.Identity(4),'Unchanged old flat-road control') for r in stockroad]
for c in control:c.hide_render=True
target=[m for m in scene.objects if m.name.startswith('Near | ')]
for ob in scene.objects:
 if ob.name.startswith('Far | '):ob.hide_render=True
scene.render.engine='CYCLES';scene.cycles.samples=72;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.012;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=2;scene.render.resolution_percentage=100;scene.render.resolution_x=950;scene.render.resolution_y=600
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Overcast light neutral city edge');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.76,.86,1.,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.43;scene.world=world
sun=bpy.data.lights.new('14deg street daylight','SUN');sun.energy=2.35;sun.angle=math.radians(2.2);sun.color=(1,.88,.73);sun_object=bpy.data.objects.new(sun.name,sun);scene.collection.objects.link(sun_object);elev=math.radians(14);azim=math.radians(19);down=Vector((math.cos(elev)*math.cos(azim),math.cos(elev)*math.sin(azim),-math.sin(elev)));sun_object.rotation_euler=down.to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Exact registered camera');ob=bpy.data.objects.new('Source asset camera',camera);scene.collection.objects.link(ob);scene.camera=ob;camera.clip_start=.015;camera.clip_end=100;camera.sensor_width=36
clay=bpy.data.materials.new('Neutral solid gray / no normal maps');clay.diffuse_color=(.42,.42,.42,1);clay.use_nodes=True;bs=clay.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.4,.4,.4,1);bs.inputs['Roughness'].default_value=.66
notes=[]
def render(key,pos,look,lens,mode='beauty',ortho=0.):
 if selection!='all' and key not in selection.split(','):return
 ob.location=pos;ob.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler();camera.lens=lens;camera.type='ORTHO' if ortho else 'PERSP';camera.ortho_scale=ortho if ortho else 9
 view=bpy.context.view_layer;view.material_override=clay if mode=='clay'else None
 for c in control:c.hide_render=(mode!='old')
 for q in target:q.hide_render=(mode=='old')
 path=out/(key+'.jpg');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);notes.append({'file':path.name,'camera_eye_blender_m':list(pos),'aim_m':list(look),'lens_mm':lens,'mode':mode,'three_quarter_context':'Original physical depth true mesh + preserved full stock neighbours. Cycles CPU, not an in-game engine view.'})
render('01-wickmarsh-player-eye',(1.26,-.52,1.55),(.28,1.66,-.02),39)
render('02-raking-across-the-dish',(1.03,.45,.17),(.22,2.16,-.018),46)
render('03-neutral-clay-actual-dish',(1.03,.45,.17),(.22,2.16,-.018),46,'clay')
render('04-same-camera-original-flat',(1.03,.45,.17),(.22,2.16,-.018),46,'old')
render('05-irregular-recess-at-foot',(.63,1.77,.21),(.43,2.14,-.015),55)
render('06-registered-plan',(3.8,1.9,10),(3.8,1.9,0),40,'beauty',9.5)
render('07-alternate-player-eye',(-.60,4.0,1.66),(.65,2.10,-.015),47)
(out/('camera-evidence-'+('all' if selection=='all' else selection.replace(',','_'))+'.json')).write_text(json.dumps({'source':bpy.data.filepath,'engine':'Blender Cycles CPU','samples':scene.cycles.samples,'sun_elevation_deg':14,'photos':'Actual recovered original Asphalt033, Concrete040, curb stock. No concept render.', 'frames':notes},indent=2)+'\n')
