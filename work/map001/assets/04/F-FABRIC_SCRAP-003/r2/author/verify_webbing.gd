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
func hit_all(all_data:Array,x:float,z:float)->Array:
 var winner=[-INF,-1]
 for a in all_data:
  var row=surface_lane(a,x,z)
  if row[0]>winner[0]:winner=row
 return winner
func go():
 var a=OS.get_cmdline_user_args();var path=a[0];var root=load(path+"/F-FABRIC_SCRAP-003.tscn").instantiate();get_root().add_child(root)
 var warp=root.get_node("NearWarp");var weft=root.get_node("NearWeft");var far=root.get_node("Far");var m=warp.material_override
 test("Portable cold receiver contains real separate warp, fill, and distant tier",root is Node3D and warp is MeshInstance3D and weft is MeshInstance3D and far is MeshInstance3D)
 test("No duplicate near/far visibility ranges",is_equal_approx(warp.visibility_range_end,.72) and is_equal_approx(weft.visibility_range_end,.72) and is_equal_approx(far.visibility_range_begin,.72) and is_equal_approx(far.visibility_range_end,4.4))
 test("Light litter omits unnecessary gameplay collision",root.find_children("*","CollisionObject3D",true,false).is_empty() and root.find_children("*","CollisionShape3D",true,false).is_empty())
 test("Near warp and fill and far have same original opaque nonmetal finish",m is StandardMaterial3D and m==weft.material_override and m==far.material_override and m.metallic==0 and m.normal_enabled and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
 var mem=0
 for pair in [[m.albedo_texture,"BaseColor"],[m.roughness_texture,"Roughness"],[m.normal_texture,"NormalGL"]]:
  var t=pair[0];var im:Image=t.get_image();test("Resolved assigned "+pair[1],t.resource_path.ends_with(pair[1]+".png"),t.resource_path);test("True mapped 512² mipmaps "+pair[1],im.get_width()==512 and im.get_height()==512 and im.get_mipmap_count()==9,[im.get_width(),im.get_height(),im.get_mipmap_count()]);mem+=im.get_data_size()
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://qa/source-plies.json"))
 var parts=[[warp,"near_warp",int(source[0].triangles)],[weft,"near_weft",int(source[1].triangles)],[far,"far",6624]]
 var totalnear=0
 for part in parts:
  var mesh:ArrayMesh=part[0].mesh;var id=part[1];var dat=mesh.surface_get_arrays(0);var ix:PackedInt32Array=dat[Mesh.ARRAY_INDEX];var vs:PackedVector3Array=dat[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=dat[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=dat[Mesh.ARRAY_TEX_UV];var ts:PackedFloat32Array=dat[Mesh.ARRAY_TANGENT];var badface=0;var badnorm=0;var baduv=0;var badtan=0
  for j in range(0,ix.size(),3):
   var ia=ix[j];var ib=ix[j+1];var ic=ix[j+2];var nl=(vs[ib]-vs[ia]).cross(vs[ic]-vs[ia]);var an=(ns[ia]+ns[ib]+ns[ic]).normalized()
   if nl.length()<1.0e-13 or nl.normalized().dot(an)>-.09:badface+=1
   if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<.000000001: baduv+=1
  for j in vs.size():
   if not ns[j].is_finite() or absf(ns[j].length()-1)>.002:badnorm+=1
   if not uv[j].is_finite() or uv[j].x<0 or uv[j].y<0 or uv[j].x>1 or uv[j].y>1:baduv+=1
   if ts.size()==vs.size()*4 and (not is_finite(ts[4*j]) or not is_finite(ts[4*j+1]) or not is_finite(ts[4*j+2]) or absf(absf(ts[4*j+3])-1)>.005):badtan+=1
  test(id+" genuine imported single surface exact submitted triangle count",mesh.get_surface_count()==1 and ix.size()/3==int(part[2]),[mesh.get_surface_count(),ix.size()/3])
  test(id+" no invalid native normals or winding",badface+badnorm==0,[badface,badnorm])
  test(id+" real tangent array and no degenerate native UV triangles",ts.size()==vs.size()*4 and baduv+badtan==0,[ts.size(),vs.size(),baduv,badtan])
  if id!="far":totalnear+=ix.size()/3
 var box=warp.mesh.get_aabb().merge(weft.mesh.get_aabb());var ctrl1=load("res://qa/Unturned_warp.obj");var ctrl2=load("res://qa/Unturned_weft.obj");var cb=ctrl1.get_aabb().merge(ctrl2.get_aabb())
 test("Native true size and ground seating",box.size.x>.066 and box.size.x<.069 and box.size.y>.013 and box.size.y<.016 and box.size.z>.029 and box.size.z<.031 and absf(box.position.y)<.00001,[box.size.x,box.size.y,box.size.z,box.position.y])
 test("Separate flat control lacks the tall corner of actual plied cloth",cb.size.y<.0018 and box.size.y-cb.size.y>.012,[box.size.y,cb.size.y])
 test("Matching flat control retains native geometry counts",totalnear==(ctrl1.get_faces().size()+ctrl2.get_faces().size())/3)
 var probes=JSON.parse_string(FileAccess.get_file_as_string("res://qa/probes.json"));var obs=[]
 for bank in [[[warp.mesh.surface_get_arrays(0),weft.mesh.surface_get_arrays(0)],"near"],[[far.mesh.surface_get_arrays(0)],"far"]]:
  var sets=bank[0]
  for line in probes:
   var x=float(line.over_under_xz_m[0]);var z=float(line.over_under_xz_m[1]);var best=[-INF,-1]
   # Sample the small central footprint: a single exact ray can peek between the two real plies. The highest registered surface must be the expected over-yarn.
   for off in [Vector2(0,0),Vector2(.00024,0),Vector2(-.00024,0),Vector2(0,.00024),Vector2(0,-.00024)]:
    var wh=hit_all(sets,x+off.x,z+off.y)
    if wh[0]>best[0]:best=wh
   var hole=hit_all(sets,line.physical_hole_xz_m[0],line.physical_hole_xz_m[1]);test(bank[1]+" registered topmost ply row "+str(line.i)+","+str(line.j),is_finite(best[0]) and int(best[1])==int(line.top_yarn_lane),[int(best[1]),int(line.top_yarn_lane)]);test(bank[1]+" open geometric hole "+str(line.i)+","+str(line.j),not is_finite(hole[0]),int(hole[1]));obs.append([bank[1],line.i,line.j,int(best[1]),int(line.top_yarn_lane),int(hole[1])])
 test("Distant tier reduces actual submitted faces by more than 60 percent",far.mesh.get_faces().size()/3 < totalnear*.4)
 var rpt={"asset":"F-FABRIC_SCRAP-003 R2","scope":"cold relocated real Godot 4.8 headless resources and source geometry; NOT a Godot framebuffer or measured map GPU","engine":Engine.get_version_info().get("string"),"mount":path,"passed":rows.size()-bad,"total":rows.size(),"failed":bad,"actual_decoded_atlas_with_mips":mem,"near_total_tris":totalnear,"far_total_tris":far.mesh.get_faces().size()/3,"checks":rows,"interleave_tests":obs}
 var f=FileAccess.open(a[1],FileAccess.WRITE);f.store_string(JSON.stringify(rpt,"\t")+"\n");f.close();print(rows.size()-bad,"/",rows.size()," original plied webbing checks");root.queue_free();quit(1 if bad else 0)
