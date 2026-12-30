extends SceneTree
func run()->void:
 var p=load("res://civic-ornamental-gate-drafts/PF_URB_FarnleyDoubleArchScreen.tscn").instantiate();root.add_child(p)
 var m=p.get_node("Near").mesh
 var arr=m.get("_surfaces")
 print("serialized surfaces count ",arr.size())
 var s=arr[0];var meta={}
 for k in s:
  var v=s[k]
  meta[k]=v.size() if v is PackedByteArray else ("array_size="+str(v.size()) if v is Array else ("dict keys="+str(v.keys()) if v is Dictionary else str(v)))
 print("serialized surface fields ",meta)
 var clone=ArrayMesh.new();clone.set("_surfaces",arr)
 print("native clone actual surface count ",clone.get_surface_count()," raw source format equal ",clone.surface_get_format(0)==m.surface_get_format(0)," native decoded complete arrays equal ",clone.surface_get_arrays(0)==m.surface_get_arrays(0)," material resource same ",clone.surface_get_material(0)==m.surface_get_material(0))
 quit()
func _initialize()->void:call_deferred("run")
