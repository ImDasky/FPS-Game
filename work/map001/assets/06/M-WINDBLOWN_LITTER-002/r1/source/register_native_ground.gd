extends SceneTree
# Offline only source registration to exact original Henshaw physical surface.
# The runtime decorative visual has no physical or gameplay query or collider.
func vec(a):return Vector3(a[0],a[1],a[2])
func ar(v:Vector3):return [v.x,v.y,v.z]
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():register.call_deferred()
func register():
 var args=OS.get_cmdline_user_args();var seed=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 var room=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state;var mesh=load("res://merecross/SM_URB_MerecrossTornLeaflet_002.obj") as Mesh
 var F=mesh.get_faces();var seen={};var support=[]
 for i in range(0,F.size(),3):
  for k in range(3):
   var p=F[i+k]
   if not seen.has(p):seen[p]=true;support.append(p)
  support.append((F[i]+F[i+1]+F[i+2])/3.)
 var rows=[];var total=0;var maxdiff=0.;var ground_roles={}
 for p in seed.poses:
  var B=Basis(vec(p.basis_columns[0]),vec(p.basis_columns[1]),vec(p.basis_columns[2]));var bound=-100.;var ming=100.;var maxg=-100.
  for v in support:
   var x=B*v;var X=float(p.xz[0])+x.x;var Z=float(p.xz[1])+x.z
   var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(X,1.,Z),Vector3(X,-.4,Z)))
   if h.is_empty():push_error("Original physical Henshaw support miss");quit(2);return
   var y=h.position.y;bound=maxf(bound,y-x.y);ming=minf(ming,y);maxg=maxf(maxg,y);total+=1
   var name=str(room.get_path_to(h.collider));ground_roles[name]=int(ground_roles.get(name,0))+1
  var y=maxf(bound,float(p.actual_visual_bound_y_m))+float(p.authored_clearance_m)
  maxdiff=maxf(maxdiff,absf(bound-float(p.actual_visual_bound_y_m)))
  rows.append({"phase":p.phase,"world":[ar(B.x),ar(B.y),ar(B.z),[p.xz[0],y,p.xz[1]]],"actual_visual_bound_y_m":p.actual_visual_bound_y_m,"actual_native_physical_bound_y_m":bound,"native_physical_support_sample_count":support.size(),"actual_native_ground_y_minmax_m":[ming,maxg],"authored_gap_m":p.authored_clearance_m})
 dump(args[1],{"asset":"M-WINDBLOWN_LITTER-002","scope":"Offline actual native physical and retained actual source visual ground registration for preauthored poses, no runtime collision/physics/gameplay. Actual imported original closed moving visual mesh support against real registered original linked concrete/limestone crossing (not cobble).","original_scene":"res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn","actual_native_mesh_triangles":F.size()/3,"actual_native_registration_rays":total,"actual_registered_physical_ground_roles":ground_roles,"actual_max_physical_vs_visual_registered_bound_difference_m":maxdiff,"poses":rows})
 print("MERECROSS_REGISTER actual source native rays ",total," max physical/visual bounds diff ",maxdiff," source ",ground_roles);quit(0)
