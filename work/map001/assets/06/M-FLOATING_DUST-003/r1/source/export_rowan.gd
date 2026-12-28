extends SceneTree
func _init():
 var m=load("res://near-original.res") as Mesh
 var groups=[]
 for i in m.get_surface_count():
  var ar=m.surface_get_arrays(i);var v=ar[Mesh.ARRAY_VERTEX];var n=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var ix=ar[Mesh.ARRAY_INDEX]
  var p=[];var normal=[];var u=[]
  for x in v:p.append([x.x,x.y,x.z])
  for x in n:normal.append([x.x,x.y,x.z])
  for x in uv:u.append([x.x,x.y])
  groups.append({"positions":p,"normals":normal,"uv0":u,"indices":Array(ix)})
 var data={"original_native_mesh_sha256":"cb062337c33450758cc68e83b318b8720351baa72b7aa48f85053025e25407a5","engine":Engine.get_version_info().string,"physical_surface_groups":groups}
 var f=FileAccess.open(OS.get_environment("ROWAN_CPU"),FileAccess.WRITE);f.store_string(JSON.stringify(data));f.close();print("Native floor arrays exported for read-only source optics");quit()
