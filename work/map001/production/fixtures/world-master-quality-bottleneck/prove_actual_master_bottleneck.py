"""Read-only source/evidence diagnostic. No mesh/material mutation, new render or storage copy.
Actual civic source body height envelopes and direct before/after pixel measurement
from separately retained real Henshaw same-material physical relief proof."""
from pathlib import Path
import json,ast,hashlib,struct,sys,numpy as np
from PIL import Image,ImageDraw
r,q=map(lambda p:Path(p).resolve(),sys.argv[1:3])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
g=r/'source/D-GRATE-003/r1-glenwick/tests/render_actual_glenwick.py'
assert sha(g)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1'
m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name=='read'],type_ignores=[]),str(g),'exec'))
a=r/'assemblies/civic-street-mixed-001';pinsfile=a/'production/existing-source-pins.json';pins=json.loads(pinsfile.read_text())['existing_input_pins'];r5=r/'source/street-foundation/D-CURB-001/r5-paired-port-study';reg5=json.loads((r5/'production/R5-physical-register.json').read_text())
def get(n):
 p=r/pins[n]['relative_source'];assert sha(p)==pins[n]['sha256'];return read(p),p
def bounds(body):
 a=np.concatenate([x['POSITION'] for parts in body.values()for x,f in parts]);return a.min(0),a.max(0)
def world_bounds(body,offset,yaw):
 out=[];c,s=np.cos(yaw),np.sin(yaw)
 for parts in body.values():
  for attrs,f in parts:
   v=attrs['POSITION'].copy();x=v[:,0].copy();z=v[:,2].copy();v[:,0]=c*x+s*z;v[:,2]=-s*x+c*z;v+=np.asarray(offset);out.append(v)
 a=np.concatenate(out);return a.min(0).tolist(),a.max(0).tolist()
records=[]
def add(name,key,offset,yaw=0,skip=None,path=None):
 if path:
  assert sha(path)==reg5['actual_native']['Near']['R5_corrected_native_sha256'];orig=read(path)
 else:orig,path=get(key)
 b={k:v for k,v in orig.items()if not skip or not k.startswith(skip)}
 lo,hi=world_bounds(b,offset,yaw)
 records.append({'name':name,'original_source':path.relative_to(r).as_posix(),'sha256':sha(path),'world_position':offset,'yaw_radians':yaw,'actual_world_bounds_min':lo,'actual_world_bounds_max':hi,'excluded_replaced_mesh':skip})
for name,z in [('RoadBefore',4),('RoadAfter',-4)]:add(name,'D-ROAD-001-Near.glb',[-8,0,z])
add('WickmarshCenter existing source minus physically replaced casting','wickmarsh/Wickmarsh-Near.glb',[0,0,-4],np.pi,skip='GutterCast03')
add('WickmarshCenter actual settled casting and finite film','wickmarsh-settled/WickmarshRecoveryBasin-Near.glb',[0,0,-4],np.pi)
for name,z in [('CurbBefore',4),('CurbCenter',0),('CurbAfter',-4)]:add(name,None,[0,0,z],path=r5/'production/D-CURB-001-R5PairedCandidate-Near.glb')
for name,z in [('WalkBefore',4),('WalkCenter',0)]:add(name,'D-SIDEWALK-001-Near.glb',[0,0,z])
add('GlenwickAfter actual cut original stock and grille','glenwick/Glenwick-Near.glb',[0,0,-4])
for i,rotation in enumerate([np.pi/2,np.pi]):add('Marshfold'+str(i),'marshfold/Marshfold-Near.glb',[.82,.099,-1],rotation)
upper=max(x['actual_world_bounds_max'][1]for x in records)
master=r/'source/street-foundation/D-SIDEWALK-001/r2-weathered-panel-study';camera=json.loads((master/'previews/camera-register.json').read_text())['views'][0]
assert camera['actual_camera'][2]==1.65
core=[]
for t in ['Near','Far']:
 a0,p=get('D-SIDEWALK-001-'+t+'.glb');v=list(a0.values())[0][0][0]['POSITION']
 inside=(v[:,1]>.095)&(v[:,0]>.225)&(v[:,0]<1.975)&(np.abs(v[:,2]-2*np.rint(v[:,2]/2))>.025)
 y=(v[inside,1]-.1)*1000
 core.append({'tier':t,'actual_cast_core_vertices':len(y),'core_height_mm_relative_to_nominal_0p1m_percentiles_0_5_25_50_75_95_100':np.percentile(y,[0,5,25,50,75,95,100]).tolist(),'sha256':sha(p),'selection':'Top cast vertices >95mm y and at least25mm from lateral/perimeter/2m seam; true grade and joint edge geometry not suppressed in actual source.'})
