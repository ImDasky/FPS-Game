extends SceneTree
# Independent source-data test of previously untested rigid assembly-parent transformations.
# No renderer, changed source meshes, new gameplay systems or direct visual claims.
var checks: Array = []
var sample_records: Array = []
const ROOT="res://work/map001/assets/03/"
const IDS=["L-ROAD_MARKING-001","L-ROAD_MARKING-002"]
const PREFABS=["PF_URB_PedestrianCrossingBars_DraftFixture.tscn","PF_URB_DirectionalRoadArrow_DraftFixture.tscn"]
const SAMPLE_OFFSETS=[Vector2(0,0),Vector2(.60,0),Vector2(0,.44),Vector2(.21,.44)]
func _initialize():
 test.call_deferred()

func ck(name:String,passed:bool,observed:Variant=null):
 checks.append({"name":name,"pass":passed,"observed":observed})

func sample(mat:ShaderMaterial,world:Vector3)->Vector2:
 var delta=world-Vector3(mat.get_shader_parameter("receiver_origin_world_m"))
 var rx=Vector3(mat.get_shader_parameter("receiver_world_to_local_row_x"))
 var rz=Vector3(mat.get_shader_parameter("receiver_world_to_local_row_z"))
 return Vector2(rx.dot(delta),rz.dot(delta))

func num_mask(k:int,p:Vector2)->float:
 var sd:float
 if k==0:
  sd=INF
  for center in [-.60,0.0,.60]:
   var d=(p-Vector2(center,0)).abs()-Vector2(.16,.95)
   sd=minf(sd,maxf(d.x,d.y))
 else:
  var d=(p-Vector2(0,-.2)).abs()-Vector2(.11,.48)
  var shaft=maxf(d.x,d.y)
  var head=maxf(absf(p.x)-.42*(.65-p.y)/.47,maxf(.18-p.y,p.y-.65))
  sd=minf(shaft,head)
 return 1.0-smoothstep(-.002,.002,sd)

func count_bound(f:Node3D, material:Material)->int:
 var n:=0
 for c in f.find_children("*","MeshInstance3D",true,false):
  if c.material_override==material:n+=1
 return n

func check_samples(f:Node3D,material:ShaderMaterial,k:int,label:String):
 var max_coord:=0.0
 var max_mask:=0.0
 var obs:Array=[]
 for o in SAMPLE_OFFSETS:
  var l=Vector3(1.25+o.x,0,1.25+o.y)
  var world=f.global_transform*l
  var new=sample(material,world)
  var a=num_mask(k,new-Vector2(1.25,1.25))
  var want=num_mask(k,o)
  max_coord=maxf(max_coord,new.distance_to(Vector2(l.x,l.z)))
  max_mask=maxf(max_mask,absf(a-want))
  obs.append({"local_offset":[o.x,o.y],"structural_recomputed_mask":a,"expected":want,"world_position":[world.x,world.y,world.z]})
 ck(label+" actual native material uniform reconstruction",max_coord<=.00001,max_coord)
 ck(label+" original four control mask values invariant",max_mask<=.00001,max_mask)
 sample_records.append({"label":label,"observed_uniform_origin":str(material.get_shader_parameter("receiver_origin_world_m")),"observed_row_x":str(material.get_shader_parameter("receiver_world_to_local_row_x")),"observed_row_z":str(material.get_shader_parameter("receiver_world_to_local_row_z")),"controls":obs})

func test():
 var stock=load(ROOT+"K-ASPHALT-004/r1/production/MAT_Halewick_Physical.tres") as Material
 for i in range(2):
  var path=ROOT+IDS[i]+"/draft02-local-receiver/native/"+PREFABS[i]
  var packed=load(path) as PackedScene
  var a=Node3D.new()
  var b=Node3D.new()
  root.add_child(a)
  root.add_child(b)
  var first=packed.instantiate()
  var second=packed.instantiate()
  a.add_child(first)
  b.position=Vector3(20,0,8)
  b.add_child(second)
  await process_frame
  await process_frame
  var m1=first.get("bound_material") as ShaderMaterial
  var m2=second.get("bound_material") as ShaderMaterial
  var tm=first.get("paint_material") as ShaderMaterial
  var untouched=m2.get_shader_parameter("receiver_origin_world_m")
  ck(IDS[i]+" initial 32 exact bound source meshes, two placement-owned materials, shader shared",m1!=null and m2!=null and m1!=m2 and m1!=tm and m1.shader==tm.shader and m2.shader==tm.shader and count_bound(first,m1)==32 and count_bound(second,m2)==32)
  check_samples(first,m1,i,IDS[i]+" initial")
  # Only parent moves. The child local transform stays identity.
  a.transform=Transform3D(Basis(Vector3.UP,PI/3),Vector3(8.0,1.3,-3.2))
  await process_frame
  await process_frame
  ck(IDS[i]+" parent rigid transform notification changed only first bound uniforms",first.get("binding_valid") and first.get("bound_material")==m1 and first.transform.is_equal_approx(Transform3D.IDENTITY) and Vector3(m1.get_shader_parameter("receiver_origin_world_m")).is_equal_approx(first.global_transform.origin) and m2.get_shader_parameter("receiver_origin_world_m")==untouched and count_bound(first,m1)==32)
  check_samples(first,m1,i,IDS[i]+" moved and yawed parent")
  # Mirror parent deliberately; invalid rigid orientation must fail safely restoring source.
  a.transform=Transform3D(Basis(Vector3(-1,0,0),Vector3(0,1,0),Vector3(0,0,1)),Vector3(8.0,1.3,-3.2))
  await process_frame
  await process_frame
  ck(IDS[i]+" reflected-parent negative restores original physical stock material on 32 nodes",not first.get("binding_valid") and count_bound(first,stock)==32 and count_bound(second,m2)==32 and m2.get_shader_parameter("receiver_origin_world_m")==untouched,count_bound(first,stock))
  a.transform=Transform3D(Basis(Vector3.UP,-PI/4),Vector3(-5.0,.7,11.0))
  await process_frame
  await process_frame
  ck(IDS[i]+" restored rigid parent reuses same bound material and 32 original meshes",first.get("binding_valid") and first.get("bound_material")==m1 and count_bound(first,m1)==32 and m2.get_shader_parameter("receiver_origin_world_m")==untouched,count_bound(first,m1))
  check_samples(first,m1,i,IDS[i]+" restored moved and yawed parent")
  ck(IDS[i]+" second independent parent and unchanged template retained",count_bound(second,m2)==32 and Vector3(tm.get_shader_parameter("receiver_origin_world_m")).is_zero_approx())
  a.queue_free()
  b.queue_free()
  await process_frame
 var n=checks.filter(func(x):return x.pass).size()
 var report={"scope":"Actual Godot existing imported source graph, independent parent transform and reflection negative, numerical original mask using actual observed native uniforms, no GPU/raster/render/AAA acceptance","engine":Engine.get_version_info(),"count":checks.size(),"pass_count":n,"checks":checks,"sample_records":sample_records}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 f.store_string(JSON.stringify(report,"  ")+"\n")
 f.close()
 print("PARENT_TRANSFORM_ROAD_CHECKS ",n,"/",checks.size())
 quit(0 if n==checks.size() else 1)
