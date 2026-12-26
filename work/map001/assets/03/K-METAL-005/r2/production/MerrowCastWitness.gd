@tool
extends MeshInstance3D
## Inert architectural cast surface witness; +Z faces the room, 154 by 106 mm. No gameplay collision.
const N=preload("SM_URB_MerrowCasting_near.obj")
const F=preload("SM_URB_MerrowCasting_far.obj")
const roles={"AccessibleFace":preload("MAT_URB_Merrow_AccessibleFace.tres"),"ProtectedReturn":preload("MAT_URB_Merrow_ProtectedReturn.tres")}
@export_enum("Close cast iron","Reduced cast iron") var detail:int=0:
 set(v):
  detail=clampi(v,0,1)
  if is_inside_tree():refresh()
func _ready():refresh()
func identify(m:ArrayMesh,i:int)->String:
 var r=m.surface_get_name(i)
 if roles.has(r):return r
 var old=m.surface_get_material(i)
 return old.resource_name if old else ""
func refresh():
 mesh=N if detail==0 else F
 for i in mesh.get_surface_count():
  var r=identify(mesh,i)
  assert(roles.has(r),"Unexpected Merrow material role: "+r)
  if roles.has(r):set_surface_override_material(i,roles[r])