h=r/'source/D-INTERSECTION-002/r5-true-slab-relief';source_reg=h/'evidence/R5-physical-relief-source-register.json';reg=json.loads(source_reg.read_text());proof=h/'evidence/independent-registered-cast-relief-native-proof.json';actual=json.loads(proof.read_text());be=h/'previews/before-unmodified';af=h/'previews/repaired-real-relief';cbe=json.loads((be/'registered-physical-slab-camera.json').read_text());caf=json.loads((af/'registered-physical-slab-camera.json').read_text());assert cbe==caf
cx,cz=reg['patch_center_xz'];radius=reg['patch_mask_outer_m'];diagnostic=[]
for j in caf['frames']:
 b=be/j['file'];a=af/j['file'];A=np.asarray(Image.open(b).convert('RGB'),np.float32);B=np.asarray(Image.open(a).convert('RGB'),np.float32);H,W=A.shape[:2]
 camera=np.array(j['camera_location']);target=np.array(j['target']);forward=target-camera;forward/=np.linalg.norm(forward);right=np.cross(forward,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,forward);fx=W*j['mm']/36
 def pixel(v):
  delta=np.array(v)-camera;depth=np.dot(delta,forward)
  return (W*.5+fx*np.dot(delta,right)/depth,H*.5-fx*np.dot(delta,up)/depth)
 # Approximate circle on nominal top plane, projected using exact registered camera;
 # no masking/altering actual source photos. Actual adaptive geometry support is circle.
 projected=[pixel([cx+radius*np.cos(x),-cz+radius*np.sin(x),.1])for x in np.linspace(0,2*np.pi,100)]
 p0=Image.new('1',(W,H));ImageDraw.Draw(p0).polygon(projected,fill=1);mask=np.asarray(p0,dtype=bool);D=np.abs(A-B).mean(2)
 diagnostic.append({'actual_matched_render':j['file'],'pixel_size':[W,H],'exact_before_sha256':sha(b),'exact_after_sha256':sha(a),'actual_before_path':b.relative_to(r).as_posix(),'actual_after_path':a.relative_to(r).as_posix(),'projected_patch_mask_pixels':int(mask.sum()),'projected_patch_percent':float(mask.mean()*100),'mean_abs_RGB_8bit_DN_inside_patch':float(D[mask].mean()),'p95_abs_RGB_DN_inside_patch':float(np.percentile(D[mask],95)),'mean_abs_RGB_DN_outside_patch':float(D[~mask].mean()),'whole_rgb_mae_8bit_DN':float(D.mean()),'note':'Non-denoised matched actual CPU source JPEGs, difference includes noise/JPEG; not a psychophysical metric or GPU proof.'})
result={'diagnosis':'Macro context and vertical scale dominate remaining player-height quality gap in current detached road/curb/walk diagnostic. Actual source bodies never reach camera eye height; actual master PBR casts are broad low relief. No one meaningful high-impact compatible material/geometry correction within no new stock, fixed layout and collider/source interface scope. Further same-material microdisplacement, tint or cosmetic iteration is not justified as cure.','status':'HOLD_NO_HIGH_IMPACT_IN_SCOPE_CORRECTION; NO_NEW_ASSET; NO_FAMILY_SCALING','original_exact_source_pins_registry_sha256':sha(pinsfile),'exact_current_master_scene_sha256':sha(master/'production/PF_Map001_CivicStreetMixed001_R5WalkSurfaceStudy.tscn'),'actual_master_native_module_count':11,'body_records_count':len(records),'body_records_note':'Wickmarsh separate exact original/replaced sub-bodies: one native module represented by two source records. Non-art neutral background in render excluded.','source_geometry_world_bounds':records,'actual_max_authored_y_m':upper,'actual_player_eye_y_m':1.65,'max_authored_y_below_eye_by_m':1.65-upper,'actual_world_extent_min':np.min([x['actual_world_bounds_min']for x in records],axis=0).tolist(),'actual_world_extent_max':np.max([x['actual_world_bounds_max']for x in records],axis=0).tolist(),'actual_master_player_eye_image_before':{'path':(master/'previews/01-original-player-eye.jpg').relative_to(r).as_posix(),'sha256':sha(master/'previews/01-original-player-eye.jpg')},'actual_master_player_eye_image_after':{'path':(master/'previews/02-candidate-player-eye.jpg').relative_to(r).as_posix(),'sha256':sha(master/'previews/02-candidate-player-eye.jpg')},'cast_core_source_geometry_diagnostic':core,'actual_same_material_prior_relief':{'source_register_sha256':sha(source_reg),'actual_geometry_proof_sha256':sha(proof),'licensed_Concrete040_16bit_source_sha256':reg['source_height_sha256'],'actual_surface_triangles_before_after':[reg['original_cast_surface_triangles'],reg['refined_cast_surface_triangles']],'actual_displaced_vertex_count':reg['actual_displaced_vertices'],'actual_measured_displacement_mm':[v*1000 for v in actual['actual_measured_displacement_range_m']],'actual_matched_render_measurements':diagnostic,'actual_near_clay_proof_montage_sha256':sha(h/'previews/Henshaw-actual-scan-relief-matched-clay.jpg')},'quality_control':'Existing real actual Henshaw camera match shows physical relief distinctly when grazing and in true gray; small source-rendered player-eye effect despite real geometry and substantially increased source mesh complexity. Do not falsely infer invisibility of all geometry or GPU performance from this bounded sample. No new mesh or material, no new layout, no stock duplicates, no new storage archive.','next_meaningful_step':'Separate authorized compositional test using actual already authored verified architecture-to-street receiver and a supported native renderer at same camera, with measured performance; existing master and family remain held. Do not create/approve additional variants while this full quality gate remains unmet.'}
(q/'actual-master-bottleneck-diagnostic.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'max_art_y_m':upper,'below_eye_m':1.65-upper,'patch_measurements':diagnostic,'status':result['status']},indent=2))
