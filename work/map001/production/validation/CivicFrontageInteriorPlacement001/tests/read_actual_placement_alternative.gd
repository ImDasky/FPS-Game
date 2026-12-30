extends SceneTree
var failures:Array=[]
var checks:int=0
func moved_expected(path:String,t:Transform3D)->Transform3D:
 var q=t
 if path.begins_with("Context/Bin/"):q.origin.z-=.36
 if path.begins_with("Street/Marshfold0/")or path.begins_with("Street/Marshfold1/"):q.origin.z+=2.
 return q
func ck(b:bool,s:String)->void:
 if b:checks+=1
 else:failures.append(s)
func ar3(v:Vector3):return [v.x,v.y,v.z]
func color(c:Color):return [c.r,c.g,c.b,c.a]
func matrix(t:Transform3D):return [ar3(t.basis.x),ar3(t.basis.y),ar3(t.basis.z),ar3(t.origin)]
func tex(v):return v.resource_path if v and v is Texture2D else ""
func store_bytes(p:String,dat:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(dat);f.close()
func form(m):
 if not m:return {"kind":"none"}
 if m is StandardMaterial3D:
  return {"kind":"standard","resource":m.resource_path,"albedo":color(m.albedo_color),"roughness":m.roughness,"metallic":m.metallic,"specular":m.metallic_specular,"albedo_map":tex(m.albedo_texture),"normal_map":tex(m.normal_texture) if m.normal_enabled else "","normal_scale":m.normal_scale,"rough_map":tex(m.roughness_texture),"rough_channel":m.roughness_texture_channel,"ao_map":tex(m.ao_texture) if m.ao_enabled else "","ao_channel":m.ao_texture_channel,"metal_map":tex(m.metallic_texture),"metal_channel":m.metallic_texture_channel,"transparent":m.transparency,"uv_scale":ar3(m.uv1_scale),"uv_offset":ar3(m.uv1_offset),"triplanar":m.uv1_triplanar,"world_triplanar":m.uv1_world_triplanar,"repeat":m.texture_repeat,"vertex_color":m.vertex_color_use_as_albedo,"vertex_srgb":m.vertex_color_is_srgb,"two_sided":m.cull_mode==BaseMaterial3D.CULL_DISABLED,"emission":color(m.emission),"emission_enabled":m.emission_enabled,"emission_energy":m.emission_energy_multiplier}
 if m is ShaderMaterial:
  var u={}
  for q in m.shader.get_shader_uniform_list():
   var k=q.name;var v=m.get_shader_parameter(k)
   if v is Texture2D:u[k]=v.resource_path
   elif v is Color:u[k]=color(v)
   elif v is Vector3:u[k]=ar3(v)
   elif v is Vector2:u[k]=[v.x,v.y]
   elif v is int or v is float or v is bool:u[k]=v
  return {"kind":"shader","resource":m.resource_path,"shader":m.shader.resource_path,"uniforms":u}
 return {"kind":m.get_class(),"resource":m.resource_path}
func only(room:Node3D,accept:Node,skip:Array=[])->Array[RID]:
 var exclude:Array[RID]=[]
 for n in room.find_children("*","CollisionObject3D",true,false):
  var include=accept==n or accept.is_ancestor_of(n)
  for k in skip:
   if k==n or k.is_ancestor_of(n):include=false
  if not include:exclude.append(n.get_rid())
 return exclude
func hit(room:Node3D,p:Vector3,q:Vector3,ex:Array[RID])->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(p,q,1,ex)
 return room.get_world_3d().direct_space_state.intersect_ray(ray)
func shape_same(a,b)->bool:
 if a==b:return true
 if a is ConcavePolygonShape3D and b is ConcavePolygonShape3D:return a.get_faces()==b.get_faces()
 if a is ConvexPolygonShape3D and b is ConvexPolygonShape3D:return a.points==b.points
 if a is BoxShape3D and b is BoxShape3D:return a.size==b.size
 return false
func hit_mask(room:Node3D,p:Vector3,q:Vector3,layer:int)->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(p,q,layer);ray.hit_back_faces=true
 return room.get_world_3d().direct_space_state.intersect_ray(ray)
func group_only(room:Node3D,nodes:Array)->Array[RID]:
 var ex:Array[RID]=[]
 for n in room.find_children("*","CollisionObject3D",true,false):
  var inc=false
  for root0 in nodes:inc=inc or root0==n or root0.is_ancestor_of(n)
  if not inc:ex.append(n.get_rid())
 return ex
func point_hit(room:Node3D,p:Vector3,ex:Array[RID])->Array[Dictionary]:
 var q=PhysicsPointQueryParameters3D.new();q.position=p;q.collision_mask=1;q.exclude=ex
 return room.get_world_3d().direct_space_state.intersect_point(q,16)
func crossing(room:Node3D,t:Node3D,x:float,outward:bool)->Dictionary:
 var body=CharacterBody3D.new();body.collision_layer=16;body.collision_mask=1;body.floor_snap_length=.12;body.safe_margin=.001;body.max_slides=5
 var sh=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.278;cap.height=1.72;sh.shape=cap;body.add_child(sh);room.add_child(body);body.global_position=t.to_global(Vector3(x,.90,-1.29 if outward else .89));await physics_frame;await physics_frame
 var n=0;var walls=0;var maxh=-INF
 var d=t.global_transform.basis*Vector3(0,0,1.24 if outward else -1.24)
 for i in range(128):
  body.velocity.y=-.7 if body.is_on_floor()else maxf(-5.,body.velocity.y-9.81/60.);body.velocity.x=d.x;body.velocity.z=d.z;body.move_and_slide()
  if i>=10 and body.is_on_floor():n+=1
  if body.is_on_wall():walls+=1
  maxh=maxf(maxh,t.to_local(body.global_position).y);await physics_frame
 var pos=t.to_local(body.global_position);var res={"local_x":x,"outward":outward,"final_local_z":pos.z,"grounded_after_settling":n,"wall_contacts":walls,"max_local_body_center_m":maxh,"pass":(pos.z>.99 if outward else pos.z<-1.24)and n>=115 and walls==0}
 body.queue_free();await physics_frame;return res
func _initialize():run.call_deferred()
func run():
 var args=OS.get_cmdline_user_args();var dat=args[0];DirAccess.make_dir_recursive_absolute(dat)
 var room=load("res://PF_Map001_CivicFrontageInteriorPlacementAlternative001.tscn").instantiate() as Node3D;root.add_child(room)
 ck(room.get_node_or_null("ExistingFrontage/Context/WicklowEntry/OriginalOpenDoorFrame")!=null,"actual inherited original Wicklow door frame runtime instance exists")
 for c in room.find_children("*","Camera3D",true,false):c.look_at(c.get_meta("aim"),Vector3.UP)
 await process_frame;await physics_frame;await physics_frame
 var sub=SubViewport.new();sub.world_3d=World3D.new();root.add_child(sub)
 var base=load("res://PF_Map001_CivicFrontageBenchmark001.tscn").instantiate();sub.add_child(base);await process_frame
 for c in base.find_children("*","Camera3D",true,false):c.look_at(c.get_meta("aim"),Vector3.UP)
 var current=room.get_node("ExistingFrontage");var stock_mesh=0;var stock_surfaces=0;var stock_shapes=0
 for m:MeshInstance3D in current.find_children("*","MeshInstance3D",true,false):
  var p=current.get_path_to(m);var n=base.get_node_or_null(p) as MeshInstance3D
  ck(n!=null and n.transform==m.transform and m.global_transform.is_equal_approx(moved_expected(str(p),n.global_transform)) and n.custom_aabb==m.custom_aabb,"original native ancestry/bounds and only exact approved distinct detached art placement delta "+str(p))
  if n==null:continue
  ck(m.mesh.get_surface_count()==n.mesh.get_surface_count(),"original street surface count")
  for s in range(m.mesh.get_surface_count()):
   ck(m.mesh.surface_get_arrays(s)==n.mesh.surface_get_arrays(s),"original actual native street arrays exact")
   ck(form(m.get_active_material(s))==form(n.get_active_material(s)),"exact unchanged native street material")
   stock_surfaces+=1
  ck(m.visible==n.visible and m.visibility_range_begin==n.visibility_range_begin and m.visibility_range_end==n.visibility_range_end,"original actual visibility/LOD")
  stock_mesh+=1
 for c:CollisionShape3D in current.find_children("*","CollisionShape3D",true,false):
  var b=base.get_node_or_null(current.get_path_to(c)) as CollisionShape3D
  ck(b!=null and c.global_transform.is_equal_approx(moved_expected(str(current.get_path_to(c)),b.global_transform)) and shape_same(c.shape,b.shape),"original actual collider shape and only exact approved detached art placement delta")
  stock_shapes+=1
 sub.queue_free();await physics_frame
 # Real detached placement alternative native seat controls only. Original
 # receiver collision bodies, source geometry and full prior room unchanged.
 var bf=current.get_node("Context/Bin") as Node3D
 var m0=current.get_node("Street/Marshfold0") as Node3D
 var m1=current.get_node("Street/Marshfold1") as Node3D
 ck(bf.position.is_equal_approx(Vector3(1.73,.1,-3.6)),"exact authorized detached bin placement")
 ck(m0.position.is_equal_approx(Vector3(.82,.099,1.)) and m1.position.is_equal_approx(Vector3(.82,.099,1.)),"exact original paired arc transform move together")
 var bin_only=group_only(room,[bf]);var grade_bin=group_only(room,[current.get_node("Street/WalkCenter")]);var bin_rows=[]
 for xz in [Vector2(-.133,-.058),Vector2(.132,-.058),Vector2(-.055,.048),Vector2(.063,.048)]:
  var p=bf.to_global(Vector3(xz.x,0,xz.y))
  var a=hit(room,p-Vector3(0,.06,0),p+Vector3(0,.1,0),bin_only)
  var b=hit(room,p+Vector3(0,.1,0),p-Vector3(0,.1,0),grade_bin)
  var gap=-999. if a.is_empty()or b.is_empty()else(a.position.y-b.position.y)*1000.
  ck(not a.is_empty() and not b.is_empty()and absf(gap)<.3,"actual moved bin original native base-to-original-grade contact")
  bin_rows.append({"actual_local_bottom_sample":[xz.x,xz.y],"actual_base_grade_gap_mm":gap})
 var save=bf.position;bf.position.y+=.025;await physics_frame;await physics_frame
 var bpt=bf.to_global(Vector3(-.133,0,-.058));var ax=hit(room,bpt-Vector3(0,.06,0),bpt+Vector3(0,.08,0),bin_only);var bx=hit(room,bpt+Vector3(0,.08,0),bpt-Vector3(0,.1,0),grade_bin)
 var bin_neg=-999. if ax.is_empty()or bx.is_empty()else(ax.position.y-bx.position.y)*1000.
 ck(absf(bin_neg-25.)<.3,"actual temporarily raised new bin placement positive gap control")
 bf.position=save;await physics_frame;await physics_frame
 var mgrade=group_only(room,[current.get_node("Street/WalkBefore")]);var mrows=[]
 for m in [m0,m1]:
  var mex=group_only(room,[m]);var v0=[]
  for r in [.445,.48,.52]:
   for a0 in [.25,.75,1.25]:
    var p=m.to_global(Vector3(r*cos(a0),0,-r*sin(a0)))
    var a=hit(room,p-Vector3(0,.04,0),p+Vector3(0,.07,0),mex);var b=hit(room,p+Vector3(0,.15,0),p-Vector3(0,.1,0),mgrade)
    var gap=-999. if a.is_empty()or b.is_empty()else(a.position.y-b.position.y)*1000.
    ck(not a.is_empty()and not b.is_empty()and gap>=-2.2 and gap<=.75,"actual moved original arc base collision surface to actual original walk grade")
    v0.append({"r":r,"angle":a0,"actual_base_grade_gap_mm":gap})
  mrows.append({"arc":str(m.name),"actual_native_base_samples":v0})
 # Preserve pairing in actual deliberate raised control, restore both positions.
 var p0=m0.position;var p1=m1.position;m0.position.y+=.025;m1.position.y+=.025
 await physics_frame;await physics_frame
 var pp=m0.to_global(Vector3(.48*cos(.75),0,-.48*sin(.75)));var mex=group_only(room,[m0])
 var ah=hit(room,pp-Vector3(0,.04,0),pp+Vector3(0,.07,0),mex);var bh=hit(room,pp+Vector3(0,.1,0),pp-Vector3(0,.1,0),mgrade)
 var mneg=-999. if ah.is_empty()or bh.is_empty()else(ah.position.y-bh.position.y)*1000.
 ck(mneg>=22.8 and mneg<=25.75,"actual paired temporarily raised 25mm art native gap control")
 m0.position=p0;m1.position=p1;await physics_frame;await physics_frame
 var placement_report={"bin_original_body_native_base_samples":bin_rows,"actual_raised_bin_negative_mm":bin_neg,"original_paired_marshfold_native_base_contacts":mrows,"actual_raised_paired_arc_negative_mm":mneg,"original_bin_and_both_pair_transforms_restored_to_exact_new_pose":true,"original_source_shapes_and_mesh_arrays_unchanged":true}
 var ent=room.get_node("ExistingFrontage/Context/WicklowEntry") as Node3D;var inner=room.get_node("InnerRoom") as Node3D
 ck(ent.global_transform==inner.global_transform,"exact existing entrance transform maps original room origin")
 ck(ent.get_node("OriginalOpenDoorFrame").scene_file_path.ends_with("/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn"),"exact original native open frame remains")
 var expect={"WindowToSideStreet":["A-WALL-007",Vector3(4,0,0),PI/2.],"InnerRearA":["A-INT-003",Vector3(0,0,-4),0.],"InnerRearB":["A-INT-003",Vector3(2,0,-4),0.],"InnerSideA":["A-INT-003",Vector3(0,0,0),PI/2.],"InnerSideB":["A-INT-003",Vector3(0,0,-2),PI/2.],"Rowan04":["A-FLOOR-001",Vector3(0,0,-4),0.],"Rowan02":["A-FLOOR-001",Vector3(0,0,-2),0.],"Rowan24":["A-FLOOR-001",Vector3(2,0,-4),0.],"Rowan22":["A-FLOOR-001",Vector3(2,0,-2),0.],"MerrinCeiling":["A-CEILING-002",Vector3(0,3,-4),0.],"ElsenOriginalWritingTable":["C-TABLE-005",Vector3(2.55,0,-3.32),0.],"IdraOriginalChair":["C-CHAIR-003",Vector3(2.57,0,-2.58),PI]}
 ck(inner.get_child_count()==12 and room.find_children("*","Camera3D",true,false).size()==2,"only twelve original inner nodes and exactly two original existing cameras")
 for k in expect:
  var n=inner.get_node_or_null(k)
  ck(n!=null and n.scene_file_path.contains(expect[k][0]) and n.position.is_equal_approx(expect[k][1]) and absf(n.rotation.y-expect[k][2])<.00001,"exact original archived room node and transform "+k)
 # Exact original 221 door rays and negative isolated fill in test layer only.
 var filled=StaticBody3D.new();filled.collision_layer=8;filled.collision_mask=0;var cs=CollisionShape3D.new();var shape=BoxShape3D.new();shape.size=Vector3(1.26,2.24,.016);cs.shape=shape;filled.add_child(cs);inner.add_child(filled);filled.position=Vector3(2.021,1.13,.05)
 await physics_frame;await physics_frame
 var holes=0;var blocked=0;var pane_front=0;var pane_back=0;var grade_sections=0
 for i in range(17):
  for k in range(13):
   var x=lerpf(1.448,2.594,i/16.);var y=lerpf(.18,2.177,k/12.)
   var a=inner.to_global(Vector3(x,y,.60));var b=inner.to_global(Vector3(x,y,-.41))
   holes+=int(hit_mask(room,a,b,1).is_empty());blocked+=int(not hit_mask(room,a,b,8).is_empty())
 ck(holes==221 and blocked==221,"all exact original doorway forward rays plus intentionally filled controls")
 for n in ["West","East"]:
  var lo=.956 if n=="West"else 2.713;var hi=1.332 if n=="West"else 3.023
  for i in range(9):
   for k in range(11):
    var x=lerpf(lo,hi,i/8.);var y=lerpf(.193,2.141,k/10.);var a=inner.to_global(Vector3(x,y,.55));var b=inner.to_global(Vector3(x,y,-.24))
    var h=hit_mask(room,a,b,1)
    if not h.is_empty() and h.collider==ent.get_node("Glass") and absf(inner.to_local(h.position).z-.0845)<.0018:pane_front+=1
    h=hit_mask(room,b,a,1)
    if not h.is_empty() and h.collider==ent.get_node("Glass") and absf(inner.to_local(h.position).z-.0785)<.0018:pane_back+=1
 ck(pane_front==198 and pane_back==198,"actual original 6mm fixed sidelights front/back")
 for i in range(27):
  var x=lerpf(1.46,2.54,i/26.);var ys=[]
  for z in [.492,.136,-.222]:
   var h=hit_mask(room,inner.to_global(Vector3(x,.25,z)),inner.to_global(Vector3(x,-.17,z)),1)
   if not h.is_empty():ys.append(inner.to_local(h.position).y)
  if ys.size()==3 and absf(ys[0])<.0003 and ys[1]>.007 and ys[1]<.02 and absf(ys[2])<.0003:grade_sections+=1
 ck(grade_sections==27,"actual exterior-to-threshold-to-Rowan receiving grade at original stations")
 filled.queue_free();await physics_frame
 var crossing_records=[]
 for outward in [false,true]:
  for x in [1.74,2.021,2.31]:
   var d=await crossing(room,inner,x,outward);ck(d["pass"],"actual transformed original six capsule crossing "+str(x)+" "+str(outward));crossing_records.append(d)
 # Shared actual floor and ceiling receiving bodies only; no wall or props as false ground.
 var floors=[inner.get_node("Rowan04"),inner.get_node("Rowan02"),inner.get_node("Rowan24"),inner.get_node("Rowan22")]
 var ceiling=inner.get_node("MerrinCeiling")
 var floor_ex=group_only(room,floors);var ceil_ex=group_only(room,[ceiling]);var seam_count=0;var room_contacts=[]
 for axis in [0,1]:
  for i in range(5):
   var v=.2+i*.9
   for off in [-.001,.001]:
    var p=Vector3(2.+off,.25,-v) if axis==0 else Vector3(v,.25,-2.+off)
    var h=hit(room,inner.to_global(p),inner.to_global(Vector3(p.x,-.17,p.z)),floor_ex)
    var ok=not h.is_empty() and absf(inner.to_local(h.position).y)<.0003;ck(ok,"actual original Rowan tile paired seam grade");seam_count+=int(ok)
 for nm in ["InnerRearA","InnerRearB","InnerSideA","InnerSideB"]:
  var m=inner.get_node(nm) as Node3D;var rows=[]
  for u in [.2,.7,1.3,1.8]:
   for v in [.04,.10]:
    var p=m.to_global(Vector3(u,0,v));var f=hit(room,p+Vector3(0,.25,0),p+Vector3(0,-.17,0),floor_ex)
    var c=hit(room,p+Vector3(0,2.8,0),p+Vector3(0,3.25,0),ceil_ex)
    var low=-999. if f.is_empty() else (f.position.y-p.y)*1000.;var high=-999. if c.is_empty() else (c.position.y-p.y-3.)*1000.
    ck(absf(low)<.3,"actual original interior partition floor proxy contact "+nm)
    ck(absf(high)<.3,"actual original interior partition ceiling proxy contact "+nm)
    rows.append({"local_core":[u,v],"floor_grade_delta_mm":low,"ceiling_base_delta_mm":high})
  room_contacts.append({"partition":nm,"native_core_contacts":rows})
 var open=0;var closed=0
 for xz in [Vector2(.02,0),Vector2(-.02,0),Vector2(0,.02),Vector2(0,-.02),Vector2(.10,0),Vector2(-.10,0),Vector2(0,.10),Vector2(0,-.10)]:
  var p=Vector3(2.+xz.x,2.9,-2.+xz.y);var h=hit(room,inner.to_global(p),inner.to_global(Vector3(p.x,3.23,p.z)),ceil_ex)
  if xz.length()<.025:open+=int(h.is_empty())
  else:closed+=int(not h.is_empty())
 ck(open==4 and closed==4,"original Merrin through-service aperture and solid controls retained")
 var side=inner.get_node("WindowToSideStreet");var north=room.get_node("ExistingFrontage/Context/RidgemereNorth")
 var side_ex=group_only(room,[side]);var north_ex=group_only(room,[north]);var corner=[]
 for y in [.2,.6,2.8]:
  for dz in [.005,.01]:
   var p=inner.to_global(Vector3(4.12,y,-dz));var s=point_hit(room,p,side_ex);var n=point_hit(room,p,north_ex)
   var positive=inner.to_global(Vector3(4.12,y,dz));var b=point_hit(room,positive,north_ex);var o=point_hit(room,positive,side_ex)
   var ok=s.size()>0 and n.is_empty() and b.size()>0 and o.is_empty()
   ck(ok,"actual original side return/front facade corner respective side occupancy, no overlap at 5/10mm")
   corner.append({"local_y":y,"local_signed_z_mm":dz*1000,"side_at_negative":s.size(),"north_at_negative":n.size(),"north_at_positive":b.size(),"side_at_positive":o.size(),"pass":ok})
 var before=side.position;side.position.z-=.025;await physics_frame;await physics_frame;var neg=0
 for y in [.2,.6,2.8]:
  var p=inner.to_global(Vector3(4.12,y,-.005));var bad=point_hit(room,p,side_ex);ck(bad.is_empty(),"real 25mm withdrawn side-return corner gap negative");neg+=int(bad.is_empty())
 side.position=before;await physics_frame;await physics_frame
 for y in [.2,.6,2.8]:ck(not point_hit(room,inner.to_global(Vector3(4.12,y,-.005)),side_ex).is_empty(),"exact restored side return")
 var inner_prop_grades=[]
 for nm in ["ElsenOriginalWritingTable","IdraOriginalChair"]:
  var n=inner.get_node(nm) as Node3D;var p=n.global_position;var h=hit(room,p+Vector3(0,.25,0),p+Vector3(0,-.17,0),floor_ex)
  var g=-999. if h.is_empty()else(h.position.y-p.y)*1000.;ck(absf(g)<.3,"actual original room prop grade pivot on original Rowan floor "+nm)
  inner_prop_grades.append({"prop":nm,"native_original_grade_to_pivot_mm":g})
 var room_report={"original_door_clear_forward":holes,"original_filled_negative":blocked,"original_sidelights_forward":pane_front,"original_sidelights_reverse":pane_back,"actual_exterior_threshold_Rowan_sections":grade_sections,"original_transformed_varying_capsule_traversals":crossing_records,"actual_original_Rowan_paired_native_seams":seam_count,"original_interior_partition_floor_ceiling_core_contacts":room_contacts,"actual_Merrin_service_hole_clear":open,"actual_Merrin_solid_controls":closed,"actual_side_return_north_facade_corners":corner,"actual_side_return_25mm_negative":neg,"actual_inner_prop_native_grade_pivots":inner_prop_grades,"external_foundation_and_roof_support":"NOT_VERIFIED, no exterior foundation or roof added; original side window wall sits outside original interior floor footprint as before. This is not a full closed structurally supported building."}
 # Actual original controller routes, without moving or hiding contextual props.
 var controllers=[]
 for x in [1.26,-2.0]:
  for d in [1.,-1.]:
   var p=load("res://player/relay_player.tscn").instantiate()
   p.local_input_enabled=false;room.add_child(p);p.position=Vector3(x,.25,2. if d>0 else -6.);await physics_frame
   for k in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var z0=p.position.z;var grounded=0;var walls=0
   for k in range(123):
    p.step_motion(1./60.,Vector2(0,d));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
   var delta=absf(p.position.z-z0);var valid=grounded==123 and walls==0 and delta>7.75 and absf(p.position.x-x)<.005
   ck(valid,"actual original controller unchanged on contextual fixture "+str(x)+" "+str(d)+" "+str(delta));controllers.append({"x":x,"direction":d,"ticks":123,"grounded":grounded,"wall_hits":walls,"advance_m":delta});p.free();await physics_frame
 var all_objects=[];var meshes={};var ids={};var mtls={};var cams={};var viewcounts={}
 for cam:Camera3D in room.find_children("*","Camera3D",true,false):
  cams[cam.name]={"transform":matrix(cam.global_transform),"vertical_fov":cam.fov,"near":cam.near,"far":cam.far}
  viewcounts[cam.name]=0
 for node:MeshInstance3D in room.find_children("*","MeshInstance3D",true,false):
  if not(node.mesh and node.is_visible_in_tree()):continue
  var m=node.mesh;var drawn:Array=[];var dists={};var center=node.global_transform*m.get_aabb().get_center()
  for cam:Camera3D in room.find_children("*","Camera3D",true,false):
   var d=cam.global_position.distance_to(center)
   if node.visibility_range_begin>0 and d<node.visibility_range_begin:continue
   if node.visibility_range_end>0 and d>=node.visibility_range_end:continue
   drawn.append(str(cam.name));dists[cam.name]=d;viewcounts[cam.name]+=1
  if drawn.is_empty():continue
  var labels=[]
  for s in m.get_surface_count():
   if m is ArrayMesh and m.surface_get_primitive_type(s)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var k=str(m.get_instance_id())+"/"+str(s);var id=""
   if ids.has(k):id=ids[k]
   else:
    id="native_%03d"%meshes.size();ids[k]=id;var a=m.surface_get_arrays(s)
    var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var n=a[Mesh.ARRAY_NORMAL] as PackedVector3Array;var t=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=a[Mesh.ARRAY_INDEX] as PackedInt32Array
    if idx.is_empty():idx.resize(v.size());for i in v.size():idx[i]=i
    store_bytes(dat+"/"+id+".xyz",v.to_byte_array());store_bytes(dat+"/"+id+".norm",n.to_byte_array());store_bytes(dat+"/"+id+".uv",t.to_byte_array());store_bytes(dat+"/"+id+".idx",idx.to_byte_array())
    if a[Mesh.ARRAY_COLOR]!=null:
     var colors=a[Mesh.ARRAY_COLOR] as PackedColorArray;store_bytes(dat+"/"+id+".col",colors.to_byte_array())
    meshes[id]={"resource":m.resource_path,"name":m.resource_name,"surface":s,"vertices":v.size(),"tris":idx.size()/3,"vertex_color":a[Mesh.ARRAY_COLOR]!=null,"actual_aabb":[ar3(m.get_aabb().position),ar3(m.get_aabb().size)]}
   var mat=node.get_active_material(s);var info=form(mat);var mh=JSON.stringify(info).sha256_text().left(16);mtls[mh]=info;labels.append([id,mh])
  var path=str(room.get_path_to(node));all_objects.append({"path":path,"world":matrix(node.global_transform),"selected_views":drawn,"range_m_from_camera":dists,"parts":labels,"context":path.begins_with("InnerRoom/")})
 var report={"status":"PASS" if failures.is_empty()else"HOLD","checks_passed":checks,"failures":failures,"native_engine":Engine.get_version_info().string,"exact_original_street_mesh_instances":stock_mesh,"exact_original_street_surfaces":stock_surfaces,"exact_original_street_collision_shapes":stock_shapes,"actual_original_room_receiving_portal_and_enclosure_gates":room_report,"actual_detached_placement_and_seat_gates":placement_report,"actual_original_controller_runs":controllers,"actual_visible_lod_placement_counts":viewcounts,"scope":"Exact original full prior frontage source arrays/collision plus actual reused transformed original inner room, doorway/floor/ceiling/side contacts and original routes. Actual CPU source arrays, no exterior foundation, roof, structural or GPU/performance approval."}
 var f=FileAccess.open(dat+"/native-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close()
 var out={"scope":"Actual Godot 4.8 loaded current detached scene native decoded source geometry, authored UV/color and material references, cameras and selected LOD; not native game pixels.","engine":Engine.get_version_info().string,"materials":mtls,"meshes":meshes,"objects":all_objects,"cameras":cams}
 var fo=FileAccess.open(dat+"/native-geometry-manifest.json",FileAccess.WRITE);fo.store_string(JSON.stringify(out,"  ")+"\n");fo.close()
 print("FRONTAGE_PLACEMENT_ALT_ACTUAL ",checks," failures ",failures," meshes ",meshes.size()," placements ",all_objects.size());quit(int(not failures.is_empty()))
