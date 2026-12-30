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
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,c);q.margin=.0002
 return space.intersect_shape(q,32).size()
func read_source_ray(m:MeshInstance3D,start:Vector3,end:Vector3):
 var F=m.mesh.get_faces();var nearest=100.;var result=null
 for i in range(0,F.size(),3):
  var p=Geometry3D.segment_intersects_triangle(start,end,m.global_transform*F[i],m.global_transform*F[i+1],m.global_transform*F[i+2])
  if p!=null and start.distance_to(p)<nearest:nearest=start.distance_to(p);result=p
 return result
func dump(path,val):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(val,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var room=load("res://PF_MarwickEnclosedStairwellFixture_001.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state;var rail=room.get_node("Stair/Visual/Rail") as MeshInstance3D;require(rail!=null and rail.mesh!=null,"Original actual inert guard rail source")
 var hits=[];var visual_front_z=-100.;var physical_front_z=-100.
 for y in [2.05,2.12,2.18]:
  var p=read_source_ray(rail,Vector3(1.25,y,-3.20),Vector3(1.25,y,-3.60))
  require(p!=null and absf(p.z-(-3.432))<.0015,"Real source inert post front ray")
  var h=shot(space,Vector3(1.25,y,-3.20),Vector3(1.25,y,-3.60))
  require(h!=null and absf(float(h[0][2])-(-3.445))<.002,"Actual original rear guard collider front")
  visual_front_z=maxf(visual_front_z,p.z);physical_front_z=maxf(physical_front_z,float(h[0][2]));hits.append({"actual_source_visual_ray":ar(p),"actual_original_physical_guard_ray":h})
 var original_col=room.find_children("*","CollisionShape3D",true,false).size();var original_mesh=room.find_children("*","MeshInstance3D",true,false).size();var before=[];var rays=[]
 for ix in range(25):
  for iz in range(39):
   var x=.05+ix*.1;var z=-3.45+iz*.1;rays.append([Vector3(x,4.5,z),Vector3(x,-.3,z)])
 for iy in range(9):
  for ix in range(21):
   var x=.25+ix*.1;var y=1.70+iy*.1;rays.append([Vector3(x,y,-2.62),Vector3(x,y,-3.85)])
 for a in rays:before.append(shot(space,a[0],a[1]))
 var s=load("res://bellmarsh/PF_URB_BellmarshSnaggedCloth_003.tscn")
 var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b);b.position=Vector3(12.,12.,12.)
 var m=a.get_node("Cloth") as MeshInstance3D;var other=b.get_node("Cloth")
 require(m.mesh is ArrayMesh and m.mesh==other.mesh and m.material_override!=other.material_override,"Shared actual closed native morph geometry, independent local material")
 require(m.mesh.get_blend_shape_count()==2 and m.mesh.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_NORMALIZED,"Actual native two normalized blend shape roles")
 require(m.mesh.get_faces().size()==852,"Actual native base triangle count")
 require(m.cast_shadow==1 and m.gi_mode==0 and is_equal_approx(m.visibility_range_end,12.),"Passive visual shadow declaration and render range")
 require(not m.visible and not a.is_processing(),"Default hidden and no idle processing")
 require(a.find_children("*","CollisionObject3D",true,false).is_empty()and a.find_children("*","Light3D",true,false).is_empty()and a.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No actual physical gameplay or lights/audio")
 var base=m.mesh.surface_get_arrays(0)
 var V=base[Mesh.ARRAY_VERTEX] as PackedVector3Array;var N=base[Mesh.ARRAY_NORMAL] as PackedVector3Array;var UV=base[Mesh.ARRAY_TEX_UV] as PackedVector2Array
 var BS=m.mesh.surface_get_blend_shape_arrays(0);var L=BS[0][Mesh.ARRAY_VERTEX] as PackedVector3Array;var R=BS[1][Mesh.ARRAY_VERTEX] as PackedVector3Array
 var LN=BS[0][Mesh.ARRAY_NORMAL] as PackedVector3Array;var RN=BS[1][Mesh.ARRAY_NORMAL] as PackedVector3Array
 require(V.size()==852 and N.size()==V.size() and UV.size()==V.size() and L.size()==V.size() and R.size()==V.size() and LN.size()==V.size() and RN.size()==V.size(),"Actual full native base/morph triangle arrays and normals/UV")
 var fixed=[];var max_morph=0.;var vv=[];var nn=[];var uu=[];var lv=[];var rv=[];var ln=[];var rn=[]
 for i in range(V.size()):
  vv.append(ar(V[i]));nn.append(ar(N[i]));uu.append([UV[i].x,UV[i].y]);lv.append(ar(L[i]));rv.append(ar(R[i]));ln.append(ar(LN[i]));rn.append(ar(RN[i]))
  max_morph=maxf(max_morph,V[i].distance_to(L[i]));max_morph=maxf(max_morph,V[i].distance_to(R[i]))
  if absf(V[i].x+.005)<.00001:
   fixed.append(i)
   require(V[i].distance_to(L[i])<.00001 and V[i].distance_to(R[i])<.00001,"Actual native anchored edge fixed in both authored morphs")
 require(fixed.size()>20 and max_morph>.015 and max_morph<.065,"Real fixed edge and nontrivial compact art deformation")
 var maps={}
 for key in ["cloth_albedo","cloth_roughness"]:
  var t=m.material_override.get_shader_parameter(key) as Texture2D;require(t!=null and t.get_width()==256 and t.get_height()==256,"Actual imported map")
  maps[key]={"path":t.resource_path,"source_sha256":FileAccess.get_sha256(t.resource_path),"size":[t.get_width(),t.get_height()]}
 a.play();require(m.visible and a.is_processing()and not other.visible,"Local independent opt-in");await physics_frame
 require(room.find_children("*","CollisionShape3D",true,false).size()==original_col and room.find_children("*","MeshInstance3D",true,false).size()==original_mesh+2,"Original scene unchanged except two visual test pieces")
 var anchor=m.global_position;require(anchor.distance_to(Vector3(1.25,2.12,-3.426))<.000002,"Original registered decorative snag anchor")
 var lowest_gap=100.;var fixed_max=0.;var free_extent_min=100.;var free_extent_max=0.;var states=[]
 for k in range(65):
  var t=float(k)/64.;a.fixed_review_pose=t
  var w=Vector2(m.get_blend_shape_value(0),m.get_blend_shape_value(1));var alpha=float(m.material_override.get_shader_parameter("piece_opacity"))
  require(w.distance_to(a.weights_at(t))<.000002 and w.x>=0. and w.y>=0. and w.x+w.y<.81 and absf(alpha-a.opacity_at(t))<.000002,"Actual native normalized art weights and opacity")
  var lo=Vector3(100.,100.,100.);var hi=-lo
  for i in range(V.size()):
   var d=V[i]*(1.-w.x-w.y)+L[i]*w.x+R[i]*w.y;var p=m.global_transform*d;lo=lo.min(p);hi=hi.max(p)
   if i in fixed:fixed_max=maxf(fixed_max,d.distance_to(V[i]))
  require(lo.z>visual_front_z+.002 and lo.z>physical_front_z+.002,"Actual complete normalized blend shape envelope clears real original visual post and physical guard front")
  require(contact(space,(lo+hi)*.5,hi-lo)==0,"Actual original physical scene full art AABB clearance")
  lowest_gap=minf(lowest_gap,lo.z-visual_front_z);free_extent_min=minf(free_extent_min,hi.z-anchor.z);free_extent_max=maxf(free_extent_max,hi.z-anchor.z)
  states.append({"phase":t,"actual_weights":[w.x,w.y],"actual_opacity":alpha,"actual_world":[ar(m.global_transform.basis.x),ar(m.global_transform.basis.y),ar(m.global_transform.basis.z),ar(m.global_position)],"actual_blended_world_bounds_min":ar(lo),"actual_blended_world_bounds_max":ar(hi)})
 require(fixed_max<.00001 and free_extent_max-free_extent_min>.004,"Actual fixed anchored edge and gentle free hem motion extent")
 require(contact(space,Vector3(1.25,2.12,-3.47),Vector3(.12,.16,.045))>0,"Actual shifted original guard collision negative")
 for i in range(rays.size()):require(before[i]==shot(space,rays[i][0],rays[i][1]),"Actual original stair physics query unchanged")
 require(a.opacity_at(0.)==0. and a.opacity_at(1.)==0.,"Exact source transparent endpoints")
 a.reduce_motion=true;require(not m.visible and not a.is_processing(),"Reduce motion")
 a.reduce_motion=false;require(m.visible,"Restore");a.strength=0.;require(not m.visible,"Zero strength");a.strength=1.;require(m.visible,"Restore")
 a.fixed_review_pose=-1.;a.visual_duration_s=.3;a.play();var w0=m.get_blend_shape_value(0);await create_timer(.12).timeout;require(absf(m.get_blend_shape_value(0)-w0)>.001,"Actual live local blend shape animation")
 await create_timer(.25).timeout;require(not m.visible and not a.is_processing(),"Actual finite local one-shot expires")
 dump(args[1],{"asset":"M-WINDBLOWN_LITTER-003","actual_native_base_triangle_vertices":vv,"actual_native_base_normals":nn,"actual_native_base_uv":uu,"actual_native_lift_vertices":lv,"actual_native_lift_normals":ln,"actual_native_twist_vertices":rv,"actual_native_twist_normals":rn,"actual_native_fixed_anchor_indices":fixed,"actual_native_material_maps":maps,"actual_native_normalized_blend_weight_frames":states,"scope":"Actual native ArrayMesh stored blend shapes, actual weights, material data and source receiver; exact normalized CPU reconstruction of actual source data only, not GPU."})
 dump(args[0],{"asset":"M-WINDBLOWN_LITTER-003","checks":checks,"engine":Engine.get_version_info().string,"actual_original_guard_surface_rays":hits,"actual_original_collision_queries_unchanged":rays.size(),"actual_original_collision_shapes":original_col,"actual_original_mesh_nodes":original_mesh,"actual_native_base_triangles":284,"actual_native_blend_shape_roles":2,"actual_native_pose_frames":65,"actual_native_fixed_anchor_triangle_vertex_entries":fixed.size(),"actual_max_fixed_anchor_blend_error_m":fixed_max,"actual_original_visual_post_min_clearance_m":lowest_gap,"actual_free_hem_z_extent_range_m":[free_extent_min,free_extent_max],"actual_original_guard_shift_negative_count":1,"scope":"Actual original optional Marwick guard/receiver and local decorative shape blends. No actual cloth wind simulation, gameplay, lighting source, native GPU or performance claim."})
 print("BELLMARSH_NATIVE ",checks," fixed ",fixed.size()," actual post gap ",lowest_gap," free extent ",free_extent_min," / ",free_extent_max);quit(0)
