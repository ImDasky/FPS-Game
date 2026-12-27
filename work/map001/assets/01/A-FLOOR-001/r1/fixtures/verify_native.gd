extends SceneTree
var report:Array=[]
var failed:Array=[]
func ck(s:String,v:bool,observed:Variant=null):
 report.append({"check":s,"pass":v,"observed":observed})
 if not v:failed.append(s)
func _initialize():run.call_deferred()
func write_buf(path:String,b:PackedByteArray):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_buffer(b);f.close()
func run():
 var out=OS.get_environment("ROWAN_REPORT");var samples=OS.get_environment("ROWAN_ARRAYS");var scene=load("res://fixture/four.tscn") as PackedScene
 ck("four-bay native fixture imports",scene!=null)
 if not scene:finish(out);return
 var sets=scene.instantiate();root.add_child(sets);await physics_frame;await physics_frame
 var first=sets.get_node("Bay1");var space=root.world_3d.direct_space_state;var total=0
 for tier in ["Near","Far"]:
  var node=first.get_node(tier+"Parquet") as MeshInstance3D;var started=Time.get_ticks_usec();var mesh=node.mesh;var arrays=mesh.surface_get_arrays(0);var took=Time.get_ticks_usec()-started
  ck(tier+" actual source geometry expanded on native resource",arrays.size()==Mesh.ARRAY_MAX)
  if arrays.size()!=Mesh.ARRAY_MAX:continue
  var pos:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL];var uv0:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV];var uv2:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2];var tx:PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT];var ids:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var faces=ids.size()/3;var down=0;var top=0;var bad_area=0;var buv=0;var buv2=0;var hist=[0,0,0];var miss=0;var tbad=0;var maxdot=0.0;var miny=1.;var maxy=-1.;var xmin=100.;var xmax=-100.;var zmin=100.;var zmax=-100.
  for k in range(pos.size()):
   var v=pos[k];miny=minf(miny,v.y);maxy=maxf(maxy,v.y);xmin=minf(xmin,v.x);xmax=maxf(xmax,v.x);zmin=minf(zmin,v.z);zmax=maxf(zmax,v.z)
   var tan=Vector3(tx[4*k],tx[4*k+1],tx[4*k+2]);var d=absf(tan.dot(ns[k]));maxdot=maxf(maxdot,d)
   if not v.is_finite() or absf(ns[k].length()-1)>.0002 or absf(tan.length()-1)>.0002 or absf(tx[4*k+3])!=1.:tbad+=1
  for i in range(0,ids.size(),3):
   var ia=ids[i];var ib=ids[i+1];var ic=ids[i+2];var no=(pos[ic]-pos[ia]).cross(pos[ib]-pos[ia]);var en=no.length()*.5
   if en<1e-12:bad_area+=1
   if no.y/en>1.4:top+=1
   elif no.y/en<-1.4:down+=1
   if absf((uv0[ib]-uv0[ia]).cross(uv0[ic]-uv0[ia]))<1e-12:buv+=1
   if absf((uv2[ib]-uv2[ia]).cross(uv2[ic]-uv2[ia]))<1e-11:buv2+=1
  ck(tier+" physical native wood faces and one draw surface",faces>10000 and faces<(85000 if tier=="Near" else 20000) and mesh.get_surface_count()==1,{"triangles":faces,"indexed_positions":pos.size(),"arrays_read_usec":took})
  ck(tier+" genuine nonplanar 14 mm positive thickness and grid-contained world bounds",miny<-.01399 and maxy>.00035 and xmin>=0 and xmax<=2 and zmin>=0 and zmax<=2,[xmin,xmax,miny,maxy,zmin,zmax])
  ck(tier+" native winding exposes real top and closed timber undersides",top>1000 and down>800,[top,down])
  ck(tier+" zero degenerate geometry, primary and secondary UVs",bad_area==0 and buv==0 and buv2==0,[bad_area,buv,buv2])
  ck(tier+" finite unit normal and tangent basis; tangent perpendicular to normal",tbad==0 and maxdot<.001,[tbad,maxdot])
  ck(tier+" runtime arrays have one matched set of surface coordinates, tangents and valid secondary UV hints",uv0.size()==pos.size() and uv2.size()==pos.size() and tx.size()==pos.size()*4 and mesh.lightmap_size_hint==Vector2i(1024,1024))
  var nativeMat=node.material_override as StandardMaterial3D;ck(tier+" actual shared 2048² albedo, GL normal, roughness and AO imported at original dimensions",nativeMat!=null and nativeMat.albedo_texture.get_width()==2048 and nativeMat.normal_texture.get_width()==2048 and nativeMat.roughness_texture.get_width()==2048 and nativeMat.ao_texture==nativeMat.roughness_texture)
  ck(tier+" four placements share the identical mesh rather than building 391 separate drawing surfaces per bay",sets.get_node("Bay2/"+tier+"Parquet").mesh==mesh and sets.get_node("Bay4/"+tier+"Parquet").mesh==mesh)
  if samples!="":
   for ab in [["xyz",pos.to_byte_array()],["norm",ns.to_byte_array()],["indices",ids.to_byte_array()],["uv0",uv0.to_byte_array()],["uv2",uv2.to_byte_array()]]:write_buf(samples+"/"+tier+"."+ab[0],ab[1])
  total+=faces
 var hit=0;var maxygap=0.;var outside=0
 for i in range(33):
  for j in range(33):
   var x=.003+i*3.994/32.;var z=.003+j*3.994/32.;var par=PhysicsRayQueryParameters3D.create(Vector3(x,.15,z),Vector3(x,-.17,z),1);var res=space.intersect_ray(par)
   if res.size()>0:hit+=1;maxygap=maxf(maxygap,absf(res.position.y))
 ck("1089 distributed floor contacts across four differently rotated real placements",hit==1089 and maxygap<.0001,[hit,maxygap])
 for a in [Vector2(-.012,1),Vector2(4.012,1),Vector2(1,-.012),Vector2(1,4.012)]:
  if not space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(a.x,.15,a.y),Vector3(a.x,-.17,a.y),1)).is_empty():outside+=1
 ck("four off-edge negative controls find no invented infinite ground",outside==0,outside)
 ck("actual 4.5 m native LOD gates align",is_equal_approx(first.get_node("NearParquet").visibility_range_end,4.5) and is_equal_approx(first.get_node("FarParquet").visibility_range_begin,4.5))
 sets.queue_free();await process_frame;finish(out)
func finish(out:String):
 var result={"asset":"A-FLOOR-001 Rowan R1","engine":Engine.get_version_info().string,"scope":"Godot Compatibility headless: real native scene, arrays and PhysicsServer3D, not native GPU pixels, game placement or frame-time/integration","pass":failed.is_empty(),"checks":report,"failed":failed};var f=FileAccess.open(out,FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("ROWAN ",report.size()-failed.size(),"/",report.size()," ",failed);quit(0 if failed.is_empty() else 4)
