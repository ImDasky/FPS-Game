from pathlib import Path
import sys
r,a=map(lambda p:Path(p).resolve(),sys.argv[1:3])
s=(a/'tests/render_actual_assembly.py').read_text()
s=s.replace('root,a=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index(\'--\')+1:]);','root,a,r,r5=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index(\'--\')+1:]);',1)
s=s.replace("pins=json.loads","sys.path.insert(0,str(r/'source'));from sediment_model import tint;field=json.loads((r/'source/exact-input-register.json').read_text())['source_field_20x20'];r5reg=json.loads((r5/'production/R5-physical-register.json').read_text());pins=json.loads",1)
s=s.replace("joint=pbr('Exact shared concrete joint PBR'","rock_art=rock.copy();rock_art.name='Exact existing concrete photo PBR plus actual linear vertex tint';nt=rock_art.node_tree;b0=nt.nodes.get('Principled BSDF');src=b0.inputs['Base Color'].links[0].from_socket;vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Native Linear Tint';mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;nt.links.new(src,mul.inputs[1]);nt.links.new(vc.outputs['Color'],mul.inputs[2]);nt.links.new(mul.outputs[0],b0.inputs['Base Color']);joint=pbr('Exact shared concrete joint PBR'",1)
s=s.replace("groups={}","groups={};treated=[]",1)
s=s.replace("for o in v:o.location.z=z;o.rotation_euler.z=rot","""for o in v:o.location.z=z;o.rotation_euler.z=rot
 if family.startswith('walk-') or family=='glenwick' and mats[0]==rock and 'ReceiverCastSlab' in shape_name:
  obj=v[0];pos=np.asarray([tuple(v.co)for v in obj.data.vertices]);q=pos[:,[0,2,1]].copy();q[:,0]+=x;q[:,2]=-(q[:,2]+y);colors=tint(q,field)
  attr=obj.data.color_attributes.new(name='Native Linear Tint',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',colors.astype('float32').ravel());treated.append(obj)""",1)
# function uses explicit role flag, only Glenwick exposed slab. No other visual.
s=s.replace('def append(family,tier,parts,mats,x=0,y=0,z=0,rot=0):','def append(family,tier,parts,mats,x=0,y=0,z=0,rot=0,shape_name=""):',1)
s=s.replace("parts=list(get(asset+'-'+tier+'.glb').values())[0];append(role,tier,parts,mats[:len(parts)],x,y)","""if asset=='D-CURB-001':
   p=r5/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb');assert sha(p)==r5reg['actual_native'][tier]['R5_corrected_native_sha256'];parts=list(read(p).values())[0]
  else:parts=list(get(asset+'-'+tier+'.glb').values())[0]
  append(role,tier,parts,mats[:len(parts)],x,y)""",1)
s=s.replace("append('glenwick',tier,part,[mat]*len(part),0,4)","append('glenwick',tier,part,[mat]*len(part),0,4,shape_name=n)",1)
s=s.replace("sc.cycles.use_denoising=False","sc.cycles.use_denoising=False",1)
s=s.replace("sc.cycles.samples=32","sc.cycles.samples=64;sc.cycles.seed=17",1)
s=s.replace("sc.render.resolution_x=740;sc.render.resolution_y=500", "sc.render.resolution_x=720;sc.render.resolution_y=480",1)
start=s.index("view=[");s=s[:start]+"""view=[('01-original-player-eye',(1.52,-.26,1.65),(.30,3.15,.12),30,full,False),('02-candidate-player-eye',(1.52,-.26,1.65),(.30,3.15,.12),30,full,True),('03-original-mixed-close',(.75,3.0,.65),(1.10,4.1,.07),39,mix,False),('04-candidate-mixed-close',(.75,3.0,.65),(1.10,4.1,.07),39,mix,True)]
records=[];assert len(treated)==6
for n,pos,aim,lodlens,config,art in view:
 for (key,t),os0 in groups.items():
  for x in os0:x.hide_render=config[key]!=t
 for q in treated:q.data.materials[0]=rock_art if art else rock
 sc.view_layers[0].material_override=None;o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lodlens;sc.render.filepath=str(r/'previews'/(n+'.jpg'));bpy.ops.render.render(write_still=True)
 records.append({'name':n+'.jpg','actual_camera':pos,'actual_aim':aim,'lens':lodlens,'source_tier_config':config,'actual_original_or_candidate':'sediment linear tint' if art else 'original exact PBR','stock_and_paired_R5_exact_unchanged':True,'source_geometry_same':True,'only_actual_cast_slab_material_tint':art});print('ACTUAL WALK SOURCE',n,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'renderer':'Actual existing native stock and paired R5 GLB geometries + equivalent same actual StandardMaterial3D photo PBR source maps with native linear quantized vertex field in Blender Cycles CPU. Original helper approximates world-coordinate PBR, no GPU/native material render or performance claim. Two exact matched optical pairs. No concept substitute.','views':records},indent=2)+'\\n')
"""
(r/'tests/render_actual_walk_study.py').write_text(s)
