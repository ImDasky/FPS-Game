extends SceneTree

# Actual Map001 shelf receiver. Tests the unmodified original model, physical
# static environment and PBR transfer. No real structural, online or GPU claim.
const ScenePath = "res://Map001/Props/C-SHELVING-001/PF_Stockroom_Aisle_2Bay.tscn"
const DonorPath = "res://art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.glb"
var failures := []
var checks := []
var stage: Node3D
var movers := []
var rid_return: int
func _initialize() -> void: call_deferred("run")
func req(condition: bool,message: String):
 checks.append({"test":message,"pass":condition})
 if not condition:failures.append(message)
func ray(p1: Vector3,p2:Vector3) -> Dictionary:
 var q=PhysicsRayQueryParameters3D.create(p1,p2,1)
 return stage.get_world_3d().direct_space_state.intersect_ray(q)
func walk(negative: bool,direction:int) -> Dictionary:
 var body:=CharacterBody3D.new()
 body.name="PlayerShapeWitness"; body.collision_layer=0;body.collision_mask=1;body.safe_margin=.001
 var shp:=CollisionShape3D.new();var cap:=CapsuleShape3D.new();cap.radius=.3;cap.height=1.7;shp.shape=cap
 body.add_child(shp);stage.add_child(body)
 var z:float=.504 if negative else .627
 body.position=Vector3(-2.15*direction,.851,z)
 await physics_frame
 var wall_stops:int=0;var floor_hits:int=0;var first_stop="";var longest_floor_gap=0.
 # Rectilinear imposed translation on a constant-height player capsule. Separate
 # ray grounds each position, not a claim of a locomotion-controller playtest.
 for i in  ninety_six():
  var hit=body.move_and_collide(Vector3(.046*direction,0,0))
  if hit!=null:
   first_stop=str(hit.get_collider().name);wall_stops+=1;break
  var g=ray(body.position+Vector3(0,-.77,0),body.position+Vector3(0,-.91,0))
  if not g.is_empty() and g.collider.name=="Floor":
   floor_hits+=1; longest_floor_gap=maxf(longest_floor_gap,absf(g.position.y))
 var tx:float=body.position.x
 body.free()
 await physics_frame
 return {"axis":direction,"known_narrow":negative,"capsule_diameter":.60,"height":1.7,"standing_eye_height":1.55,"fixed_path_z":z,"steps_accepted":floor_hits,"terminal_x":tx,"first_contact":first_stop,"blocked":wall_stops>0,"max_ground_height_error_m":longest_floor_gap}
