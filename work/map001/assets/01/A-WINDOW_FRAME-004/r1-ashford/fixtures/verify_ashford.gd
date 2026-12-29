extends SceneTree
var checks={}
var facts={}
var bad=[]
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int,offset=Vector3.ZERO):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.position=offset
func run():
 var p=load("res://PF_AshfordNativeHighReceiver_004.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Transom");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://ashford-expected.json"));var tris={}
 for k in ex.roles:
  var v=r.get_node("DiagnosticUpperWall") if k=="Receiver"else a.get_node("Visual/"+k);var d=v.mesh.surface_get_arrays(0);var nv=d[Mesh.ARRAY_VERTEX].size();var nt=d[Mesh.ARRAY_INDEX].size()/3
  test(k+" actual source counts imported",int(nt)==int(ex.roles[k].triangles));test(k+" native tangent normal and UV",d[Mesh.ARRAY_TEX_UV].size()==nv and d[Mesh.ARRAY_NORMAL].size()==nv and d[Mesh.ARRAY_TANGENT].size()==nv*4);test(k+" actual material reference",v.material_override!=null and v.material_override.resource_path!="");tris[k]=int(nt)
 var keys=["Glass1","Glass2","Glass3"];var paths=[];var thickness=0
 for key in keys:
  var v=a.get_node("Visual/"+key);paths.append(v.mesh.resource_path)
  if absf(v.mesh.get_aabb().size.z-.006)<.00001:thickness+=1
  proxy(r,v.mesh,8);proxy(r,v.mesh,16,Vector3(.006,0,-.012))
 test("three native independent replaceable 6mm glass meshes",thickness==3 and paths[0]!=paths[1] and paths[1]!=paths[2] and paths[0]!=paths[2])
 test("original actual transom height datum and player eye level",absf(r.get_node("HighPlayerEye").position.y+.65)<.0001)
 test("actual base mesh remains; small low-profile covers culled after 14m",a.get_node("Visual/Outer").visibility_range_end==0 and a.get_node("Visual/LowerCovers").visibility_range_end==14)
 proxy(r,a.get_node("Visual/GlassSeals").mesh,32);proxy(r,a.get_node("Visual/Stops").mesh,64);proxy(r,a.get_node("Visual/Mullions").mesh,128);proxy(r,a.get_node("Visual/WeatherCap").mesh,256);proxy(r,r.get_node("DiagnosticUpperWall").mesh,512)
 await physics_frame;await physics_frame
 var clear=0;var glass=0;var collision=0;var unobstructed=0;var shiftdepth=0
 for x in [.11,.22,.33,.44,.50,.68,.83,1.,1.17,1.31,1.52,1.64,1.75,1.86,1.90]:
  for y in [.105,.18,.25,.32,.39]:
   var p0=Vector3(x,y,.3);var p1=Vector3(x,y,-.3)
   var q=ray(p0,p1,8);if not q.is_empty() and absf(q.position.z+.103)<.0005:glass+=1
   if ray(p0,p1,512).is_empty():clear+=1
   if ray(p0,p1,64).is_empty() and ray(p0,p1,128).is_empty():unobstructed+=1
   var h=ray(p0,p1);if not h.is_empty() and absf(h.position.z+.10)<.0005:collision+=1
   q=ray(p0,p1,16);if not q.is_empty() and absf(q.position.z+.115)<.0005:shiftdepth+=1
 test("75 actual high opening receiver rays clear",clear==75)
 test("75 exact real pane depths across three glass meshes",glass==75)
 test("75 panes not filled by actual fixed stop or mullion",unobstructed==75)
 test("75 sealed static game display collision hits",collision==75)
 test("75 intentionally displaced wrong glass z controls",shiftdepth==75)
 var gasket=0;var wrongseat=0;var mullion=0;var cap=0
 for y in [.09,.17,.25,.33,.41]:
  for pane in ex.pane_bounds_m:
   for x in [float(pane[0])+.014,float(pane[1])-.014]:
    var u=Vector3(x,y,.2);var v=Vector3(x,y,-.2)
    if not ray(u,v,32).is_empty() and not ray(u,v,8).is_empty():gasket+=1
    if ray(u,v,16).is_empty():wrongseat+=1
  for x in ex.mullion_centers_m:
   if not ray(Vector3(x,y,.2),Vector3(x,y,-.2),128).is_empty():mullion+=1
 test("30 actual pane edges sit in distinct physical seal",gasket==30)
 test("15 deliberate sideways pane shifts lose actual seat",wrongseat==15)
 test("10 physical dual mullion strokes",mullion==10)
 for x in [.1,.35,.6,.85,1.1,1.35,1.6,1.85]:
  var h=ray(Vector3(x,.487,.1),Vector3(x,.487,-.15),256)
  if not h.is_empty() and h.position.z>.003:cap+=1
 test("8 actual top formed projecting weather cap rays",cap==8)
 facts={"source_triangles":tris,"real_receiver_clear":clear,"real_three_pane_depth":glass,"unobstructed_centers":unobstructed,"static_glass_collision":collision,"wrong_glass_depth":shiftdepth,"physical_gasket_overlap":gasket,"shifted_seat_misses":wrongseat,"actual_twin_mullions":mullion,"actual_weather_cap":cap}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WINDOW_FRAME-004 Ashford","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual native static game-only transom geometry and source mesh contact/negative diagnostics, not operation or game opening. No native GPU or art grade."},"  ")+"\n");f.close();print("ASHFORD ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
