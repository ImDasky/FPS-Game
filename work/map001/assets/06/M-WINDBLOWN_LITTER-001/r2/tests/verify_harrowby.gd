extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func shot(space,a,b):
 var q=PhysicsRayQueryParameters3D.create(a,b);q.hit_from_inside=true
 var h=space.intersect_ray(q)
 return null if h.is_empty() else [ar(h.position),str(h.collider.name)]
func contacts(space,p,sz):
 var b=BoxShape3D.new();b.size=sz
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,p);q.margin=.00025
 return space.intersect_shape(q,32).size()
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args()
 var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 require(room.get_node("ActualPavement")!=null and room.get_node("PrimaryEntrance")!=null,"Exact original receiver")
 var space=root.world_3d.direct_space_state
 var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
 var rays=[];var before=[]
 for x in range(13):
  for y in range(17):rays.append([Vector3(1.24+.12*x,.25+.10*y,.65),Vector3(1.24+.12*x,.25+.10*y,-.71)])
 for x in range(25):
  for z in range(21):rays.append([Vector3(.1+.05*x,1.,.5+.05*z),Vector3(.1+.05*x,-.28,.5+.05*z)])
 for ray in rays:before.append(shot(space,ray[0],ray[1]))
 var s=load("res://harrowby/PF_URB_HarrowbyDecorativeLitter_001.tscn") as PackedScene
 var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b);b.position=Vector3(12.,12.,12.)
 var nodes=a.get_node("VisualPieces").get_children();var other=b.get_node("VisualPieces").get_children()
 require(nodes.size()==6 and other.size()==6,"Six actual native visual pieces")
 require(nodes[0].mesh==nodes[3].mesh and nodes[4].mesh==nodes[5].mesh and nodes[0].mesh!=nodes[4].mesh,"Two distinct actual shared closed shapes")
 require(nodes[0].mesh==other[0].mesh and nodes[4].mesh==other[4].mesh and nodes[0].material_override!=other[0].material_override,"Shared geometry across instances, independent material")
 require(nodes[0].mesh.get_faces().size()==660 and nodes[4].mesh.get_faces().size()==912,"Actual native per-role topology")
 require(not a.get_node("VisualPieces").visible and not b.get_node("VisualPieces").visible and not a.is_processing(),"Off by default")
 require(a.find_children("*","CollisionObject3D",true,false).size()==0 and a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"Pure visual only")
 var topo=[];var mesh_roles=[nodes[0].mesh,nodes[4].mesh]
 for mesh in mesh_roles:
  var arr=mesh.surface_get_arrays(0);var V=arr[Mesh.ARRAY_VERTEX] as PackedVector3Array;var N=arr[Mesh.ARRAY_NORMAL] as PackedVector3Array;var C=arr[Mesh.ARRAY_COLOR] as PackedColorArray;var UV=arr[Mesh.ARRAY_TEX_UV] as PackedVector2Array
  require(V.size()==N.size() and V.size()==C.size() and V.size()==UV.size(),"Actual full attribute arrays")
  var verts=[];var norms=[];var cols=[];var uvs=[]
  for i in range(V.size()):
   require(absf(N[i].length()-1.)<.0001,"Actual normal")
   verts.append(ar(V[i]));norms.append(ar(N[i]));cols.append([C[i].r,C[i].g,C[i].b,C[i].a]);uvs.append([UV[i].x,UV[i].y])
  topo.append({"vertices":verts,"normals":norms,"vertex_rgba":cols,"uv":uvs})
 var actual_maps=[]
 for k in [0,4]:
  var mat=nodes[k].material_override;var row={}
  for key in ["albedo_map","roughness_map"]:
   var t=mat.get_shader_parameter(key) as Texture2D
   require(t!=null and t.get_width()==256 and t.get_height()==256,"Actual native imported map is present")
   row[key]={"resource_path":t.resource_path,"width":t.get_width(),"height":t.get_height(),"actual_source_file_sha256":FileAccess.get_sha256(t.resource_path)}
  actual_maps.append(row)
 var mesh_triangles=0
 for n in nodes:
  mesh_triangles+=int(n.mesh.get_faces().size()/3.)
  require(n.cast_shadow==0 and n.gi_mode==0 and is_equal_approx(n.visibility_range_end,19.),"Bounded decorative render declaration")
 require(mesh_triangles==1488,"Actual native proxy total triangle count")
 a.play();require(a.get_node("VisualPieces").visible and not b.get_node("VisualPieces").visible and a.is_processing(),"Opt-in independent")
 await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+12,"Original scene physical content unchanged")
 var records=[];var gap=100.;var clearance=0;var live=0
 for frame in range(36):
  var t=float(frame)/35.;a.fixed_review_pose=t;var row=[]
  for k in range(nodes.size()):
   var n=nodes[k];var T=n.global_transform;var op=float(n.material_override.get_shader_parameter("piece_opacity"))
   require(T.origin.distance_to(a.position_at(k,t))<.000001,"Actual native original pose")
   require(op>=0. and op<=.9201 and absf(op-a.opacity_at(k,t))<.000001,"Actual per-piece bounded alpha")
   var v=n.material_override.get_shader_parameter("instance_tint")
   var lo=Vector3(100.,100.,100.);var hi=-lo
   for x in n.mesh.get_faces():
    var p=T*x;lo=lo.min(p);hi=hi.max(p)
   require(contacts(space,(lo+hi)*.5,hi-lo)==0,"Full actual rotated mesh clear of original receiver")
   for offset in [Vector2(lo.x,lo.z),Vector2(lo.x,hi.z),Vector2(hi.x,lo.z),Vector2(hi.x,hi.z),Vector2(T.origin.x,T.origin.z)]:
    var ground=shot(space,Vector3(offset.x,1.4,offset.y),Vector3(offset.x,-.28,offset.y))
    require(ground!=null and ground[1]=="WalkGrade","Actual original pavement hit at full mesh projected support")
    gap=minf(gap,lo.y-float(ground[0][1]));require(lo.y-float(ground[0][1])>.020,"Actual original physical clearance")
    clearance+=1
   if op>.001:live+=1
   row.append({"shape":0 if k<4 else 1,"world":[ar(T.basis.x),ar(T.basis.y),ar(T.basis.z),ar(T.origin)],"instance_tint":ar(v),"opacity":op})
  records.append({"phase":t,"native_mesh_instances":row})
 for k in range(nodes.size()):require(a.opacity_at(k,0.)==0. and a.opacity_at(k,1.)==0.,"Clear endpoints")
 for i in range(rays.size()):require(shot(space,rays[i][0],rays[i][1])==before[i],"Actual original physical probe unchanged")
 require(contacts(space,Vector3(.89,-.005,1.03),Vector3(.16,.11,.16))>0,"Actual shifted pavement negative")
 require(contacts(space,Vector3(.69,.42,.12),Vector3(.35,.62,.30))>0,"Actual shifted facade negative")
 a.reduce_motion=true;require(not a.get_node("VisualPieces").visible and not a.is_processing(),"Reduce motion")
 a.reduce_motion=false;require(a.get_node("VisualPieces").visible,"Restore")
 a.strength=0.;require(not a.get_node("VisualPieces").visible,"Zero strength")
 a.strength=1.;require(a.get_node("VisualPieces").visible,"Restore strength")
 a.fixed_review_pose=-1.;a.artist_duration_s=.30;a.play()
 var old_pos=nodes[0].position;await create_timer(.12).timeout
 require(nodes[0].position.distance_to(old_pos)>.001,"Actual live art motion on one-shot clock")
 await create_timer(.25).timeout;require(not a.get_node("VisualPieces").visible and not a.is_processing(),"Actual bounded one-shot expiry and no idle processing")
 dump(args[1],{"asset":"M-WINDBLOWN_LITTER-001","actual_native_mesh_roles":topo,"actual_native_motion":records,"actual_native_maps":actual_maps,"scope":"Actual native mesh/normal/color/UV and world transforms/opacity. Pure decorative artist keyframes; not GPU."})
 dump(args[0],{"asset":"M-WINDBLOWN_LITTER-001","checks":checks,"engine":Engine.get_version_info().string,"actual_native_shared_roles":2,"actual_native_texture_roles":4,"actual_native_mesh_nodes_per_enabled_instance":6,"actual_native_triangle_count_enabled":mesh_triangles,"actual_original_ground_clearance_checks":clearance,"min_actual_original_pavement_clearance_m":gap,"actual_original_door_queries_unchanged":221,"actual_original_ground_queries_unchanged":525,"actual_original_collision_shapes":orig_col,"actual_original_mesh_nodes":orig_mesh,"actual_native_fixed_phase_frames":36,"actual_visible_piece_frame_states":live,"actual_original_physical_negatives":2,"scope":"Actual native data and original physical receiver; no native GPU, measured frame rate, actual wind or physics, gameplay/lighting/damage/audio."})
 print("HARROWBY_NATIVE ",checks," actual min original clearance ",gap);quit(0)
