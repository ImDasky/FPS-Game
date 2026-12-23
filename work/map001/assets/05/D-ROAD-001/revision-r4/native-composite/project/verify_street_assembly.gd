extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func ray(x:float,z:float)->Dictionary:
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.3,z),Vector3(x,-.3,z),1))
func add(p:PackedScene,pos:Vector3,yaw:float=0):
 var o=p.instantiate()
 o.position=pos
 o.rotation.y=yaw
 root.add_child(o)
 return o
func run():
 var road=load("res://D-ROAD-001.tscn")
 var curb=load("res://D-CURB-001.tscn")
 var walk=load("res://D-SIDEWALK-001.tscn")
 var assembly=load("res://StreetSegment_001.tscn")
 var witness=null
 for i in range(3):
  var cell=add(assembly,Vector3(0,0,-4*i))
  need(cell.get_child_count()==5,"actual 5 constituent nodes per street scene")
  if i==0:
   witness=cell.get_node("RightWalk")
   var rr=cell.get_node("Road")
   var rc=[]
   for rmesh in [rr.meshes(rr.get_node("Near"))[0],rr.meshes(rr.get_node("Far"))[0]]:
    var counts_r=[]
    for si in range(rmesh.mesh.get_surface_count()):
     var arr=rmesh.mesh.surface_get_arrays(si)
     counts_r.append(arr[Mesh.ARRAY_INDEX].size()/3)
     for normal in arr[Mesh.ARRAY_NORMAL]:
      need(normal.y>0.0,"actual native R3 road positive normal")
     need(arr[Mesh.ARRAY_TANGENT].size()==arr[Mesh.ARRAY_VERTEX].size()*4,"actual native tangent")
    rc.append(counts_r)
   need(rc==[[6392,4808],[1600]],"exact R2 road surface roles")
   need(absf(rr.meshes(rr.get_node("Near"))[0].get_surface_override_material(1).normal_scale-.75)<.001,"actual equalized road detail normal role")
   var cc=cell.get_node("RightCurb")
   for mm in [cc.meshes(cc.get_node("Near"))[0],cc.meshes(cc.get_node("Far"))[0]]:
    need(mm.mesh.get_surface_count()==2 and mm.get_surface_override_material(0).albedo_texture.get_size()==Vector2(1024,1024),"actual R2 limestone atlas curb role")
 add(road,Vector3(20,0,0))
 add(curb,Vector3(28,0,0))
 add(walk,Vector3(28.02,0,0))
 await physics_frame
 await physics_frame
 var near=witness.meshes(witness.get_node("Near"))
 var far=witness.meshes(witness.get_node("Far"))
 var counts=[]
 for n in [near[0],far[0]]:
  need(n.mesh.get_surface_count()==2,"two distinct slab/joint roles")
  var surfaces=[]
  for j in range(n.mesh.get_surface_count()):
   var a=n.mesh.surface_get_arrays(j);surfaces.append(a[Mesh.ARRAY_INDEX].size()/3)
   need(a[Mesh.ARRAY_TANGENT].size()==a[Mesh.ARRAY_VERTEX].size()*4,"native tangent")
   var m=n.get_surface_override_material(j) as StandardMaterial3D
   need(m!=null and m.uv1_triplanar and m.uv1_world_triplanar and m.uv1_scale.is_equal_approx(Vector3(.7142857,.7142857,.7142857)) and m.normal_enabled and m.ao_enabled,"shared native world material")
  counts.append(surfaces)
 need(counts==[[8072,36],[2512,36]],"exact authored triangle/material roles")
 var hits=0
 for z in [-.25,-1.99,-2.0,-3.99,-4.0,-4.01,-7.99,-8.0,-8.01,-11.75]:
  for x in [-1.95,-.22,-.10,.01,7.99,8.10,8.22,9.95]:
   var h=ray(x,z);var goal=0.0 if x>=0 and x<=8 else .1
   need(not h.is_empty() and absf(h.position.y-goal)<.001,"composite grade "+str(x)+" "+str(z))
   if not h.is_empty():hits+=1
 need(ray(28.21,-2).is_empty(),"shifted sidewalk actual gap")
 var body=CharacterBody3D.new();body.collision_layer=0;body.collision_mask=1
 var cs=CollisionShape3D.new();var sh=CapsuleShape3D.new();sh.radius=.3;sh.height=1.7;cs.shape=sh;body.add_child(cs);root.add_child(body)
 var runs=[]
 for pair in [[9.1,-3.1,-2.0],[9.1,-4.9,2.0],[-1.1,-7.1,-2.0],[-1.1,-8.9,2.0]]:
  body.position=Vector3(pair[0],.951,pair[1]);await physics_frame
  var grounded=0;var walls=0
  for j in range(65):
   await physics_frame
   body.velocity=Vector3(0,-2,pair[2]);body.move_and_slide()
   if body.is_on_floor():grounded+=1
   if body.is_on_wall():walls+=1
  var travel=absf(body.position.z-pair[1]);need(grounded>=63 and walls==0 and travel>2.0,"walk parallel to curb across seam")
  runs.append({"x":pair[0],"start_z":pair[1],"end_z":body.position.z,"grounded":grounded,"walls":walls})
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"triangles":counts,"composite_grade_hits":hits,"four_walk_runs":runs,"scope":"actual three-bay detached Godot diagnostic, 8m carriageway + 0.2m curb + 1.8m sidewalk both sides, grade .1 provisional, no actual game controller/curb climb or Godot graphics"}))
 quit(0 if fails.is_empty() else 1)
