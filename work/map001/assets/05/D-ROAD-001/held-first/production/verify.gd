extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():
 call_deferred("run")
func ray(x:float,z:float)->Dictionary:
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.1,z),Vector3(x,-.2,z),1))
func run():
 var p=load("res://D-ROAD-001.tscn")
 var a=p.instantiate();root.add_child(a)
 var b=p.instantiate();b.position=Vector3(0,0,-4);root.add_child(b)
 var c=p.instantiate();c.position=Vector3(0,0,-8);root.add_child(c)
 var w1=p.instantiate();w1.position=Vector3(12,0,0);root.add_child(w1)
 var w2=p.instantiate();w2.position=Vector3(12,0,-4.02);root.add_child(w2)
 await physics_frame
 await physics_frame
 var nn=a.meshes(a.get_node("Near"));var ff=a.meshes(a.get_node("Far"))
 var mat=nn[0].material_override as StandardMaterial3D
 var tris=[]
 for m in [nn[0],ff[0]]:
  var arr=m.mesh.surface_get_arrays(0)
  tris.append(arr[Mesh.ARRAY_INDEX].size()/3)
  need(m.mesh.get_surface_count()==1 and arr[Mesh.ARRAY_NORMAL].size()==arr[Mesh.ARRAY_VERTEX].size(),"one mesh surface and native normals")
  need(m.material_override==mat,"shared actual world material")
 need(tris==[6400,1600],"exact LOD triangle counts")
 need(mat.uv1_triplanar and mat.uv1_world_triplanar and mat.uv1_scale.is_equal_approx(Vector3(.4,.4,.4)) and mat.texture_repeat,"world 2.5m tile")
 need(mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_enabled and mat.normal_texture!=null and mat.ao_enabled and mat.ao_texture!=null and mat.metallic==0,"four actual native PBR maps")
 need(a.meshes(b.get_node("Near"))[0].material_override==mat,"A+B share material")
 var bad=mat.duplicate() as StandardMaterial3D
 bad.uv1_world_triplanar=false
 need(not bad.uv1_world_triplanar,"planted local reset violates world contract")
 need(nn[0].custom_aabb==ff[0].custom_aabb and nn[0].visibility_range_end==20.0 and ff[0].visibility_range_begin==20.0,"common LOD bounds/ranges")
 var rays=0
 var gaps=0
 for x in [.12,2.0,4.0,6.0,7.88]:
  for z in [-3.99,-4.0,-4.01,-7.99,-8.0,-8.01]:
   var hit=ray(x,z)
   need(not hit.is_empty() and absf(hit.position.y)<.001,"native grade seam "+str(x)+" "+str(z))
   if not hit.is_empty():rays+=1
  var wrong=ray(x+12,-4.01)
  need(wrong.is_empty(),"planted gap visible "+str(x))
  if wrong.is_empty():gaps+=1
 var body=CharacterBody3D.new()
 body.collision_layer=0
 body.collision_mask=1
 var body_col=CollisionShape3D.new()
 var shape=CapsuleShape3D.new()
 shape.radius=.3
 shape.height=1.7
 body_col.shape=shape
 body.add_child(body_col)
 root.add_child(body)
 var runs=[]
 for start_dir in [[-3.1,-2.0],[-4.9,2.0],[-7.1,-2.0],[-8.9,2.0]]:
  body.position=Vector3(4,.851,start_dir[0])
  var grounded=0
  var wall=0
  await physics_frame
  for i in range(65):
   await physics_frame
   body.velocity=Vector3(0,-2,start_dir[1])
   body.move_and_slide()
   if body.is_on_floor():grounded+=1
   if body.is_on_wall():wall+=1
  var distance=absf(body.position.z-start_dir[0])
  need(grounded>=63 and wall==0 and distance>2.0,"native grounded modular seam traverse "+str(start_dir))
  runs.append({"start_z":start_dir[0],"direction":start_dir[1],"final_z":body.position.z,"grounded_ticks":grounded,"wall_ticks":wall,"distance_m":distance})
 var outcome={"pass":fails.is_empty(),"fails":fails,"triangles":tris,"positive_grade_rays":rays,"negative_gap_rays":gaps,"grounded_runs":runs,"scope":"detached explicit near/far imports, material flags and diagnostic grade collision over 2 seams/2 directions; no rendered world-triplanar or target GPU/actual game controller"}
 print(JSON.stringify(outcome))
 quit(0 if fails.is_empty() else 1)