func ninety_six(): return range(96)
func run():
 stage=load(ScenePath).instantiate()
 root.add_child(stage)
 await physics_frame;await physics_frame
 req(FileAccess.get_sha256(DonorPath)=="7424a3b5078f6abfef4011405ecf16879aa1d858114335564b5481e98c350146","Exact recovered source GLB")
 req(absf(stage.get_node("StandingEye").position.y-1.55)<.00001,"Player-eye receiver marker")
 var meshes=stage.get_node("RackLeft").find_children("*","MeshInstance3D",true,false)
 var other=stage.get_node("RackRight").find_children("*","MeshInstance3D",true,false)
 req(meshes.size()==2 and other.size()==2,"Two exact instanced racks and two mesh surfaces each")
 var lod_report=[];var near_sum:int=0;var far_sum:int=0;var resource_bytes=0;var lod_bytes=0
 for k in range(meshes.size()):
  var m=meshes[k] as MeshInstance3D
  req(m.mesh==other[k].mesh,"Shared mesh for "+str(m.name))
  req(m.mesh.surface_get_material(0)==other[k].mesh.surface_get_material(0),"Shared actual single material for "+str(m.name))
  var d:Dictionary=m.mesh.get("_surfaces")[0];var levels=[];var L:Array=d.get("lods",[])
  var stride=4 if int(d.vertex_count)>65536 else 2
  var base_tris=int(d.index_count)/3;near_sum+=base_tris;var last=base_tris
  for i in range(0,L.size(),2):
   var data:PackedByteArray=L[i+1];var idx=int(data.size()/stride)
   req(idx>0 and idx%3==0 and idx/3<last,"Valid decreasing LOD "+str(i/2)+" for "+str(m.name))
   var bad=0
   for offset in range(0,data.size(),stride):
    var vi=data.decode_u16(offset) if stride==2 else data.decode_u32(offset)
    if vi>=d.vertex_count:bad+=1
   req(bad==0,"LOD valid source indices "+str(i/2)+" "+str(m.name))
   last=idx/3;lod_bytes+=data.size();levels.append({"native_metric":L[i],"tris":last,"index_bytes":data.size()})
  far_sum+=last;req(L.size()>0,"Native LODs actually present for "+str(m.name))
  for key in ["vertex_data","attribute_data","index_data","skin_data"]:
   if d.has(key):resource_bytes+=d[key].size()
  lod_report.append({"component":str(m.name),"vertices":d.vertex_count,"base":base_tris,"levels":levels})
 req(near_sum==9600 and far_sum<near_sum,"Original near count and meaningful LOD reduction")
 req(stage.get_node("RackLeft/Body").get_child_count()==11 and stage.get_node("RackRight/Body").get_child_count()==11,"11 positive contact shapes per rack, no catch-all box")
 var test_receiving=[]
 for rack in ["RackLeft","RackRight"]:
  var r=stage.get_node(rack)
  for sx in [-1,1]:
   for sz in [-1,1]:
    var loc=r.to_global(Vector3(sx*.589,0,sz*.249))
    var foot=ray(loc+Vector3.UP*.024,loc-Vector3.UP*.01)
    req(not foot.is_empty() and foot.collider==r.get_node("Body") and absf(foot.position.y-.01)<.001,rack+" shoe seats close to floor "+str(sx)+"/"+str(sz))
  for y in [.325,.929,1.530]:
   var pos=r.to_global(Vector3(.29,y,0))
   var q=ray(pos+Vector3.UP*.04,pos-Vector3.UP*.04)
   req(not q.is_empty() and q.collider==r.get_node("Body") and absf(q.position.y-(y+.003))<.0005,rack+" deck proxy contact "+str(y))
  for y in [.5,1.1,1.8]:
   var inside=r.to_global(Vector3(.15,y,-.40));var front=r.to_global(Vector3(.15,y,.40))
   req(ray(front,inside).is_empty(),rack+" no phantom solid filling open shelves "+str(y))
 var clear=[]
 for d in [1,-1]:
  var walk_result=await walk(false,d)
  clear.append(walk_result)
  req(not walk_result.blocked and walk_result.steps_accepted==96 and walk_result.terminal_x*d>2.23,"Actual 0.60m capsule clears both racks, direction="+str(d))
 var w=stage.get_node("AisleReturn");var saved=w.position;w.position.z-=.26
 await physics_frame;await physics_frame
 var blocked=[]
 for d in [1,-1]:
  var run_result=await walk(true,d);blocked.append(run_result)
  req(run_result.blocked and run_result.steps_accepted<35,"Same shelf pair blocks deliberately compressed aisle, direction="+str(d))
 w.position=saved
 await physics_frame;await physics_frame
 var restored=await walk(false,1)
 req(not restored.blocked and restored.steps_accepted==96,"Restoring fixture alone restores same walk")
 var rib={"asset":"C-SHELVING-001","candidate":"A10/G218; new optional static colliders + paired detached stockroom receiver; exact visual donor untouched","godot":Engine.get_version_info().string,"saw_native_graphics":false,"native_lod":lod_report,"base_tris_per_bay":near_sum,"coarsest_tris_per_bay":far_sum,"reported_base_vertex_attribute_index_payload_bytes":resource_bytes,"lod_index_payload_bytes":lod_bytes,"budgets_note":"Native resource variable payload; excludes allocation, metadata, draw/GPU cost. Two art mesh instances with one shared material per bay. Three unique 2048 atlas image sources shared between instances.","clear":clear,"blocked":blocked,"clear_after_restore":restored,"checks":checks,"failed":failures,"pass":failures.is_empty()}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(rib,"  ")+"\n");f.close()
 print("STOCKROOM_NATIVE ",JSON.stringify({"checks":checks.size(),"pass":failures.is_empty(),"fails":failures,"clear":clear,"blocked":blocked,"far_tris":far_sum}));stage.free();quit(0 if failures.is_empty() else 3)
