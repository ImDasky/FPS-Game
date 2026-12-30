extends SceneTree
var checks={}
var failures=[]
func ck(k:String,v:bool):
 checks[k]=v
 if not v:failures.append(k)
func _initialize():run.call_deferred()
# Actual opened native imported indexed triangles, direct ray math independent of PhysicsServer micro-thickness triangle cooking.
func tris(m:MeshInstance3D):
 var a=m.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var res=[]
 for i in range(0,ix.size(),3):res.append([m.to_global(v[ix[i]]),m.to_global(v[ix[i+1]]),m.to_global(v[ix[i+2]])])
 return res
func first(a:Vector3,dir:Vector3,tmax:float,tri:Array):
 var best=INF
 for p in tri:
  var e=p[1]-p[0];var f=p[2]-p[0];var h=dir.cross(f);var det=e.dot(h)
  if absf(det)<.00000000001:continue
  var s=a-p[0];var u=s.dot(h)/det;if u<-.000001 or u>1.000001:continue
  var q=s.cross(e);var v=dir.dot(q)/det;if v<-.000001 or u+v>1.000001:continue
  var d=f.dot(q)/det
  if d>0 and d<tmax and d<best:best=d
 return best
func same_mesh(a:Mesh,b:Mesh):
 var x=a.surface_get_arrays(0);var y=b.surface_get_arrays(0)
 for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:if x[k]!=y[k]:return false
 return a.resource_path==b.resource_path
func vec(x:Array):return Vector3(x[0],x[1],x[2])
func run():
 var old=load("res://PF_AldwychWeatheredMasterOriginalControl_001.tscn").instantiate();root.add_child(old);old.position.x=40.
 var r=load("res://PF_AldwychRegisteredPaintedTimberReceiver_001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var n=r.get_node("Aldwych");var o=old.get_node("Aldwych");var expected=JSON.parse_string(FileAccess.get_file_as_string("res://registered-paint-geometry.json"))
 var old_mesh_count=0
 for x in old.find_children("*","MeshInstance3D",true,false):
  var p=old.get_path_to(x);var y=r.get_node(p)as MeshInstance3D;old_mesh_count+=1
  ck("unchanged actual original mesh arrays material and relative transform "+str(p),same_mesh(x.mesh,y.mesh)and x.material_override==y.material_override and x.transform==y.transform)
 for q in old.find_children("*","CollisionShape3D",true,false):
  var p=old.get_path_to(q);var y=r.get_node(p)as CollisionShape3D
  ck("actual inherited nominal static collision reference + local transform unchanged "+str(p),q.shape==y.shape and q.transform==y.transform)
 for cam in old.find_children("*","Camera3D",true,false):
  var p=old.get_path_to(cam);var x=r.get_node(p)
  ck("unchanged actual original and macro diagnostic native camera "+str(p),cam.transform==x.transform and cam.fov==x.fov)
 var boards=[[],[]];var coats=[[],[]];var cnt={}
 for t in [0,1]:
  var tier="Near"if t==0 else "Far"
  boards[t]=tris(n.get_node(tier+"/Timber"))+tris(n.get_node(tier+"/Slats"))
  var m=n.get_node(tier+"/PaintFilm")as MeshInstance3D;coats[t]=tris(m);cnt[tier]=coats[t].size()
  var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var ix=ar[Mesh.ARRAY_INDEX];var ok=vv.size()==uv.size()and nn.size()==vv.size()and ar[Mesh.ARRAY_TANGENT].size()==vv.size()*4 and ix.size()/3==int(expected.roles[tier].triangles)
  for k in vv.size():ok=ok and vv[k].is_finite()and uv[k].is_finite()and nn[k].is_finite()and nn[k].length()>.99
  ck("actual separate film native finite geometry UV normal triangle count "+tier,ok)
  var ma=m.material_override as StandardMaterial3D;ck("actual four registered photographic material roles; dielectric, no height bound "+tier,ma and ma.albedo_texture.resource_path.ends_with("distressed_painted_planks_basecolor_sRGB_2k.png") and ma.normal_texture.resource_path.ends_with("distressed_painted_planks_normalGL_2k.png") and ma.roughness_texture.resource_path.ends_with("distressed_painted_planks_roughness_2k.png") and ma.ao_texture.resource_path.ends_with("distressed_painted_planks_AO_2k.png") and ma.normal_scale==1.0 and ma.roughness==1.0 and ma.metallic==0.0 and ma.ao_enabled and ma.normal_enabled and not ma.texture_repeat and not ma.heightmap_enabled)
  ck("actual exact prior 12m LOD threshold "+tier,m.visibility_range_end==12. if t==0 else m.visibility_range_begin==12.)
 var heights=[];var rear=[];var rows=[]
 for p in expected.actual_peel_probes:
  var P=n.to_global(vec(p.actual_underlying_point_world_local_m));var C=n.to_global(vec(p.coated_point_world_local_m));var norm=n.global_transform.basis*vec(p.normal);norm=norm.normalized()
  var A=P+norm*.002;var B=C+norm*.002
  var basep=first(A,-norm,.004,boards[0]);var film=first(A,-norm,.004,coats[0]);var basec=first(B,-norm,.004,boards[0]);var filmc=first(B,-norm,.004,coats[0])
  var name=p.component;var valid=is_finite(basep)and is_finite(basec)and is_finite(filmc)
  var exposed=valid and (not is_finite(film)or film>=basep-.000015)
  var dep=(basec-filmc)*1000. if valid else -1.
  if valid:heights.append(dep)
  ck("actual source revealed wood inside real absent film notch "+name,exposed)
  ck("actual adjacent physical film above original source face "+name,valid and dep>.08 and dep<.25)
  rows.append({"component":name,"actual_source_exposed_hit_m":basep if is_finite(basep)else null,"actual_coat_at_peel_m":film if is_finite(film)else null,"coat_adjacent_real_source_projection_mm":dep,"actual_peel_exposed":exposed})
 for x in [.83,1.96]:
  for t in [0,1]:
   for i in range(17):
    var y=1.101+i*.065+.0325
    var a=Vector3(x,y,.55);ck("original actual louvre gap not filled by additional physical coating %.2f %d %d"%[x,t,i],not is_finite(first(a,Vector3(0,0,-1),.35,coats[t])))
 var result={"scope":"Actual loaded original old geometry/collision/camera parity, actual new physical coating via direct native imported indexed-ray math. No native GPU, real paint chemistry, real engineering or whole map art approval.","checks":checks,"failed":failures,"metrics":{"unchanged_original_actual_mesh_placements":old_mesh_count,"new_film_triangle_counts":cnt,"actual_adjacent_coat_projection_mm_minmax":[heights.min(),heights.max()],"actual_selected_peel_probes":rows,"actual_louvre_gap_near_far_count":68}}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("ALDWYCH_PAINT_MASTER ",checks.size()-failures.size(),"/",checks.size()," ",failures," coat projection ",result.metrics.actual_adjacent_coat_projection_mm_minmax);quit(0 if failures.is_empty()else 6)
