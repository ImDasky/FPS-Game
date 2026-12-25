extends SceneTree
var n=0;var failed=[];var measurements={}
func ck(t:bool,txt:String):n+=1;if not t:failed.append(txt)
# Numerical diagnostic of documented/tagged Godot GLES3 attenuation behavior;
# it operates only on native readback + actual test positions. NOT a GPU pixel.
func predict(e:Environment,r:float,y:float)->float:
 if not e.fog_enabled:return 0.
 var u=clampf((r-e.fog_depth_begin)/(e.fog_depth_end-e.fog_depth_begin),0.,1.)
 var dep=pow(u*u*(3.-2.*u),e.fog_depth_curve)*e.fog_density
 var ht=1.-exp(minf(0.,(y-e.fog_height)*e.fog_height_density))
 return maxf(dep,ht)
func _initialize():call_deferred("run")
func run():
 var prefix=OS.get_environment("GROUND_PREFIX")
 if prefix=="":prefix="res://"
 elif not prefix.ends_with("/"):prefix+="/"
 var pre=load(prefix+"ENV_URB_CourtGroundVeil_002.tres") as Environment
 var wrap=load(prefix+"AtCourtyardGrade.gd") as Script
 var helper=load(OS.get_environment("FOG_SHARED_HELPER")) as Script
 var known=load(OS.get_environment("FOG_SHARED_PRIOR")) as Environment
 if pre==null or wrap==null or helper==null or known==null:push_error("Shared helpers not supplied");quit(2);return
 ck(pre.fog_enabled and pre.fog_mode==Environment.FOG_MODE_DEPTH and abs(pre.fog_height-.35)<.0001 and abs(pre.fog_height_density-.062)<.0001,"actual detached native low-veil preset")
 ck(abs(pre.fog_depth_begin-30)<.0001 and abs(pre.fog_depth_end-102)<.0001 and abs(pre.fog_depth_curve-1.55)<.0001 and abs(pre.fog_density-.075)<.0001,"actual independent distance component")
 ck(pre.fog_light_color.is_equal_approx(Color(.645,.613,.566,1)) and pre.fog_sky_affect<.101 and not pre.volumetric_fog_enabled,"real warm-neutral low sky influence, no introduced volumetric")
 var base=Environment.new();base.background_mode=Environment.BG_COLOR;base.background_color=Color(.10,.12,.15);base.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;base.ambient_light_color=Color(.63,.69,.75,1);base.ambient_light_energy=1.22;base.tonemap_mode=Environment.TONE_MAPPER_FILMIC;base.tonemap_exposure=.94
 var world=WorldEnvironment.new();world.environment=base;root.add_child(world)
 var saved={};for k in base.get_property_list():
  if (int(k.usage)&PROPERTY_USAGE_STORAGE)!=0 and not String(k.name).begins_with("resource_") and k.name!="script" and k.type!=TYPE_NIL:saved[String(k.name)]=base.get(k.name)
 var e=wrap.call("variant_at_grade",base,pre,0.,helper,true) as Environment
 var raised=wrap.call("variant_at_grade",base,pre,12.,helper,true) as Environment
 var off=wrap.call("variant_at_grade",base,pre,0.,helper,false) as Environment
 if e==null or raised==null or off==null:push_error("copy helper could not create grade-bound environments");quit(3);return
 var wrongpre=pre.duplicate() as Environment;wrongpre.fog_height_density=-.062
 ck(wrap.call("variant_at_grade",base,wrongpre,0.,helper,true)==null,"wrong inverted top-heavy candidate rejected")
 ck(wrap.call("variant_at_grade",base,pre,NAN,helper)==null and wrap.call("variant_at_grade",null,pre,0.,helper)==null and wrap.call("variant_at_grade",base,pre,0.,null)==null,"missing/nonfinite inputs rejected")
 ck(e!=base and raised!=base and off!=e and world.environment==base and not base.fog_enabled and not off.fog_enabled,"never mutates installed environment; detached variants created")
 var intact=true;var nn=0;var miss=[]
 var fog_keys=helper.get_script_constant_map().get("FOG_KEYS",[])
 ck(fog_keys.size()==12,"uses actual prior whitelisted helper")
 for k in saved.keys():
  if base.get(k)!=saved[k]:intact=false
  if k in fog_keys or k=="fog_enabled":continue
  nn+=1;if e.get(k)!=saved[k] or raised.get(k)!=saved[k] or off.get(k)!=saved[k]:miss.append(k)
 ck(intact and nn>=80 and miss.is_empty(),"all saved non-fog properties preserved on all copies")
 var prior_before=known.fog_height_density
 var previous=helper.call("variant_of",base,known,true) as Environment
 ck(previous.fog_height_density==0 and previous.fog_density>.23 and previous.fog_depth_begin<15. and prior_before==known.fog_height_density,"previous depth-only source unchanged and distinct")
 var cam=Camera3D.new();cam.fov=70;cam.near=.05;cam.far=190;root.add_child(cam);cam.position=Vector3(0,1.55,0);cam.make_current()
 var hold={};var rebase_max=0.;var high_mix=0
 for z in [8.,22.,55.,96.]:
  var factors=[];var rr=[];var independent=[]
  for y in [-2.25,-1.15,.1,1.55,3.8]:
   # Keep each station at exactly the same radial metric distance. Only height differs.
   var pos=Vector3(.23,y,-sqrt(z*z-(y-1.55)*(y-1.55)-.23*.23));var marker=Marker3D.new();root.add_child(marker);marker.position=pos
   var radial=cam.global_position.distance_to(marker.global_position)
   var active=predict(e,radial,marker.global_position.y);var rebound=predict(raised,radial,marker.global_position.y+12.)
   rebase_max=maxf(rebase_max,abs(active-rebound));rr.append(radial);factors.append(active)
   ck(abs(radial-z)<.0001 and cam.is_position_in_frustum(marker.global_position),"actual same-radius native frustum station %.0f/%.2f"%[z,y])
   ck(predict(off,radial,y)==0. and abs(active-rebound)<.00001,"off control and equal grade-rebased sample")
   independent.append(predict(previous,radial,y));marker.queue_free()
  ck(abs(independent.max()-independent.min())<.00001,"original cool distance-only high/low identical");hold[str(z)]={"native_radius_m":rr,"warm_height_and_depth_factor_estimate":factors,"previous_depth_only_estimate":independent}
 ck(hold[str(8.)].warm_height_and_depth_factor_estimate[0]>.14 and hold[str(8.)].warm_height_and_depth_factor_estimate[0]<.16 and hold[str(8.)].warm_height_and_depth_factor_estimate[4]==0.,"near low court affected but upper facade unchanged")
 ck(hold[str(55.)].warm_height_and_depth_factor_estimate[1]>.08 and hold[str(55.)].warm_height_and_depth_factor_estimate[4]<.015,"matched mid-distance upper facade still readable in factor diagnostic")
 ck(hold[str(96.)].warm_height_and_depth_factor_estimate[4]>.070 and hold[str(96.)].warm_height_and_depth_factor_estimate[4]<.076,"distant upper response capped at restrained native density")
 var abuse=predict(e,22.,-38.);ck(abuse>.88,"extreme beneath-grade basement negative rejected for intended outdoor use")
 var errdatum=predict(e,8.,12.-2.25);ck(errdatum==0. and predict(raised,8.,12.-2.25)>.14,"failure to rebase grade collapses low court effect")
 world.environment=e;var native_applied=world.environment==e;world.environment=off;var nat_off=not world.environment.fog_enabled;world.environment=base
 ck(native_applied and nat_off and world.environment==base,"local test-only actual WorldEnvironment bind/off/restore")
 measurements={"native_height_base":e.fog_height,"native_rebased_height":raised.fog_height,"native_density_height":e.fog_height_density,"native_depth_parameters":[e.fog_depth_begin,e.fog_depth_end,e.fog_depth_curve,e.fog_density],"actual_preserved_nonfog_properties":nn,"changed_nonfog_properties":miss,"same_radius_native_positions_and_cpu_analytic_receiving_estimates":hold,"maximum_estimated_difference_after_12m_rebase":rebase_max,"wrong_unrebased_estimate":errdatum,"invalid_deep_basement_estimate":abuse}
 var j={"asset":"O-FOG-002","result":"PASS_NATIVE_AND_DIAGNOSTIC" if failed.is_empty() else "FAIL","engine":Engine.get_version_info().string,"renderer":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"display_driver":DisplayServer.get_name(),"checks":n,"failed":failed,"measurements":measurements,"no_native_rendered_pixels":true}
 var p=OS.get_environment("GROUND_EVIDENCE");if p!="":
  var f=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(j,"  ")+"\n")
 print("GROUND_AUDIT ",JSON.stringify(j));cam.queue_free();world.queue_free();quit(0 if failed.is_empty() else 1)
