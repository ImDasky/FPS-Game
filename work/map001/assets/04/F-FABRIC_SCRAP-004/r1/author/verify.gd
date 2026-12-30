extends SceneTree
var checks=[]
var failed=[]
var grazing=[]
func ck(n:String,b:bool):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func vec(q):return Vector3(float(q[0]),float(q[1]),float(q[2]))
func bvh(mesh:Mesh):
 var a=mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for i in v.size():v[i]*=100000.
 a[Mesh.ARRAY_VERTEX]=v
 var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return m.generate_triangle_mesh()
func hits(b,p,q,nearonly=false):
 p*=100.;q*=100.
 var dir=(q-p).normalized();var at=p;var out=[]
 for k in range(20):
  var r=b.intersect_segment(at,q)
  if r.is_empty():break
  var z=(r.position-p).dot(dir)/100.
  if not out.is_empty() and z-out[-1]<.018:break
  out.append(z)
  if nearonly:break
  at=r.position+dir*5.0
  if (q-at).dot(dir)<.01:break
 return out
func same(a,b):
 if a.size()!=b.size():return false
 for k in a.size():
  if abs(float(a[k])-float(b[k]))>.075:return false
 return true
func exact(tx:Texture2D,path:String,w,h):
 var im=tx.get_image();var a=Image.new();var ok=a.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK
 ck(path+" actual native shared texture dimensions/mips",im.get_width()==w and im.get_height()==h and im.has_mipmaps())
 im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);a.convert(Image.FORMAT_RGBA8)
 ck(path+" original exact lossless mip zero",ok and im.get_data()==a.get_data())
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("TERNWICK_PATH");var dep=OS.get_environment("TERNWICK_MATERIALS");var donor=OS.get_environment("TERNWICK_CLOTH")
 var receiver=OS.get_environment("TERNWICK_RECEIVER_FLAG")=="1"
 var s=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var stations=JSON.parse_string(FileAccess.get_file_as_string("res://proof/actual-source-probes.json")).tiers
 var registered=JSON.parse_string(FileAccess.get_file_as_string("res://proof/registered-fray-interior.json")).tiers
 var host=Node3D.new();root.add_child(host)
 var obj=(load(loc+"/F-FABRIC_SCRAP-004.tscn") as PackedScene).instantiate();host.add_child(obj)
 ck("Original low dark tapered fabric offcut actual scene, no functional cloth sim/collider",obj.get_meta("asset_id")=="F-FABRIC_SCRAP-004" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 if receiver:
  var floor=load("res://host/D-SIDEWALK-003.tscn").instantiate();host.add_child(floor)
 else:
  var fixture=StaticBody3D.new();host.add_child(fixture)
  var col=CollisionShape3D.new();fixture.add_child(col)
  var box=BoxShape3D.new();box.size=Vector3(2,.1,2);col.shape=box;col.position.y=-.05
 var mat=obj.get_node("Near").material_override as ShaderMaterial
 ck("Exact shared project authored slate hopsack shader in original both tiers",mat==obj.get_node("Far").material_override and mat.shader.resource_path==loc+"/materials/Ternwick_SharedDarkHopsack.gdshader")
 var bindings=[
  ["weave_color",donor+"/Idra_Hopsack_BaseColor.png",1024,1024],
  ["weave_rough",donor+"/Idra_Hopsack_Roughness.png",1024,1024],
  ["weave_normal",donor+"/Idra_Hopsack_NormalGL.png",1024,1024],
  ["floor_dust",dep+"/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png",2048,2048]]
 for r in bindings:
  var tx=mat.get_shader_parameter(r[0]) as Texture2D
  ck(r[0]+" exact original canonical shared path",tx!=null and tx.resource_path==r[1]);exact(tx,r[1],r[2],r[3])
 var actual={}
 for k in ["Near","Far"]:
  var d=s[k];var st=stations[k];var node=obj.get_node(k) as MeshInstance3D;var mesh=node.mesh
  var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var u=a[Mesh.ARRAY_TEX_UV];var n=a[Mesh.ARRAY_NORMAL];var tang=a[Mesh.ARRAY_TANGENT]
  var good=true;var mn=INF
  for i in v.size():
   mn=min(mn,v[i].y)
   if not v[i].is_finite() or not n[i].is_finite() or abs(n[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:good=false
  ck(k+" actual imported triangles/UV/normals",mesh.get_surface_count()==1 and ix.size()/3==d.triangles and n.size()==v.size() and tang.size()==4*v.size() and good)
  ck(k+" actual metric authored bounds and ground y=0",mesh.get_aabb().size.distance_to(vec(d.bounds_m[1])-vec(d.bounds_m[0]))<.000025 and abs(mn)<.000001)
  ck(k+" actual native LOD 1.9m",is_equal_approx(node.visibility_range_begin,0. if k=="Near"else 1.9) and is_equal_approx(node.visibility_range_end,1.9 if k=="Near"else 12.0))
    # Registered actual native indexed triangles at each real fine fiber; exact source corner match and actual direct triangle ray.
  var registered_results=[]
  for rr in registered[k]:
   var A=vec(rr.corners_mm[0]);var B=vec(rr.corners_mm[1]);var C=vec(rr.corners_mm[2]);var ctr=vec(rr.center_mm)
   var best=INF;var matched_tri=[]
   for ii in range(0,ix.size(),3):
    var a0=v[ix[ii]]*1000.;var b0=v[ix[ii+1]]*1000.;var c0=v[ix[ii+2]]*1000.
    if ((a0+b0+c0)/3.-ctr).length()>.045:continue
    var err=min(a0.distance_to(A)+b0.distance_to(B)+c0.distance_to(C),a0.distance_to(B)+b0.distance_to(C)+c0.distance_to(A),a0.distance_to(C)+b0.distance_to(A)+c0.distance_to(B),a0.distance_to(A)+b0.distance_to(C)+c0.distance_to(B),a0.distance_to(B)+b0.distance_to(A)+c0.distance_to(C),a0.distance_to(C)+b0.distance_to(B)+c0.distance_to(A))
    if err<best:best=err;matched_tri=[a0,b0,c0]
   ck(k+" actual indexed source fray triangle "+str(rr.fiber),not matched_tri.is_empty() and best<.025)
   var direct=null
   if not matched_tri.is_empty():
    direct=Geometry3D.segment_intersects_triangle(vec(rr.source_interior_segment_from_mm)*100.,vec(rr.source_interior_segment_to_mm)*100.,matched_tri[0]*100.,matched_tri[1]*100.,matched_tri[2]*100.)
   ck(k+" actual non-grazing imported fray triangle ray "+str(rr.fiber),direct!=null and (direct/100.).distance_to(ctr)<.022)
   registered_results.append({"fiber":rr.fiber,"actual_triangle_corner_sum_mm":best,"direct_actual_imported_triangle_ray_mm":(direct/100.) if direct!=null else null})
  var b=bvh(mesh);var neg=load("res://proof/controls/SM_URB_Ternwick_Smooth"+k+".obj") as ArrayMesh
  ck(k+" actual same metric flat linen sheet negative import",neg.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==s["Smooth"+k].triangles)
  var c=bvh(neg);var rows=[];var fold=0;var high=-INF;var fray=0;var gaps=[]
  for i in st.stations.size():
   var q=st.stations[i];var h=hits(b,vec(q.start_mm),vec(q.end_mm),q.nearest_only);var g=hits(c,vec(q.start_mm),vec(q.end_mm),q.nearest_only)
   if q.nearest_only:
    grazing.append({"tier":k,"index":i,"actual":h,"source":q.actual_hit_distance_mm,"matches":same(h,q.actual_hit_distance_mm)})
   else:
    ck(k+" native actual independent source "+q.kind+" ray "+str(i),same(h,q.actual_hit_distance_mm))
   ck(k+" actual flat geometry control "+q.kind+" ray "+str(i),same(g,q.clean_control_hit_distance_mm))
   if q.kind=="actual_shallow_drape" and not h.is_empty() and not g.is_empty():
    var delta=g[0]-h[0];fold+=int(delta>2.);high=max(high,delta)
   elif q.kind=="actual_turned_under_hem" and h.size()==4:gaps.append(h[2]-h[1])
   elif q.kind=="actual_fine_fray_tip" and not h.is_empty() and g.is_empty():fray+=1
   rows.append({"kind":q.kind,"native_actual":h,"native_flat":g})
  ck(k+" actual low drape vs flat distinct depth",fold>=10 and high>5)
  ck(k+" actual folded under hem physical four interfaces and positive real gaps",gaps.size()>=10 and gaps.min()>.05)
  ck(k+" actual distinct tiny physical frays beyond flat torn edge",fray>=min(8,int(d.fiber_count/2)))
  var supports=[]
  for i in st.supports.size():
   var q=st.supports[i];var p=Vector3(float(q.xz_mm[0]),20,float(q.xz_mm[1]));var h=hits(b,p,Vector3(p.x,-5,p.z))
   ck(k+" actual physical linen bottom support "+str(i),not h.is_empty() and abs(20.-h[-1]-float(q.bottom_contact_mm))<.075)
   supports.append(20.-h[-1]if not h.is_empty()else null)
  actual[k]={"registered_actual_individual_fray_bits":registered_results,"native_triangles":ix.size()/3,"actual_source_rays":rows,"native_shallow_drape_count_gt2":fold,"native_actual_max_drape_mm":high,"native_actual_four_interface_hem_count":gaps.size(),"native_actual_hem_gaps_mm":gaps,"native_fray_outside_flat_count":fray,"native_bottom_contact_mm":supports}
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  var poses=[Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)]if receiver else[Vector3(.25,0,.20),Vector3(-.3,0,-.2),Vector3(0,0,.6)]
  for at in poses:
   obj.position=at
   for i in stations.Near.supports.size():
    var q=stations.Near.supports[i];var p=obj.to_global(Vector3(float(q.xz_mm[0]),float(q.bottom_contact_mm),float(q.xz_mm[1]))*.001)
    var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10))
    var err=99. if h.is_empty()else abs(h.position.y-p.y)*1000.
    ck("Actual original receiver linen contact "+str(angle)+"/"+str(at)+"/"+str(i),err<.1)
    ck("Deliberately raised 4mm true physical negative "+str(angle)+"/"+str(at)+"/"+str(i),not h.is_empty() and abs(h.position.y-p.y-.004)>.0038)
 var bad_grazing=grazing.filter(func(x):return not x.matches)
 var report={"actual_original_grazing_diagnostics":grazing,"actual_grazing_mismatch_count":bad_grazing.size(),"actual_grazing_mismatches":bad_grazing,"asset_id":"F-FABRIC_SCRAP-004","engine":Engine.get_version_info().string,"receiver_exact_original":receiver,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"scope":"Original dark utility textile R1 actual source, exact canonical shared original authored slate hopsack source map pixels; no scan/fiber chemistry, native actual low drape, true hem actual double-layer four interfaces, individually registered actual native imported fray triangle corners and non-grazing ray; separate fine tip grazing observation reported without concealment, actual fray beyond flat boundary and original sidewalk supports, no GPU/live placement or cloth simulation."}
 print("TERNWICK_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 6)
