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
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,c);q.margin=.0003
 return space.intersect_shape(q,32).size()
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args()
 var room=Node3D.new();root.add_child(room)
 var wall=load("res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn").instantiate();wall.name="ExactWicklowWall";room.add_child(wall)
 var prop=load("res://Map001/Props/B-STREETLIGHT-003/revisions/r1_1/PF_BrookmereLaneWallFixture_R1_1.tscn").instantiate();prop.name="ExactBrookmerePassiveReceiver";room.add_child(prop);prop.position=Vector3(2.,2.69,.25)
 await physics_frame;await physics_frame
 require(prop.find_children("*","Light3D",true,false).is_empty(),"Actual original passive unlit stock fixture")
 var context_nodes=[wall.get_node("Near/SplayedOpeningShell"),wall.get_node("Near/RakedHeadstoneCourse"),wall.get_node("Near/SegmentedStoneDoorReveals")]
 for k in ["cast","zinc","seal","opal"]:context_nodes.append(prop.get_node("Near_"+k))
 var faces_summary=[];DirAccess.make_dir_recursive_absolute(args[3])
 for a in context_nodes:
  var w=PackedVector3Array()
  for v in a.mesh.get_faces():w.append(a.global_transform*v)
  require(w.size()>0 and w.size()%3==0,"Actual receiver triangle data captured")
  var f=FileAccess.open(args[3]+"/"+a.name+".xyz",FileAccess.WRITE);f.store_buffer(w.to_byte_array());f.close()
  faces_summary.append({"name":str(a.name),"triangles":int(w.size()/3),"raw_native_transformed_triangles_sha256":FileAccess.get_sha256(args[3]+"/"+a.name+".xyz"),"raw_source_world_meters":true})
 dump(args[3]+"/source-manifest.json",{"scope":"Actual original selected native Wicklow stock (three near surfaces matching prior camera) and genuine original Brookmere R1.1 visible receiver four near roles. No full-map claim.","files":faces_summary})
 var space=root.world_3d.direct_space_state
 var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size();var before=[];var rays=[]
 for ix in range(23):
  for iy in range(23):
   var x=1.76+ix*.022;var y=2.43+iy*.024
   rays.append([Vector3(x,y,1.2),Vector3(x,y,-.3)])
 for a in rays:before.append(shot(space,a[0],a[1]))
 var s=load(args[2])
 var p=s.instantiate();var p2=s.instantiate();room.add_child(p);room.add_child(p2);p.position=p.ATTACH_DATUM;p2.position=Vector3(12.,12.,12.)
 var nodes=p.get_node("Flecks").get_children();var other=p2.get_node("Flecks").get_children()
 require(nodes.size()==4 and other.size()==4,"Four purely decorative pin pieces")
 require(not p.get_node("Flecks").visible and not p.is_processing(),"Default stopped/off")
 require(p.find_children("*","CollisionObject3D",true,false).is_empty()and p.find_children("*","Light3D",true,false).is_empty()and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No physical interaction light or audio")
 require(p.find_children("*","GPUParticles3D",true,false).is_empty() and p.find_children("*","CollisionShape3D",true,false).is_empty(),"No secondary emitters or collision shapes")
 var triangle_count=0
 for k in range(nodes.size()):
  var n=nodes[k];var lentil=k in [1,3]
  require(n.mesh==(nodes[1].mesh if lentil else nodes[0].mesh) and n.mesh.get_faces().size()==(24 if lentil else 48) and n.cast_shadow==0 and n.gi_mode==0 and is_equal_approx(n.visibility_range_end,6.),"Actual shared closed artistic native mesh role")
  triangle_count+=int(n.mesh.get_faces().size()/3)
 require(triangle_count==48 and nodes[0].mesh!=nodes[1].mesh,"Actual two role total static geometry")
 require(nodes[0].mesh==other[0].mesh and nodes[0].material_override!=other[0].material_override,"Shared geometry and independent art material")
 p.play();require(p.get_node("Flecks").visible and p.is_processing()and not p2.get_node("Flecks").visible,"Independent opt-in")
 await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+8,"Unchanged original physical scene, only visual pieces")
 var max_live=0;var min_gap=100.;var count=0;var rows=[];var hit_names={}
 for i in range(48):
  var t=float(i)/47.;p.fixed_review_pose=t;var row=[]
  for k in range(nodes.size()):
   var n=nodes[k];var T=n.global_transform;var alpha=float(n.material_override.get_shader_parameter("art_alpha"));var rgb=n.material_override.get_shader_parameter("art_rgb")
   require(T.origin.distance_to(p.to_global(p.position_at(k,t)))<.000002 and absf(alpha-p.opacity_at(k,t))<.000002,"Actual native ornamental phase and opacity")
   require(alpha>=0. and alpha<=.801,"Bounded art alpha")
   var lo=Vector3(100.,100.,100.);var hi=-lo
   for v in n.mesh.get_faces():
    var g=T*v;lo=lo.min(g);hi=hi.max(g)
   require(lo.x>1.98 and lo.y>2.57 and lo.z>.28 and hi.x<2.13 and hi.y<2.73 and hi.z<.43,"Every actual mesh contained in original known-clear decorative envelope")
   require(contact(space,(lo+hi)*.5,hi-lo)==0,"Actual original clear full rotated native mesh")
   var floor=shot(space,Vector3(T.origin.x,T.origin.y,hi.z+.001),Vector3(T.origin.x,T.origin.y,-.3));require(floor!=null and lo.z-float(floor[0][2])>.001,"Actual original surface ray and front clearance")
   min_gap=minf(min_gap,lo.z-float(floor[0][2]));hit_names[floor[1]]=int(hit_names.get(floor[1],0))+1
   if alpha>.001:count+=1
   row.append({"world":[ar(T.basis.x),ar(T.basis.y),ar(T.basis.z),ar(T.origin)],"shape_role":1 if k in [1,3] else 0,"rgb":ar(rgb),"opacity":alpha,"source_index":k})
  var live=0
  for a in row:
   if a.opacity>.001:live+=1
  max_live=maxi(max_live,live);require(live<=2,"At most two decorative pin accents at once")
  rows.append({"phase":t,"native_mesh_instances":row})
 for k in range(nodes.size()):require(p.opacity_at(k,0.)==0. and p.opacity_at(k,1.)==0.,"Clear art endpoints")
 for i in range(rays.size()):require(before[i]==shot(space,rays[i][0],rays[i][1]),"Actual original wall backing collision query unchanged")
 for v in [Vector3(2.036,2.62,.265),Vector3(2.0,2.71,.255)]:
  require(contact(space,v,Vector3(.014,.017,.010))>0,"Intentional moved-back glint envelope intersects the original real fixture or wall")
 p.reduce_motion=true;require(not p.get_node("Flecks").visible and not p.is_processing(),"Reduce motion")
 p.reduce_motion=false;require(p.get_node("Flecks").visible,"Restore")
 p.strength=0.;require(not p.get_node("Flecks").visible,"Zero strength")
 p.strength=1.;require(p.get_node("Flecks").visible,"Restore")
 p.fixed_review_pose=-1.;p.visual_duration_s=.3;p.play();var old=nodes[0].position;await create_timer(.13).timeout
 require(nodes[0].position.distance_to(old)>.0001,"Actual local live visual clock transform")
 await create_timer(.25).timeout;require(not p.get_node("Flecks").visible and not p.is_processing(),"Actual one-shot stopped, no idle processing")
 var verts=[];var texuv=[]
 for n in [nodes[0],nodes[1]]:
  var vv=[];var uu=[]
  var A=n.mesh.surface_get_arrays(0);var V=A[Mesh.ARRAY_VERTEX] as PackedVector3Array;var U=A[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var Ix=A[Mesh.ARRAY_INDEX] as PackedInt32Array
  require(V.size()==U.size(),"Actual imported native UV attribute")
  if Ix.is_empty():
   for i in range(V.size()):vv.append(ar(V[i]));uu.append([U[i].x,U[i].y])
  else:
   for i in Ix:vv.append(ar(V[i]));uu.append([U[i].x,U[i].y])
  require(vv.size()==n.mesh.get_faces().size()and uu.size()==vv.size(),"Actual native triangle and UV witness")
  verts.append(vv);texuv.append(uu)
 dump(args[1],{"asset":"M-ELECTRICAL_SPARK-002","actual_native_closed_face_vertices_by_role":verts,"actual_native_face_uv_by_role":texuv,"actual_native_motion_frames":rows,"scope":"Actual native shared closed ornamental geometry and actual native transform and material capture, not GPU nor real fire process."})
 dump(args[0],{"asset":"M-ELECTRICAL_SPARK-002","checks":checks,"engine":Engine.get_version_info().string,"actual_original_physical_queries_unchanged":rays.size(),"actual_original_collision_shapes":orig_col,"actual_original_mesh_nodes":orig_mesh,"actual_original_physical_negatives":2,"actual_native_mesh_nodes_enabled":4,"maximum_simultaneously_visible_pieces":max_live,"actual_native_shared_closed_shape_roles":2,"actual_enabled_triangle_static_proxy":triangle_count,"actual_native_pose_frames":48,"actual_native_positive_piece_pose_states":count,"actual_full_native_mesh_fit_and_front_depth_queries":48*4,"actual_min_original_front_receiver_gap_m":min_gap,"actual_original_receiver_collider_roles":hit_names,"scope":"Actual original Wicklow wall and Brookmere passive wall fixture; no whole-map or movement claim; purely decorative, no actual fire/heat/light, native GPU or performance."})
 print("TARNWICK_NATIVE ",checks," min actual original wall/fixture gap ",min_gap," source ",hit_names);quit(0)
