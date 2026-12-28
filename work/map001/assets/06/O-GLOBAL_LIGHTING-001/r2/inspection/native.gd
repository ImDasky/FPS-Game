extends SceneTree
var failures=[];var checks=0
func ck(ok:bool,msg:String):
 checks+=1
 if not ok:failures.append(msg)
func _init():call_deferred("probe")
func geom(root0:Node)->Dictionary:
 var result={}
 for n in root0.find_children("*","MeshInstance3D",true,false):
  var m=n.mesh as Mesh
  if m==null:continue
  var d={"mesh":m.resource_path,"bounds":[m.get_aabb().position,m.get_aabb().size],"position":n.global_position,"basis":n.global_transform.basis,"slotcount":m.get_surface_count(),"mat":str(n.material_override.resource_path) if n.material_override else ""}
  result[str(root0.get_path_to(n))]=JSON.stringify(d)
 return result
func probe():
 var f=load("res://receiver-fixture.tscn") as PackedScene
 if not f:push_error("missing exact receiving fixture");quit(1);return
 var n=f.instantiate();root.add_child(n)
 var old=Environment.new();old.background_mode=Environment.BG_COLOR;old.background_color=Color(.12,.18,.17)
 var sentinel=WorldEnvironment.new();sentinel.environment=old;root.add_child(sentinel)
 var cams=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("COURT_REG")))["cameras"]
 var cam=Camera3D.new();root.add_child(cam);cam.make_current();cam.position=Vector3(-.8,1.62,-.7)
 await process_frame
 var before=geom(n);var collision=n.find_children("*","CollisionObject3D",true,false);var old_count=collision.size()
 var p=OS.get_environment("COURT_ASSET");var E=load(p+"/production/ENV_URB_OvercastCourtyard_001_R2.tres") as Environment
 var previous=load(p.get_base_dir()+"/r1/production/ENV_URB_OvercastCourtyard_001.tres") as Environment
 var attr=load(p.get_base_dir()+"/r1/production/CAM_URB_OvercastBaseline_001.tres") as CameraAttributesPractical
 ck(E!=null and attr!=null and previous!=null,"actual R1, R2 resources reopen")
 if not E or not attr or not previous:quit(2);return
 ck(sentinel.environment==old and cam.environment==null,"load alone never replaces global")
 ck(E.background_mode==Environment.BG_SKY,"environment uses actual finite sky")
 ck(E.sky and E.sky.sky_material and E.sky.sky_material is ShaderMaterial,"native Sky and shader stand alone")
 var sm=E.sky.sky_material as ShaderMaterial;var params={}
 for slot in sm.shader.get_shader_uniform_list():params[slot.name]=sm.get_shader_parameter(slot.name)
 for key in ["zenith_rgb","horizon_rgb","ground_exitant_rgb","ground_transition"]:ck(params.has(key),"real native sky parameter "+key)
 ck(E.reflected_light_source==2 and E.ambient_light_source==Environment.AMBIENT_SOURCE_SKY and E.ambient_light_sky_contribution==1.,"same neutral sky illuminates and reflects")
 ck(E.background_energy_multiplier==1. and E.ambient_light_energy==1.,"fixed energy");ck(E.sky.radiance_size==Sky.RADIANCE_SIZE_128,"128 radiance cache, no updates or extra lights from gameplay");ck(E.sky.process_mode==Sky.PROCESS_MODE_AUTOMATIC,"cached automatic static sky")
 ck(not attr.auto_exposure_enabled and attr.exposure_multiplier==1.,"locked actual camera exposure")
 ck(not attr.dof_blur_far_enabled and not attr.dof_blur_near_enabled,"no hidden depth blur")
 ck(E.tonemap_mode==Environment.TONE_MAPPER_AGX and E.tonemap_exposure==3. and E.tonemap_agx_white==4. and absf(E.tonemap_agx_contrast-1.05)<.001,"explicit neutral tone curve")
 ck(not E.adjustment_enabled and not E.glow_enabled and not E.fog_enabled and not E.volumetric_fog_enabled,"no global grade, sparkle, fog or bloom")
 ck(not E.sdfgi_enabled and not E.ssil_enabled and not E.ssr_enabled,"no implicit expensive real-time effects")
 ck(E.ssao_enabled and absf(E.ssao_radius-.42)<.001 and absf(E.ssao_intensity-.9)<.001 and E.ssao_light_affect==0.,"optional tightly bounded contact setting")
 ck(n.find_children("*","Light3D",true,false).size()==0,"fixture adds no direct light")
 ck(n.get_child_count()==24 and before.size()==138 and old_count==60,"actual original street/architecture material and collision instances")
 cam.environment=E;cam.attributes=attr
 await process_frame
 ck(sentinel.environment==old and sentinel.environment.background_color==Color(.12,.18,.17),"opt-in camera viewing preserves global environment")
 ck(before==geom(n) and old_count==n.find_children("*","CollisionObject3D",true,false).size(),"source geometry, transform, material, collision identities unchanged")
 var sky_copy=E.duplicate(true) as Environment;sky_copy.ssao_enabled=false;ck(E.ssao_enabled and not sky_copy.ssao_enabled,"local compatibility option independent")
 var cam2=Camera3D.new();root.add_child(cam2);ck(cam2.environment==null and cam2.attributes==null,"another camera does not inherit local override")
 # Numerical sky proof uses actual stored shader constants, no fabricated frame.
 var z:Vector3=params["zenith_rgb"];var h:Vector3=params["horizon_rgb"];var g:Vector3=params["ground_exitant_rgb"];var width:float=params["ground_transition"];var l=Vector3(.2126,.7152,.0722)
 var hratio=l.dot(z)/(l.dot(h)/3.);ck(hratio>2.94 and hratio<3.06,"physical near-3:1 under uniform cloud")
 var Ehorizontal=Vector3.ZERO;var Evertical=Vector3.ZERO;var monotone=true;var last=0.
 for k in 2048:
  var y=(k+.5)/2048.;var color=h.lerp(z,y)*(1.+2.*y)/3.;var lum=color.dot(l)
  if lum<last:monotone=false
  last=lum;Ehorizontal+=color*(TAU*y/2048.)
  Evertical+=(color+g)*2.*sqrt(1.-y*y)/2048.
 ck(Ehorizontal.dot(l)>.985 and Ehorizontal.dot(l)<1.02,"near-unit horizontal irradiance")
 ck(monotone and Evertical.dot(l)/Ehorizontal.dot(l)<.7 and Evertical.dot(l)/Ehorizontal.dot(l)>.45,"monotone angular sky, vertical light stays contextual")
 ck( absf(width-.08)<.00001 and g.dot(l)>.045 and g.dot(l)<.07,"bounded lower reflection")
 cam.environment=null;cam.attributes=null;ck(sentinel.environment==old and cam.environment==null,"explicit removal returns original view")
 var unexpected=[];var changed=[]
 for row in previous.get_property_list():
  var k=str(row.name)
  if k in ["resource_name","resource_scene_unique_id","resource_path","sky","script","resource_local_to_scene"] or not (int(row.usage) & PROPERTY_USAGE_STORAGE):continue
  if previous.get(k)!=E.get(k):changed.append(k)
 ck(changed==["tonemap_exposure"],"the actual one changed stored Environment setting is fixed photographic exposure")
 var original_sky=previous.sky.sky_material as ShaderMaterial
 ck(sm.shader==original_sky.shader,"actual identical unchanged sky source")
 for k in params:ck(original_sky.get_shader_parameter(k)==params[k],"identical native sky input "+str(k))
 ck(previous.tonemap_exposure==1. and E.tonemap_exposure==3. and absf(log(3.)/log(2.)-1.5849625)<.0001,"separate +1.585 EV optical candidate")
 var metric={"asset":"O-GLOBAL_LIGHTING-001 Overcourt R2","R1_R2_changed_optical_storage_fields":changed,"native_fixed_multiplier_before_after":[previous.tonemap_exposure,E.tonemap_exposure],"engine":Engine.get_version_info().string,"renderer":"Godot 4.8 headless; no rendered GPU/experimental GI claim","checks":checks,"failed":failures,"fixture_native_instances":n.get_child_count(),"native_mesh_instances":before.size(),"original_collisions":old_count,"unchanged_fixture_material_mesh_transforms":before==geom(n),"upper_zenith_horizon_ratio":hratio,"horizontal_irradiance_RGB":[Ehorizontal.x,Ehorizontal.y,Ehorizontal.z],"relative_vertical_irradiance_luma":Evertical.dot(l)/Ehorizontal.dot(l),"native_shader_defaults":{"zenith":[z.x,z.y,z.z],"horizon":[h.x,h.y,h.z],"ground":[g.x,g.y,g.z],"width":width},"stored_radiance_size_enum":E.sky.radiance_size,"unresolved":"native framebuffer, Forward+ SSAO significance/cost, Compatibility-specific appearance and target performance still not proven"}
 var file=FileAccess.open(OS.get_environment("COURT_OUT"),FileAccess.WRITE);file.store_string(JSON.stringify(metric,"  ")+"\n");file.close();print(JSON.stringify(metric));quit(0 if failures.is_empty() else 2)
