extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b: fails.append(s)
func _initialize():
 call_deferred("run")
func probe(a:Vector3,b:Vector3)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,1);return root.world_3d.direct_space_state.intersect_ray(q)
func run():
 var scene=load("res://C-CHAIR-001.tscn")
 var c=scene.instantiate();root.add_child(c)
 var lifted=scene.instantiate();lifted.position=Vector3(2,.027,0);root.add_child(lifted)
 await physics_frame
 await physics_frame
 var near=c.meshes(c.get_node("Near"));var far=c.meshes(c.get_node("Far"))
 need(near.size()==1 and far.size()==1,"one batched imported mesh per LOD")
 var tris=[]
 for mesh_instance in [near[0],far[0]]:
  var mm=mesh_instance.mesh;need(mm.get_surface_count()==1,"one material surface")
  var arrays=mm.surface_get_arrays(0);tris.append(arrays[Mesh.ARRAY_INDEX].size()/3)
  need(arrays[Mesh.ARRAY_TANGENT].size()==arrays[Mesh.ARRAY_VERTEX].size()*4,"native tangents match vertices")
  var mat=mm.surface_get_material(0) as StandardMaterial3D
  need(mat!=null and mat.albedo_texture!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null and mat.metallic==0.0,"native actual PBR channels")
 need(tris==[3396,1244],"exact source triangle counts")
 need(near[0].custom_aabb==far[0].custom_aabb and near[0].custom_aabb.has_volume() and near[0].custom_aabb.encloses(near[0].mesh.get_aabb()) and far[0].custom_aabb.encloses(far[0].mesh.get_aabb()),"common explicit enclosing LOD bounds")
 need(near[0].visibility_range_end==12.0 and far[0].visibility_range_begin==12.0,"LOD threshold")
 need(c.get_node("ChairCollision").get_child_count()==7,"separate seven visual collision proxies")
 var feet=[]
 var lifted_feet=[]
 var foot_shapes=[]
 for x in [-.194,.194]:
  var h=probe(Vector3(x,-.5,.205),Vector3(x,.18,.205))
  need(not h.is_empty() and absf(h.position.y)<.002,"front sole seated "+str(x))
  feet.append(h.get("position",Vector3.INF))
  foot_shapes.append(h.get("shape",-1))
  var neg=probe(Vector3(x+2,-.5,.205),Vector3(x+2,.18,.205))
  need(not neg.is_empty() and absf(neg.position.y-.027)<.002 and absf(neg.position.y)>.02,"lifted front negative "+str(x))
  lifted_feet.append(neg.get("position",Vector3.INF))
 for x in [-.184,.184]:
  var h=probe(Vector3(x,-.5,-.218),Vector3(x,.18,-.218))
  need(not h.is_empty() and absf(h.position.y)<.002,"rear sole seated "+str(x))
  feet.append(h.get("position",Vector3.INF))
  foot_shapes.append(h.get("shape",-1))
  var neg=probe(Vector3(x+2,-.5,-.218),Vector3(x+2,.18,-.218))
  need(not neg.is_empty() and absf(neg.position.y-.027)<.002 and absf(neg.position.y)>.02,"lifted rear negative "+str(x))
  lifted_feet.append(neg.get("position",Vector3.INF))
 var seat=probe(Vector3(0,.60,.015),Vector3(0,.40,.015))
 need(not seat.is_empty() and seat.position.y>=.43 and seat.position.y<=.46,"seat collision height")
 var back=probe(Vector3(0,.819,-.50),Vector3(0,.819,.1))
 need(not back.is_empty(),"back rail seated collision")
 var lower=probe(Vector3(0,.615,-.50),Vector3(0,.615,.1))
 need(not lower.is_empty(),"lower back rail collision")
 need(probe(Vector3(0,.109,-.65),Vector3(0,.109,.65)).is_empty(),"open underside clear")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"tris":tris,"feet":feet,"lifted_feet":lifted_feet,"foot_shapes":foot_shapes,"lower_back":lower.get("position"),"seat":seat.get("position"),"back":back.get("position"),"scope":"detached native import/physics, no rendered pixels or actual playable integration; +27mm deliberate floor-negative"}))
 quit(0 if fails.is_empty() else 1)
