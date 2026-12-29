@tool
extends Node3D
## Original Darrow transform tree and its single continuous body are inherited. Replace exactly two render resources; one local 2m service repair, never add collision or double the original limestone sheets.
const RESETS=[preload("res://darrow-reset/DarrowResetOuter-Near.glb"),preload("res://darrow-reset/DarrowResetOuter-Far.glb")]
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const GRANITE=preload("res://burnet-stock/MAT_URB_BurnetGraniteFinite.tres")
const JOINT=preload("res://MAT_URB_Curb_Joint.tres")
func _ready()->void:
 var filled:Array[MeshInstance3D]=[]
 for tier in ["Near","Far"]:
  var list=get_node("Bay2/"+tier).find_children("OuterCurb","MeshInstance3D",true,false)
  if list.size()!=1:push_error("Expected the original central outside kerb");return
  var receiver:MeshInstance3D=list[0]
  var sample:Node3D=RESETS[filled.size()].instantiate()
  var candidate:MeshInstance3D=sample as MeshInstance3D
  if candidate==null:
   var all=sample.find_children("*","MeshInstance3D",true,false)
   if all.size()!=1:push_error("Expected exactly one replacement source");sample.free();return
   candidate=all[0]
  var replacement:Mesh=candidate.mesh;sample.free()
  if replacement.get_surface_count()!=3:push_error("Invalid Darrow repaired source");return
  receiver.mesh=replacement;filled.append(receiver)
  for k in range(3):
   var label=replacement.surface_get_material(k).resource_name
   match label:
    "Limestone":receiver.set_surface_override_material(k,STONE)
    "ResetGranite":receiver.set_surface_override_material(k,GRANITE)
    "CurbJoint":receiver.set_surface_override_material(k,JOINT)
    _:push_error("Unknown material on source Darrow curb "+label);return
 if filled.size()==2:
  var box=filled[0].mesh.get_aabb().merge(filled[1].mesh.get_aabb())
  for one in filled:one.custom_aabb=box
