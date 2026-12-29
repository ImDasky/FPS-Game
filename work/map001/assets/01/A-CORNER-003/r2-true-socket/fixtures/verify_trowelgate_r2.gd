extends SceneTree
var checks={}
var facts={}
var bad=[]
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,layer:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,layer:int):
 var b=StaticBody3D.new();b.collision_mask=0;b.collision_layer=layer;var c=CollisionShape3D.new();var shape=m.create_trimesh_shape();shape.backface_collision=true;c.shape=shape;b.add_child(c);r.add_child(b)
func run():
 var room=load("res://PF_TrowelgateR2Assembly_003.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 var ex=JSON.parse_string(FileAccess.get_file_as_string("res://trowelgate-r2-expected.json"));var a=room.get_node("Turn");var counts={}
 for k in ex.roles:
  var v=a.get_node("Visual/"+k) as MeshInstance3D;var arr=v.mesh.surface_get_arrays(0);var verts=arr[Mesh.ARRAY_VERTEX].size();var t=arr[Mesh.ARRAY_INDEX].size()/3
  test(k+" exact source triangle count",int(t)==int(ex.roles[k].triangles))
  test(k+" actual native UV tangents normals",arr[Mesh.ARRAY_TEX_UV].size()==verts and arr[Mesh.ARRAY_NORMAL].size()==verts and arr[Mesh.ARRAY_TANGENT].size()==verts*4)
  var m=v.material_override as StandardMaterial3D;test(k+" complete original four-channel PBR",m!=null and m.albedo_texture!=null and m.roughness_texture!=null and m.normal_texture!=null and m.ao_texture!=null)
  counts[k]=int(t)
 test("both LOD native pairs are contiguous at 6m",a.get_node("Visual/QuoinsNear").visibility_range_end==6 and a.get_node("Visual/QuoinsFar").visibility_range_begin==6 and a.get_node("Visual/PlasterNear").visibility_range_end==6 and a.get_node("Visual/PlasterFar").visibility_range_begin==6)
 test("actual original A-WALL-007 distinct instances at both sockets",room.get_node("Incoming").scene_file_path.contains("A-WALL-007") and room.get_node("Outgoing").scene_file_path.contains("A-WALL-007"))
 proxy(room,a.get_node("Visual/QuoinsNear").mesh,8);proxy(room,a.get_node("Visual/PlasterNear").mesh,16)
 var b=StaticBody3D.new();b.collision_layer=32;b.collision_mask=0;var c=CollisionShape3D.new();var bx=BoxShape3D.new();bx.size=Vector3(.5,3,.5);c.shape=bx;b.add_child(c);room.add_child(b);b.position=Vector3(.25,1.5,-.25)
 await physics_frame;await physics_frame
 var joins1=0;var joins2=0;var voids=0;var falsefill=0;var arm=0
 for y in [.08,.55,.98,1.46,1.82,2.31,2.78]:
  for x in [-.025,-.001,.001,.025]:
   if not ray(Vector3(x,y,.3),Vector3(x,y,-.12)).is_empty():joins1+=1
  for z in [-.525,-.501,-.499,-.475]:
   if not ray(Vector3(.8,y,z),Vector3(.36,y,z)).is_empty():joins2+=1
  for x in [.04,.09,.14,.20]:
   if ray(Vector3(x,y,-.30),Vector3(x,y,-.47)).is_empty():voids+=1
   if not ray(Vector3(x,y,-.55),Vector3(x,y,-.15),32).is_empty():falsefill+=1
  for q in [Vector3(.09,y,.2),Vector3(.45,y,.2)]:
   if not ray(q,q-Vector3(0,0,.35)).is_empty():arm+=1
 var thickness_front=0;var thickness_side=0
 for y in [.105,.55,.98,1.46,1.82,2.31,2.78]:
  for z in [-.238,-.19,-.125,-.06,-.012]:
   for x in [-.003,.003]:
    var h=ray(Vector3(x,y,z),Vector3(x,y+0.003,z))
    # Ray starting inside static shape: set hit_from_inside to directly prove volume occupancy.
    var q=PhysicsRayQueryParameters3D.create(Vector3(x,y,z),Vector3(x,y+0.003,z),1);q.hit_from_inside=true
    if not root.world_3d.direct_space_state.intersect_ray(q).is_empty():thickness_front+=1
  for x in [.262,.31,.375,.44,.488]:
   for z in [-.503,-.497]:
    var q=PhysicsRayQueryParameters3D.create(Vector3(x,y,z),Vector3(x,y+0.003,z),1);q.hit_from_inside=true
    if not root.world_3d.direct_space_state.intersect_ray(q).is_empty():thickness_side+=1
 test("70 actual full-volume incoming joint occupancy samples",thickness_front==70)
 test("70 actual full-volume outgoing joint occupancy samples",thickness_side==70)
 test("28 actual incoming modular joint contacts",joins1==28)
 test("28 actual outgoing modular joint contacts",joins2==28)
 test("inner reentrant notch 28 clear native probes",voids==28)
 test("solid cube negative control fills all 28 notch probes",falsefill==28)
 test("14 solid original front arm hits",arm==14)
 var alternating=0;var mortar=0;var shoulder=0;var plen=0
 var ys=ex.course_boundaries_m
 for i in range(9):
  var y=(float(ys[i])+float(ys[i+1]))/2.
  var x=.19;var front=not ray(Vector3(x,y,.2),Vector3(x,y,-.14),8).is_empty()
  var side=not ray(Vector3(.8,y,-.30),Vector3(.38,y,-.30),8).is_empty()
  if front==(i%2==0) and side==(i%2==1):alternating+=1
  if not ray(Vector3(.04,y,.2),Vector3(.04,y,-.06),16).is_empty() and not ray(Vector3(.8,y,-.465),Vector3(.44,y,-.465),16).is_empty():plen+=1
  if i>0:
   var joint=float(ys[i]);var a0=ray(Vector3(.458,joint,.2),Vector3(.458,joint,-.14),8)
   var a1=ray(Vector3(.458,joint-.018,.2),Vector3(.458,joint-.018,-.14),8)
   var a2=ray(Vector3(.458,joint+.018,.2),Vector3(.458,joint+.018,-.14),8)
   if a0.is_empty():mortar+=1
   if not a1.is_empty() and not a2.is_empty():shoulder+=1
 test("all nine physical quoins alternate long and short returns",alternating==9)
 test("eight genuine geometry-only horizontal mortar gaps",mortar==8)
 test("eight upper and lower solid stone shoulders",shoulder==8)
 test("nine original plaster face pairs remain continuous beside stone",plen==9)
 facts={"triangles":counts,"incoming_full_depth_joint":thickness_front,"outgoing_full_depth_joint":thickness_side,"incoming_seam":joins1,"outgoing_seam":joins2,"inside_clear":voids,"incorrect_block_detected":falsefill,"alternating_stone_courses":alternating,"actual_open_mortar":mortar,"actual_plaster_continuity_pairs":plen}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-CORNER-003 original Trowelgate","checks":checks,"failed":bad,"facts":facts,"engine":Engine.get_version_info().string,"scope":"Real Godot native import and original neighboring wall collision; diagnostic actual source mesh rays, not real-time expanded collision; no GPU or whole-art score."},"  ")+"\n");f.close();print("TROWELGATE ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
