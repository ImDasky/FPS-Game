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
 var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 require(room.has_node("ActualPavement") and room.has_node("MerrinCeiling"),"Exact actual original room fixture")
 var space=root.world_3d.direct_space_state
 var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size();var before=[];var rays=[]
 for ix in range(25):
  for iz in range(25):
   var x=.60+ix*.058;var z=-3.75+iz*.053
   rays.append([Vector3(x,2.8,z),Vector3(x,-.45,z)])
 for a in rays:before.append(shot(space,a[0],a[1]))
 var s=load(args[2])
 var p=s.instantiate();var p2=s.instantiate();room.add_child(p);room.add_child(p2);p.position=p.ATTACH_DATUM;p2.position=Vector3(12.,12.,12.)
 var nodes=p.get_node("Flecks").get_children();var other=p2.get_node("Flecks").get_children()
 require(nodes.size()==5 and other.size()==5,"Five purely decorative mineral flakes")
 require(not p.get_node("Flecks").visible and not p.is_processing(),"Default stopped/off")
 require(p.find_children("*","CollisionObject3D",true,false).is_empty()and p.find_children("*","Light3D",true,false).is_empty()and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No physical interaction light or audio")
 require(p.find_children("*","GPUParticles3D",true,false).is_empty() and p.find_children("*","CollisionShape3D",true,false).is_empty(),"No secondary emitters or collision shapes")
 var binds={}
 for k in ["plaster_base","plaster_rough","plaster_normal"]:
  var tex=nodes[0].material_override.get_shader_parameter(k)
  require(tex is Texture2D and tex.get_width()==2048 and tex.get_height()==2048,"Actual original registered material channel")
  binds[k]={"path":tex.resource_path,"sha256":FileAccess.get_sha256(tex.resource_path),"native_width":tex.get_width(),"native_height":tex.get_height()}
 var triangle_count=0
 for k in range(nodes.size()):
  var n=nodes[k];var lentil=k in [1,3]
  require(n.mesh==(nodes[1].mesh if lentil else nodes[0].mesh) and n.mesh.get_faces().size()==(108 if lentil else 126) and n.cast_shadow==0 and n.gi_mode==0 and is_equal_approx(n.visibility_range_end,6.),"Actual shared closed artistic native mesh role")
  triangle_count+=int(n.mesh.get_faces().size()/3)
 require(triangle_count==198 and nodes[0].mesh!=nodes[1].mesh,"Actual two role total static geometry")
 require(nodes[0].mesh==other[0].mesh and nodes[0].material_override!=other[0].material_override,"Shared geometry and independent art material")
 p.play();require(p.get_node("Flecks").visible and p.is_processing()and not p2.get_node("Flecks").visible,"Independent opt-in")
 await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+10,"Unchanged original physical scene, only visual pieces")
 var max_live=0;var min_gap=100.;var count=0;var rows=[];var hit_names={}
 for i in range(48):
  var t=float(i)/47.;p.fixed_review_pose=t;var row=[]
  for k in range(nodes.size()):
   var n=nodes[k];var T=n.global_transform;var alpha=float(n.material_override.get_shader_parameter("art_alpha"));var rgb=n.material_override.get_shader_parameter("art_rgb")
   require(T.origin.distance_to(p.to_global(p.position_at(k,t)))<.000002 and absf(alpha-p.opacity_at(k,t))<.000002,"Actual native ornamental phase and opacity")
   require(alpha>=0. and alpha<=.921,"Bounded art alpha")
   var lo=Vector3(100.,100.,100.);var hi=-lo
   for v in n.mesh.get_faces():
    var g=T*v;lo=lo.min(g);hi=hi.max(g)
   require(lo.x>.86 and lo.y>1.28 and lo.z>-3.5 and hi.x<1.73 and hi.y<2.28 and hi.z<-3.10,"Every actual mesh contained in original known-clear decorative envelope")
   require(contact(space,(lo+hi)*.5,hi-lo)==0,"Actual original clear full rotated native mesh")
   var floor=shot(space,T.origin,Vector3(T.origin.x,-.3,T.origin.z));require(floor!=null and lo.y-float(floor[0][1])>.12,"Complete original living-space ground clearance")
   min_gap=minf(min_gap,lo.y-float(floor[0][1]));hit_names[floor[1]]=int(hit_names.get(floor[1],0))+1
   if alpha>.001:count+=1
   row.append({"world":[ar(T.basis.x),ar(T.basis.y),ar(T.basis.z),ar(T.origin)],"shape_role":1 if k in [1,3] else 0,"rgb":ar(rgb),"opacity":alpha,"source_index":k})
  var live=0
  for a in row:
   if a.opacity>.001:live+=1
  max_live=maxi(max_live,live);require(live<=3,"At most three decorative flakes at once")
  rows.append({"phase":t,"native_mesh_instances":row})
 for k in range(nodes.size()):require(p.opacity_at(k,0.)==0. and p.opacity_at(k,1.)==0.,"Clear art endpoints")
 for i in range(rays.size()):require(before[i]==shot(space,rays[i][0],rays[i][1]),"Actual original wall backing collision query unchanged")
 for v in [Vector3(.94,1.50,-3.23),Vector3(1.25,1.68,-3.38)]:
  var G=shot(space,v,Vector3(v.x,-.3,v.z));require(G!=null,"Original grounded ray")
  require(contact(space,Vector3(v.x,float(G[0][1]),v.z),Vector3(.017,.035,.017))>0,"Intentional lowered original receiver negative")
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
 dump(args[1],{"asset":"M-FALLING_DEBRIS-001","actual_native_closed_face_vertices_by_role":verts,"actual_native_face_uv_by_role":texuv,"actual_native_motion_frames":rows,"scope":"Actual native shared closed decorative mineral art geometry and actual native transform and material capture, not GPU nor real fire process."})
 dump(args[0],{"asset":"M-FALLING_DEBRIS-001","checks":checks,"engine":Engine.get_version_info().string,"actual_original_physical_queries_unchanged":rays.size(),"actual_original_collision_shapes":orig_col,"actual_original_mesh_nodes":orig_mesh,"actual_original_physical_negatives":2,"actual_native_mesh_nodes_enabled":5,"maximum_simultaneously_visible_pieces":max_live,"actual_native_shared_closed_shape_roles":2,"actual_enabled_triangle_static_proxy":triangle_count,"actual_native_pose_frames":48,"actual_native_positive_piece_pose_states":count,"actual_native_full_mesh_fit_and_ground_rays":48*5,"actual_min_full_mesh_ground_clearance_m":min_gap,"actual_original_receiver_collider_roles":hit_names,"exact_actual_native_material_source_bindings":binds,"scope":"Original Wicklow interior alcove; no whole-map or movement claim; purely decorative, no actual fire/heat/light, native GPU or performance."})
 print("ASHBROOK_NATIVE ",checks," min actual original wall/fixture gap ",min_gap," source ",hit_names);quit(0)
