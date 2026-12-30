extends SceneTree
var checks={}
var failed=[]
func ck(k:String,v:bool):
 checks[k]=v
 if not v:failed.append(k)
func _initialize(): run.call_deferred()
func hash_bytes(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func vecstr(v:Vector3)->String:
 return PackedVector3Array([v]).to_byte_array().hex_encode()
func triangles(m:Mesh,with_normals:bool)->Array:
 var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var ix=a[Mesh.ARRAY_INDEX];var rows:Array=[]
 for i in range(0,ix.size(),3):
  var tri:Array=[]
  for j in range(3):
   var k=ix[i+j];tri.append(vecstr(v[k])+(vecstr(n[k]) if with_normals else ""))
  # Retain actual native cyclic orientation; order-independent set of triangles, no reversed winding accepted.
  var cycles=[tri[0]+tri[1]+tri[2],tri[1]+tri[2]+tri[0],tri[2]+tri[0]+tri[1]]
  cycles.sort();rows.append(cycles[0])
 rows.sort();return rows
func write(p:String,b:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(b);f.close()
func run():
 var args=OS.get_cmdline_user_args();var old=load("res://PF_AldwychWeatheredMasterActualReceiver_001.tscn").instantiate();root.add_child(old);old.position.x=40.
 var r=load("res://PF_AldwychRegisteredPaintedTimberReceiver_001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var candidate=r.get_node("Aldwych");var previous=old.get_node("Aldwych")
 var p={"diff":"distressed_painted_planks_basecolor_sRGB_2k.png","nor":"distressed_painted_planks_normalGL_2k.png","rough":"distressed_painted_planks_roughness_2k.png","ao":"distressed_painted_planks_AO_2k.png"}
 var expect={"diff":"1e6a7e7c83ae098ebbd93094dda717687b3836c0c3028cac9786ee1e36e593e7","nor":"3b7b0406c14f776781a50168c9593b9603a5c54d6bf45000bb3f473fcf32721b","rough":"dfea959d463ce0d9a232a23cca230a339151199f0e5acb8daf3bfdcee6e9d814","ao":"d9c92bcc0a3217ff2497acf5e0a30ef2c5b9f71be605a01e2e6f7e8dd353fdd9"}
 var metrics={}
 for tier in ["Near","Far"]:
  var o=previous.get_node(tier+"/PaintFilm")as MeshInstance3D;var n=candidate.get_node(tier+"/PaintFilm")as MeshInstance3D
  var ot=triangles(o.mesh,false);var nt=triangles(n.mesh,false);var on=triangles(o.mesh,true);var nn=triangles(n.mesh,true)
  ck(tier+" old and new exact actual native oriented triangle positions",ot==nt)
  ck(tier+" old and new exact actual native per-corner normals",on==nn)
  ck(tier+" local and LOD transforms retained",o.transform==n.transform and o.visibility_range_begin==n.visibility_range_begin and o.visibility_range_end==n.visibility_range_end)
  var ar=n.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var nu=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var ix=ar[Mesh.ARRAY_INDEX];var ta=ar[Mesh.ARRAY_TANGENT]
  var finite=ta.size()==v.size()*4;var minuv=Vector2(INF,INF);var maxuv=Vector2(-INF,-INF);var area=INF;var tangent_error=0.
  for i in uv.size():
   minuv=minuv.min(uv[i]);maxuv=maxuv.max(uv[i]); finite=finite and uv[i].is_finite()
   var t=Vector3(ta[4*i],ta[4*i+1],ta[4*i+2]);finite=finite and t.is_finite()and is_finite(ta[4*i+3])
   tangent_error=maxf(tangent_error,absf(nu[i].dot(t)))
  for i in range(0,ix.size(),3):area=minf(area,absf((uv[ix[i+1]]-uv[ix[i]]).cross(uv[ix[i+2]]-uv[ix[i]]))*.5)
  ck(tier+" actual native finite nondegenerate crop, tangent orthogonality",finite and area>1e-10 and minuv.x>0 and minuv.y>0 and maxuv.x<1 and maxuv.y<1 and tangent_error<.0001)
  DirAccess.make_dir_recursive_absolute(args[1])
  write(args[1]+"/"+tier+".xyz",v.to_byte_array());write(args[1]+"/"+tier+".idx",ix.to_byte_array());write(args[1]+"/"+tier+".norm",nu.to_byte_array());write(args[1]+"/"+tier+".uv",uv.to_byte_array());write(args[1]+"/"+tier+".tangent",ta.to_byte_array())
  var oldar=o.mesh.surface_get_arrays(0)
  write(args[1]+"/"+tier+"-old.xyz",oldar[Mesh.ARRAY_VERTEX].to_byte_array());write(args[1]+"/"+tier+"-old.idx",oldar[Mesh.ARRAY_INDEX].to_byte_array());write(args[1]+"/"+tier+"-old.norm",oldar[Mesh.ARRAY_NORMAL].to_byte_array());write(args[1]+"/"+tier+"-old.uv",oldar[Mesh.ARRAY_TEX_UV].to_byte_array())
  var mat=n.material_override as StandardMaterial3D
  var roles={"diff":mat.albedo_texture,"nor":mat.normal_texture,"rough":mat.roughness_texture,"ao":mat.ao_texture}
  var texproof={}
  for k in roles:
   var tex=roles[k];var im:Image=tex.get_image();var dat=im.get_data();var base=dat.slice(0,im.get_mipmap_offset(1));var h=hash_bytes(base)
   var okay=tex.resource_path.ends_with(p[k])and im.get_width()==2048 and im.get_height()==2048 and im.get_mipmap_count()==11 and h==expect[k]
   ck(tier+" actual shared native texture base codes and 11 mips "+k,okay)
   texproof[k]={"resource":tex.resource_path,"base_sha256":h,"base_bytes":base.size(),"format":im.get_format(),"mip_count":im.get_mipmap_count()}
  ck(tier+" exact material dielectric 4 roles, no height, untinted, no repeat",mat.albedo_color==Color(1,1,1,1) and mat.metallic==0.0 and mat.roughness==1.0 and mat.normal_enabled and mat.normal_scale==1.0 and mat.ao_enabled and not mat.heightmap_enabled and not mat.texture_repeat and mat.uv1_scale==Vector3.ONE)
  metrics[tier]={"old_vertices":o.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size(),"candidate_vertices":v.size(),"old_triangles":ot.size(),"candidate_triangles":nt.size(),"actual_uv_min":[minuv.x,minuv.y],"actual_uv_max":[maxuv.x,maxuv.y],"actual_smallest_uv_triangle_area":area,"actual_tangent_normal_max_dot":tangent_error,"actual_texture_roles":texproof}
 var report={"checks":checks,"failed":failed,"metrics":metrics,"scope":"Actual prior R2 vs R3 native film oriented world-local triangle positions and native corner normals, same LOD; new UV tangent and 4 exact shared texture base data. No native GPU or full wall/appearance approval."}
 var file=FileAccess.open(args[0],FileAccess.WRITE);file.store_string(JSON.stringify(report,"  ")+"\n");file.close();print("REGISTERED_FILM_PARITY ",checks.size()-failed.size(),"/",checks.size()," ",failed)
 quit(0 if failed.is_empty()else 4)
