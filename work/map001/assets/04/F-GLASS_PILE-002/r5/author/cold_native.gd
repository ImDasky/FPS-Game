extends SceneTree
var checks: Array = []
var failed: Array = []
func ck(title: String, ok: bool):
 checks.append({"name":title, "pass":ok})
 if not ok:failed.append(title)
func _initialize(): call_deferred("run")
func run():
 var base: String=OS.get_environment("COMBER_FIXTURE_PATH")
 var old=(load(base+"/r4/production/F-GLASS_PILE-002.tscn") as PackedScene).instantiate()
 var fresh=(load(base+"/r5/production/F-GLASS_PILE-002.tscn") as PackedScene).instantiate()
 root.add_child(old);root.add_child(fresh)
 ck("native instanced R4 base and R5 candidate",old!=null and fresh!=null and old!=fresh and fresh.scene_file_path.ends_with("/r5/production/F-GLASS_PILE-002.tscn"))
 ck("stable identity and original ten children only",old.get_meta("asset_id")==fresh.get_meta("asset_id") and fresh.get_child_count()==10)
 ck("nothing makes passive debris into a kinetic or colliding prop",fresh.find_children("*","CollisionObject3D").is_empty() and fresh.find_children("*","AudioStreamPlayer3D").is_empty())
 var held=["Near_AmberHeel","Near_OliveShoulder"];var total=0;var changed=0
 for old_node in old.get_children():
  var a=old_node as MeshInstance3D;var b=fresh.get_node(NodePath(a.name)) as MeshInstance3D
  ck(str(a.name)+": identical underlying native mesh",a.mesh==b.mesh and a.mesh.get_surface_count()==1 and b.mesh.get_faces().size()>30)
  ck(str(a.name)+": same transform, distances, culling and cast",a.transform==b.transform and a.visibility_range_begin==b.visibility_range_begin and a.visibility_range_end==b.visibility_range_end and a.cast_shadow==b.cast_shadow)
  var ao=a.material_override as ShaderMaterial;var bo=b.material_override as ShaderMaterial
  if str(a.name) in held:
   changed+=1;var n=str(a.name).trim_prefix("Near_");ck(n+": different material with geometry-dependent optical shader",ao!=bo and ao.shader!=bo.shader and bo.shader.code.contains("absorption_per_m*absorption_travel") and bo.shader.code.contains("texture(escape_path_lut,UV)") and not ao.shader.code.contains("escape_path_lut"))
   ck(n+": original mask + normal + caliper + extinction and color coefficients",ao.get_shader_parameter("surface_data")==bo.get_shader_parameter("surface_data") and ao.get_shader_parameter("micro_normal")==bo.get_shader_parameter("micro_normal") and ao.get_shader_parameter("mesh_caliper")==bo.get_shader_parameter("mesh_caliper") and ao.get_shader_parameter("absorption_per_m")==bo.get_shader_parameter("absorption_per_m") and ao.get_shader_parameter("extinction")==bo.get_shader_parameter("extinction") and ao.get_shader_parameter("tint_face")==bo.get_shader_parameter("tint_face") and ao.get_shader_parameter("tint_edge")==bo.get_shader_parameter("tint_edge"))
   var t=bo.get_shader_parameter("escape_path_lut") as Texture2D;var im=t.get_image();im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);var src=Image.new();var rc=src.load_png_from_buffer(FileAccess.get_file_as_bytes(base+"/r5/production/maps/"+n+"_OpticalPath.png"));src.convert(Image.FORMAT_RGB8)
   ck(n+": uniquely bound imported 24x24 RGB linear data matches all original bytes",t.resource_path.ends_with(n+"_OpticalPath.png")and t.get_width()==24 and t.get_height()==24 and rc==OK and im.get_data()==src.get_data())
   var p=im.get_data();var uneven=0;var unequal=0
   for j in range(0,p.size(),3):
    if p[j]!=p[j+2]:unequal+=1
    if p[j]<50 or p[j]>150:uneven+=1
   ck(n+": measurable directional variation, not uniform filter",unequal>210 and uneven>50)
   ck(n+": positive conservative path, retain physical screen-lookup distance and far blend",bo.shader.code.contains("VERTEX+rt*travel") and bo.shader.code.contains("travel*exp2(-1.25+3.25*inside_path_encoding)") and bo.shader.code.contains("1.0-smoothstep(1.10,1.85,length(VERTEX))") and bo.shader.code.contains("near_weight"))
  else:
   ck(str(a.name)+": same original unmodified runtime material instance",ao==bo)
   if str(a.name).begins_with("Far_"):ck(str(a.name)+": no screen/extra path sample",not bo.shader.code.contains("hint_screen_texture") and not bo.shader.code.contains("escape_path_lut"))
  total+=b.mesh.get_surface_count()
 ck("exactly two changed of ten; ten genuinely instanced mesh surfaces",changed==2 and total==10)
 var r={"engine":Engine.get_version_info().string,"count":checks.size(),"failed":failed,"checks":checks,"scope":"Actual two cold independent Godot headless import/placement/readback checks. No native GPU pixels, photorealism, full TIR or performance certification."}
 print("COMBER_R5 ",JSON.stringify(r));quit(0 if failed.is_empty() else 7)
