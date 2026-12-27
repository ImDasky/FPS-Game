extends SceneTree
var count=0
var failures=[]
var row=[]
func ck(ok:bool,n:String):
 count+=1
 if not ok:failures.append(n);printerr(n)
func quadrature(model,origin:Vector3,dir:Vector3,maxd:float,world:Transform3D):
 var i=world.affine_inverse()
 var d=dir.normalized()
 var step=maxd/1024.
 var integral=0.
 for k in 1024:
  var q=1.-(i*(origin+d*(step*(k+.5)))).length_squared()
  integral+=maxf(q,0.)*maxf(q,0.)*step
 return integral
func env_snapshot(e):
 var d={}
 for info in e.get_property_list():
  if int(info.usage)&PROPERTY_USAGE_STORAGE!=0 and str(info.name)!="script":d[info.name]=var_to_str(e.get(info.name))
 return d
func _initialize():call_deferred("run")
func run():
 var home=OS.get_environment("HAZE_HOME")
 var Model=load(home+"/CourtOptics.gd")
 var pf=load(home+"/PF_URB_CourtAirHaze_001.tscn") as PackedScene
 var first=pf.instantiate();var next=pf.instantiate()
 ck(first is MeshInstance3D and first.mesh is BoxMesh,"Actual editor-selectable proxy resource")
 ck(first.mesh.size.is_equal_approx(Vector3(2,2,2)) and first.mesh.get_faces().size()==36,"native closed box 12 triangles before callbacks")
 ck(first.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and first.gi_mode==GeometryInstance3D.GI_MODE_DISABLED and first.get_child_count()==0,"no light, collision or gameplay child")
 ck(first.visibility_range_end==63. and first.material_override.render_priority==-2,"bounded actual CPU distance gate and render ordering")
 var node=WorldEnvironment.new();node.environment=Environment.new()
 node.environment.fog_enabled=true;node.environment.fog_density=.083;node.environment.fog_light_color=Color(.12,.21,.32);node.environment.ambient_light_color=Color(.4,.45,.5)
 node.environment.adjustment_enabled=true;node.environment.adjustment_contrast=1.18
 root.add_child(node)
 var old=env_snapshot(node.environment)
 root.add_child(first);root.add_child(next);await process_frame
 ck(not first.is_processing() and first.visible and first.scale.is_equal_approx(Model.DEFAULT_RADII),"persistent default, no per-frame updates")
 ck(first.material_override!=next.material_override and first.material_override.resource_local_to_scene,"local material not shared runtime state")
 var m=first.material_override
 for key_value in [["extinction_per_m",.0105],["max_alpha",.19],["cull_begin_m",44.],["cull_end_m",60.],["enabled_density",1.]]:
  ck(is_equal_approx(m.get_shader_parameter(key_value[0]),key_value[1]),"native "+str(key_value[0]))
 ck(m.get_shader_parameter("scatter_tint").is_equal_approx(Model.TINT),"native tint")
 first.extinction_per_m=.05
 ck(is_equal_approx(first.extinction_per_m,.02) and is_equal_approx(m.get_shader_parameter("extinction_per_m"),.02),"density cap")
 first.extinction_per_m=-1.
 ck(not first.visible and is_equal_approx(m.get_shader_parameter("enabled_density"),0.),"zero extinction clears effect")
 first.extinction_per_m=.0105
 first.field_radii=Vector3(99,0.1,.2)
 ck(first.scale.is_equal_approx(Vector3(15,.75,1.)),"bounded real geometry radii")
 first.field_radii=Vector3(NAN,5,2)
 ck(first.scale.is_equal_approx(Vector3(15,.75,1.)),"invalid radii rejected")
 first.field_radii=Model.DEFAULT_RADII
 first.peak_alpha=.9
 ck(is_equal_approx(first.peak_alpha,.24),"optical alpha cap")
 first.peak_alpha=.19
 first.effect_enabled=false
 ck(not first.visible and next.visible and is_equal_approx(next.material_override.get_shader_parameter("enabled_density"),1.),"two separate instance switches")
 first.effect_enabled=true
 first.lifetime_seconds=.10
 ck(first.is_processing() and first.visible,"opt-in finite lifetime")
 for frame_counter in 12:await process_frame
 ck(not first.visible and not first.is_processing(),"finite duration genuinely expires")
 first.restart_lifetime();ck(first.visible and first.is_processing(),"finite duration re-arm")
 first.lifetime_seconds=0.;ck(not first.is_processing() and first.visible,"non-expiring persistent profile")
 ck(old==env_snapshot(node.environment),"unchanged pre-existing global fog, post, ambient and all stored Environment properties")
 var tf=first.global_transform
 var cen=tf.origin
 var axes=[tf.basis.x.normalized(),tf.basis.y.normalized(),tf.basis.z.normalized()]
 for k in 3:
  var d:Vector3=axes[k]
  var O=cen-d*25.
  var one=Model.optical_interval(O,d,65.,tf)
  ck(abs(one[2]-16./15.*Model.DEFAULT_RADII[k])<.0001,"center optical distance axis "+str(k))
  var half=Model.optical_interval(O,d,25.,tf)
  ck(abs(half[2]-one[2]*.5)<.0001,"midpoint first-opaque cutoff "+str(k))
  var before=Model.optical_interval(O,d,5.,tf)
  ck(before[2]==0.,"opaque receiver in front of volume "+str(k))
  var inside=Model.optical_interval(cen,d,12.,tf)
  ck(abs(inside[2]-half[2])<.0001,"native player center eye sees only forward half "+str(k))
  row.append({"axis":k,"center_metres":one[2],"opaque_midpoint":half[2],"inside_metres":inside[2]})
 var side=cen+Vector3(8.01,0,29)
 ck(Model.optical_interval(side,Vector3.FORWARD,60.,tf)[2]==0.,"outside side plane")
 ck(Model.optical_interval(cen+Vector3(0,3.1,29),Vector3.FORWARD,60.,tf)[2]<1.e-9,"tangent at real top edge")
 ck(Model.optical_interval(cen+Vector3(0,3.099,29),Vector3.FORWARD,60.,tf)[2]<1.e-5,"grazing edge fades instead of cut")
 var near=Model.alpha(cen+Vector3(0,0,26),Vector3.FORWARD,52.,tf)
 ck(near>.1 and near<.12,"scope-appropriate centerline low attenuation")
 ck(Model.alpha(cen+Vector3(0,0,70),Vector3.FORWARD,150.,tf)==0.,"distance cull past 60 m")
 ck(Model.cull_weight(44.)==1. and abs(Model.cull_weight(52.)-.5)<1.e-10 and Model.cull_weight(60.)==0.,"real smooth range")
 var test_tf=Transform3D(tf.basis.rotated(Vector3.UP,.42),cen+Vector3(13,1.7,-9))
 var end_err=0.
 var previous=-1.
 for i in 12:
  var o=cen+Vector3(0.25+float(i)*.5,.3,25.)
  var d=(cen-o+Vector3(0.6,1.8,0.)).normalized()
  var t=float(16+i)*1.82
  # independent non-polynomial midpoint integrator on the exact native transform.
  var exact=Model.optical_interval(o,d,t,tf)
  var numeric=quadrature(Model,o,d,t,tf)
  var err=abs(exact[2]-numeric);end_err=maxf(end_err,err)
  ck(err<.00015,"analytic vs numerical integration ray "+str(i))
  var real_t=(test_tf*tf.affine_inverse())*o
  var real_d=test_tf.basis*tf.basis.inverse()*d
  ck(abs(Model.optical_interval(real_t,real_d,t,test_tf)[2]-exact[2])<.00003,"physical rigid translated/rotated volume ray "+str(i))
 for k in 45:
  var a=Model.alpha(cen+Vector3(0,0,25),Vector3.FORWARD,float(k),tf)
  ck(a+1.e-10>=previous and a<=.19,"opaque depth response monotonic "+str(k));previous=a
 var shader=m.shader
 var uniforms=shader.get_shader_uniform_list()
 ck(shader.code.contains("hint_depth_texture") and shader.code.contains("RENDERER_COMPATIBILITY") and shader.code.contains("t1=min(mid+wid,opaque_t)"),"actual source of native depth shader and renderer branches")
 ck(shader.code.contains("cull_front") and shader.code.contains("depth_draw_never") and shader.code.contains("fog_disabled"),"actual local bound source flags")
 ck(old==env_snapshot(node.environment),"host Environment remains identical after all toggles and expiry")
 var f=FileAccess.open(OS.get_environment("HAZE_OUT"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"asset":"M-HAZE-001","checks":count,"failures":failures,"global_environment_unchanged_fields":old.size(),"actual_proxy_triangle_count":12,"analytic_axis_receivers":row,"largest_numeric_integral_error_m":end_err,"centerline_alpha":near,"declared_shader_uniforms_native_headless":uniforms.size(),"scope":"Native clean Godot 4.8 compatibility resource, nodes, AABB, material, controls, lifetime and numerical volume model. A dummy rendering driver cannot certify shader compilation, reverse-Z depth pixels, alpha ordering, visible GPU output or performance. No global environment mutation."},"",false,true));f.close()
 quit(0 if failures.is_empty()else 1)
