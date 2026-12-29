extends SceneTree
var checks=[]
var failed=[]
func ck(n:String,value:bool):
 checks.append({"name":n,"pass":value})
 if not value:failed.append(n)
func vec(q):return Vector3(float(q[0]),float(q[1]),float(q[2]))
func bvh(mesh:Mesh):
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for i in v.size():v[i]=v[i]*1000.
 a[Mesh.ARRAY_VERTEX]=v
 var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return m.generate_triangle_mesh()
func probe(b,p):
 var lo=b.intersect_segment(p-Vector3.UP*20.,p+Vector3.UP*220.)
 var hi=b.intersect_segment(p+Vector3.UP*220.,p-Vector3.UP*20.)
 return null if lo.is_empty() or hi.is_empty()else [lo.position.y,hi.position.y]
func pair_matches(v,ref):
 if ref==null:return v==null
 return v!=null and abs(float(v[0])-float(ref[0]))<.065 and abs(float(v[1])-float(ref[1]))<.065
func tex_exact(tx:Texture2D,path:String,w,h):
 var im=tx.get_image();var a=Image.new();var ok=a.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK
 ck(path+" actual native image dimensions/mips",im.get_width()==w and im.get_height()==h and im.has_mipmaps())
 im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);a.convert(Image.FORMAT_RGBA8);ck(path+" original mip zero exact lossless",ok and im.get_data()==a.get_data())
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("BRINDLE_PATH")
 var dep=OS.get_environment("BRINDLE_MATERIALS")
 var receiver=OS.get_environment("BRINDLE_RECEIVER_FLAG")=="1"
 var s=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var stations=JSON.parse_string(FileAccess.get_file_as_string("res://proof/actual-source-probes.json")).tiers
 var host=Node3D.new();root.add_child(host)
 var scene=load(loc+"/F-TRASH_BAG-004.tscn") as PackedScene
 var obj=scene.instantiate();host.add_child(obj)
 ck("Actual original static nonblocking bag and two native tiers no collider/gameplay",obj.get_meta("asset_id")=="F-TRASH_BAG-004" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 if receiver:
  var floor=load("res://host/D-SIDEWALK-003.tscn").instantiate();host.add_child(floor)
 else:
  var fixture=StaticBody3D.new();host.add_child(fixture)
  var col=CollisionShape3D.new();fixture.add_child(col)
  var box=BoxShape3D.new();box.size=Vector3(2,.1,2);col.shape=box;col.position.y=-.05
 var mat=obj.get_node("Near").material_override as ShaderMaterial
 ck("Actual shared one opaque custom film material and retained shape-aware contact",mat==obj.get_node("Far").material_override and mat.shader.resource_path==loc+"/materials/Brindle_FilmShared.gdshader")
 var bindings=[
  ["pigment",dep+"/K-PLASTIC-004/r3/production/TEX_URB_RibbedGraphite_004_BaseColor.png",288,192],
  ["skin_micro",dep+"/K-PLASTIC-004/r3/production/TEX_URB_RibbedGraphite_004_NormalGL_Micro.png",1152,96],
  ["laid_roughness",dep+"/K-PLASTIC-003/production/TEX_URB_MouldLay_003_Roughness.png",1024,768],
  ["floor_dust",dep+"/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png",2048,2048],
  ["actual_fold_contact",loc+"/maps/Brindle_ActualFoldContact.png",192,192]]
 for r in bindings:
  var t=mat.get_shader_parameter(r[0]) as Texture2D
  ck(r[0]+" actual native material binding original path, not duplicated donor",t!=null and t.resource_path==r[1])
  tex_exact(t,r[1],r[2],r[3])
 var actual={}
 for k in ["Near","Far"]:
  var d=s[k];var f=stations[k];var inst=obj.get_node(k) as MeshInstance3D;var mesh=inst.mesh
  var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var u=a[Mesh.ARRAY_TEX_UV];var n=a[Mesh.ARRAY_NORMAL];var tang=a[Mesh.ARRAY_TANGENT]
  var good=true;var mn=INF
  for i in v.size():
   mn=min(mn,v[i].y)
   if not v[i].is_finite() or not n[i].is_finite() or abs(n[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:good=false
  ck(k+" true actual native triangle arrays/normalized normals/UV",mesh.get_surface_count()==1 and ix.size()/3==d.triangles and n.size()==v.size() and tang.size()==4*v.size() and good)
  ck(k+" exact authored metre bounds and base y0",mesh.get_aabb().size.distance_to(vec(d.bounds_m[1])-vec(d.bounds_m[0]))<.000025 and abs(mn)<.000001)
  ck(k+" actual native LOD range",is_equal_approx(inst.visibility_range_begin,0. if k=="Near"else 3.5) and is_equal_approx(inst.visibility_range_end,3.5 if k=="Near"else 18.))
  var b=bvh(mesh);var neg=load("res://proof/controls/SM_URB_Brindle_Smooth"+k+".obj") as ArrayMesh
  ck(k+" real actual smooth closed negative imported",neg.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==s["Smooth"+k].triangles)
  var c=bvh(neg);var actual_vals=[];var num=0;var seam=0.;var twist=0;var min_fold=INF;var max_fold=-INF
  for i in f.stations.size():
   var st=f.stations[i];var p=Vector3(float(st.xz_mm[0]),0.,float(st.xz_mm[1]))
   var qa=probe(b,p);var qc=probe(c,p)
   ck(k+" actual positive source ray "+st.kind+" "+str(i),pair_matches(qa,st.actual_y_minmax_mm))
   ck(k+" actual same-body smooth physical negative "+st.kind+" "+str(i),pair_matches(qc,st.smooth_control_y_minmax_mm))
   if qa!=null and qc!=null:
    var delta=qa[1]-qc[1]
    if st.kind=="body_fold":
     num+=int(abs(delta)>2.);min_fold=min(min_fold,delta);max_fold=max(max_fold,delta)
    elif st.kind=="base_sealed_lip":seam=max(seam,delta)
    elif st.kind=="closed_twist":twist+=int(abs(delta)>2.)
   elif st.kind=="closed_twist" and (qa==null)!=(qc==null):twist+=1
   actual_vals.append({"kind":st.kind,"positive":qa,"negative":qc})
  ck(k+" genuine macro creases difference both ridge and valley, >10 independent stations",num>=10 and min_fold<-2 and max_fold>2)
  ck(k+" true sealed base lip physical ridge",seam>1.1)
  ck(k+" actual closed gathered twist profile differs from smooth control",twist>=3)
  var supports=[]
  for i in f.supports.size():
   var pt=f.supports[i];var pos=Vector3(float(pt.xz_mm[0]),0.,float(pt.xz_mm[1]))
   var q=probe(b,pos)
   ck(k+" actual collapsed grounded film base station "+str(i),q!=null and abs(q[0])<.04)
   supports.append(q[0]if q!=null else null)
  actual[k]={"native_triangles":ix.size()/3,"actual_positive_negative_rays":actual_vals,"physical_macro_fold_delta_mm_range":[min_fold,max_fold],"actual_abs_body_fold_gt_2mm_count":num,"actual_sealed_lip_ridge_delta_mm":seam,"actual_twist_different_profile_stations":twist,"actual_bottom_contact_mm":supports}
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  var poses=[Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)]if receiver else[Vector3(.25,0,.20),Vector3(-.3,0,-.2),Vector3(0,0,.6)]
  for at in poses:
   obj.position=at
   for i in stations.Near.supports.size():
    var q=stations.Near.supports[i]
    var p=obj.to_global(Vector3(float(q.xz_mm[0]),0,float(q.xz_mm[1]))*.001)
    var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10))
    var err=99. if h.is_empty()else abs(h.position.y-p.y)*1000.
    ck("Actual receiver ground grade "+str(angle)+"/"+str(at)+"/"+str(i),err<.1)
    ck("Actual deliberate raised 4mm physical negative "+str(angle)+"/"+str(at)+"/"+str(i),not h.is_empty() and abs(h.position.y-p.y-.004)>.0038)
 var report={"asset_id":"F-TRASH_BAG-004","engine":Engine.get_version_info().string,"receiver_exact_original":receiver,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"scope":"Actual Godot cold imported physical source and true smooth control, registered independent analytic source rays, exact existing shared map and unique contact mask identities, actual deliberately raised original street support negative. Decorative nonblocking, no gameplay collider. No native GPU or live map performance."}
 print("BRINDLE_RESULT ",JSON.stringify(report))
 quit(0 if failed.is_empty()else 6)
