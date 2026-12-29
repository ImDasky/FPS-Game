extends SceneTree
var checks:Dictionary={}
var facts:Dictionary={}
var bad:Array=[]
func _initialize():run.call_deferred()
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func ray(a:Vector3,b:Vector3,layer:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func temporary_visual_mesh(body:Node3D,mesh:Mesh,bit:int,pos=Vector3.ZERO):
 var st=StaticBody3D.new();st.collision_mask=0;st.collision_layer=bit;var c=CollisionShape3D.new();var s=mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;st.add_child(c);body.add_child(st);st.position=pos
 return st
func actual_mesh_ray(mesh:Mesh,y:float)->float:
 var data=mesh.surface_get_arrays(0);var vv=data[Mesh.ARRAY_VERTEX] as PackedVector3Array;var ids=data[Mesh.ARRAY_INDEX] as PackedInt32Array;var top=-1.
 for i in range(0,ids.size(),3):
  var h=Geometry3D.ray_intersects_triangle(Vector3(.00017*1000.,y*1000.,25.),Vector3(0,0,-1),vv[ids[i]]*1000.,vv[ids[i+1]]*1000.,vv[ids[i+2]]*1000.)
  if h is Vector3:top=maxf(top,h.z/1000.)
 return top
func run():
 var r=load("res://PF_FenwickAlignedStreetTest_010.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Fenwick")
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://fenwick-r2-expected.json"))
 var counts={}
 for k in exp.new_mesh_roles:
  var vk="Disc0" if k=="Disc" else k
  var node=a.get_node("Visual/"+vk) as MeshInstance3D;var d=node.mesh.surface_get_arrays(0)
  var ids=d[Mesh.ARRAY_INDEX] as PackedInt32Array;var vv=d[Mesh.ARRAY_VERTEX] as PackedVector3Array
  test(k+" exact source face count imported",ids.size()==3*int(exp.new_mesh_roles[k][2]))
  test(k+" UV/normals/tangents native",d[Mesh.ARRAY_TEX_UV].size()==vv.size() and d[Mesh.ARRAY_NORMAL].size()==vv.size() and d[Mesh.ARRAY_TANGENT].size()==4*vv.size())
  test(k+" effective material",node.material_override!=null and node.material_override.resource_path!="")
  counts[k]=int(ids.size()/3)
 var vn=a.get_node("Visual/MasonryNear");var vf=a.get_node("Visual/MasonryFar")
 test("brick full source registered PBR",vn.material_override.albedo_texture.get_size()==Vector2(2048,1024) and vn.material_override.roughness_texture and vn.material_override.normal_texture and vn.material_override.ao_texture)
 test("wall LOD no gap",vn.visibility_range_end==7 and vf.visibility_range_begin==7)
 test("leaf LOD no gap",a.get_node("Visual/StampedNear").visibility_range_end==7 and a.get_node("Visual/StampedFar").visibility_range_begin==7)
 test("all original receiver neighbor and pavement actually loaded",r.get_node("OriginalRidgemere").scene_file_path.contains("A-WALL-007") and r.get_node("Walk0").scene_file_path.contains("D-SIDEWALK-001"))
 var witness=temporary_visual_mesh(r,vn.mesh,8)
 var disc=temporary_visual_mesh(r,a.get_node("Visual/Disc0").mesh,16,Vector3(6,1.5,2))
 await physics_frame;await physics_frame
 var true_open=0;var false_near=0;var panel=0;var deeper=0
 for x in [1.82,1.91,2.03,2.17,2.31,2.43,2.52]:
  for y in [.84,1.,1.15,1.35,1.55,1.75,1.95]:
   if ray(Vector3(x,y,.4),Vector3(x,y,-.3),8).is_empty():true_open+=1
   if ray(Vector3(x,y,.25),Vector3(x,y,-.075)).is_empty():false_near+=1
   var h=ray(Vector3(x,y,.25),Vector3(x,y,-.3));if not h.is_empty() and absf(h.position.z+.092)<.006:panel+=1
   h=ray(Vector3(x,y,-.117),Vector3(x,y,-.3));if not h.is_empty() and absf(h.position.z+.188)<.002:deeper+=1
 test("49 actual imported mesh rays confirm masonry opening",true_open==49)
 test("49 probes reject flush-cover error",false_near==49)
 test("49 probes meet blind leaf, not flat facade",panel==49)
 test("49 actual blind backing behind leaf",deeper==49)
 var solid=0;var seam=0
 for x in [.1,.7,1.1,3.1,3.6,3.9]:
  for y in [.1,.7,1.2,1.7,2.3,2.8]:
   var h=ray(Vector3(x,y,.4),Vector3(x,y,-.3),8);if not h.is_empty() and h.position.z>-.08:solid+=1
 test("36 actual source brick faces remain solid beside cut",solid==36)
 for x in [-.035,-.002,.002,.035,3.96,3.998,4.002,4.04]:
  for y in [.10,.6,1.12,1.65,2.3,2.8]:
   if not ray(Vector3(x,y,.35),Vector3(x,y,-.35)).is_empty():seam+=1
 test("48 seams with original Ridgemere and repeat wall",seam==48)
 # Positive case samples actual depth of both edges on both sides of sockets.
 var depth_left=0;var depth_right=0;var wrong_depth=0
 var misplaced=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();r.add_child(misplaced);misplaced.position=Vector3(10,0,0)
 var corrected=load("res://assets/map001/architecture/A-WALL-010/RecoveryR2/PF_URB_FenwickBlindServiceWall_R2_010.tscn").instantiate();r.add_child(corrected);corrected.position=Vector3(14,0,0)
 await physics_frame;await physics_frame
 for y in [.1,.6,1.1,1.6,2.3,2.8]:
  for z in [-.238,-.19,-.125,-.06,-.012]:
   for x in [-.003,.003]:
    for tag in [0,1,2]:
     var offset=[0.,4.,14.][tag];var q=PhysicsRayQueryParameters3D.create(Vector3(x+offset,y,z),Vector3(x+offset,y+.003,z),1);q.hit_from_inside=true
     if not root.world_3d.direct_space_state.intersect_ray(q).is_empty():
      if tag==0:depth_left+=1
      elif tag==1:depth_right+=1
      else:wrong_depth+=1
 test("60 actual full thickness original Ridgemere solid joint",depth_left==60)
 test("60 actual full thickness same-depth repeat joint",depth_right==60)
 test("original misplaced neighbor negative loses half actual depth contacts",wrong_depth==30)
 var center=ray(Vector3(6,1.5,2.02),Vector3(6,1.5,1.98),16);var shoulder=ray(Vector3(6,1.5045,2.02),Vector3(6,1.5045,1.98),16)
 var relief=0.
 if not center.is_empty() and not shoulder.is_empty():relief=1000*(shoulder.position.z-center.position.z)
 var disc_geometry=a.get_node("Visual/Disc0").mesh
 var slo=actual_mesh_ray(disc_geometry,0.0);var shi=actual_mesh_ray(disc_geometry,.0045);var precise_relief=(shi-slo)*1000
 test("actual imported indexed disc triangle physical slot 1.7mm",absf(precise_relief-1.7)<.10 and slo>0)
 # Real first-person capsule remains outside a sealed wall and stays on the original receiving sidewalk.
 var b=CharacterBody3D.new();b.collision_layer=32;b.collision_mask=1;b.floor_snap_length=.12;b.safe_margin=.001
 var c=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.28;cap.height=1.7;c.shape=cap;b.add_child(c);r.add_child(b);b.position=Vector3(2.174,.85,1.15);await physics_frame;await physics_frame
 var grounded=0;var hit=0;var minz=2.
 for i in 190:
  b.velocity=Vector3(0,-.6 if b.is_on_floor() else maxf(-5.,b.velocity.y-9.81/60.),-1.18 if i<110 else 1.18);b.move_and_slide()
  if i>8 and b.is_on_floor():grounded+=1
  if i<110 and b.is_on_wall():hit+=1
  minz=minf(minz,b.position.z);await physics_frame
 test("native original sidewalk approach preserves sealed wall and retreat",grounded>=177 and hit>15 and minz>.1 and minz<.33 and b.position.z>1.2)
 facts={"true_left_full_depth":depth_left,"true_repeat_full_depth":depth_right,"misplaced_negative_full_depth":wrong_depth,"mesh_triangles":counts,"actual_masonry_empty_cut":true_open,"wrong_flush_reject":false_near,"blind_panel_hits":panel,"blind_back":deeper,"physical_solid_wall":solid,"real_neighbor_seams":seam,"native_disc_slot_triangle_mm":precise_relief,"microscopic_physics_shape_xy_diagnostic_mm":relief,"grounded_frames":grounded,"forward_wall_contacts":hit,"minimum_capsule_z":minz,"returned_capsule_z":b.position.z}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WALL-010 R2.1 true-aligned receiver correction","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Godot native meshes, material properties and collision; actual visual mesh diagnostic ray fixtures not shipped real-time additional colliders. No GPU/frame rate/art certification."},"  ")+"\n");f.close()
 print("FENWICK R2 ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
