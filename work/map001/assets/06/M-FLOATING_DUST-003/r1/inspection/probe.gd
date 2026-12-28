extends SceneTree
var failures=[];var checks=0
func ck(ok:bool,msg:String):
 checks+=1
 if not ok:failures.append(msg)
func _init():call_deferred("run")
func drift(p:float,loft:float,s:float)->Vector3:
 var swell=4.*p*(1.-p);var a=TAU*s;var w=Vector3(cos(a)*(.036+.034*s)+.021*sin(TAU*p+s*2.4),0.,sin(a)*(.029+.029*s))*swell
 w.y=lerpf(.028,.165,loft)*swell*(.94+.06*cos(TAU*p+a));return w
func run():
 var f=load("res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn") as PackedScene
 var profile=load(OS.get_environment("TERN_HOME")+"/production/PF_URB_TernwellSettledFloorDust_003.tscn") as PackedScene
 if not f or not profile:push_error("missing real original fixture or actual dust prefab");quit(1);return
 var floor0=f.instantiate();root.add_child(floor0);var base=floor0.get_node("NearParquet") as MeshInstance3D;var original=base.mesh;var collision_ct=floor0.find_children("*","CollisionObject3D",true,false).size()
 var a=profile.instantiate();var b=profile.instantiate();root.add_child(a);root.add_child(b);b.rotation.y=PI*0.5;b.position=Vector3(3,0,4)
 await process_frame
 var quads=(a.get_node("SettledPatch") as MeshInstance3D);var m=quads.mesh as ArrayMesh;var body=quads.material_override as ShaderMaterial;var data=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TERN_SOURCE")))
 var arr=m.surface_get_arrays(0);var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var uv2:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV2];var co:PackedColorArray=arr[Mesh.ARRAY_COLOR];var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 ck(m.get_surface_count()==1 and p.size()==216 and ids.size()==324,"actual one native mesh 54 physical quads 108 faces");ck(uv.size()==216 and uv2.size()==216 and co.size()==216,"all real per-corner data stored")
 var oa=original.surface_get_arrays(0);var op:PackedVector3Array=oa[Mesh.ARRAY_VERTEX];var oi:PackedInt32Array=oa[Mesh.ARRAY_INDEX]
 ck(oi.size()/3==73508,"actual physical source receiver")
 var bv=original.generate_triangle_mesh();var max_spatial=0.;var max_coded=0.;var max_contact=0.;var max_picking=0.;var bad_support=0;var bounds_errors=0;var samples=0;var min_y=1.;var max_y=0.;var n_false=0;var unique={}
 var uv_choice=[Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1)]
 var all_phase_speed_min=1.2;var all_phase_speed_max=0.;var skin_dimensions=[]
 for i in 54:
  var row=data.actual_native_instance_register[i];var vv=row.instance_origin_m;var ss=row.instance_custom
  var center=Vector3(vv[0],vv[1],vv[2]);var average=Vector3.ZERO;var width0=.01*lerpf(.15,.46,ss[3]);skin_dimensions.append(width0)
  var rate=lerpf(.82,1.17,ss[2]);all_phase_speed_min=minf(all_phase_speed_min,rate);all_phase_speed_max=maxf(all_phase_speed_max,rate)
  for j in 4:
   var k=i*4+j;var q=uv_choice[j];average+=p[k]*.25;var expected=center+Vector3((q.x-.5)*.01,(.5-q.y)*.01,0.)
   max_spatial=maxf(max_spatial,expected.distance_to(p[k]));max_coded=maxf(max_coded,maxf(absf(uv2[k].x-ss[0]),maxf(absf(uv2[k].y-ss[1]),maxf(absf(co[k].r-ss[2]),absf(co[k].g-ss[3])))))
   ck(uv[k]==q,"physical quad orientation "+str(k))
  unique[average]=true
  var idx=int(row.support_triangle)*3;var a0=op[oi[idx]];var b0=op[oi[idx+1]];var c0=op[oi[idx+2]]
  var A=Vector2(a0.x,a0.z);var B=Vector2(b0.x,b0.z)-A;var C=Vector2(c0.x,c0.z)-A;var D=Vector2(average.x,average.z)-A
  var den=B.cross(C);var u=D.cross(C)/den;var v=B.cross(D)/den;var yy=a0.y+u*(b0.y-a0.y)+v*(c0.y-a0.y)
  if u<-.0001 or v<-.0001 or u+v>1.0001:bad_support+=1
  max_contact=maxf(max_contact,absf(.0018-(average.y-yy)))
  var pick=bv.intersect_ray(average+Vector3.UP*.05,Vector3.DOWN)
  if pick.is_empty():bad_support+=1
  else:max_picking=maxf(max_picking,absf(yy-pick.position.y))
  if absf(.0018-(average.y-.004-yy))>.00399:n_false+=1
  for j in 193:
   var t=float(j)/192.*5.;var ph=fposmod(ss[0]+t*rate,1.)
   var d=drift(ph,ss[1],ss[2]);var pc=average+d
   min_y=minf(min_y,pc.y-yy);max_y=maxf(max_y,pc.y-yy)
   var rr=Vector3.ONE*width0*.51
   if not m.custom_aabb.has_point(pc-rr) or not m.custom_aabb.has_point(pc+rr):bounds_errors+=1
   samples+=1
 ck(unique.size()==54,"54 distinct actual geometric centers");ck(max_spatial<2.e-7,"reopened actual quad source position");ck(max_coded<.00001,"reopened actual UV2 and quantized color controls")
 ck(bad_support==0 and max_contact<.000002,"source exact physically supported 54 original triangle positions");ck(max_picking<.001,"independent original physical pick check");ck(n_false==54,"all 4mm recessed-contact false controls rejected")
 ck(bounds_errors==0 and samples==10422,"actual motion-law sample envelope over five cycles");ck(min_y>=.00179 and max_y<.169,"local floor film range, no high airborne volume");ck(quads.visibility_range_end<=3.151 and quads.visibility_range_end>=3.0,"bounded distance")
 ck(quads.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and quads.gi_mode==GeometryInstance3D.GI_MODE_DISABLED and not a.is_processing(),"no shadow/GI/per-frame GDScript")
 ck(a.find_children("*","CollisionObject3D",true,false).is_empty() and a.find_children("*","AudioStreamPlayer3D",true,false).is_empty() and a.find_children("*","Light3D",true,false).is_empty(),"visual only, no gameplay audio/direct-lights")
 ck(floor0.get_node("NearParquet").mesh==original and floor0.find_children("*","CollisionObject3D",true,false).size()==collision_ct,"original floor mesh and collision unchanged")
 ck(body!=b.get_node("SettledPatch").material_override,"material instance independence")
 var uniform_names=[]
 for q in body.shader.get_shader_uniform_list():uniform_names.append(str(q.name))
 for key in ["intensity","cycle_s","phase_bias","hold_phase","motion_scale"]:ck(uniform_names.has(key),"native shader uniform "+key)
 a.freeze_at(.48);ck(absf(float(body.get_shader_parameter("hold_phase"))-.48)<.00001 and float(b.get_node("SettledPatch").material_override.get_shader_parameter("hold_phase"))==-1.,"per-instance phase")
 a.reduced_motion=true;ck(not quads.visible and float(body.get_shader_parameter("motion_scale"))==0. and b.get_node("SettledPatch").visible,"reduced motion clears actual visual independently")
 a.reduced_motion=false;ck(quads.visible,"reversible reduced motion");a.intensity=0.;ck(not quads.visible,"zero intensity");a.intensity=.64
 a.cycle_seconds=100;ck(a.cycle_seconds==16.,"bounded cycle") ;a.lifetime_seconds=.12;a.play();ck(quads.visible and a.get_node("Lifetime").time_left>0.,"finite native visual lifetime")
 for j in range(12):await process_frame
 ck(not quads.visible,"finite lifetime ends");a.lifetime_seconds=0.;a.play();ck(quads.visible,"restart");a.stop();ck(not quads.visible and b.get_node("SettledPatch").visible,"instance stop")
 skin_dimensions.sort()
 var report={"asset":"M-FLOATING_DUST-003 Ternwell R1","engine":Engine.get_version_info().string,"renderer":"Godot headless/Dummy; trajectory samples are source/array math, actual shader motion & optics unverified on GPU","checks":checks,"failures":failures,"actual_original_triangles":oi.size()/3,"source_native_quads":p.size()/4,"triangles":ids.size()/3,"actual_distinct_centers":unique.size(),"max_native_quad_source_delta_m":max_spatial,"actual_parameter_storage_error":max_coded,"max_actual_top_contact_error_m":max_contact,"max_native_picking_proxy_vs_drawn_source_m":max_picking,"false_contacts_rejected":n_false,"actual_motion_law_samples":samples,"samples_outside_declared_native_aabb":bounds_errors,"sampled_height_above_source_m":[min_y,max_y],"source_quad_width_m":[skin_dimensions[0],skin_dimensions[-1]],"cycle_rate_multiplier_range":[all_phase_speed_min,all_phase_speed_max],"original_floor_collision_count":collision_ct,"no_gpu_or_coverage_claim":true}
 var ff=FileAccess.open(OS.get_environment("TERN_OUT"),FileAccess.WRITE);ff.store_string(JSON.stringify(report,"  ")+"\n");ff.close();print(JSON.stringify(report));quit(0 if failures.is_empty() else 2)
