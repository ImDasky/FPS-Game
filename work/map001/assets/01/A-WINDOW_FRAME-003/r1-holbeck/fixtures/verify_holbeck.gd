extends SceneTree
var checks={}
var facts={}
var bad=[]
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,layer:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int,offset=Vector3.ZERO):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.position=offset
func run():
 var p=load("res://PF_HolbeckNativeOpeningFixture_003.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Frame");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://holbeck-expected.json"));var tris={}
 for k in ex.roles:
  var v=r.get_node("DiagnosticMasonry") if k=="Receiver" else a.get_node("Visual/"+k)
  var m=v.mesh as ArrayMesh;var d=m.surface_get_arrays(0);var n=d[Mesh.ARRAY_VERTEX].size();var ix=d[Mesh.ARRAY_INDEX].size()/3
  test(k+" exact native triangles",int(ix)==int(ex.roles[k].triangles));test(k+" valid native UV/tangent/normals",d[Mesh.ARRAY_TEX_UV].size()==n and d[Mesh.ARRAY_TANGENT].size()==4*n and d[Mesh.ARRAY_NORMAL].size()==n)
  test(k+" native actual material reference",v.material_override and v.material_override.resource_path!="")
  tris[k]=int(ix)
 var left=a.get_node("Visual/Glass1");var right=a.get_node("Visual/Glass2")
 test("glass independent replaceable per pane resource",left.mesh.resource_path!=right.mesh.resource_path and left!=right)
 test("native real six mm glass thickness",absf(left.mesh.get_aabb().size.z-.006)<.00001 and absf(right.mesh.get_aabb().size.z-.006)<.00001)
 var m=a.get_node("Visual/Outer").material_override as StandardMaterial3D;test("original powder coat all appropriate independent native maps",m.albedo_texture and m.normal_texture and m.roughness_texture and m.normal_enabled)
 test("original seated glass transparency retained",left.material_override.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and right.material_override.resource_path==left.material_override.resource_path)
 test("small detail culling only; low base LOD stays in scene",a.get_node("Visual/DrainLips").visibility_range_end==14 and a.get_node("Visual/InnerPull").visibility_range_end==14 and a.get_node("Visual/Leaf").visibility_range_end==0)
 proxy(r,r.get_node("DiagnosticMasonry").mesh,8)
 proxy(r,left.mesh,16);proxy(r,right.mesh,16)
 proxy(r,a.get_node("Visual/GlassSeal").mesh,32)
 proxy(r,a.get_node("Visual/Outer").mesh,64)
 proxy(r,a.get_node("Visual/Leaf").mesh,128)
 proxy(r,a.get_node("Visual/Mullion").mesh,256)
 # Negative displaced pane pair: actual reference geometry offset 9mm sideways and 12mm deeper.
 proxy(r,left.mesh,512,Vector3(.009,0,-.012));proxy(r,right.mesh,512,Vector3(.009,0,-.012))
 await physics_frame;await physics_frame
 var openwall=0;var panehits=0;var noleaf=0;var sealed=0;var wrongdepth=0
 for x in [.15,.25,.35,.45,.75,.85,.95,1.05]:
  for y in [.18,.37,.57,.77,.97,1.17]:
   var p0=Vector3(x,y,.3);var p1=Vector3(x,y,-.3)
   if ray(p0,p1,8).is_empty():openwall+=1
   var h=ray(p0,p1,16);if not h.is_empty() and absf(h.position.z+.094)<.0005:panehits+=1
   if ray(p0,p1,128).is_empty() and ray(p0,p1,256).is_empty():noleaf+=1
   h=ray(p0,p1);if not h.is_empty() and absf(h.position.z+.091)<.0005:sealed+=1
   h=ray(p0,p1,512);if not h.is_empty() and absf(h.position.z+.106)<.0005:wrongdepth+=1
 test("48 real imported receiver wall aperture rays clear",openwall==48)
 test("both real panes 48 exact front depth intersections",panehits==48)
 test("no solid fake filled sash or mullion across either pane",noleaf==48)
 test("48 actual sealed game glass collision probes",sealed==48)
 test("48 deliberately shifted-depth glass negative control known mismatch",wrongdepth==48)
 var mullion=0;var outside=0;var gasket=0;var shift_loss=0
 for y in [.16,.34,.52,.70,.88,1.06,1.24]:
  for x in [.595,.605]:
   if not ray(Vector3(x,y,.3),Vector3(x,y,-.25),256).is_empty():mullion+=1
  for x in [-.004,1.204]:
   if not ray(Vector3(x,y,.3),Vector3(x,y,-.35),8).is_empty():outside+=1
  for x in [.083,.521,.679,1.117]:
   var q0=Vector3(x,y,.2);var q1=Vector3(x,y,-.15)
   var sg=ray(q0,q1,32);var g=ray(q0,q1,16);var wrong=ray(q0,q1,512)
   if not sg.is_empty() and not g.is_empty():gasket+=1
   if wrong.is_empty():shift_loss+=1
 test("14 actual intermediate mullion physical strokes",mullion==14)
 test("14 actual original test receiver solid jamb strokes",outside==14)
 test("all 28 actual glass edges overlap continuous separate physical seal",gasket==28)
 test("14 side-shift pane edge fails physical seat negative control",shift_loss==14)
 facts={"triangles":tris,"clear_actual_receiver":openwall,"sealed_panes_at_depth":panehits,"unobstructed_sash_centers":noleaf,"sealed_game_collision":sealed,"wrong_depth_negative":wrongdepth,"actual_mullion":mullion,"solid_receiver":outside,"actual_gasket_overlap":gasket,"shifted_pane_seat_control":shift_loss,"actual_production_triangles":int(tris.Outer+tris.OuterSeal+tris.Mullion+tris.Glass1+tris.Glass2+tris.Leaf+tris.GlassSeal+tris.DrainLips+tris.InnerPull)}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WINDOW_FRAME-003 Holbeck R1","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual native production meshes and separate static glass. Diagnostic actual receiver and ghost meshes test physical seats; not extra game collision geometry. No GPU or art grade."},"  ")+"\n");f.close();print("HOLBECK ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
