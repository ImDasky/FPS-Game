extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func vec(a):return Vector3(a[0],a[1],a[2])
func shot(space,a,b):
 var q=PhysicsRayQueryParameters3D.create(a,b);q.hit_from_inside=true
 var h=space.intersect_ray(q)
 return null if h.is_empty() else [ar(h.position),str(h.collider.name)]
func contacts(space,p,sz):
 var b=BoxShape3D.new();b.size=sz
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,p);q.margin=.0003
 return space.intersect_shape(q,32).size()
func write_json(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var reg=JSON.parse_string(FileAccess.get_file_as_string("res://registration_r2b.json"))
 var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 require(room.get_node("ActualPavement")!=null and room.get_node("PrimaryEntrance")!=null,"Original actual source receiver")
 var space=root.world_3d.direct_space_state
 var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
 var rays=[];var baseline=[]
 for ix in range(13):
  for iy in range(17):
   rays.append([Vector3(1.24+.12*ix,.25+.10*iy,.65),Vector3(1.24+.12*ix,.25+.10*iy,-.71)])
 for ix in range(25):
  for iz in range(21):
   var x=.10+.05*ix;var z=.5+.05*iz
   rays.append([Vector3(x,1.,z),Vector3(x,-.28,z)])
 for q in rays:baseline.append(shot(space,q[0],q[1]))
 var p=load("res://mellor_r2b/PF_URB_MellorDecorativeSidewalkCloud_001_R2b.tscn").instantiate()
 room.add_child(p);p.position=vec(reg.pivot_xyz_m)
 var mesh:MeshInstance3D=p.get_node("DensityEnvelope")
 require(mesh.mesh is BoxMesh and mesh.mesh.size.is_equal_approx(vec(reg.proxy_size_m)),"Exact actual source proxy")
 require(not mesh.visible and not p.is_processing(),"Default off with no processing")
 require(mesh.cast_shadow==0 and mesh.gi_mode==0,"No cast shadow/GI")
 require(is_equal_approx(mesh.visibility_range_end,20.),"Bound distance")
 require(p.find_children("*","CollisionObject3D",true,false).size()==0 and p.find_children("*","Light3D",true,false).size()==0 and p.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"No interaction, collision, light or audio")
 require(contacts(space,mesh.global_position,mesh.mesh.size)==0,"Whole actual proxy clear")
 require(contacts(space,Vector3(mesh.global_position.x,-.01,mesh.global_position.z),mesh.mesh.size)>0,"Actual shifted ground negative")
 require(contacts(space,Vector3(.69,.42,.12),Vector3(.35,.62,.30))>0,"Actual shifted facade negative")
 p.play();await physics_frame
 require(mesh.visible and p.is_processing(),"Opt-in visual state")
 var mat=mesh.material_override
 require(mat.shader.code.contains("SIGN[18]") and mat.shader.code.contains("positive*(1.-.68*pocket_response)") and reg.fields.size()==18,"Actual native source 18 sculpted art shapes")
 var accents=reg.fields.filter(func(f):return f.role=="connected-accent").size();var pockets=reg.fields.filter(func(f):return f.sign<0).size()
 require(accents==5 and pockets==4,"Actual art source registry connected accents and coverage pockets")
 require(is_equal_approx(float(mat.get_shader_parameter("visual_strength")),3.0),"Strength")
 require(is_equal_approx(float(mat.get_shader_parameter("opacity_cap")),.42),"Cap")
 p.fixed_review_pose=.375;require(is_equal_approx(float(mat.get_shader_parameter("art_pose")),.375)and not p.is_processing(),"Deterministic art review independent of live clock")
 p.fixed_review_pose=0.;require(is_equal_approx(float(mat.get_shader_parameter("art_pose")),0.),"Pose zero")
 p.fixed_review_pose=1.;require(is_equal_approx(float(mat.get_shader_parameter("art_pose")),1.),"Pose end")
 p.fixed_review_pose=.375
 p.reduce_motion=true;require(not mesh.visible and not p.is_processing(),"Reduced motion disables")
 p.reduce_motion=false;require(mesh.visible,"Restore")
 p.visual_strength=0.;require(not mesh.visible,"Zero strength")
 p.visual_strength=3.0;require(mesh.visible,"Restore strength")
 p.opacity_cap=0.;require(not mesh.visible,"Zero opacity")
 p.opacity_cap=.42;require(mesh.visible,"Restore cap")
 await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+1,"Original physical host unchanged except one visual")
 for i in range(rays.size()):require(shot(space,rays[i][0],rays[i][1])==baseline[i],"Original physical query unchanged")
 var minv=mesh.position-mesh.mesh.size*.5;var maxv=mesh.position+mesh.mesh.size*.5
 var min_actual_gap=100.;var min_support=Vector3(10,10,10);var max_support=Vector3(-10,-10,-10);var ground_samples=0
 for f in reg.fields:
  for k in range(121):
   var t=k/120.;var e=smoothstep(0.,.77,t);var w=TAU*(.76*t+float(f.seed))
   var cen=vec(f.start).lerp(vec(f.end),e)+Vector3(.017*sin(w),.016*cos(w+.4),.019*sin(w+.8))*sin(PI*t)
   var rad=vec(f.r0).lerp(vec(f.r1),e)
   var extent=rad+Vector3(.095*abs(sin(w))*rad.y,0.,.075*abs(cos(w))*rad.y)
   var lo=cen-extent;var hi=cen+extent;min_support=min_support.min(lo);max_support=max_support.max(hi)
   require(lo.x>minv.x and lo.y>minv.y and lo.z>minv.z and hi.x<maxv.x and hi.y<maxv.y and hi.z<maxv.z,"Full bounded artistic lobe, every pose")
   for offset in [Vector2.ZERO,Vector2(extent.x,0),Vector2(-extent.x,0),Vector2(0,extent.z),Vector2(0,-extent.z)]:
    var x=p.position.x+cen.x+offset.x;var z=p.position.z+cen.z+offset.y
    var ground=shot(space,Vector3(x,.95,z),Vector3(x,-.28,z))
    require(ground!=null and ground[1]=="WalkGrade","Actual original physical sidewalk hit")
    var gap=lo.y-float(ground[0][1]);min_actual_gap=min(min_actual_gap,gap)
    require(gap>.016,"Actual original pavement clearance at registered full support")
    ground_samples+=1
 var p2=load("res://mellor_r2b/PF_URB_MellorDecorativeSidewalkCloud_001_R2b.tscn").instantiate()
 room.add_child(p2);require(p2.get_node("DensityEnvelope").material_override!=mat,"Per-instance material independence")
 p.fixed_review_pose=-1.;p.artist_duration_s=.1;p.play();await create_timer(.19).timeout
 require(not mesh.visible and not p.is_processing(),"Actual one-shot art expires locally, no continued processing")
 var arr=mesh.mesh.get_mesh_arrays();var V=arr[Mesh.ARRAY_VERTEX] as PackedVector3Array;var ids=arr[Mesh.ARRAY_INDEX] as PackedInt32Array;var verts=[]
 for v in V:verts.append(ar(mesh.global_transform*v))
 write_json(args[1],{"asset":"M-DESTRUCTION_DUST-001","revision":"R2b","actual_native_proxy_vertices":verts,"actual_native_proxy_indices":Array(ids),"actual_native_world_center":ar(mesh.global_position),"actual_source_shader_resource":mat.shader.resource_path,"actual_native_proxy_size_m":ar(mesh.mesh.size),"scope":"Actual native BoxMesh and uniform control data; purely decorative visual, not actual GPU pixels."})
 var result={"asset":"M-DESTRUCTION_DUST-001","revision":"R2b","engine":Engine.get_version_info().string,"checks":checks,"actual_original_door_queries_unchanged":221,"actual_original_ground_queries_unchanged":525,"actual_original_host_collision_shapes":orig_col,"actual_original_host_mesh_nodes":orig_mesh,"actual_ground_clearance_samples":ground_samples,"actual_min_original_ground_gap_m":min_actual_gap,"actual_supported_phase_checks":reg.fields.size()*121,"actual_support_min_local_m":ar(min_support),"actual_support_max_local_m":ar(max_support),"actual_proxy_clear":true,"actual_decorative_fields":reg.fields.size(),"actual_connected_accents":accents,"actual_art_negative_pockets":pockets,"actual_shifted_ground_facade_negatives":2,"scope":"Exact original Wicklow native physical source; purely decorative one-shot local art, no actual destruction system or real-world process. Dummy renderer native data/physics only; no GPU pixel/performance."}
 write_json(args[0],result);print("MELLOR_R2B_NATIVE ",JSON.stringify(result));quit(0)
