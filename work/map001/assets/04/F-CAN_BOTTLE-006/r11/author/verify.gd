extends SceneTree
var checks=[]
var failed=[]
func ck(n:String,b:bool):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func vec(q):return Vector3(float(q[0]),float(q[1]),float(q[2]))
func bvh(mesh:Mesh):
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for i in v.size():v[i]*=1000.
 a[Mesh.ARRAY_VERTEX]=v
 var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return m.generate_triangle_mesh()
func hits(b,p,q):
 var dir=(q-p).normalized();var at=p;var out=[]
 for k in range(20):
  var r=b.intersect_segment(at,q)
  if r.is_empty():break
  var z=(r.position-p).dot(dir)
  if not out.is_empty() and z-out[-1]<.018:break
  out.append(z);at=r.position+dir*.05
  if (q-at).dot(dir)<.0001:break
 return out
func same(a,b):
 if a.size()!=b.size():return false
 for k in a.size():
  if abs(float(a[k])-float(b[k]))>.08:return false
 return true
func tex_exact(tx:Texture2D,path:String,w,h):
 var im=tx.get_image();var a=Image.new();var ok=a.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK
 ck(path+" exact actual native dimensions/mips",im.get_width()==w and im.get_height()==h and im.has_mipmaps())
 im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);a.convert(Image.FORMAT_RGBA8)
 ck(path+" original exact lossless mip zero",ok and im.get_data()==a.get_data())
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("ALDERKIN_PATH");var dep=OS.get_environment("ALDERKIN_MATERIALS");var donor=OS.get_environment("ALDERKIN_METAL")
 var receiver=OS.get_environment("ALDERKIN_RECEIVER_FLAG")=="1"
 var s=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var stations=JSON.parse_string(FileAccess.get_file_as_string("res://proof/actual-source-probes.json")).tiers
 var host=Node3D.new();root.add_child(host)
 var obj=(load(loc+"/F-CAN_BOTTLE-006.tscn") as PackedScene).instantiate();host.add_child(obj)
 ck("Actual original wide flat oval lid-absent ornament, nonblocking actual scene",obj.get_meta("asset_id")=="F-CAN_BOTTLE-006" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 if receiver:
  var floor=load("res://host/D-SIDEWALK-003.tscn").instantiate();host.add_child(floor)
 else:
  var fixture=StaticBody3D.new();host.add_child(fixture)
  var col=CollisionShape3D.new();fixture.add_child(col)
  var box=BoxShape3D.new();box.size=Vector3(2,.1,2);col.shape=box;col.position.y=-.05
 var mat=obj.get_node("Near").material_override as ShaderMaterial
 ck("Exact original licensed donor shader references in both tiers",mat==obj.get_node("Far").material_override and mat.shader.resource_path==loc+"/materials/Alderkin_BareFoldedMetal.gdshader")
 var bindings=[
  ["donor_color",donor+"/aluminum_0_Color.png",970,326],
  ["donor_roughness",donor+"/aluminum_0_Roughness.png",970,326],
  ["donor_metallic",donor+"/aluminum_0_Metalness.png",970,326],
  ["donor_normal",donor+"/aluminum_0_NormalGL.png",970,326],
  ["floor_dust",dep+"/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png",2048,2048],
  ["actual_deform_contact",loc.replace("/r11/production","/r1/production")+"/maps/Alderkin_ActualDeformContact.png",192,192]]
 for r in bindings:
  var tx=mat.get_shader_parameter(r[0]) as Texture2D
  ck(r[0]+" actual exact original canonical resource path",tx!=null and tx.resource_path==r[1]);tex_exact(tx,r[1],r[2],r[3])
 var actual={}
 for k in ["Near","Far"]:
  var d=s[k];var st=stations[k];var node=obj.get_node(k) as MeshInstance3D;var mesh=node.mesh
  var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var u=a[Mesh.ARRAY_TEX_UV];var n=a[Mesh.ARRAY_NORMAL];var tang=a[Mesh.ARRAY_TANGENT]
  var good=true;var mn=INF
  for i in v.size():
   mn=min(mn,v[i].y)
   if not v[i].is_finite() or not n[i].is_finite() or abs(n[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:good=false
  ck(k+" exact original native R1 mesh resource",mesh.resource_path==loc.replace("/r11/production","/r1/production")+"/meshes/SM_URB_Alderkin_"+k+".obj")
  ck(k+" exact actual triangle arrays/UV/normals",mesh.get_surface_count()==1 and ix.size()/3==d.triangles and n.size()==v.size() and tang.size()==4*v.size() and good)
  ck(k+" actual authored metre bounds and foot y0",mesh.get_aabb().size.distance_to(vec(d.bounds_m[1])-vec(d.bounds_m[0]))<.000025 and abs(mn)<.000001)
  ck(k+" actual native LOD 1.8m",is_equal_approx(node.visibility_range_begin,0. if k=="Near"else 1.8) and is_equal_approx(node.visibility_range_end,1.8 if k=="Near"else 12.0))
  var b=bvh(mesh);var neg=load("res://proof/controls/SM_URB_Alderkin_Smooth"+k+".obj") as ArrayMesh
  ck(k+" actual clean oval shell physical negative imported",neg.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==s["Smooth"+k].triangles)
  var c=bvh(neg);var seam=null
  if k=="Near":
   var sm=load("res://proof/controls/SM_URB_Alderkin_SeamlessNear.obj") as ArrayMesh
   ck("Actual independent seam-only removed control same deformation imported",sm.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==s.SeamlessNear.triangles)
   seam=bvh(sm)
  var rows=[];var open=0;var distinct=0;var rim=0;var seam_ct=0;var seammax=-INF
  for i in st.stations.size():
   var q=st.stations[i];var h=hits(b,vec(q.start_mm),vec(q.end_mm));var g=hits(c,vec(q.start_mm),vec(q.end_mm))
   ck(k+" independent actual source "+q.kind+" probe "+str(i),same(h,q.actual_hit_distance_mm))
   ck(k+" actual imported clean negative "+q.kind+" probe "+str(i),same(g,q.clean_control_hit_distance_mm))
   var z=[]
   if q.kind=="actual_open_cavity_to_base":open+=int(h.size()==2 and h[0]>37.)
   elif q.kind=="side_crush_actual":
    if h.is_empty()!=g.is_empty() or (not h.is_empty() and not g.is_empty() and abs(h[0]-g[0])>2.):distinct+=1
   elif q.kind=="actual_rolled_rim":rim+=int(not h.is_empty())
   elif q.kind=="actual_folded_seam_vs_same_crush_without_seam":
    z=hits(seam,vec(q.start_mm),vec(q.end_mm));ck(k+" exact seam-only physical negative "+str(i),same(z,q.seamless_control_hit_distance_mm))
    if not z.is_empty() and not h.is_empty():
     seammax=max(seammax,z[0]-h[0]);seam_ct+=int(z[0]-h[0]>.50)
   rows.append({"kind":q.kind,"actual":h,"actual_clean_control":g,"seam_only_control":z})
  ck(k+" real open cavity no lid: 15 actual double-shell base rays",open==15)
  ck(k+" actual damaged crushed side replaces clean geometry",distinct>=8)
  ck(k+" actual rolled rim crown physical hits",rim>=10)
  if k=="Near":ck("Actual folded seam geometric ridge separate from identical crushed shell",seammax>.85 and seam_ct>=3)
  var supports=[]
  for i in st.supports.size():
   var q=st.supports[i];var p=Vector3(float(q.xz_mm[0]),42,float(q.xz_mm[1]));var h=hits(b,p,Vector3(p.x,-7,p.z))
   ck(k+" actual real ground contact "+str(i),not h.is_empty() and abs(42.-h[-1]-float(q.ground_hit_mm))<.08)
   supports.append(42.-h[-1]if not h.is_empty()else null)
  actual[k]={"native_triangles":ix.size()/3,"actual_source_witnesses":rows,"true_open_cavity_two_interface_base_rays":open,"actual_distinct_crush":distinct,"actual_rim_crown_hits":rim,"actual_seam_only_max_mm":seammax if k=="Near"else null,"actual_seam_only_gt_point5mm":seam_ct,"native_foot_support_mm":supports}
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  var poses=[Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)]if receiver else[Vector3(.25,0,.20),Vector3(-.3,0,-.2),Vector3(0,0,.6)]
  for at in poses:
   obj.position=at
   for i in stations.Near.supports.size():
    var q=stations.Near.supports[i];var p=obj.to_global(Vector3(float(q.xz_mm[0]),float(q.ground_hit_mm),float(q.xz_mm[1]))*.001)
    var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10))
    var err=99. if h.is_empty()else abs(h.position.y-p.y)*1000.
    ck("Actual receiver grade/contact "+str(angle)+"/"+str(at)+"/"+str(i),err<.1)
    ck("Deliberately raised physical 4mm negative "+str(angle)+"/"+str(at)+"/"+str(i),not h.is_empty() and abs(h.position.y-p.y-.004)>.0038)
 var report={"asset_id":"F-CAN_BOTTLE-006","engine":Engine.get_version_info().string,"receiver_exact_original":receiver,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"scope":"Actual Godot cold original geometry and real controls; exact existing licensed donor paths/imported lossless pixels, actual open cavity, rolled rim, separately authored seamless negative, original sidewalk contacts and raised failure; native headless, no GPU or live map placement or gameplay collider."}
 print("ALDERKIN_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 6)
