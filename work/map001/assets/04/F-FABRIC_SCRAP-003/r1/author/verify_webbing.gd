extends SceneTree
var rows:Array=[]
var bad=0
func test(key:String,ok:bool,measured=null):
 rows.append({"check":key,"pass":ok,"value":measured})
 if not ok:bad+=1
func _initialize():call_deferred("go")
func surface_lane(dat:Array,x:float,z:float)->Array:
 var tri:PackedInt32Array=dat[Mesh.ARRAY_INDEX];var vs:PackedVector3Array=dat[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=dat[Mesh.ARRAY_TEX_UV];var best=-INF;var lane=-1
 for i in range(0,tri.size(),3):
  var ia=tri[i];var ib=tri[i+1];var ic=tri[i+2];var a=vs[ia];var b=vs[ib];var c=vs[ic]
  var x1=b.x-a.x;var z1=b.z-a.z;var x2=c.x-a.x;var z2=c.z-a.z;var det=x1*z2-x2*z1
  if absf(det)<.0000000000001:continue
  var u=((x-a.x)*z2-(z-a.z)*x2)/det;var v=(x1*(z-a.z)-z1*(x-a.x))/det
  if minf(u,v)>=-.000001 and u+v<=1.000001:
   var ht=a.y+u*(b.y-a.y)+v*(c.y-a.y)
   if ht>best:
    best=ht;lane=floori((1.0-(uv[ia].y+u*(uv[ib].y-uv[ia].y)+v*(uv[ic].y-uv[ia].y)))*31.0)
 return [best,lane]
func go():
 var a=OS.get_cmdline_user_args();var path=a[0];var s=load(path+"/F-FABRIC_SCRAP-003.tscn").instantiate();get_root().add_child(s);var near=s.get_node("Near");var far=s.get_node("Far")
 test("Portable prefab loads at the actual host mount",s is Node3D and near is MeshInstance3D and far is MeshInstance3D,path)
 test("Assigned nonoverlap LOD ranges",near.visibility_range_begin==0 and is_equal_approx(near.visibility_range_end,.72) and is_equal_approx(far.visibility_range_begin,.72) and is_equal_approx(far.visibility_range_end,4.4))
 test("Light litter excludes collision intentionally",s.find_children("*","CollisionObject3D",true,false).is_empty() and s.find_children("*","CollisionShape3D",true,false).is_empty())
 var m=near.material_override;test("Both tiers share one actual opaque nonmetal material",m is StandardMaterial3D and m==far.material_override and m.metallic==0 and m.normal_enabled and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
 var mem=0
 for pair in [[m.albedo_texture,"BaseColor"],[m.roughness_texture,"Roughness"],[m.normal_texture,"NormalGL"]]:
  var t=pair[0];test("Resolved correct "+pair[1]+" source",t!=null and t.resource_path.ends_with(pair[1]+".png"),t.resource_path)
  var im:Image=t.get_image();test("Actual 512² mipmapped "+pair[1],im.get_width()==512 and im.get_height()==512 and im.has_mipmaps(),[im.get_width(),im.get_mipmap_count(),im.get_data_size()]);mem+=im.get_data_size()
 for pair in [[near,"near",10700],[far,"far",6624]]:
  var mesh=pair[0].mesh;var tier=pair[1];test(tier+" native ArrayMesh/single surface",mesh is ArrayMesh and mesh.get_surface_count()==1)
  var arr=mesh.surface_get_arrays(0);var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX];var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ta:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var box=mesh.get_aabb();var low=0;var movedlow=0;var nerr=0;var terr=0;var invalid=0;var zeroarea=0;var uv_area=0;var winderr=0
  for j in v.size():
   if v[j].y<.0004:low+=1
   if v[j].y+.004<.0004:movedlow+=1
   if not v[j].is_finite() or not uv[j].is_finite() or uv[j].x<0 or uv[j].x>1 or uv[j].y<0 or uv[j].y>1:invalid+=1
   if not n[j].is_finite() or absf(n[j].length()-1.0)>.002:nerr+=1
   if ta.size()==v.size()*4:
    if not is_finite(ta[j*4]) or not is_finite(ta[j*4+1]) or not is_finite(ta[j*4+2]) or absf(absf(ta[j*4+3])-1)>.005:terr+=1
  for j in range(0,idx.size(),3):
   var ia=idx[j];var ib=idx[j+1];var ic=idx[j+2];var cross=(v[ib]-v[ia]).cross(v[ic]-v[ia]);var un=(n[ia]+n[ib]+n[ic]).normalized()
   if cross.length()<1.0e-13:zeroarea+=1
   if cross.normalized().dot(un)>-.11:winderr+=1
   if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<.000000001:uv_area+=1
  test(tier+" exact base tris and valid uploaded arrays",idx.size()/3==pair[2] and v.size()==n.size() and v.size()==uv.size() and ta.size()==v.size()*4,[idx.size()/3,v.size()])
  test(tier+" native SI scale and grounded origin",box.size.x>.066 and box.size.x<.069 and box.size.z>.029 and box.size.z<.031 and box.size.y>.0130 and box.size.y<.015 and absf(box.position.y)<.00001 and low>3,[box.size.x,box.size.y,box.size.z,low])
  test(tier+" all authored normals tangents and UV coordinates finite",invalid+nerr+terr==0,[invalid,nerr,terr])
  test(tier+" exterior winding/normal agreement",winderr==0,winderr);test(tier+" no collapsed triangles",zeroarea==0,zeroarea);test(tier+" no zero-area UV triangles",uv_area==0,uv_area)
  test(tier+" identical floated 4mm fails contact gate",movedlow==0,movedlow)
 var probes=JSON.parse_string(FileAccess.get_file_as_string("res://qa/probes.json"));var tests=[]
 for pair in [[near,"near"],[far,"far"]]:
  var raw=pair[0].mesh.surface_get_arrays(0)
  for line in probes:
   var solid=surface_lane(raw,line.over_under_xz_m[0],line.over_under_xz_m[1]);var hole=surface_lane(raw,line.physical_hole_xz_m[0],line.physical_hole_xz_m[1]);var okay=is_finite(solid[0]) and int(solid[1])==int(line.top_yarn_lane);var gap=not is_finite(hole[0]) and hole[1]==-1
   test(pair[1]+" actual topmost interleaved yarn row "+str(line.i)+","+str(line.j),okay,[solid[1],int(line.top_yarn_lane)])
   test(pair[1]+" real geometric through-hole "+str(line.i)+","+str(line.j),gap,int(hole[1]))
   tests.append([pair[1],line.i,line.j,solid[1],int(line.top_yarn_lane),int(hole[1])])
 var ctrl:ArrayMesh=load("res://qa/UnturnedWeaveControl.obj")
 test("Matching negative curl is physically lost, not a map trick",ctrl.get_aabb().size.y<.0016 and near.mesh.get_aabb().size.y-ctrl.get_aabb().size.y>.012,[near.mesh.get_aabb().size.y,ctrl.get_aabb().size.y])
 test("Unturned control keeps genuine closed cord surface",ctrl.get_faces().size()==near.mesh.get_faces().size())
 test("Lower tier reduces submitted faces without closing native openings",far.mesh.get_faces().size()<near.mesh.get_faces().size()*.65)
 var rpt={"asset":"F-FABRIC_SCRAP-003","kind":"cold relocated Godot 4.8 headless imported real geometry, valid native material, tiers, openings, order and contact; not a graphical game screenshot","engine":Engine.get_version_info().get("string"),"mount":path,"passed":rows.size()-bad,"total":rows.size(),"failed":bad,"actual_decoded_atlas_payload_with_mips_bytes":mem,"checks":rows,"ray_probes":tests}
 var file=FileAccess.open(a[1],FileAccess.WRITE);file.store_string(JSON.stringify(rpt,"\t")+"\n");file.close();print(rows.size()-bad,"/",rows.size()," native webbing probes passed.");s.queue_free();quit(1 if bad else 0)
