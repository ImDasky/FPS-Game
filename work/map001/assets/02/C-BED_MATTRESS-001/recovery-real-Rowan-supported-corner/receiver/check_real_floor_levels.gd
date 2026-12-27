extends SceneTree
func _initialize():call_deferred("run")
func run():
 var out={};var f=[];var m=load("res://assets/map001/shared/materials/RowanParquet/MAT_URB_RowanOriginalVarnishedParquet.tres") as StandardMaterial3D
 for k in ["albedo_texture","normal_texture","roughness_texture"]:
  var t=m.get(k) as Texture2D;var im=t.get_image()
  out[k]={"native_input":t.resource_path,"width":im.get_width(),"height":im.get_height(),"lower_levels":im.get_mipmap_count()}
  if im.get_mipmap_count()!=11 or im.get_width()!=2048 or im.get_height()!=2048:f.append(k)
 var j={"scope":"Three actual installed native 2048-wide material roles after the floor maker's source-identical mip fix. No implied target GPU memory/visual feature or capture.","engine":Engine.get_version_info().string,"failures":f,"passed":f.is_empty(),"maps":out};var path=OS.get_cmdline_user_args()[0];var t=FileAccess.open(path,FileAccess.WRITE);t.store_string(JSON.stringify(j,"  ")+"\n");t.close();print("FURNISHED_ROWAN_MIPS ",out);quit(0 if f.is_empty() else 3)
