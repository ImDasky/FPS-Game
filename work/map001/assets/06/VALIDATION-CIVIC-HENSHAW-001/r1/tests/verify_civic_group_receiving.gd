extends SceneTree
var checks=0
func req(c:bool,m:String):
 if not c:push_error(m);quit(2);assert(c,m)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func shot(s,A,B):
 var q=s.intersect_ray(PhysicsRayQueryParameters3D.create(A,B))
 return null if q.is_empty()else [ar(q.position),str(q.collider.name)]
func all_mesh(root_node:Node):
 var out=[]
 if root_node is MeshInstance3D:out.append(root_node)
 out.append_array(root_node.find_children("*","MeshInstance3D",true,false));return out
func native_faces(nodes):
 var F=PackedVector3Array()
 for m in nodes:
  if not m.mesh:continue
  var T=m.global_transform
  for v in m.mesh.get_faces():F.append(T*v)
 return F
func hit_visual(F,A,B,use_min=false):
 var val=100. if use_min else -100.;var hit=false
 for i in range(0,F.size(),3):
  var t=Geometry3D.segment_intersects_triangle(A,B,F[i],F[i+1],F[i+2])
  if t==null:continue
  hit=true;val=minf(val,t.y)if use_min else maxf(val,t.y)
 return val if hit else null
func capsule(s,pos,root_node):
 var c=CapsuleShape3D.new();c.radius=.30;c.height=1.70
 var q=PhysicsShapeQueryParameters3D.new();q.shape=c;q.transform=Transform3D(Basis.IDENTITY,pos);q.margin=.0001
 var a=[]
 for v in s.intersect_shape(q,32):a.append(str(root_node.get_path_to(v.collider)))
 a.sort();return a
func bounds(F):
 var lo=Vector3(1000,1000,1000);var hi=-lo
 for v in F:lo=lo.min(v);hi=hi.max(v)
 return AABB(lo,hi-lo)
