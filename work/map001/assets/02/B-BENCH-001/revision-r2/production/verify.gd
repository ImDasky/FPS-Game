extends SceneTree
var fail:Array[String]=[]
func need(b:bool,s:String):
 if not b:fail.append(s)
func _initialize():call_deferred("run")
func ray(a:Vector3,b:Vector3)->Dictionary:return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func run():
 var n=load("res://B-BENCH-001.tscn").instantiate();root.add_child(n);await physics_frame;await physics_frame
 var near=n.meshes(n.get_node("Near"));var far=n.meshes(n.get_node("Far"));need(near.size()==1 and far.size()==1,"actual one merged per LOD")
 var counts=[];var roles=[]
 for mm in [near[0],far[0]]:
  need(mm.mesh.get_surface_count()==3,"three actual PBR roles")
  var total=0
  for i in range(mm.mesh.get_surface_count()):
   var a=mm.mesh.surface_get_arrays(i);total+=a[Mesh.ARRAY_INDEX].size()/3;var ns=a[Mesh.ARRAY_NORMAL];var ts=a[Mesh.ARRAY_TANGENT]
   need(ts.size()==ns.size()*4,"native tangent cardinality")
   for j in ns.size():
    var v=Vector3(ts[4*j],ts[4*j+1],ts[4*j+2]);need(v.is_finite() and absf(v.length()-1)<.002 and absf(v.dot(ns[j]))<.002 and absf(absf(ts[4*j+3])-1)<.001,"native tangent")
   var m=mm.mesh.surface_get_material(i) as StandardMaterial3D;need(m!=null,"native role")
   if m.normal_enabled:need(m.normal_texture!=null and m.albedo_texture!=null and m.roughness_texture!=null,"actual native wood PBR")
   roles.append({"name":m.resource_name,"metal":m.metallic,"normal":m.normal_enabled})
  counts.append(total)
 need(counts==[2464,1376],"exact authored triangles")
 need(near[0].visibility_range_end==10.0 and far[0].visibility_range_begin==10.0,"actual configured 10m LOD")
 var hits=0;var feet=0
 for y in [-.25,-.16,-.07,.02,.11]:
  var top=.455-(.017/.36)*(y+.25)
  for x in [-.66,.66]:
   var h=ray(Vector3(x,.55,-y),Vector3(x,.38,-y));need(not h.is_empty() and absf(h.position.y-top)<.003,"seat proxy contact");if not h.is_empty():hits+=1
 for x in [-.66,.66]:
  for y in [-.285,.261]:
   var h=ray(Vector3(x,-.2,-y),Vector3(x,.02,-y));need(not h.is_empty() and absf(h.position.y)<.0001,"ground foot pad");if not h.is_empty():feet+=1
 need(ray(Vector3(0,.22,-.5),Vector3(0,.22,.5)).is_empty(),"open center underneath")
 need(not ray(Vector3(0,.69,.3),Vector3(0,.69,-.45)).is_empty(),"back visual proxy")
 print(JSON.stringify({"pass":fail.is_empty(),"fails":fail,"triangles":counts,"role_metrics":roles,"actual_seat_proxy_hits":hits,"actual_grade_pads":feet,"scope":"detached actual geometry/native three materials/tangents/10m ranges and approximate static game prop proxies, not actual player or GPU/real furniture design"}));quit(0 if fail.is_empty() else 1)
