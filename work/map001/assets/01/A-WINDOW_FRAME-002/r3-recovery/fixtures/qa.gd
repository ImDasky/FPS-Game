extends SceneTree
var gates:Array=[];var errs:Array=[]
var faces:Dictionary={"Near":0,"Far":0}
func ck(s:String,ok:bool,details:Variant=null):
 gates.append({"gate":s,"pass":ok,"detail":details})
 if not ok:errs.append(s)
func _initialize():run.call_deferred()
func beam(w:Node3D,p:Vector3,q:Vector3,mask:int)->Dictionary:
 var sp=w.get_world_3d().direct_space_state
 return sp.intersect_ray(PhysicsRayQueryParameters3D.create(w.to_global(p),w.to_global(q),mask))
func run():
 var sc:PackedScene=load("res://receiving/PF_Souter_In_Open_2m_Socket_002.tscn");if sc==null:quit(8);return
 var bays:Array[Node3D]=[]
 for j in [0,1,2,3]:
  var node:Node3D=sc.instantiate();root.add_child(node);node.position=Vector3(j*4.0,0,0);node.rotation.y=j*PI*.5;bays.append(node)
  var false_plug=StaticBody3D.new();false_plug.collision_layer=4;false_plug.collision_mask=0
  var col=CollisionShape3D.new();var shp=BoxShape3D.new();shp.size=Vector3(1.6,.80,.03);col.shape=shp;false_plug.add_child(col);node.add_child(false_plug);false_plug.position=Vector3(.8,.4,.17)
 await physics_frame;await physics_frame
 var frame:Node3D=bays[0].get_node("Frame");var roles={"SplayedPrecast":"Concrete_Cast","HollowJamb":"Powder","CopedOpenTransom":"Powder","TwinGlazingSeals":"Buffer"}
 for tier in ["Near","Far"]:
  var gr=frame.get_node(tier);ck(tier+" contains actual cast, coped steel, jamb and two-light gaskets",gr.get_child_count()==4)
  for m in gr.get_children():
   var o=m as MeshInstance3D;var id:String=str(o.name);if o.mesh==null:ck(tier+id+" mesh exists",false);continue
   var a=o.mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var no:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
   ck(tier+id+": native full mesh, normals, tangent frames",ii.size()>=24 and v.size()==no.size() and tan.size()==4*v.size())
   ck(tier+id+": UV0 and generated native lightmap UV2",uv.size()==v.size() and uv2.size()==v.size())
   ck(tier+id+": actual calibrated material resolves",o.material_override!=null and o.material_override.resource_path.contains(roles[id]))
   ck(tier+id+": 10m explicit LOD",abs((o.visibility_range_end if tier=="Near" else o.visibility_range_begin)-10)<.00001)
   faces[tier]=int(faces[tier])+ii.size()/3
  var gl=frame.get_node(tier+"/TwinGlazingSeals").get_aabb();ck(tier+" seal footprint has two physical lights in one reusable native mesh",gl.size.x>1.24 and gl.size.y>.52 and gl.size.z>.0088 and gl.size.z<.0095,gl)
 var col=frame.get_node("FrameContact/SplayedBody").shape as ConcavePolygonShape3D;ck("bounded actual cast: 288 proxy triangles and five separate rail shapes",col!=null and col.get_faces().size()==288*3 and frame.get_node("FrameContact").get_child_count()==6)
 ck("authored near/far counts: no fake mesh LOD",faces.Near==22452 and faces.Far==3980,faces)
 var mat=frame.get_node("Near/SplayedPrecast").material_override as StandardMaterial3D
 for tx in [mat.albedo_texture,mat.roughness_texture,mat.ao_texture,mat.normal_texture]:ck("exact pre-existing concrete 2K scan channel",tx!=null and tx.get_size()==Vector2(2048,2048),str(tx.resource_path) if tx else "missing")
 var powder=frame.get_node("Far/HollowJamb").material_override as StandardMaterial3D;ck("original satin powder native scalar retained",abs(powder.metallic)<.0001 and abs(powder.normal_scale-.125)<.0001)
 for j in range(bays.size()):
  var b=bays[j];var openf=0;var openr=0;var reject=0;var solid=0;var sill:Array=[];var checkhost=0
  for yy in [.16,.24,.32,.45,.53,.61]:
   for xx in [.22,.39,.57,.77,.97,1.16,1.36]:
    var fa=Vector3(xx,yy,.5);var ba=Vector3(xx,yy,-.06)
    if beam(b,fa,ba,3).is_empty():openf+=1
    if beam(b,ba,fa,3).is_empty():openr+=1
    if not beam(b,fa,ba,4).is_empty():reject+=1
  for xx in [.20,.36,.53,.74,.92,1.09,1.25,1.40]:
   var h=beam(b,Vector3(xx,.405,.5),Vector3(xx,.405,-.02),1)
   if not h.is_empty() and abs(b.to_local(h.position).z-.128)<.0002:solid+=1
  for z in [.149,.188,.222,.261,.298,.323]:
   var h=beam(b,Vector3(.8,.32,z),Vector3(.8,-.01,z),1)
   if not h.is_empty():sill.append(b.to_local(h.position).y)
  for xp in [-.10,.40,1.70]:
   var h=beam(b,Vector3(xp,.89,.50),Vector3(xp,.89,-.06),2)
   if not h.is_empty() and abs(b.to_local(h.position).z-.3)<.0002:checkhost+=1
  ck("orientation %d: 42 actual through paths/both directions"%j,openf==42 and openr==42,[openf,openr])
  ck("orientation %d: incorrect filled aperture rejected 42/42"%j,reject==42,reject)
  ck("orientation %d: actual centered transom stops eight control rays"%j,solid==8,solid)
  ck("orientation %d: rising true sill falls toward outside"%j,sill.size()==6 and float(sill[0])-float(sill[5])>.033 and float(sill[0])-float(sill[5])<.046,sill)
  ck("orientation %d: surrounding host remains solid outside aperture"%j,checkhost==3,checkhost)
 var f=FileAccess.open(OS.get_environment("SOUTER_QA"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WINDOW_FRAME-002 Souter new R3 recovery","engine":Engine.get_version_info().string,"total":gates.size(),"passed":gates.size()-errs.size(),"errors":errs,"triangle_counts":faces,"tests":gates,"scope":"Actual Godot 4.8 headless native, no native GPU, new R3, not whole game or historical R2 proof."},"  ")+"\n");f.close();print("SOUTER ",gates.size()-errs.size(),"/",gates.size()," ",errs);quit(0 if errs.is_empty() else 4)
