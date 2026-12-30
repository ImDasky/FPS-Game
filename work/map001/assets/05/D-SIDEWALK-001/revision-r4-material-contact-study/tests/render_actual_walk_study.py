"""Actual exported source bodies and native placement transforms. Only Blender CPU source art inspection; not a Godot GPU capture or concept image."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,bpy,numpy as np
from mathutils import Vector
root,a,r,r5=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);g=root/'source/D-GRATE-003/r1-glenwick/tests/render_actual_glenwick.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(g)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1'
m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]),str(g),'exec'))
sys.path.insert(0,str(r/'source'));from sediment_model import tint;field=json.loads((r/'source/exact-input-register.json').read_text())['source_field_20x20'];r5reg=json.loads((r5/'production/R5-physical-register.json').read_text());pins=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];F=root/'work/glenwick-cold-native/short/textures';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def get(n):
 p=root/pins[n]['relative_source'];assert sha(p)==pins[n]['sha256'];return read(p)
rock=pbr('Exact shared concrete photo PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65)
rock_art=rock.copy();rock_art.name='Exact existing concrete photo PBR plus actual linear vertex tint';nt=rock_art.node_tree;b0=nt.nodes.get('Principled BSDF');src=b0.inputs['Base Color'].links[0].from_socket;vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Native Linear Tint';mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;nt.links.new(src,mul.inputs[1]);nt.links.new(vc.outputs['Color'],mul.inputs[2]);nt.links.new(mul.outputs[0],b0.inputs['Base Color']);joint=pbr('Exact shared concrete joint PBR',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64))
local=pbr('Exact photo local cast',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],0,.65)
gcast=pbr('Exact Wickmarsh cast',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],0,.72)
curb=pbr('Exact original limestone PBR',F,'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
road=pbr('Exact original asphalt PBR',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
dark=pbr('Existing Wickmarsh recess bed',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],0,.72,(.71,.69,.65))
zinc=pbr('Exact authored existing zinc, not photo',F,'TEX_URB_Zinc_Weathered_001_',['BaseColor','NormalGL','Roughness','Metallic'],0,1.,metal=True)
film=simple('Original transparent finite static art water plane source optical approximation',(.32,.40,.43),.085);nt=film.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Alpha'].default_value=.30
# Existing native stock materials reused. AO and GPU reflections not claimed by this CPU shader approximation.
groups={};treated=[]
def append(family,tier,parts,mats,x=0,y=0,z=0,rot=0,shape_name=""):
 name=family+' '+tier;v=put(name,meshparts(name,parts,mats),x,y)
 for o in v:o.location.z=z;o.rotation_euler.z=rot
 if family.startswith('walk-') or family=='glenwick' and mats[0]==rock and 'ReceiverCastSlab' in shape_name:
  obj=v[0];pos=np.asarray([tuple(v.co)for v in obj.data.vertices]);q=pos[:,[0,2,1]].copy();q[:,0]+=x;q[:,2]=-(q[:,2]+y);colors=tint(q,field)
  attr=obj.data.color_attributes.new(name='Native Linear Tint',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',colors.astype('float32').ravel());treated.append(obj)
 groups.setdefault((family,tier),[]).extend(v)
for tier in ['Near','Far']:
 for role,asset,y,x,mats in [('road-before','D-ROAD-001',-4,-8,[road,road]),('road-after','D-ROAD-001',4,-8,[road,road]),('curb-before','D-CURB-001',-4,0,[curb,joint]),('curb-center','D-CURB-001',0,0,[curb,joint]),('curb-after','D-CURB-001',4,0,[curb,joint]),('walk-before','D-SIDEWALK-001',-4,0,[rock,joint]),('walk-center','D-SIDEWALK-001',0,0,[rock,joint])]:
  if asset=='D-CURB-001':
   p=r5/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb');assert sha(p)==r5reg['actual_native'][tier]['R5_corrected_native_sha256'];parts=list(read(p).values())[0]
  else:parts=list(get(asset+'-'+tier+'.glb').values())[0]
  append(role,tier,parts,mats[:len(parts)],x,y)
 for n,part in get('wickmarsh/Wickmarsh-'+tier+'.glb').items():
  if n.startswith('GutterCast03'):continue
  mat=road if n.startswith('OriginalAsphalt')else(dark if n.startswith('RecessedBedding')else gcast);append('wick',tier,part,[mat]*len(part),0,4,0,math.pi)
 for n,part in get('wickmarsh-settled/WickmarshRecoveryBasin-'+tier+'.glb').items():
  mat=film if n.startswith('GravityWater')else gcast;append('wick',tier,part,[mat]*len(part),0,4,0,math.pi)
 for n,part in get('glenwick/Glenwick-'+tier+'.glb').items():
  mat=zinc if n.startswith('GrilleZinc')else(joint if n.startswith('ReceiverWalkJoint')else rock);append('glenwick',tier,part,[mat]*len(part),0,4,shape_name=n)
 for j,rot in enumerate([math.pi/2,math.pi]):
  part=list(get('marshfold/Marshfold-'+tier+'.glb').values())[0];append('marsh'+str(j),tier,part,[local],.82,1,.099,rot)
gray=simple('True gray without maps',(.34,.35,.36),.82)
sc.world=bpy.data.worlds.new('Neutral overcast');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.84,.95,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.60
floor=simple('External diagnostic non-map backdrop',(.22,.23,.24),.85);bpy.ops.mesh.primitive_plane_add(size=35,location=(-1,2,-.20));bpy.context.object.data.materials.append(floor)
sun=bpy.data.lights.new('Raking key','SUN');sun.energy=3.0;sun.angle=.07;sun.color=(1,.94,.84);s=bpy.data.objects.new('Actual directional inspection',sun);sc.collection.objects.link(s);s.rotation_euler=Vector((.65,.55,-.42)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Actual player-height');o=bpy.data.objects.new('Matched source camera',cam);sc.collection.objects.link(o);sc.camera=o;cam.clip_start=.015;cam.sensor_width=36
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.seed=17;sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=82;sc.render.resolution_x=720;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
keys={k for k,t in groups};full={k:'Near'for k in keys};mix=dict(full);mix.update({'wick':'Far','walk-center':'Far','glenwick':'Far','curb-after':'Far','road-before':'Far','marsh1':'Far'})
view=[('01-original-player-eye',(1.52,-.26,1.65),(.30,3.15,.12),30,full,False),('02-candidate-player-eye',(1.52,-.26,1.65),(.30,3.15,.12),30,full,True),('03-original-mixed-close',(.75,3.0,.65),(1.10,4.1,.07),39,mix,False),('04-candidate-mixed-close',(.75,3.0,.65),(1.10,4.1,.07),39,mix,True)]
records=[];assert len(treated)==6
for n,pos,aim,lodlens,config,art in view:
 for (key,t),os0 in groups.items():
  for x in os0:x.hide_render=config[key]!=t
 for q in treated:q.data.materials[0]=rock_art if art else rock
 sc.view_layers[0].material_override=None;o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lodlens;sc.render.filepath=str(r/'previews'/(n+'.jpg'));bpy.ops.render.render(write_still=True)
 records.append({'name':n+'.jpg','actual_camera':pos,'actual_aim':aim,'lens':lodlens,'source_tier_config':config,'actual_original_or_candidate':'sediment linear tint' if art else 'original exact PBR','stock_and_paired_R5_exact_unchanged':True,'source_geometry_same':True,'only_actual_cast_slab_material_tint':art});print('ACTUAL WALK SOURCE',n,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'renderer':'Actual existing native stock and paired R5 GLB geometries + equivalent same actual StandardMaterial3D photo PBR source maps with native linear quantized vertex field in Blender Cycles CPU. Original helper approximates world-coordinate PBR, no GPU/native material render or performance claim. Two exact matched optical pairs. No concept substitute.','views':records},indent=2)+'\n')