func dump(p,val):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var source=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn");var room=source.instantiate();root.add_child(room);await physics_frame;await physics_frame
 var walk=room.get_node("RightFootway0");req(walk.global_position.is_equal_approx(Vector3(4.,0.,-8.)),"Exact existing original 4m receiver's attachment datum")
 var original_grade=walk.get_node("WalkGrade/Grade") as CollisionShape3D;req(original_grade.shape is BoxShape3D and original_grade.shape.size.is_equal_approx(Vector3(1.8,.13,4.0)),"Exact original footway grade")
 var original_vis=native_faces(all_mesh(walk.get_node("Near")));req(original_vis.size()>1200,"Original native stock actual visible mesh faces")
 var space=root.world_3d.direct_space_state;var num_col=room.find_children("*","CollisionShape3D",true,false).size();var num_mesh=room.find_children("*","MeshInstance3D",true,false).size();var rays=[];var before=[];var path_samples=[];var before_caps=[]
 for ix in range(21):
  for iz in range(37):
   var x=4.36+ix*.03;var z=-8.17-iz*.10;rays.append([Vector3(x,1.,z),Vector3(x,-.4,z)])
 for r in rays:before.append(shot(space,r[0],r[1]))
 for x in [4.52,4.65,4.78]:
  for i in range(35):
   var z=-8.31-i*.099;var c=Vector3(x,.1+.85+.003,z);path_samples.append(c);before_caps.append(capsule(space,c,room))
 var materials=JSON.parse_string(FileAccess.get_file_as_string(args[2]))["files"]
 var grp=load(args[1]).instantiate();room.add_child(grp);grp.position=walk.global_position;await physics_frame;await physics_frame
 req(grp.get_child_count()==2 and grp.get_node("CanalWalkMarker")!=null and grp.get_node("BranwickBin")!=null,"Actual detached native two-source accessory group")
 var meshes_added=grp.find_children("*","MeshInstance3D",true,false).size();var shapes_added=grp.find_children("*","CollisionShape3D",true,false).size()
 req(meshes_added==18 and shapes_added>0,"Existing original near/far props and source colliders present")
 req(room.find_children("*","MeshInstance3D",true,false).size()==num_mesh+meshes_added and room.find_children("*","CollisionShape3D",true,false).size()==num_col+shapes_added,"No original receiver geometry mutation")
 req(grp.find_children("*","CharacterBody3D",true,false).is_empty()and grp.find_children("*","Light3D",true,false).is_empty()and grp.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"Pure environment static receiving group")
 var material_data={};var native_boxes={};var fit_summ=[];var min_visual_gap=100.;var max_visual_gap=-100.;var prop_meshes={}
 for n in [grp.get_node("CanalWalkMarker"),grp.get_node("BranwickBin")]:
  var near=[];var source_faces=0;var texture_count=0
  for m in n.find_children("*","MeshInstance3D",true,false):
   req(m.mesh!=null and m.mesh.get_faces().size()>0,"Actual native existing source mesh import")
   var k=m.mesh.resource_path.trim_prefix("res://")
   req(materials.has(k) and FileAccess.get_sha256(m.mesh.resource_path)==materials[k].sha256,"Exact registered original OBJ body")
   if String(m.name).begins_with("Near"):near.append(m);source_faces+=int(m.mesh.get_faces().size()/3)
   var mg=m.get_active_material(0) as StandardMaterial3D
   req(mg!=null,"Original actual PBR resource")
   for tex in [mg.albedo_texture,mg.roughness_texture,mg.normal_texture,mg.metallic_texture]:
    if not tex:continue
    var x=tex.resource_path.trim_prefix("res://")
    req(materials.has(x) and FileAccess.get_sha256(tex.resource_path)==materials[x].sha256,"Actual exact prior texture source body")
    material_data[x]={"sha256":materials[x].sha256,"width":tex.get_width(),"height":tex.get_height()};texture_count+=1
  var f=native_faces(near);var bb=bounds(f);native_boxes[str(n.name)]={"min":ar(bb.position),"max":ar(bb.end),"actual_near_triangles":source_faces}
  req(bb.position.y>.095 and bb.position.y<.105 and bb.position.x>5.16 and bb.end.x<5.75 and bb.position.z>-12. and bb.end.z<-8.,"Actual source shape stays on original grade/outer-edge receiving envelope")
  prop_meshes[n.name]=f
  var X=[-.085,0.,.085] if n.name=="CanalWalkMarker"else[-.11,0.,.11]
  var Z=[-.07,0.,.07]if n.name=="CanalWalkMarker"else[-.10,0.,.10]
  for dx in X:
   for dz in Z:
    var x=n.global_position.x+float(dx);var z=n.global_position.z+float(dz)
    var ref=hit_visual(original_vis,Vector3(x,.38,z),Vector3(x,-.22,z))
    var seat=hit_visual(f,Vector3(x,-.06,z),Vector3(x,.15,z),true)
    req(ref!=null and seat!=null,"Actual true native stock surface and true modeled foot underside")
    if ref==null or seat==null:return
    var gap=seat-ref;min_visual_gap=minf(min_visual_gap,gap);max_visual_gap=maxf(max_visual_gap,gap)
    req(absf(gap)<.0030,"Actual source visual surface/foot seat within 3 mm")
    # Original exact native group's floor grade from adjoining ray/proxy is unchanged; actual visual seat is separately checked above.
    fit_summ.append({"asset":str(n.name),"at_m":[x,z],"original_surface_y_m":ref,"actual_foot_underside_y_m":seat,"visual_seat_gap_m":gap})
 var a=native_boxes["CanalWalkMarker"];var b=native_boxes["BranwickBin"]
 var mutual_gap=float(b["min"][2])-float(a["max"][2]);req(mutual_gap>.9,"Actual whole visible props separated longitudinally in group")
 for i in range(rays.size()):req(before[i]==shot(space,rays[i][0],rays[i][1]),"Original footway physical rays preserved in retained walking strip")
 for i in range(path_samples.size()):
  var after=capsule(space,path_samples[i],room);req(after==before_caps[i],"Actual diagnostic capsule clearance identical along retained walking strip")
 # Actual original static prop collider negatives must be detectable.
 for n in [grp.get_node("CanalWalkMarker"),grp.get_node("BranwickBin")]:
  var test=Vector3(n.global_position.x,.95,n.global_position.z);var results=capsule(space,test,room);var found=false
  for name in results:
   if name.contains(str(n.name)):found=true
  req(found,"Intentional proxy overlap negative hits existing original static prop")
 var marker=grp.get_node("CanalWalkMarker");var start=marker.global_position;marker.position.y+=.025;await physics_frame
 var f2=[]
 for m in marker.find_children("*","MeshInstance3D",true,false):
  if String(m.name).begins_with("Near"):f2.append(m)
 var low=hit_visual(native_faces(f2),start+Vector3(0,-.14,0),start+Vector3(0,.11,0),true);var ground=hit_visual(original_vis,start+Vector3(0,.3,0),start+Vector3(0,-.2,0))
 req(low!=null and ground!=null and absf(low-ground-.025)<.003,"Intentional physical-grade lift negative")
 marker.position.y-=.025;await physics_frame
 req(marker.global_position.is_equal_approx(start),"Original registered diagnostic placement restored")
 dump(args[0],{"fixture":"VALIDATION-CIVIC-HENSHAW-001","engine":Engine.get_version_info().string,"checks":checks,"scope":"Detached reusable original source accessory grouping diagnostic receiver fit only; no new baseline, live map, gameplay, route balance or hardware graphics performance approval.","original_receiver_meshes":num_mesh,"original_receiver_collision_shapes":num_col,"actual_original_accessory_mesh_nodes":meshes_added,"actual_original_accessory_collision_shapes":shapes_added,"exact_native_material_binding_source_files":material_data,"actual_near_mesh_world_bounds":native_boxes,"actual_component_gap_z_m":mutual_gap,"exact_actual_grade_support_samples":fit_summ,"min_visual_seat_gap_m":min_visual_gap,"max_visual_seat_gap_m":max_visual_gap,"original_walkstrip_rays_unchanged":rays.size(),"actual_isolated_walkstrip_capsule_positions_unchanged":path_samples.size(),"actual_deliberate_prop_collision_negative_count":2,"actual_grade_lift_control_gap_m":low-ground})
 print("CIVIC_RECEIVER ",checks," native; source grade minmax gap ",min_visual_gap," ",max_visual_gap," actual clear strip probes ",path_samples.size());quit(0)
