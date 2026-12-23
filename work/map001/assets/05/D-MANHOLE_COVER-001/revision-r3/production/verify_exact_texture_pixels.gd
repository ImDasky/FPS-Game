extends SceneTree
const EXPECTED={
"body-base":"15a2dc28e5bf45b65bb8cf25aa0553e36a9fdfd015e95225fcaa3c6bb8103746",
"body-metallic":"006edefc02cb8450834158acda3004f4da63053effe1cf82a9a2e3ca0003a040",
"body-roughness":"b576e546be56fa5af49e9bdf1b5fee4bab46e34ea55147db653c7a3057ffb3a1",
"lug-base":"008d9a35a5fd6fe4d4bd7b7743f43c7646c07c6fab6f2e1c6366f72783968443",
"lug-metallic":"ddf1860a3effb94e0e3b4f82d4b129cd4c8b89064a5e99ba2e01171805de8020",
"lug-roughness":"3f856bd48422efc4c15c094a89b06a292314c7a6b73b875b153c974331dffa84",
"original-grain-normal":"3cd40fd1a25e4fdc0e30b93c55ce4650527831da3a1608b155ee02b0a6722179"}
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func read(tex:Texture2D,role:String)->Dictionary:
 var im=tex.get_image();need(im.get_size()==Vector2i(1024,1024) and im.has_mipmaps() and im.get_mipmap_count()==10,"mips/size "+role);im.convert(Image.FORMAT_RGBA8)
 var bytes=im.get_data().slice(0,4194304);var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(bytes);var sha=h.finish().hex_encode()
 need(sha==EXPECTED[role],"exact RGBA8 L0 "+role)
 return {"role":role,"sha":sha,"mip_count":im.get_mipmap_count(),"path":tex.resource_path}
func run():
 var n=load("res://D-MANHOLE_COVER-001.tscn").instantiate();root.add_child(n);await process_frame
 var rows=[];var done={};var body=load("res://MAT_URB_Cover_body_R3.tres");var lug=load("res://MAT_URB_Cover_lug_R3.tres")
 for m in n.meshes(n.get_node("Metal")):
  for i in range(m.mesh.get_surface_count()):
   var over=m.get_active_material(i) as StandardMaterial3D;var role="body" if i==0 else "lug";need(over==(body if i==0 else lug) and over.normal_scale==1.0 and over.roughness==1.0 and over.metallic==1.0 and over.roughness_texture_channel==0 and over.metallic_texture_channel==0 and over.cull_mode==2 and over.texture_repeat,"exact surface role/factors "+role)
   if not done.has(role):
    rows.append(read(over.albedo_texture,role+"-base"));rows.append(read(over.roughness_texture,role+"-roughness"));rows.append(read(over.metallic_texture,role+"-metallic"));done[role]=true
 if not done.has("normal"):
  rows.append(read(body.normal_texture,"original-grain-normal"));need(lug.normal_texture==body.normal_texture,"shared original normal")
 need(rows.size()==7,"all seven exact role maps")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"rows":rows,"scope":"actual native exact L0 texture bytes/mips and scene property roles, no graphics or physical hardware claim"}));n.queue_free();await process_frame;quit(0 if fails.is_empty() else 1)
