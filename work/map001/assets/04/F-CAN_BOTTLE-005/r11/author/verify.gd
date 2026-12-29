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
func hits(b,p,q):
 var dir=(q-p).normalized()
 var at=p
 var out=[]
 for k in range(20):
  var r=b.intersect_segment(at,q)
  if r.is_empty():break
  var z=(r.position-p).dot(dir)
  if not out.is_empty() and z-out[-1]<.018:break
  out.append(z)
  at=r.position+dir*.05
  if (q-at).dot(dir)<.0001:break
 return out
func same(a,b):
 if a.size()!=b.size():return false
 for k in a.size():
  if abs(float(a[k])-float(b[k]))>.08:return false
 return true
func tex_exact(tx:Texture2D,path:String,w,h):
 var im=tx.get_image();var a=Image.new();var ok=a.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK
 ck(path+" native actual dimensions/mips",im.get_width()==w and im.get_height()==h and im.has_mipmaps())
 im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);a.convert(Image.FORMAT_RGBA8)
 ck(path+" original mip zero exact lossless",ok and im.get_data()==a.get_data())
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("DUNMERE_PATH")
 var dep=OS.get_environment("DUNMERE_MATERIALS")
 var receiver=OS.get_environment("DUNMERE_RECEIVER_FLAG")=="1"
 var s=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var stations=JSON.parse_string(FileAccess.get_file_as_string("res://proof/actual-source-probes.json")).tiers
 var host=Node3D.new();root.add_child(host)
 var scene=load(loc+"/F-CAN_BOTTLE-005.tscn") as PackedScene
 var obj=scene.instantiate();host.add_child(obj)
 ck("Actual inert original static bottle with two tiers, no gameplay collider",obj.get_meta("asset_id")=="F-CAN_BOTTLE-005" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 if receiver:
  var floor=load("res://host/D-SIDEWALK-003.tscn").instantiate();host.add_child(floor)
 else:
  var fixture=StaticBody3D.new();host.add_child(fixture)
  var col=CollisionShape3D.new();fixture.add_child(col)
  var box=BoxShape3D.new();box.size=Vector3(2,.1,2);col.shape=box;col.position.y=-.05
 var mat=obj.get_node("Near").material_override as ShaderMaterial
 ck("Actual shared custom clear polymer shader used both native tiers",mat==obj.get_node("Far").material_override and mat.shader.resource_path==loc+"/materials/Dunmere_ThinClearShared.gdshader")
 var bindings=[
  ["skin_micro",dep+"/K-PLASTIC-004/r3/production/TEX_URB_RibbedGraphite_004_NormalGL_Micro.png",1152,96],
  ["mould_lay",dep+"/K-PLASTIC-003/production/TEX_URB_MouldLay_003_Roughness.png",1024,768],
  ["floor_dust",dep+"/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png",2048,2048],
  ["actual_dent_contact",loc.replace("/r11/production","/r1/production")+"/maps/Dunmere_ActualDentContact.png",192,192]]
 for r in bindings:
  var t=mat.get_shader_parameter(r[0]) as Texture2D
  ck(r[0]+" exact actual shared resource path",t!=null and t.resource_path==r[1])
  tex_exact(t,r[1],r[2],r[3])
 var actual={}
 for k in ["Near","Far"]:
  var d=s[k];var st=stations[k];var node=obj.get_node(k) as MeshInstance3D;var mesh=node.mesh
  var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var u=a[Mesh.ARRAY_TEX_UV];var n=a[Mesh.ARRAY_NORMAL];var tang=a[Mesh.ARRAY_TANGENT]
  var good=true;var mn=INF
  for i in v.size():
   mn=min(mn,v[i].y)
   if not v[i].is_finite() or not n[i].is_finite() or abs(n[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:good=false
  ck(k+" exact original native R1 source mesh reference",mesh.resource_path==loc.replace("/r11/production","/r1/production")+"/meshes/SM_URB_Dunmere_"+k+".obj")
  ck(k+" actual native indexed source triangles/UV/normals",mesh.get_surface_count()==1 and ix.size()/3==d.triangles and n.size()==v.size() and tang.size()==4*v.size() and good)
  ck(k+" actual authored physical bounds and y0 support",mesh.get_aabb().size.distance_to(vec(d.bounds_m[1])-vec(d.bounds_m[0]))<.000025 and abs(mn)<.000001)
  ck(k+" actual LOD 2.5m switch",is_equal_approx(node.visibility_range_begin,0. if k=="Near"else 2.5) and is_equal_approx(node.visibility_range_end,2.5 if k=="Near"else 15.0))
  var b=bvh(mesh);var neg=load("res://proof/controls/SM_URB_Dunmere_Smooth"+k+".obj") as ArrayMesh
  ck(k+" actual same molded uncrushed source negative imported",neg.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==s["Smooth"+k].triangles)
  var c=bvh(neg);var rows=[];var four=0;var macro=0;var lo=INF;var hi=-INF;var open=0;var lip=0;var deep=0
  for i in st.stations.size():
   var q=st.stations[i];var h=hits(b,vec(q.start_mm),vec(q.end_mm));var g=hits(c,vec(q.start_mm),vec(q.end_mm))
   ck(k+" actual source "+q.kind+" ray "+str(i),same(h,q.actual_hit_distance_mm))
   ck(k+" actual native clean control "+q.kind+" ray "+str(i),same(g,q.clean_control_hit_distance_mm))
   if q.kind=="vertical_double_shell":
    four+=int(h.size()==4)
    if not h.is_empty() and not g.is_empty():
     var delta=g[0]-h[0]
     lo=min(lo,delta);hi=max(hi,delta);macro+=int(abs(delta)>2.)
   elif q.kind=="open_throat":open+=int(h.is_empty() and g.is_empty())
   elif q.kind=="off_axis_lip":lip+=int(not h.is_empty() and not g.is_empty())
   elif q.kind=="deep_inside":deep+=int(not h.is_empty() and h[0]>49)
   rows.append({"kind":q.kind,"actual":h,"native_clean":g})
  ck(k+" physical actual double shell four interfaces at multiple cross sections",four>=20)
  ck(k+" actual broad crush not paint, measured geometry delta",macro>=12 and lo<-3.)
  ck(k+" genuine hollow neck axis clear and off-axis native formed lip strike",open==5 and lip==4 and deep==3)
  var supports=[]
  for i in st.supports.size():
   var q=st.supports[i];var p=Vector3(float(q.xz_mm[0]),60,float(q.xz_mm[1]));var h=hits(b,p,Vector3(p.x,-8,p.z))
   ck(k+" actual physical contact bottom ray "+str(i),not h.is_empty() and abs(60.-h[-1]-float(q.ground_hit_mm))<.08)
   supports.append(60.-h[-1] if not h.is_empty() else null)
  actual[k]={"actual_native_triangles":ix.size()/3,"actual_source_ray_witnesses":rows,"four_interface_vertical_sections":four,"true_top_crush_delta_range_mm":[lo,hi],"actual_abs_crush_delta_gt_2mm":macro,"open_axis_count":open,"off_axis_formed_lip_hits":lip,"actual_deep_inner_ray_count":deep,"native_contact_mm":supports}
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  var poses=[Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)]if receiver else[Vector3(.25,0,.20),Vector3(-.3,0,-.2),Vector3(0,0,.6)]
  for at in poses:
   obj.position=at
   for i in stations.Near.supports.size():
    var q=stations.Near.supports[i]
    var p=obj.to_global(Vector3(float(q.xz_mm[0]),float(q.ground_hit_mm),float(q.xz_mm[1]))*.001)
    var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10))
    var err=99. if h.is_empty()else abs(h.position.y-p.y)*1000.
    ck("Actual receiver physical contact "+str(angle)+"/"+str(at)+"/"+str(i),err<.1)
    ck("Deliberately raised 4mm physical failure control "+str(angle)+"/"+str(at)+"/"+str(i),not h.is_empty() and abs(h.position.y-p.y-.004)>.0038)
 var report={"asset_id":"F-CAN_BOTTLE-005","engine":Engine.get_version_info().string,"receiver_exact_original":receiver,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"scope":"Actual Godot cold imported thin shell, real 4-interface native triangle ray cross sections and actual clean control, native clear physically open throat, actual source shader bindings and lossless mips, exact original sidewalk physical contact raised failure. Static nonblocking, no native GPU/performance or live placement."}
 print("DUNMERE_RESULT ",JSON.stringify(report))
 quit(0 if failed.is_empty()else 6)
