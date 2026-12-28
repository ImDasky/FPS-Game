extends SceneTree
const BASE = "res://assets/map001/architecture/A-WALL-005/"
var checks: Array = []
var issues: Array = []
var mesh_report := {}
var texture_report := {}
var contact_rows: Array = []
var view: Node3D
func gate(label: String, yes: bool, data = null) -> void:
  var e = {"name":label,"ok":yes}
  if data != null: e["data"] = data
  checks.append(e)
  if not yes: issues.append(label)
func _initialize():
  call_deferred("go")
func ray(p: Vector3,q: Vector3):
  var req = PhysicsRayQueryParameters3D.create(p,q,1)
  return root.world_3d.direct_space_state.intersect_ray(req)
func around(angle:float, height:float, extra:float):
  var u = Vector3(sin(angle),0,cos(angle))
  var c = Vector3(3.84,height,0.09)
  var h = ray(c+u*(0.35+extra), c+u*0.08)
  if h.is_empty(): return INF
  return (h.position-c).dot(u)-.16
func go():
  var packed = load(BASE+"PF_URB_Sablewick_Formed_Corner_Facade_005.tscn")
  gate("genuine native PackedScene loaded",packed is PackedScene)
  if not packed: quit(2); return
  view=packed.instantiate(); root.add_child(view)
  await physics_frame; await physics_frame
  var src = JSON.parse_string(FileAccess.get_file_as_string("res://expected-sources.json"))
  for tier in ["Near","Far"]:
    var q = view.get_node(tier); gate(tier+" six named meshes",q.get_child_count()==6)
    for m in q.get_children():
      var k = tier+"/"+str(m.name)
      var om=m.mesh; var loops=0; var badUV=0; var badTan=0; var bad2=0;var badN=0; var auc=0
      var a: Array = om.surface_get_arrays(0)
      var vertices: PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ids: PackedInt32Array = a[Mesh.ARRAY_INDEX];var normals: PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2]!=null else PackedVector2Array();var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT] if a[Mesh.ARRAY_TANGENT]!=null else PackedFloat32Array()
      gate(k+" array formats",vertices.size()>0 and normals.size()==vertices.size() and uv.size()==vertices.size() and tan.size()==vertices.size()*4)
      for i in range(vertices.size()):
        if not vertices[i].is_finite() or not normals[i].is_finite() or abs(normals[i].length()-1)>.001: badN+=1
        if not uv[i].is_finite(): badUV+=1
        if tan.size()==vertices.size()*4:
          var t=Vector3(tan[i*4],tan[i*4+1],tan[i*4+2])
          if abs(t.length()-1)>.01 or not t.is_finite():badTan+=1
      for i in range(0,ids.size(),3):
        var t0=ids[i];var t1=ids[i+1];var t2=ids[i+2]
        if (vertices[t1]-vertices[t0]).cross(vertices[t2]-vertices[t0]).length_squared()>1.e-24: loops+=1
        if abs((uv[t1]-uv[t0]).cross(uv[t2]-uv[t0]))<1.e-13:auc+=1
        if uv2.size()!=0 and abs((uv2[t1]-uv2[t0]).cross(uv2[t2]-uv2[t0]))<1.e-14:bad2+=1
      mesh_report[k]={"native_faces":ids.size()/3,"source_faces":src[k],"nondegenerate":loops,"uv2_vertices":uv2.size(),"vertices":vertices.size(),"uv0_fail":auc,"uv2_fail":bad2,"bad_normals":badN,"bad_tangents":badTan}
      gate(k+" all native triangles retained exactly",ids.size()==int(src[k])*3)
      gate(k+" positive primary UV and spatial faces",auc==0 and loops*3==ids.size() and badUV==0)
      gate(k+" valid native secondary coordinates",uv2.size()==vertices.size() and bad2==0)
      gate(k+" native vertex basis",badN==0 and badTan==0)
      gate(k+" resolved production finish",m.material_override is Material)
      gate(k+" measured LOD transition",(tier=="Near" and m.visibility_range_end==12) or (tier=="Far" and m.visibility_range_begin==12))
  var sage = view.get_node("Near/GlazedField").material_override
  var ivory = view.get_node("Near/FormedListel").material_override
  gate("two independently authored enamel materials",sage!=ivory and sage is ShaderMaterial and ivory is ShaderMaterial)
  for p in ["captured_ceramic","captured_roles","captured_relief"]:
    var im=sage.get_shader_parameter(p) as Texture2D
    gate(p+" actual native 2K scan texture",im!=null and im.get_width()==2048 and im.get_height()==2048)
    if im:
      # Headless dummy may expose no real pixel upload; report actual disk import mode via sidecar independently.
      var cfg=ConfigFile.new();var e=cfg.load(im.resource_path+".import")
      texture_report[p]={"path":im.resource_path,"sidecar":e,"mipmaps":cfg.get_value("params","mipmaps/generate",false)}
      gate(p+" real distance filtering in import sidecar",e==OK and texture_report[p]["mipmaps"])
  gate("9 explicit structural collision sectors",view.get_node("MasonryContact").get_child_count()==9)
  var corners=[];var straight=0;var returns=0
  for yq in [[.07,.043],[.6,.021],[1.85,.0205]]:
    var y=float(yq[0]);var q=float(yq[1]);var maxerr=0.;var accepted=0
    for i in range(81):
      var ang=PI*.5*float(i)/80.;var off=around(ang,y,0.0);var err=abs(off-q)
      if is_finite(off) and err<.00045:accepted+=1
      maxerr=max(maxerr,err)
    gate("curved 160mm outside-wall seat at "+str(y),accepted==81,{"accepted":accepted,"max_err_mm":maxerr*1000.0})
    var st=0;var ret=0
    for i in range(41):
      var x=.01+3.81*i/40.;var h=ray(Vector3(x,y,.7),Vector3(x,y,-.01))
      if not h.is_empty() and abs(h.position.z-(.25+q))<.0004:st+=1
    for i in range(21):
      var z=-.49+.57*i/20.;var h=ray(Vector3(4.4,y,z),Vector3(3.70,y,z))
      if not h.is_empty() and abs(h.position.x-(4.+q))<.0004:ret+=1
    straight+=st;returns+=ret
    gate("straight facade envelope "+str(y),st==41)
    gate("return facade envelope "+str(y),ret==21)
  var empty=0
  for i in range(31):
    var x=.05+3.68*i/30.;if ray(Vector3(x,3.2,-.2),Vector3(x,.01,-.2)).is_empty():empty+=1
  gate("31/31 points in genuine service-side recess free",empty==31)
  var bad=StaticBody3D.new();var collision=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(4.0,3.0,.75);collision.shape=box;collision.position=Vector3(2,1.5,-.125);bad.add_child(collision);root.add_child(bad);await physics_frame;await physics_frame
  # Cast from ABOVE bad bbox, never start rays inside it.
  var rejected=0
  for i in range(31):
    var x=.05+3.68*i/30.;var h=ray(Vector3(x,3.2,-.2),Vector3(x,.01,-.2));if not h.is_empty() and h.collider==bad:rejected+=1
  gate("deliberate single-hull bridge rejected at each recess point",rejected==31)
  var args=OS.get_cmdline_user_args();var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"actual Godot headless independent resource, native mesh transfer, collision, wrong-hull and texture import; not native graphical output","checks":checks,"failures":issues,"meshes":mesh_report,"textures":texture_report,"straight":straight,"returned":returns,"graded_arc_stations":243,"nonhull":empty,"wrong_hull_rejections":rejected},"  ")+"\n"); f.close()
  print("SABLEWICK ",checks.size()-issues.size(),"/",checks.size()," failures ",issues)
  quit(0 if issues.is_empty() else 3)
