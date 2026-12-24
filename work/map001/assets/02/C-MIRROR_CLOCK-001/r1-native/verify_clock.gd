extends SceneTree
const PATH="res://Map001/Props/C-MIRROR_CLOCK-001/C-MIRROR_CLOCK-001.tscn"
var fails=[];var checks=0
func ok(c:bool,s:String):checks+=1;if not c:fails.append(s)
func _initialize():call_deferred("run")
func ray(a:Vector3,b:Vector3)->Dictionary:return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func run():
 var sc=load(PATH)
 var c=sc.instantiate(); root.add_child(c)
 var wrong=sc.instantiate();wrong.position=Vector3(.42,0,.012);root.add_child(wrong)
 await physics_frame;await physics_frame
 var sums={};var winding={};var degens={}
 for lev in ["Near","Far"]:
  var node=c.get_node(lev);var m=node.mesh
  ok(m!=null and m.get_surface_count()==4,"four material bands "+lev)
  ok(m==wrong.get_node(lev).mesh,"mesh cached across instances "+lev)
  var bounds=m.get_aabb()
  ok(abs(bounds.size.x-.320)<.0004 and abs(bounds.size.y-.320)<.0004 and abs(bounds.size.z-.044)<.00005 and abs(bounds.position.z)<.00001,"wall origin and 320x320x44 envelope "+lev+" "+str(bounds))
  var ts=0; winding[lev]=[];degens[lev]=[]
  var mins=[];var maxs=[]
  for j in range(m.get_surface_count()):
   var arr=m.surface_get_arrays(j);var vs=arr[Mesh.ARRAY_VERTEX];var ns=arr[Mesh.ARRAY_NORMAL]
   var ii=arr[Mesh.ARRAY_INDEX];var uv=arr[Mesh.ARRAY_TEX_UV];var tang=arr[Mesh.ARRAY_TANGENT];ts+=ii.size()/3
   ok(ns.size()==vs.size() and uv.size()==vs.size() and tang.size()==vs.size()*4,"actual vertex array "+lev+" slot "+str(j))
   var backfacing=0;var zero=0;var zmin=INF;var zmax=-INF
   for v in vs:zmin=minf(zmin,v.z);zmax=maxf(zmax,v.z)
   for k in range(0,ii.size(),3):
    var a=ii[k];var b=ii[k+1];var d=ii[k+2]
    var ng=(vs[b]-vs[a]).cross(vs[d]-vs[a]);var vn=(ns[a]+ns[b]+ns[d]).normalized()
    if ng.length_squared()<1e-24:zero+=1
    elif ng.normalized().dot(vn)>0.0:backfacing+=1
   ok(backfacing==0,"winding agrees with declared normal "+lev+" "+str(j)+" "+str(backfacing))
   ok(zero==0,"no degenerate triangles "+lev+" "+str(j)+" "+str(zero))
   winding[lev].append(backfacing);degens[lev].append(zero);mins.append(zmin);maxs.append(zmax)
  ok(abs(mins[2]-.0246)<.00005 and abs(maxs[2]-.0246)<.00005 and mins[3]>.038 and maxs[3]>.0439,"physical recessed face and proud lens")
  var da=m.surface_get_arrays(2);var tt=da[Mesh.ARRAY_TANGENT]
  var gen=SurfaceTool.new();gen.begin(Mesh.PRIMITIVE_TRIANGLES)
  for id in da[Mesh.ARRAY_INDEX]:
   gen.set_normal(da[Mesh.ARRAY_NORMAL][id]);gen.set_uv(da[Mesh.ARRAY_TEX_UV][id]);gen.add_vertex(da[Mesh.ARRAY_VERTEX][id])
  gen.generate_tangents();var control=gen.commit_to_arrays()[Mesh.ARRAY_TANGENT]
  ok(absf(tt[3]-control[3])<.001 and absf(tt[0]-control[0])<.001,"native Mikk tangent matches independent UV/normal-only reconstruction")
  var z0=INF;var z1=-INF;var ma=m.surface_get_arrays(1)
  for v in ma[Mesh.ARRAY_VERTEX]:
   var rad=Vector2(v.x,v.y).length()
   if rad>.00125 and rad<.0015:z0=minf(z0,v.z);z1=maxf(z1,v.z)
  ok(z0<.027 and z1>.031,"continuous shaft rings bridge hand gaps and seat in both collars")
  var dial=m.surface_get_material(2);ok(dial.albedo_texture.get_size()==Vector2(1024,1024) and dial.normal_enabled and dial.normal_texture.get_size()==Vector2(1024,1024) and dial.roughness_texture.get_size()==Vector2(1024,1024),"printed dial channels")
  sums[lev]=ts
  # Export exact live engine mesh to temporary interoperable GLB for offline inspection only.
  var holder=Node3D.new();holder.name="RillInspection"+lev
  var stream=MeshInstance3D.new();stream.name="Rill"+lev;stream.mesh=m;holder.add_child(stream);stream.owner=holder
  var gd=GLTFDocument.new();var st=GLTFState.new();var e=gd.append_from_scene(holder,st)
  ok(e==OK,"export appending "+lev)
  var outs=OS.get_cmdline_user_args()
  if outs.size():ok(gd.write_to_filesystem(st,outs[0]+"/clock-"+lev+".glb")==OK,"write actual interop mesh "+lev)
  holder.free()
 ok(sums.Near>sums.Far*2 and sums.Near<7400,"distance mesh savings "+str(sums))
 ok(c.get_node("Near").visibility_range_end==7 and c.get_node("Far").visibility_range_begin==7,"matching native LOD handoff")
 var front=ray(Vector3(0,0,.10),Vector3(0,0,-.02));var back=ray(Vector3(0,0,-.08),Vector3(0,0,.09))
 ok(front.get("collider")==c.get_node("WallDressingProxy") and abs(front.position.z-.044)<.00005,"front envelope proxy")
 ok(back.get("collider")==c.get_node("WallDressingProxy") and abs(back.position.z)<.00005,"wall seat")
 var wrongback=ray(Vector3(.42,0,-.08),Vector3(.42,0,.09))
 ok(wrongback.get("collider")==wrong.get_node("WallDressingProxy") and abs(wrongback.position.z-.012)<.00005,"deliberate floating-by-12mm control detected")
 ok(ray(Vector3(.166,0,.08),Vector3(.166,0,-.02)).is_empty(),"outside fixture no phantom collision")
 print(JSON.stringify({"pass":fails.is_empty(),"checks":checks,"failures":fails,"triangles":sums,"surface_winding_errors":winding,"degenerate_triangles":degens,"scope":"detached native geometry, actual mesh array and static proxy only; not a functional timepiece, GPU performance, visual approval or live map placement"}))
 c.free();wrong.free();quit(0 if fails.is_empty() else 1)
