@tool
extends MeshInstance3D
## Inert 192 by 144mm finish; no gameplay collision. Positive Z faces the room.
const N=preload("SM_URB_LedaLime_near.obj")
const F=preload("SM_URB_LedaLime_far.obj")
const roles={
"LimeBody":preload("MAT_URB_Leda_LimeBody.tres"),
"MineralCut":preload("MAT_URB_Leda_MineralCut.tres"),
"PrimerField":preload("MAT_URB_Leda_PrimerField.tres"),
"PrimerRim":preload("MAT_URB_Leda_PrimerRim.tres"),
"PaintFace":preload("MAT_URB_Leda_PaintFace.tres"),
"PaintFilmEdge":preload("MAT_URB_Leda_PaintFilmEdge.tres"),
"PaintReverse":preload("MAT_URB_Leda_PaintReverse.tres")
}
@export_enum("Physical close","Reduced physical") var detail:int=0:
 set(v):
  detail=clampi(v,0,1)
  if is_inside_tree():refresh()
func _ready():refresh()
func identify(m:ArrayMesh,si:int)->String:
 var q:=m.surface_get_name(si);if roles.has(q):return q
 var r=m.surface_get_material(si)
 return r.resource_name if r else ""
func refresh():
 mesh=N if detail==0 else F
 for i in mesh.get_surface_count():
  var key:=identify(mesh,i)
  assert(roles.has(key),"Unexpected Leda source material: "+key)
  if roles.has(key):set_surface_override_material(i,roles[key])
