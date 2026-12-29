extends SceneTree
var checks={};var facts={};var bad=[]
func _initialize():run.call_deferred()
func test(n:String,x:bool):
 checks[n]=x
 if not x:bad.append(n)
func ray(a:Vector3,b:Vector3,m=1)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,m);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func walk(room:Node3D,x:float):
 var b=CharacterBody3D.new(); b.collision_mask=1;b.collision_layer=32;b.floor_snap_length=.12;b.safe_margin=.001
 var c=CollisionShape3D.new();var s=CapsuleShape3D.new();s.radius=.28;s.height=1.7;c.shape=s;b.add_child(c);room.add_child(b);b.position=Vector3(x,.85,1.30)
 await physics_frame;await physics_frame
 var ground=0;var contacts=0;var minz=10.;var back=0
 for i in range(190):
  b.velocity.y=-0.6 if b.is_on_floor() else maxf(-5.,b.velocity.y-9.81/60.)
  b.velocity.z=-1.24 if i<121 else 1.24;b.move_and_slide();minz=minf(minz,b.position.z)
  if i>8 and b.is_on_floor():ground+=1
  if i<120 and b.is_on_wall():contacts+=1
  if i>124 and b.is_on_wall():back+=1
  await physics_frame
 var r={"x":x,"grounded_of_181":ground,"forward_wall_frames":contacts,"return_wall_frames":back,"deepest_center_z":minz,"returned_z":b.position.z,"ok":ground>=177 and contacts>5 and back==0 and minz < -.40 and minz>-.57 and b.position.z>.88};b.queue_free();await physics_frame;return r
func run():
 var p=load("res://PF_CressetPointedAssembly_009.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Cresset");var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected-pointed.json"));var totals={}
 for k in expected.roles:
  var vis=a.get_node("Visual/"+k) as MeshInstance3D;var msh=vis.mesh as ArrayMesh;var ar=msh.surface_get_arrays(0);var iv=ar[Mesh.ARRAY_INDEX].size();var vv=ar[Mesh.ARRAY_VERTEX].size()
  test(k+" authored faces survive native import",iv==3*int(expected.roles[k].triangles))
  test(k+" primary UV and tangent model",ar[Mesh.ARRAY_TEX_UV].size()==vv and ar[Mesh.ARRAY_TANGENT].size()==4*vv)
  var mat=vis.material_override as StandardMaterial3D;test(k+" all four effective shared physical maps",mat and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture and mat.normal_enabled)
  totals[k]=[int(iv/3),vv]
 var brick=a.get_node("Visual/InfillNear").material_override;var con=a.get_node("Visual/CastCheeks").material_override
 test("registered brick tiles retain non-square 2K aspect",brick.albedo_texture.get_size()==Vector2(2048,1024))
 test("concrete is different original square scan",con.albedo_texture.get_size()==Vector2(2048,2048) and brick.resource_path!=con.resource_path)
 test("3.5m and 10m LOD handoffs has no intended visibility gap",a.get_node("Visual/InfillNear").visibility_range_end==3.5 and a.get_node("Visual/InfillFar").visibility_range_begin==3.5 and a.get_node("Visual/InfillFar").visibility_range_end==10 and a.get_node("Visual/InfillDistant").visibility_range_begin==10)
 test("source fixture reused real earlier Wicklow and original sidewalk",r.get_node("OriginalWicklow").scene_file_path.contains("A-WALL-008") and r.get_node("WalkCenter").scene_file_path=="res://D-SIDEWALK-001.tscn")
 var catch=0;var pulled=0;var control=0;var seams=0;var joins=0;var apron=0
 var falsefront=StaticBody3D.new();falsefront.collision_layer=8;falsefront.collision_mask=0;var col=CollisionShape3D.new();var bx=BoxShape3D.new();bx.size=Vector3(2.7,2.9,.02);col.shape=bx;falsefront.add_child(col);r.add_child(falsefront);falsefront.position=Vector3(2,1.6,0);await physics_frame;await physics_frame
 for x in [.84,1.01,1.24,1.58,1.95,2.31,2.69,3.,3.24]:
  for y in [.40,.79,1.20,1.55,1.96,2.48,2.85]:
   var x0=Vector3(x,y,.54);var x1=Vector3(x,y,-1.13);var h=ray(x0,x1)
   if not h.is_empty() and h.collider==a.get_node("StaticStructure") and absf(h.position.z+.83)<.003:catch+=1
   if ray(x0,Vector3(x,y,-.60)).is_empty():pulled+=1
   if not ray(x0,Vector3(x,y,-.60),8).is_empty():control+=1
 for x in [-.03,-.002,.002,.03,3.97,3.998,4.002,4.03]:
  for y in [.11,.62,1.09,1.64,2.28,2.74]:
   if not ray(Vector3(x,y,.55),Vector3(x,y,-.35)).is_empty():seams+=1
 for x in [.82,1.14,1.63,2.14,2.88,3.21]:
  for z in [.025,.017,.012,.007,0.,-.14,-.37,-.64]:
   var hh=ray(Vector3(x,.50,z),Vector3(x,-.30,z))
   if not hh.is_empty() and absf(hh.position.y)<.013:joins+=1
  var hr=ray(Vector3(x,.4,-.63),Vector3(x,-.2,-.63));var hl=ray(Vector3(x,.4,-.05),Vector3(x,-.2,-.05))
  if not hr.is_empty() and not hl.is_empty() and hr.position.y-hl.position.y>.006 and hr.position.y-hl.position.y<.010:apron+=1
 test("63 deeply recessed sealed wall raycasts",catch==63);test("front 600mm stays genuinely empty",pulled==63);test("63 artificially flattened negative rays caught",control==63)
 test("all 48 two-edge seam rays intercepted",seams==48);test("48 original street to actual new sloping apron height rays",joins==48);test("all 6 measured physical apron slopes",apron==6)
 var walks=[]
 for x in [1.20,2.02,2.96]:walks.append(await walk(r,x))
 test("three actual player capsules enter, meet back kicker and leave",walks.all(func(q):return q.ok))
 facts={"native_triangles_vertices":totals,"deep_wall":catch,"open_recess":pulled,"flat_reject":control,"shared_wall_joins":seams,"pavement_join_rays":joins,"apron_grade_cross_sections":apron,"walks":walks}
 var rep={"asset":"A-WALL-009","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Fresh original native import and physics; no GPU/hardware timing or multiplayer/whole-asset art verdict."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rep,"  ")+"\n");f.close();print("CRESSET ",checks.size()-bad.size(),"/",checks.size()," ",bad);quit(0 if bad.is_empty() else 6)
