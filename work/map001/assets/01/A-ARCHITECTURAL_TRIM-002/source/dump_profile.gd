extends SceneTree
const C=preload("res://map001/architecture/A-ARCHITECTURAL_TRIM-002/SM_URB_Painted_Ceiling_Cove_2m_002.tres")
func _initialize()->void:
 var out={}
 for l in ['Near','Far']:
  var m=C.duplicate();m.distant=l=='Far';var row=[]
  for q in m.section():row.append([q.x,q.y])
  out[l]=row
 var f=FileAccess.open(OS.get_environment('COVE_PROFILE'),FileAccess.WRITE);f.store_string(JSON.stringify(out));quit(0)
