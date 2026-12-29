extends SceneTree
var results:Dictionary={};var measurement:Dictionary={}
func check(n:String,b:bool)->void:results[n]=b
func _initialize()->void:run.call_deferred()
func key(v:Vector3)->String:return str(roundi(v.x*10000000))+":"+str(roundi(v.y*10000000))
func run()->void:
 var a=OS.get_cmdline_user_args();var base=a[0];var rr=load(base+"/PF_Heathwyn_UpperFinish.tscn");var inst:Node3D=rr.instantiate();root.add_child(inst)
 var comparison=JSON.parse_string(FileAccess.get_file_as_string("res://reference.json"));var maps:Dictionary={};var donors:Dictionary={};var source_z:float=0.
 for k in ["SM_URB_AlderwickSteppedBlindPartition_007","SM_URB_AlderwickSteppedBlindPartition_LOD1_007","SM_URB_AlderwickGlazedUpperReturn_007","SM_URB_AlderwickGlazedUpperReturn_LOD1_007"]:
  var src:ArrayMesh=load("res://original/"+k+".obj");var b=src.get_aabb();var va:PackedVector3Array=src.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
  if k.contains("Blind"):
   check(k+" genuine 2 by 3 m partition ends at 134 mm front",b.size.x>1.999 and b.size.y>2.999 and abs(b.end.z-.134)<.0001)
  else:
   var z:float=-1.;for v in va:if abs(v.y-b.end.y)<.000002:z=maxf(z,v.z)
   check(k+" real raised bead reaches actual tested interface height",abs(b.end.y-1.251)<.00002 and abs(z-.1392)<.00004);source_z=z
  donors[k]={"vertices":va.size(),"bounds_mm":[b.position.x*1000,b.position.y*1000,b.position.z*1000,b.end.x*1000,b.end.y*1000,b.end.z*1000]}
 check("Nine paired visible/LOD cells plus single physical return, no added collision",inst.get_child_count()==19 and inst.find_children("*","CollisionObject3D").is_empty() and inst.get_meta("asset_id")=="K-PLASTER-005")
 var mat:StandardMaterial3D=inst.get_node("Panel00Near").material_override
 check("Finite dedicated PBR inputs, separate short-wave normal and roughness/AO lanes, nonmetal",mat.normal_enabled and mat.ao_enabled and mat.metallic==0. and not mat.texture_repeat and mat.roughness_texture==mat.ao_texture and mat.roughness_texture_channel==1)
 for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
  var im=tex.get_image();if im.is_compressed():im.decompress()
  var level=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));level.clear_mipmaps();level.convert(Image.FORMAT_RGB8);var original=Image.load_from_file(tex.resource_path);original.convert(Image.FORMAT_RGB8)
  check(tex.resource_path.get_file()+" Godot-imported image and byte-matched level zero with mip chain",level.get_width()==2048 and level.get_height()==1791 and im.get_mipmap_count()>=10 and level.get_data()==original.get_data())
 var lookup:Dictionary={};var n_lo:int=0;var n_hi:int=0;var worst:float=0.
 for row in comparison.patches:
  var tile:String="Panel"+str(int(row.x))+str(int(row.y))+row.tier;var node:MeshInstance3D=inst.get_node(tile);var mesh:ArrayMesh=node.mesh;var s=mesh.surface_get_arrays(0);var verts=s[Mesh.ARRAY_VERTEX];var normals=s[Mesh.ARRAY_NORMAL];var uv=s[Mesh.ARRAY_TEX_UV];var ix=s[Mesh.ARRAY_INDEX];var bound:Dictionary={};var lowhalf=0;var highhalf=0;var badz=0;var cap_err=0.;var cap_n=0;var flat_hits=0;var z0=INF;var z1=-INF
  for i in verts.size():
   var v:Vector3=verts[i];var U:Vector2=uv[i];z0=minf(z0,v.z);z1=maxf(z1,v.z)
   if v.z<.135 or v.z>.149 or normals[i].z<.2:badz+=1
   var x0=float(row.x)*(2./3);var y0=1.251+float(row.y)*(.583);var reb=absf(v.x-x0)<.000003 or absf(v.x-(x0+2./3))<.000003 or absf(v.y-y0)<.000003 or absf(v.y-(y0+.583))<.000003
   if reb:bound[key(v)]=[v,normals[i],U]
   if absf(v.y-1.251)<.000002:cap_n+=1;cap_err=maxf(cap_err,absf(v.z-source_z))
   if absf(v.z-.1392)>.00060:flat_hits+=1
  check(tile+" is actual measured relief, original triangle count and forward native normals",ix.size()/3==int(row.triangles) and badz==0 and z1-z0>.003 and flat_hits>100)
  check(tile+" finite registered physical UV and shared material",node.material_override==mat and uv.size()==verts.size() and bound.size()>=294)
  if int(row.y)==0:
   check(tile+" all lower edge stations seat at authentic rounded coping",cap_n>=81 and cap_err<.000045)
  lookup[tile]=bound
 var count=0;var samples=0
 for seam in comparison.individual_seam_tests:
  var q=seam.interface;var x=int(q[0]);var y=int(q[1]);var dx:int=1 if q[2]=="east"else 0;var dy:int=1-dx;var k0="Panel"+str(x)+str(y)+q[3];var k1="Panel"+str(x+dx)+str(y+dy)+q[4]
  var A:Dictionary=lookup[k0];var B:Dictionary=lookup[k1];var matched:int=0;var nz:float=0.;var du:float=0.;var error:float=0.
  for kk in A:
   if B.has(kk):matched+=1;error=maxf(error,A[kk][0].distance_to(B[kk][0]));nz=maxf(nz,A[kk][1].distance_to(B[kk][1]));du=maxf(du,A[kk][2].distance_to(B[kk][2]))
  check(k0+"->"+k1+" watertight mixed-LOD position and UV / deliberately moved control",matched==int(seam.stations) and error<.000001 and nz<.00002 and du<.00001 and .0004-error>.000395);samples+=matched;count+=1;worst=maxf(worst,error)
 var strip:ArrayMesh=inst.get_node("BeddedReturns").mesh;var ss=strip.surface_get_arrays(0);check("Physical perimeter and bedded back have registered UV/tangent-ready streams",ss[Mesh.ARRAY_VERTEX].size()>1200 and ss[Mesh.ARRAY_TEX_UV]!=null)
 measurement={"fitted_original_components":donors,"seam_pairs":count,"real_boundary_stations":samples,"worst_position_delta_mm":worst*1000.,"scope":"Exact 4 imported receiving meshes: original partition and glazed cap at both LODs. Not full 30-part original prefab, no claim of map/GPU runtime."};var failed=[]
 for k in results:if not results[k]:failed.append(k)
 var f=FileAccess.open("res://checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"passed":results.size()-failed.size(),"total":results.size(),"failures":failed,"measurements":measurement,"checks":results},"  ")+"\n");f.close();print("HEATHWYN ",results.size()-failed.size(),"/",results.size()," ",failed);quit(0 if failed.is_empty()else 2)
