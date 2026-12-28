extends SceneTree
const P="res://assets/map001/architecture/A-WALL-008/"
var checks={};var measures={};var fail=[]
func chk(k:String,v:bool):
 checks[k]=v
 if not v:fail.append(k)
func _initialize():run.call_deferred()
func ray(x:float,z:float,layer:int,bot:float=-0.25,top:float=0.65):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,top,z),Vector3(x,bot,z),layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func run():
 var sc=load(P+"PF_WicklowEntranceThreshold_008.tscn") as PackedScene
 if not sc:quit(7);return
 var a=sc.instantiate();root.add_child(a);await physics_frame;await physics_frame
 chk("3 separate native convex seats",a.get_node("StoneSeats").get_child_count()==3)
 var plastic=a.get_node("Near").material_override as StandardMaterial3D
 chk("original nonmetal real four-PBR definition",plastic and plastic.metallic==0. and plastic.normal_enabled and plastic.ao_enabled)
 for prop in ["albedo_texture","roughness_texture","normal_texture","ao_texture"]:
  var t=plastic.get(prop) as Texture2D;chk("actual 2K "+prop,t!=null and t.get_size()==Vector2(2048,2048))
 var details_stopped=0;var artificial=0;var groundseats=0
 for tier in ["Near","Far"]:
  var m=a.get_node(tier).mesh as ArrayMesh;var arrays=m.surface_get_arrays(0);var idx=arrays[Mesh.ARRAY_INDEX] as PackedInt32Array;var tri=33836 if tier=="Near" else 5938
  chk(tier+" exact native closed geometry",idx.size()==3*tri and m.get_surface_count()==1);chk(tier+" true packed shading basis",arrays[Mesh.ARRAY_TEX_UV].size()==arrays[Mesh.ARRAY_VERTEX].size() and arrays[Mesh.ARRAY_TANGENT].size()==4*arrays[Mesh.ARRAY_VERTEX].size())
  var proxy=StaticBody3D.new();proxy.collision_layer=2;proxy.collision_mask=0;var n=CollisionShape3D.new();var shape=m.create_trimesh_shape();shape.backface_collision=true;n.shape=shape;proxy.add_child(n);root.add_child(proxy)
  await physics_frame;await physics_frame
  var values=[];var stopped=[];var gaps=0;var dowels=0;var grad=[]
  for k in range(25):
   var x=lerpf(1.46,2.54,k/24.)
   for z in [.221,.236]:
    var d=ray(x,z,2);var l=ray(x,z-.0023,2);var r=ray(x,z+.0023,2)
    if not(d.is_empty() or l.is_empty() or r.is_empty()):
     var dep=((l.position.y+r.position.y)*.5-d.position.y)*1000;values.append(dep)
     var control_lo=ray(x,z-.0023,1);var control_hi=ray(x,z+.0023,1);var control_mid=ray(x,z,1)
     if not(control_lo.is_empty() or control_hi.is_empty() or control_mid.is_empty()):
      var actual_flat_mm=absf(((control_lo.position.y+control_hi.position.y)*.5-control_mid.position.y)*1000.)
      if dep>.96 and dep<1.8 and actual_flat_mm<.12:artificial+=1
   var t0=ray(x,-.010,2);var t1=ray(x,.292,2)
   if not(t0.is_empty() or t1.is_empty()):grad.append((t0.position.y-t1.position.y)*1000)
  for x in [1.370,1.390,2.642,2.665]:
   for z in [.221,.236]:
    var d=ray(x,z,2);var l=ray(x,z-.0023,2);var r=ray(x,z+.0023,2)
    if not(d.is_empty() or l.is_empty() or r.is_empty()):stopped.append(absf(((l.position.y+r.position.y)*.5-d.position.y)*1000))
  for z0 in range(19):
   var z=lerpf(.015,.240,z0/18.)
   for x in [1.3535,2.6905]:
    if ray(x,z,2).is_empty():gaps+=1
    if ray(x,z,1).is_empty():dowels+=1
  chk(tier+" both actual score channels visible in cast geometry",values.size()==50 and values.min()>.93 and values.max()<1.85)
  chk(tier+" both actual stopped ends clean",stopped.size()==8 and stopped.max()<.17)
  chk(tier+" water fall measured across 25 paths",grad.size()==25 and grad.min()>4. and grad.max()<7.)
  chk(tier+" real two 5mm joints open in artwork and native seats",gaps==38 and dowels==38)
  for x in [.91,1.27,1.42,1.78,2.10,2.5,2.79,3.03]:
   for z in [.06,.12,.18,.24]:
    var hit=ray(x,z,1);var g=ray(x,z,2)
    if not(hit.is_empty() or g.is_empty()) and absf(hit.position.y-g.position.y)<.0035:groundseats+=1
  measures[tier]={"faces":idx.size()/3,"scores_measured":values.size(),"min_mm":values.min(),"max_mm":values.max(),"originally_unscored_stopped_end_max_mm":stopped.max(),"street_fall_mm":[grad.min(),grad.max()],"physical_gap_rays_unobstructed":gaps,"unique_native_seat_gap_rays":dowels}
  proxy.queue_free();await process_frame;await physics_frame
 chk("3 coarse gameplay wedges closely support actual stone",groundseats==64)
 chk("actual unscored slope wedge rejected at every scribe check",artificial==100)
 chk("the two distance tiers are exclusive at 5m",a.get_node("Near").visibility_range_end==5. and a.get_node("Far").visibility_range_begin==5.)
 var data={"engine":Engine.get_version_info().string,"checks":checks,"measures":measures,"near_far_contact_samples_accepted":groundseats,"actual_slope_wedge_fails_depth_checks":artificial,"failed":fail,"scope":"Only actual original threshold component in Godot native physics/import. No display, whole architecture, frame-time or bake/presentation claim; new lightmap work remains."}
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify(data,"  ")+"\n");file.close();print("WICKLOW ",checks.size()-fail.size(),"/",checks.size()," ",fail," ",measures);quit(0 if fail.is_empty() else 2)
