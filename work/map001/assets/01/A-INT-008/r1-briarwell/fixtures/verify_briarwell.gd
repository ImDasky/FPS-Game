extends SceneTree
var checks={}
var bad=[]
func test(n:String,b:bool):
 checks[n]=b
 if not b:bad.append(n)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int,t=Transform3D.IDENTITY):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.transform=t
func world_proxy(r:Node3D,node:MeshInstance3D,bit:int,offset=Vector3.ZERO):
 var t=node.global_transform;t.origin+=offset;proxy(r,node.mesh,bit,t)
func run():
 var p=load("res://PF_BriarwellActualApartmentReceiver_008.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var main=r.get_node("MainPartition");var adj=r.get_node("AdjacentPartition");var end=r.get_node("Terminal")
 var ex=JSON.parse_string(FileAccess.get_file_as_string("res://briarwell-expected.json"));var tris={}
 for k in ex.roles:
  var node=end.get_node(k) if k.begins_with("Return") else main.get_node("Visual/"+k)
  var d=node.mesh.surface_get_arrays(0);var nv=d[Mesh.ARRAY_VERTEX].size();var nt=d[Mesh.ARRAY_INDEX].size()/3
  test(k+" actual authored triangle count",int(nt)==int(ex.roles[k].triangles));test(k+" native normals tangents and UV",d[Mesh.ARRAY_NORMAL].size()==nv and d[Mesh.ARRAY_TEX_UV].size()==nv and d[Mesh.ARRAY_TANGENT].size()==nv*4);test(k+" material native and bound",node.material_override!=null and node.material_override.resource_path!="");tris[k]=int(nt)
 test("2m snap datum original 150mm interior receiver",absf(adj.position.x-2.)<.0000001 and main.position.is_equal_approx(Vector3.ZERO))
 var wall=r.get_node("ExistingServiceReturn");test("actual original service return in socket, not reversed",wall.to_global(Vector3(2,0,.15)).distance_to(Vector3(0,0,.15))<.00001)
 test("separate terminal at dead end not on four-metre snap",end.position.x==2. and end.get_node("ReturnWood").mesh.get_aabb().end.x>2.011 and main.get_node("Visual/WoodNear").mesh.get_aabb().end.x<2.00001)
 for k in ["Plaster","Wood"]:
  test(k+" explicit actual 5m LOD",main.get_node("Visual/"+k+"Near").visibility_range_end==5 and main.get_node("Visual/"+k+"Far").visibility_range_begin==5)
 var wm=main.get_node("Visual/WoodNear").material_override as StandardMaterial3D
 test("actual original wood PBR channels retained",wm.albedo_texture.resource_path.ends_with("Wood092_Color.png") and wm.normal_texture.resource_path.ends_with("Wood092_NormalGL.png") and wm.roughness_texture.resource_path.ends_with("Wood092_Roughness.png"))
 for key in ["WoodNear","PlasterNear","Core"]:world_proxy(r,main.get_node("Visual/"+key),{"WoodNear":8,"PlasterNear":16,"Core":32}[key])
 world_proxy(r,main.get_node("Visual/WoodFar"),64)
 world_proxy(r,main.get_node("Visual/PlasterFar"),128)
 for k in ["WoodNear","PlasterNear"]:
  world_proxy(r,adj.get_node("Visual/"+k),{"WoodNear":8,"PlasterNear":16}[k])
  world_proxy(r,adj.get_node("Visual/"+k),256,Vector3(.006,0,0))
  world_proxy(r,main.get_node("Visual/"+k),256)
 world_proxy(r,end.get_node("ReturnWood"),512)
 world_proxy(r,end.get_node("ReturnPlaster"),1024)
 await physics_frame;await physics_frame
 var fields=0;var ridges=0;var grooves=0;var groovesfar=0;var cap=0;var base=0;var collision=0;var closed=0
 for i in range(4):
  for y in [.24,.40,.62,.81]:
   var x=.5*i+.25
   var h=ray(Vector3(x,y,.30),Vector3(x,y,.10),8);if not h.is_empty() and absf(h.position.z-.145)<.0003:fields+=1
   x=.5*i+.048;h=ray(Vector3(x,y,.30),Vector3(x,y,.10),8);if not h.is_empty() and absf(h.position.z-.151)<.0003:ridges+=1
   x=.5*i+.064;h=ray(Vector3(x,y,.30),Vector3(x,y,.10),8);if not h.is_empty() and absf(h.position.z-.136)<.0003:grooves+=1
   h=ray(Vector3(x,y,.30),Vector3(x,y,.10),64);if not h.is_empty() and absf(h.position.z-.136)<.001:groovesfar+=1
  for x in [.5*i+.1,.5*i+.25,.5*i+.4]:
   var h=ray(Vector3(x,1.005,.30),Vector3(x,1.005,.10),8);if not h.is_empty() and absf(h.position.z-.176)<.0002:cap+=1
   h=ray(Vector3(x,.077,.30),Vector3(x,.077,.10),8);if not h.is_empty() and absf(h.position.z-.166)<.0002:base+=1
   for y in [.3,.6,1.5,2.4]:
    h=ray(Vector3(x,y,.28),Vector3(x,y,-.3),1);if not h.is_empty() and absf(h.position.z-.15)<.0002:collision+=1
    if not ray(Vector3(x,y,.3),Vector3(x,y,-.3),32).is_empty():closed+=1
 test("16 actual raised field faces at 145mm",fields==16)
 test("16 actual 151mm raised panel molding ridges",ridges==16)
 test("16 actual near recessed 136mm wooden grooves",grooves==16)
 test("16 actual far grooves remain true 136mm relief",groovesfar==16)
 test("12 actual cap rays at .176m",cap==12)
 test("12 actual skirting rays at .166m",base==12)
 test("48 actual wall collision and 48 closed backing stations",collision==48 and closed==48)
 var seam=0;var control=0
 for x in [1.998,1.999,2.001,2.002,2.004]:
  for y in [.08,.50,1.008,1.45,2.21,2.8]:
   var bit=8 if y<1.02 else 16
   if not ray(Vector3(x,y,.32),Vector3(x,y,-.1),bit).is_empty():seam+=1
   if x>2. and ray(Vector3(x,y,.32),Vector3(x,y,-.1),256).is_empty():control+=1
 test("30 actual contiguous two-bay seam stations",seam==30)
 test("18 actual deliberately shifted 6mm seam stations expose gap",control==18)
 var wrap=0
 for y in [.2,.5,.8,1.007,1.45,2.3]:
  var h=ray(Vector3(4.035,y,.125),Vector3(3.99,y,.125),512 if y<1.023 else 1024)
  if not h.is_empty() and h.position.x>4.005:wrap+=1
 test("6 actual end wrap rays, no snap seam accessory",wrap==6)
 # Original actual floor receiver and furnishing footprint. Verify both original floor tiles through actual casts.
 var floor=0
 for x in [.15,.5,1.,1.65,1.95,2.05,2.4,3.,3.7,3.92]:
  for z in [.22,.37,1.8,2.04]:
   var h=ray(Vector3(x,.045,z),Vector3(x,-.12,z),1)
   if not h.is_empty() and absf(h.position.y)<.001:floor+=1
 test("40 original Rowan floor ground contacts beside both bays",floor==40)
 test("actual original desk and chair keep y=0 floor datum",r.get_node("OriginalElsenDesk").position.y==0 and r.get_node("OriginalIdraChair").position.y==0)
 var facts={"source_triangles":tris,"raised_field":fields,"molding_ridges":ridges,"grooves_near":grooves,"grooves_far":groovesfar,"cap_rays":cap,"skirting_rays":base,"wall_collision":collision,"closed_backing":closed,"seam_right":seam,"deliberately_wrong_seam":control,"terminal_wrap":wrap,"original_floor_contacts":floor}
 var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);out.store_string(JSON.stringify({"asset":"A-INT-008 Briarwell","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual Godot imported geometry and original diagnostic furnished receiver. Positive and deliberate negative physical rays, not renderer/GPU or multiplayer claims."},"  ")+"\n");out.close();print("BRIARWELL ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
