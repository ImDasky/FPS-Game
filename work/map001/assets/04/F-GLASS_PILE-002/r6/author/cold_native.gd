extends SceneTree
var checks:Array=[]
var failed:Array=[]
func ck(title:String,ok:bool):
 checks.append({"name":title,"pass":ok})
 if not ok:failed.append(title)
func _initialize():call_deferred("run")
func run():
 var pref=OS.get_environment("COMBER_FIXTURE_PATH");var r5=(load(pref+"/r5/production/F-GLASS_PILE-002.tscn")as PackedScene).instantiate();var r6=(load(pref+"/r6/production/F-GLASS_PILE-002.tscn")as PackedScene).instantiate();root.add_child(r5);root.add_child(r6)
 ck("same original Comber ID and ten native placed children",r5!=r6 and r6.get_meta("asset_id")=="F-GLASS_PILE-002" and r5.get_child_count()==10 and r6.get_child_count()==10)
 ck("inert art only, no collision",r6.find_children("*","CollisionObject3D").is_empty())
 var changed=0
 for a in r5.get_children():
  var b=r6.get_node(NodePath(a.name))as MeshInstance3D;ck(str(a.name)+": native mesh, transform, existing visibility and cast unchanged",a.mesh==b.mesh and a.transform==b.transform and a.visibility_range_begin==b.visibility_range_begin and a.visibility_range_end==b.visibility_range_end and a.cast_shadow==b.cast_shadow)
  var old=a.material_override as ShaderMaterial;var neu=b.material_override as ShaderMaterial
  if str(a.name)=="Near_AmberHeel"or str(a.name)=="Near_OliveShoulder":
   changed+=1;ck(str(a.name)+": new native executable shader resource",neu!=old and neu.shader!=old.shader and neu.shader.code.contains("measured_bulk_absorption_per_m") and not old.shader.code.contains("measured_bulk_absorption_per_m"))
   for k in ["escape_path_lut","micro_normal","surface_data","mesh_caliper","absorption_per_m","extinction","tint_face","tint_edge","shell_mm"]:
    ck(str(a.name)+": original "+k+" preserved",old.get_shader_parameter(k)==neu.get_shader_parameter(k))
   ck(str(a.name)+": physically measured correct independent float3",neu.get_shader_parameter("measured_bulk_absorption_per_m").is_equal_approx(Vector3(142.5,208.05,259.35)if str(a.name)=="Near_AmberHeel"else Vector3(175.56,145.92,221.73)))
   ck(str(a.name)+": original near optics retained; only long volume paths switch",neu.shader.code.contains("smoothstep(0.004,0.010,absorption_travel)")and neu.shader.code.contains("spectral_absorption*absorption_travel") and neu.shader.code.contains("VERTEX+rt*travel") and neu.shader.code.count("texture(escape_path_lut,UV)")==1 and neu.shader.code.count("textureLod(opaque_background,")==1)
   var m=neu.get_shader_parameter("measured_bulk_absorption_per_m");var ori=neu.get_shader_parameter("absorption_per_m");var low=ori.lerp(m,smoothstep(.004,.010,.0039));var high=ori.lerp(m,smoothstep(.004,.010,.0101));ck(str(a.name)+": decoded native stage controls preserve <=4mm face and use reference beyond 10mm",low.is_equal_approx(ori)and high.is_equal_approx(m)and not m.is_equal_approx(ori))
  else:ck(str(a.name)+": same untouched material resource instance",old==neu)
 ck("two exclusively close changes",changed==2)
 var v={"engine":Engine.get_version_info().string,"count":checks.size(),"failed":failed,"checks":checks,"scope":"Two actual independent clean native Godot resource/import and inherited production mesh checks. No GPU comparison, measured target frame time, real-world material or whole art certification."};print("COMBER_R6 ",JSON.stringify(v));quit(0 if not failed else 2)
