@tool
extends Node3D
const Shapes=preload("CalderGeometry.gd")
@export_flags_3d_render var receiver_mask:int=0:
 set(v):
  receiver_mask=v&0xFFFFF
  if is_node_ready():get_node("LocalDownwash").light_cull_mask=receiver_mask
func _ready()->void:
 for i in 2:
  var x:=get_node("Near" if i==0 else "Far") as MeshInstance3D
  x.mesh=Shapes.create(i==0)
 get_node("LocalDownwash").light_cull_mask=receiver_mask
