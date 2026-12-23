extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func ray(a:Vector3,b:Vector3)->Dictionary:
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func run():
 var t=load("res://C-TABLE-001.tscn").instantiate();root.add_child(t)
 await physics_frame
 await physics_frame
 var n=t.meshes(t.get_node("Near"));var f=t.meshes(t.get_node("Far"));need(n.size()==1 and f.size()==1,"single native mesh each")
 var counts=[];var arrays_ok=true
 for mm in [n[0],f[0]]:
  need(mm.mesh.get_surface_count()==1,"single material")
  var a=mm.mesh.surface_get_arrays(0);counts.append(a[Mesh.ARRAY_INDEX].size()/3)
  need(a[Mesh.ARRAY_TANGENT].size()==a[Mesh.ARRAY_VERTEX].size()*4,"tangent array")
  need(mm.mesh.surface_get_material(0)!=null,"PBR material imported")
  need(mm.custom_aabb.position.is_equal_approx(Vector3(-.54,0,-.36)) and mm.custom_aabb.size.is_equal_approx(Vector3(1.08,.745,.72)),"common bounds")
 need(counts==[2036,788],"actual authored triangle counts")
 need(n[0].visibility_range_end==8.0 and f[0].visibility_range_begin==8.0,"actual 8m LOD contract")
 var top_count=0;var feet=0
 for pair in [[0.,0.],[-.45,-.25],[.45,-.25],[-.45,.25],[.45,.25]]:
  var h=ray(Vector3(pair[0],1,pair[1]),Vector3(pair[0],.5,pair[1]));need(not h.is_empty() and absf(h.position.y-.745)<.0001,"top proxy");if not h.is_empty():top_count+=1
 for x in [-.48,.48]:
  for z in [-.30,.30]:
   var h=ray(Vector3(x,-.2,z),Vector3(x,.070,z));need(not h.is_empty() and absf(h.position.y)<.0001,"seated leg sole");if not h.is_empty():feet+=1
 need(ray(Vector3(0,.25,-.5),Vector3(0,.25,.5)).is_empty(),"under-table open space")
 need(t.get_node("TableProxy").get_child_count()==9,"separate nine static proxy pieces")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"triangles":counts,"tabletop_proxy_hits":top_count,"four_floor_hits":feet,"scope":"detached actual native mesh, LOD and 9 simple visual-game prop static proxies; no player integration or graphical performance"}))
 quit(0 if fails.is_empty() else 1)
