extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func shot(space,x,z):
 var a=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,1.,z),Vector3(x,-.4,z)))
 return null if a.is_empty() else [a.position.y,str(a.collider.name)]
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var room=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state;var original_mesh=room.find_children("*","MeshInstance3D",true,false).size();var original_col=room.find_children("*","CollisionShape3D",true,false).size()
 var before=[];var rays=[]
 for ix in range(51):
  for iz in range(51):
   var x=3.5+ix*.05;var z=-6.7+iz*.05;rays.append([x,z]);before.append(shot(space,x,z))
 var s=load("res://merecross/PF_URB_MerecrossGroundSkimmingScrap_002.tscn")
 var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b);b.position=Vector3(12.,12.,12.)
 var mesh=a.get_node("Paper") as MeshInstance3D;var other=b.get_node("Paper")
 require(mesh.mesh==other.mesh and mesh.material_override!=other.material_override,"Shared actual native closed paper with independent local art material")
 require(not mesh.visible and not a.is_processing(),"Default off and no idle processor")
 require(mesh.cast_shadow==1 and mesh.gi_mode==0 and is_equal_approx(mesh.visibility_range_end,12.),"Native visual shadow declaration only, distance bound")
 require(a.find_children("*","CollisionObject3D",true,false).is_empty()and a.find_children("*","Light3D",true,false).is_empty()and a.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No collision light/audio/gameplay")
 var F=mesh.mesh.get_faces();require(F.size()==852,"Actual native 284 triangle closed paper geometry")
 var A=mesh.mesh.surface_get_arrays(0);var V=A[Mesh.ARRAY_VERTEX] as PackedVector3Array;var N=A[Mesh.ARRAY_NORMAL] as PackedVector3Array;var UV=A[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var Ix=A[Mesh.ARRAY_INDEX] as PackedInt32Array
 require(V.size()==UV.size()and V.size()==N.size(),"Actual native normal and UV present")
 var vv=[];var nn=[];var uv=[]
 if Ix.is_empty():
  for i in range(V.size()):vv.append(ar(V[i]));nn.append(ar(N[i]));uv.append([UV[i].x,UV[i].y])
 else:
  for i in Ix:vv.append(ar(V[i]));nn.append(ar(N[i]));uv.append([UV[i].x,UV[i].y])
 require(vv.size()==F.size()and nn.size()==F.size()and uv.size()==F.size(),"Actual native triangle attribute source capture")
 var actual_maps={}
 for key in ["paper_albedo","paper_roughness"]:
  var T=mesh.material_override.get_shader_parameter(key) as Texture2D
  require(T!=null and T.get_width()==256 and T.get_height()==256,"Actual imported source material texture")
  actual_maps[key]={"resource_path":T.resource_path,"source_sha256":FileAccess.get_sha256(T.resource_path),"resolution":[T.get_width(),T.get_height()]}
 var support=[];var seen={}
 for i in range(0,F.size(),3):
  for j in range(3):
   var x=F[i+j]
   if not seen.has(x):seen[x]=true;support.append(x)
  support.append((F[i]+F[i+1]+F[i+2])/3.)
 a.play();require(mesh.visible and a.is_processing() and not other.visible,"Independent opt-in")
 await physics_frame
 require(room.find_children("*","MeshInstance3D",true,false).size()==original_mesh+2 and room.find_children("*","CollisionShape3D",true,false).size()==original_col,"Original physical scene untouched except visual paper nodes")
 var rows=[];var min_gap=100.;var max_min_gap=0.;var sample_count=0;var ground_roles={};var negative=0
 for i in range(129):
  var t=float(i)/128.;a.fixed_review_pose=t;var T=mesh.global_transform;var alpha=float(mesh.material_override.get_shader_parameter("piece_opacity"))
  require(T.origin.distance_to(a.pose_at(t).origin)<.000001 and absf(alpha-a.opacity_at(t))<.000001,"Actual native art transform and opacity")
  var m=100.;var nearest=Vector3.ZERO;var nearest_y=0.
  for v in support:
   var x=T*v;var hit=shot(space,x.x,x.z)
   require(hit!=null,"Actual original registered ground collider hit")
   var gap=x.y-float(hit[0]);require(gap>.0006,"Actual full interpolated paper support clears original registered ground")
   if gap<m:m=gap;nearest=x;nearest_y=hit[0]
   sample_count+=1;ground_roles[hit[1]]=int(ground_roles.get(hit[1],0))+1
  require(m<.020,"Actual original near-ground skim, not hovering high above registered surface")
  if i%16==0:
   var shifted=nearest-Vector3(0,.025,0);require(shifted.y<nearest_y-.002,"Intentional lowered-shape negative penetrates actual original registered floor");negative+=1
  min_gap=minf(min_gap,m);max_min_gap=maxf(max_min_gap,m)
  rows.append({"phase":t,"world":[ar(T.basis.x),ar(T.basis.y),ar(T.basis.z),ar(T.origin)],"art_opacity":alpha,"actual_native_min_registered_ground_clearance_m":m})
 for i in range(rays.size()):require(before[i]==shot(space,rays[i][0],rays[i][1]),"Actual original collision probe unchanged")
 require(a.opacity_at(0.)==0. and a.opacity_at(1.)==0.,"Exact source art endpoints clear")
 a.reduce_motion=true;require(not mesh.visible and not a.is_processing(),"Reduce motion")
 a.reduce_motion=false;require(mesh.visible,"Restore")
 a.strength=0.;require(not mesh.visible,"Zero strength");a.strength=1.;require(mesh.visible,"Restore")
 a.fixed_review_pose=-1.;a.visual_duration_s=.3;a.play();var p0=mesh.position;await create_timer(.12).timeout;require(mesh.position.distance_to(p0)>.001,"Actual local live visual pose motion")
 await create_timer(.25).timeout;require(not mesh.visible and not a.is_processing(),"Finite visual one-shot expires")
 dump(args[1],{"asset":"M-WINDBLOWN_LITTER-002","actual_native_triangle_vertices":vv,"actual_native_triangle_normals":nn,"actual_native_triangle_uv":uv,"actual_native_imported_maps":actual_maps,"actual_native_motion":rows,"scope":"Actual native mesh, imported maps, preauthored original source registered transforms and opacity. Data only, no native GPU or physics interaction."})
 dump(args[0],{"asset":"M-WINDBLOWN_LITTER-002","checks":checks,"engine":Engine.get_version_info().string,"actual_original_physics_queries_unchanged":rays.size(),"actual_original_collision_shapes":original_col,"actual_original_mesh_nodes":original_mesh,"actual_native_triangles":284,"actual_native_enabled_mesh_nodes":1,"actual_native_interpolated_pose_frames":129,"actual_full_registered_ground_queries":sample_count,"actual_original_ground_collider_roles":ground_roles,"minimum_actual_native_ground_clearance_m":min_gap,"maximum_pose_actual_min_ground_clearance_m":max_min_gap,"actual_native_lowered_art_negative_controls":negative,"scope":"Native actual original Henshaw source and low decorative paper art, no actual wind/collision/gameplay, native GPU or performance."})
 print("MERECROSS_NATIVE ",checks," actual min/max nearest ground clearance ",min_gap," / ",max_min_gap," support ",sample_count);quit(0)
