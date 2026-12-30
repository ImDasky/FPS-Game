"""Matched CPU optical inspection of actual corrected and exact original exported curb source, adjacent exact original stock walk and R2 gutter; no fabricated geometry or GPU claim."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,bpy,numpy as np
from mathutils import Vector
r,root,a,r3=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);g=root/'source/D-GRATE-003/r1-glenwick/tests/render_actual_glenwick.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(g)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]),str(g),'exec'))
D=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];reg=json.loads((r/'production/R4-physical-register.json').read_text());F=root/'work/glenwick-cold-native/short/textures';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def get(name):
 p=root/D[name]['relative_source'];assert sha(p)==D[name]['sha256'];return read(p)
rock=pbr('Exact original concrete photo PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65)
joint=pbr('Exact original concrete joint PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64))
curb=pbr('Exact original limestone PBR',F,'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
road=pbr('Exact original asphalt PBR',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
gcast=pbr('Exact original Wickmarsh cast photo maps',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],0,.72)
dark=pbr('Exact original Wickmarsh recess bed',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],0,.72,(.71,.69,.65))
film=simple('Existing bounded source water optical proxy',(.32,.40,.43),.085);film.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.3
prior=r3/'production/D-CURB-001-R3Candidate-Near.glb';assert sha(prior)==reg['actual_native']['Near']['exact_R3_input_sha256'];actual_old=list(read(prior).values())[0];candidate=r/'production/D-CURB-001-R4InteriorCandidate-Near.glb';assert sha(candidate)==reg['actual_native']['Near']['R4_corrected_native_sha256'];actual_new=list(read(candidate).values())[0]
old=put('Original native curb',meshparts('Exact original near curb',actual_old,[curb,joint]));new=put('Exact corrected native curb',meshparts('Corrected near actual curb',actual_new,[curb,joint]))
walk=put('Original exact native sidewalk',meshparts('Original walk',list(get('D-SIDEWALK-001-Near.glb').values())[0],[rock,joint]))
for n,parts in get('wickmarsh/Wickmarsh-Near.glb').items():
 if n.startswith('GutterCast03'):continue
 mat=road if n.startswith('OriginalAsphalt')else(dark if n.startswith('RecessedBedding')else gcast);o=put(n,meshparts(n,parts,[mat]*len(parts)),0,4)
 for p in o:p.rotation_euler.z=math.pi
for n,parts in get('wickmarsh-settled/WickmarshRecoveryBasin-Near.glb').items():
 mat=film if n.startswith('GravityWater')else gcast;o=put(n,meshparts(n,parts,[mat]*len(parts)),0,4)
 for p in o:p.rotation_euler.z=math.pi
gray=simple('True neutral clay no maps',(.34,.35,.36),.82);sc.world=bpy.data.worlds.new('Neutral sky');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.84,.95,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.56
sun=bpy.data.lights.new('Low direction','SUN');sun.energy=3.;sun.angle=.06;sun.color=(1,.94,.84);so=bpy.data.objects.new('Inspection key',sun);sc.collection.objects.link(so);so.rotation_euler=Vector((.65,.5,-.42)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Matched first-person close inspection');co=bpy.data.objects.new('Exact matched camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_start=.005;cam.sensor_width=36.
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=83;sc.render.resolution_x=680;sc.render.resolution_y=450;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
lens=42
views=[('01-R3-previous-interior1-clay',False,True,1.),('02-R4-corrected-interior1-clay',True,True,1.),('03-R3-previous-interior3-pbr',False,False,3.),('04-R4-corrected-interior3-pbr',True,False,3.)]
records=[]
for name,corr,clay,station in views:
 pos=(-.19,station-.036,.11);aim=(.008,station,.072)
 for o in old:o.hide_render=corr
 for o in new:o.hide_render=not corr
 sc.view_layers[0].material_override=gray if clay else None;co.location=pos;co.rotation_euler=(Vector(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(r/'previews'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 records.append({'name':name+'.jpg','exact_same_camera':pos,'aim':aim,'lens':lens,'same_original_adjacent_stock':True,'actual_corrected_source':corr,'actual_center_station_blender_y':station,'true_gray_no_maps':clay})
 print('ACTUAL R4 INTERIOR OPTICAL',name,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'renderer':'Actual native source exact retained R3 and incremental R4 near, original actual adjacent road/curb/sidewalk. Blender CPU source-map approximation; no game GPU or measured performance; identical matched cameras and lighting.','views':records},indent=2)+'\n')
