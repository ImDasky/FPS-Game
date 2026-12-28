extends SceneTree
# Register actual originally authored finish geometry; no nominal plane assumption.
const COUNT=54
const LIMIT_X=Vector2(.57,1.13)
const LIMIT_Z=Vector2(.61,1.15)
var candidates=[]
var primary:Mesh
func halton(x:int,r:int):
 var f=1.;var z=0.;var q=x
 while q>0:
  f/=r;z+=f*(q%r);q=floori(float(q)/r)
 return z
func hit(x:float,z:float):
 var p=Vector2(x,z);var top=-1000.;var hit_id=-1
 for t in candidates:
  var a:Vector3=t[1];var b:Vector3=t[2];var c:Vector3=t[3]
  var A=Vector2(a.x,a.z);var B=Vector2(b.x,b.z)-A;var C=Vector2(c.x,c.z)-A;var D=p-A
  var det=B.cross(C)
  if absf(det)<1.e-12:continue
  var u=D.cross(C)/det;var v=B.cross(D)/det
  if u<-.00001 or v<-.00001 or u+v>1.00001:continue
  var h=a.y+u*(b.y-a.y)+v*(c.y-a.y)
  if h>top:top=h;hit_id=t[0]
 return [top,hit_id]
func _init():
 primary=load("res://near-original.res") as Mesh
 if not primary:quit(1);return
 var tri_count=0
 for surface in primary.get_surface_count():
  var a=primary.surface_get_arrays(surface);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  for j in range(0,ix.size(),3):
   var v0=p[ix[j]];var v1=p[ix[j+1]];var v2=p[ix[j+2]];var mi=v0.min(v1).min(v2);var ma=v0.max(v1).max(v2)
   tri_count+=1
   if ma.x<LIMIT_X.x or mi.x>LIMIT_X.y or ma.z<LIMIT_Z.x or mi.z>LIMIT_Z.y:continue
   if ma.y<-.012:continue
   candidates.append([tri_count-1,v0,v1,v2])
 var points=PackedVector3Array();var normals=PackedVector3Array();var uv=PackedVector2Array();var uv2=PackedVector2Array();var colors=PackedColorArray();var faces=PackedInt32Array()
 var m=ArrayMesh.new();m.resource_name="Ternwell actual authored floor dust billboards"
 var quad=[Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1)]
 var entries=[];var lo=Vector3(10,10,10);var hi=-lo;var min_h=1.;var max_h=-1.
 for i in COUNT:
  var base=i+17
  var x=lerpf(LIMIT_X.x,LIMIT_X.y,halton(base,2));var z=lerpf(LIMIT_Z.x,LIMIT_Z.y,halton(base,3))
  var hh=hit(x,z)
  if hh[1]<0 or hh[0]<-.012 or hh[0]>.008:push_error("original floor contact absent");quit(2);return
  var p=Vector3(x,hh[0]+.0018,z)
  var phase=halton(base,5);var lift=halton(base,7);var style=roundf(halton(base,11)*255.)/255.;var size=roundf(halton(base,13)*255.)/255.
  var at=points.size()
  for q in quad:
   points.append(p+Vector3((q.x-.5)*.01,(.5-q.y)*.01,0.));normals.append(Vector3(0,0,1));uv.append(q);uv2.append(Vector2(phase,lift));colors.append(Color(style,size,0,1))
  faces.append_array(PackedInt32Array([at,at+1,at+2,at,at+2,at+3]))
  lo=lo.min(p-Vector3(.11,.009,.11));hi=hi.max(p+Vector3(.11,.205,.11))
  min_h=minf(min_h,hh[0]);max_h=maxf(max_h,hh[0])
  entries.append({"id":i,"support_triangle":hh[1],"actual_top_y":hh[0],"instance_origin_m":[p.x,p.y,p.z],"instance_custom":[phase,lift,style,size]})
 var arrays=[];arrays.resize(Mesh.ARRAY_MAX);arrays[Mesh.ARRAY_VERTEX]=points;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_TEX_UV]=uv;arrays[Mesh.ARRAY_TEX_UV2]=uv2;arrays[Mesh.ARRAY_COLOR]=colors;arrays[Mesh.ARRAY_INDEX]=faces
 m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
 m.custom_aabb=AABB(lo,hi-lo)
 if ResourceSaver.save(m,"res://settled.res")!=OK:quit(3);return
 var rt=load("res://settled.res") as ArrayMesh
 if not rt or rt.surface_get_array_len(0)!=COUNT*4 or rt.surface_get_array_index_len(0)!=6*COUNT:quit(4);return
 var record={"asset":"M-FLOATING_DUST-003 Ternwell settled floor micro-drafts","native_donor":"SM_URB_RowanBakedFingers_Near_001.res","native_original_triangle_count":tri_count,"actual_receiver_candidate_faces":candidates.size(),"source_mesh_ID":"cb062337c33450758cc68e83b318b8720351baa72b7aa48f85053025e25407a5","origin_count":COUNT,"measured_original_top_y_range_m":[min_h,max_h],"source_contact_offset_m":.0018,"trajectory_envelope_AABB":{"position":[lo.x,lo.y,lo.z],"size":[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z]},"constant_origin_patch":{"x":[LIMIT_X.x,LIMIT_X.y],"z":[LIMIT_Z.x,LIMIT_Z.y]},"actual_native_instance_register":entries,"note":"Exact physical near finish contact from native triangle vertex arrays. Generated single ArrayMesh carries 54 native physical quads and independently repeatable phase/lift/quantized style/size data. Source math/array validation, not native GPU framebuffer."}
 var f=FileAccess.open(OS.get_environment("TERN_SRC"),FileAccess.WRITE);f.store_string(JSON.stringify(record,"  ")+"\n");f.close();print(tri_count," original physical triangles; ",rt.surface_get_array_len(0)/4," actual native quads; ",candidates.size()," receiving triangles in footprint");quit()
