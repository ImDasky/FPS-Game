extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func shot(space,a,b):
 var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b))
 return null if h.is_empty() else [ar(h.position),str(h.collider.name)]
func contact(space,c,sz):
 var b=BoxShape3D.new();b.size=sz
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,c);q.margin=.0001
 return space.intersect_shape(q,32).size()
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args()
 var room=load("res://PF_HolbeckEnclosedRoomFixture_003.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state
 var inert=room.get_node("Frame/Visual/InnerPull") as MeshInstance3D
 require(inert!=null and inert.mesh!=null,"Actual original inert window pull geometry")
 var F=inert.mesh.get_faces();var pull_lo=Vector3(100.,100.,100.);var pull_hi=-pull_lo
 var hit_pos=Vector3.ZERO;var best=100.;var source_ray=Vector3(.680,.636,-.35);var far=Vector3(.680,.636,.1);var support_count=0
 for k in range(0,F.size(),3):
  var a=inert.global_transform*F[k];var b=inert.global_transform*F[k+1];var c=inert.global_transform*F[k+2]
  pull_lo=pull_lo.min(a).min(b).min(c);pull_hi=pull_hi.max(a).max(b).max(c)
  var h=Geometry3D.segment_intersects_triangle(source_ray,far,a,b,c)
  if h!=null:
   support_count+=1
   if source_ray.distance_to(h)<best:best=source_ray.distance_to(h);hit_pos=h
 require(support_count>0 and absf(hit_pos.z-(-.1544))<.001,"Actual source ray hits true original inert metal pull")
 var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
 var before=[];var rays=[]
 for iy in range(23):
  for ix in range(23):
   var x=.05+ix*.05;var y=.08+iy*.053;rays.append([Vector3(x,y,.55),Vector3(x,y,-2.35)])
 for ix in range(13):
  for iz in range(19):
   var x=.02+ix*.075;var z=-.32-iz*.09;rays.append([Vector3(x,.95,z),Vector3(x,-1,z)])
 for q in rays:before.append(shot(space,q[0],q[1]))
 var s=load("res://ravensill/PF_URB_RavensillOrnamentalGlint_001.tscn")
 var p=s.instantiate();var p2=s.instantiate();room.add_child(p);room.add_child(p2);p2.position=Vector3(12.,12.,12.)
 var nodes=p.get_node("Glints").get_children();var other=p2.get_node("Glints").get_children()
 require(nodes.size()==7 and other.size()==7,"Seven actual native ornamental pieces")
 require(not p.get_node("Glints").visible and not p.is_processing(),"Default off no processing")
 require(p.find_children("*","CollisionObject3D",true,false).is_empty()and p.find_children("*","Light3D",true,false).is_empty()and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No interaction light or audio")
 require(nodes[0].mesh==nodes[5].mesh and nodes[1].mesh==nodes[6].mesh and nodes[0].mesh!=nodes[1].mesh,"Two shared closed compact native art geometry roles")
 var triangle_count=0
 for k in range(nodes.size()):
  var n=nodes[k];var core=(k==0 or k==5)
  require(n.mesh==(nodes[0].mesh if core else nodes[1].mesh) and n.mesh.get_faces().size()==(24 if core else 36) and n.cast_shadow==0 and n.gi_mode==0 and is_equal_approx(n.visibility_range_end,14.),"Actual native compact shape role and visual declaration")
  triangle_count+=int(n.mesh.get_faces().size()/3)
 require(triangle_count==76,"Actual enabled static triangle count")
 require(nodes[0].mesh==other[0].mesh and nodes[0].material_override!=other[0].material_override,"Shared mesh and independent local material")
 p.play();require(p.get_node("Glints").visible and p.is_processing() and not p2.get_node("Glints").visible,"Independent local opt in")
 await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+14,"Actual original host unchanged except visual pieces")
 var min_gap=100.;var count=0;var cap=0.;var rec=[]
 for i in range(36):
  var t=i/35.;p.fixed_review_pose=t;var row=[]
  for k in range(nodes.size()):
   var n=nodes[k];var T=n.global_transform;var alpha=float(n.material_override.get_shader_parameter("art_alpha"));var col=n.material_override.get_shader_parameter("art_rgb")
   require(T.origin.distance_to(p.position_at(k,t))<.000002 and absf(alpha-p.opacity_at(k,t))<.000002,"Actual native pose/alpha matches artistic profile")
   require(alpha>=0. and alpha<=.9901,"Bounded art aperture")
   var lo=Vector3(100.,100.,100.);var hi=-lo
   for v in n.mesh.get_faces():
    var g=T*v;lo=lo.min(g);hi=hi.max(g)
   require((pull_lo.z-hi.z)>.005,"Actual full geometry clears real inert pull bounds")
   require(contact(space,(lo+hi)*.5,hi-lo)==0,"Actual full visual mesh clears unchanged original receiver's collider")
   min_gap=minf(min_gap,pull_lo.z-hi.z);cap=maxf(alpha,cap)
   if alpha>.001:count+=1
   row.append({"world":[ar(T.basis.x),ar(T.basis.y),ar(T.basis.z),ar(T.origin)],"rgb":ar(col),"opacity":alpha,"source_index":k,"shape_role":0 if (k==0 or k==5) else 1})
  rec.append({"phase":t,"native_mesh_instances":row})
 for k in range(nodes.size()):require(p.opacity_at(k,0.)==0. and p.opacity_at(k,1.)==0.,"Exact visual endpoints off")
 for i in range(rays.size()):require(before[i]==shot(space,rays[i][0],rays[i][1]),"Original physical query unchanged")
 require(contact(space,Vector3(.60,.31,-.10),Vector3(.37,.60,.34))>0,"Actual original mullion negative")
 require(contact(space,Vector3(.03,.31,-.10),Vector3(.20,.54,.20))>0,"Actual original jamb negative")
 p.reduce_motion=true;require(not p.get_node("Glints").visible and not p.is_processing(),"Reduce motion")
 p.reduce_motion=false;require(p.get_node("Glints").visible,"Restore")
 p.strength=0.;require(not p.get_node("Glints").visible,"Zero strength")
 p.strength=1.;require(p.get_node("Glints").visible,"Restore")
 p.fixed_review_pose=-1.;p.visual_duration_s=.3;p.play();var old=nodes[0].position
 await create_timer(.13).timeout;require(nodes[0].position.distance_to(old)>.0001,"Actual live local one-shot motion")
 await create_timer(.25).timeout;require(not p.get_node("Glints").visible and not p.is_processing(),"Actual local one-shot expires and no idle processor")
 var verts=[]
 for n in [nodes[0],nodes[1]]:
  var vv=[]
  for v in n.mesh.get_faces():vv.append(ar(v))
  verts.append(vv)
 dump(args[1],{"asset":"M-ELECTRICAL_SPARK-001","actual_imported_native_face_vertices_by_role":verts,"actual_native_motion_frames":rec,"actual_inert_prop_mesh_path":str(inert.get_path()),"actual_inert_prop_bounding_min":ar(pull_lo),"actual_inert_prop_bounding_max":ar(pull_hi),"actual_registered_inert_prop_support_hit":ar(hit_pos),"scope":"Actual original inert window-pull prop geometry and native ornamental closed visual meshes, data only; no native GPU or actual electrical mechanism."})
 dump(args[0],{"asset":"M-ELECTRICAL_SPARK-001","checks":checks,"engine":Engine.get_version_info().string,"original_inert_prop_mesh_triangles":F.size()/3,"actual_original_inert_prop_ray_triangles_hit":support_count,"actual_original_inert_prop_anchor_hit":ar(hit_pos),"actual_original_collision_queries_unchanged":rays.size(),"actual_original_collision_shapes":orig_col,"actual_original_mesh_nodes":orig_mesh,"actual_original_jamb_mullion_negative":2,"actual_native_visual_meshes":7,"actual_native_enabled_triangle_static_proxy":76,"actual_native_shared_roles":2,"actual_native_phase_frames":36,"actual_native_positive_piece_pose_states":count,"actual_full_mesh_clearance_support_checks":36*7,"actual_min_full_mesh_clearance_from_inert_pull_z_m":min_gap,"max_actual_opacity":cap,"scope":"Actual optional Holbeck room original source and inert hardware geometry, purely fictional ornamental local art. Native data/physics only, no actual electrical, gameplay, light, physics, ignition effect, native GPU/performance."})
 print("RAVENSILL_NATIVE ",checks," actual inert anchor ",hit_pos," min gap ",min_gap);quit(0)
