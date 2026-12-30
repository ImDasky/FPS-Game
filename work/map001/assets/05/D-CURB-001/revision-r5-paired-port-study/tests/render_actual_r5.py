"""Actual matched paired source near/far native GLBs, R4 both before vs R5 both after. Original shared world coordinate mortar maps, exact adjacent stock. Blender CPU only."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,bpy,numpy as np
from mathutils import Vector
r,root,a,r4=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);g=root/'source/D-GRATE-003/r1-glenwick/tests/render_actual_glenwick.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(g)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]),str(g),'exec'))
D=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];reg=json.loads((r/'production/R5-physical-register.json').read_text());F=root/'work/glenwick-cold-native/short/textures';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def get(name):
 p=root/D[name]['relative_source'];assert sha(p)==D[name]['sha256'];return read(p)
rock=pbr('Exact original concrete photo PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65)
joint=pbr('Exact original shared world-coordinate mortar PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64))
curb=pbr('Exact original limestone PBR',F,'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
road=pbr('Exact original asphalt PBR',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
gcast=pbr('Exact original Wickmarsh cast photo PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],0,.72)
dark=pbr('Existing exact Wickmarsh recess',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],0,.72,(.71,.69,.65))
zinc=pbr('Existing authored zinc not photogrammetry',F,'TEX_URB_Zinc_Weathered_001_',['BaseColor','NormalGL','Roughness','Metallic'],0,1.,metal=True)
film=simple('Existing bounded source water optical approximation',(.32,.40,.43),.085);film.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.3
old=[];new=[]
# Each seam always pairs same version on both neighboring halves. One mixed Near/Far direction at each joint. Original 4m native placement preserved.
for i,(tier,y) in enumerate([('Far',-4.),('Near',0.),('Far',4.)]):
 p=r4/'production'/('D-CURB-001-R4InteriorCandidate-'+tier+'.glb');q=r/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb');assert sha(p)==reg['actual_native'][tier]['exact_R4_input_sha256'] and sha(q)==reg['actual_native'][tier]['R5_corrected_native_sha256'];o0=list(read(p).values())[0];n0=list(read(q).values())[0]
 old+=put('R4 matched curb '+str(i),meshparts('Exact R4 '+tier+str(i),o0,[curb,joint]),0.,y)
 new+=put('R5 matched curb '+str(i),meshparts('Exact R5 '+tier+str(i),n0,[curb,joint]),0.,y)
for y in [-4.,4.]:
 parts=list(get('D-ROAD-001-Near.glb').values())[0];put('Exact original adjacent road',meshparts('Road '+str(y),parts,[road,road][:len(parts)]),-8,y)
for y in [-4.,0.]:put('Exact original walk',meshparts('Exact original walk '+str(y),list(get('D-SIDEWALK-001-Near.glb').values())[0],[rock,joint]),0,y)
for n,parts in get('glenwick/Glenwick-Near.glb').items():
 mat=zinc if n.startswith('GrilleZinc')else(joint if n.startswith('ReceiverWalkJoint')else rock);put(n,meshparts(n,parts,[mat]*len(parts)),0,4)
for n,parts in get('wickmarsh/Wickmarsh-Near.glb').items():
 if n.startswith('GutterCast03'):continue
 mat=road if n.startswith('OriginalAsphalt')else(dark if n.startswith('RecessedBedding')else gcast);o=put(n,meshparts(n,parts,[mat]*len(parts)),0,4)
 for q in o:q.rotation_euler.z=math.pi
for n,parts in get('wickmarsh-settled/WickmarshRecoveryBasin-Near.glb').items():
 mat=film if n.startswith('GravityWater')else gcast;o=put(n,meshparts(n,parts,[mat]*len(parts)),0,4)
 for q in o:q.rotation_euler.z=math.pi
gray=simple('True gray no maps',(.34,.35,.36),.82);sc.world=bpy.data.worlds.new('Neutral sky');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.84,.95,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.56
sun=bpy.data.lights.new('Low direction','SUN');sun.energy=3.;sun.angle=.06;sun.color=(1,.94,.84);so=bpy.data.objects.new('Inspection key',sun);sc.collection.objects.link(so);so.rotation_euler=Vector((.65,.5,-.42)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Exact paired source camera');co=bpy.data.objects.new('Matched camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_start=.005;cam.sensor_width=36
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=83;sc.render.resolution_x=680;sc.render.resolution_y=450;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
lens=42;views=[('01-R4-paired-north-clay',False,True,0.),('02-R5-paired-north-clay',True,True,0.),('03-R4-paired-south-pbr',False,False,4.),('04-R5-paired-south-pbr',True,False,4.)];records=[]
for name,corr,clay,station in views:
 pos=(-.19,station-.036,.11);aim=(.008,station,.072)
 for o in old:o.hide_render=corr
 for o in new:o.hide_render=not corr
 sc.view_layers[0].material_override=gray if clay else None;co.location=pos;co.rotation_euler=(Vector(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(r/'previews'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 records.append({'name':name+'.jpg','camera':pos,'aim':aim,'lens':lens,'actual_port_station_blender_y':station,'actual_two_mated_halves_same_version':'R5'if corr else'R4','actual_tiers':['Far','Near']if station==0 else['Near','Far'],'same_original_adjacent_stock':True,'true_gray_no_maps':clay});print('ACTUAL PAIRED R5',name,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'renderer':'Actual exported native old R4 and separately corrected R5, same version both mating halves with mixed original Near/Far, original actual adjacent road and sidewalk/Glenwick. Blender CPU source world-coordinate material approximation, not GPU/real performance. Exact same cameras and illumination.','views':records},indent=2)+'\n')
