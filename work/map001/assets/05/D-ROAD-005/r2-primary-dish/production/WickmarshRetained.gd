@tool
extends "res://wickmarsh/Wickmarsh.gd"
## Only the third casting and its bounded physical film. Existing roadway, ports, original donor, collision ownership and all other cast mesh instances stay intact.
const BASINS=[preload("res://wickmarsh-settled/WickmarshRecoveryBasin-Near.glb"),preload("res://wickmarsh-settled/WickmarshRecoveryBasin-Far.glb")]
const FILM=preload("res://wickmarsh-settled/MAT_URB_WickmarshRetainedFilm.tres")
static func settlement(x:float,t:float)->float:
 var a=maxf(0.0,1.0-pow((x-.155)/.153,2));var b=maxf(0.0,1.0-pow((t-2.50)/.459,2))
 return -.0071*a*a*b*b
func _ready()->void:
 super._ready()
 for i in range(2):
  var tier:String=["Near","Far"][i];var parent=get_node(tier);var existing=parent.find_child("GutterCast03",true,false) as MeshInstance3D
  if existing==null:push_error("Missing actual R1 third casting");return
  var src:Node3D=BASINS[i].instantiate();var cast:MeshInstance3D=src.find_child("SettledCast03",true,false);var drop:MeshInstance3D=src.find_child("GravityWater",true,false)
  if cast==null or drop==null:push_error("Missing actual pond geometry");src.free();return
  existing.mesh=cast.mesh;existing.set_surface_override_material(0,MATS["CastFace"]);var surface=MeshInstance3D.new();surface.name="PhysicalRainLens";surface.mesh=drop.mesh;parent.add_child(surface)
  surface.set_surface_override_material(0,FILM);surface.visibility_range_begin=existing.visibility_range_begin;surface.visibility_range_end=existing.visibility_range_end;surface.custom_aabb=existing.custom_aabb;surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;surface.gi_mode=GeometryInstance3D.GI_MODE_DISABLED;src.free()
 var shape_node:CollisionShape3D=$Grade/ChannelAndRoad
 var original:ConcavePolygonShape3D=shape_node.shape;var flat=original.get_faces()
 for j in range(flat.size()):
  var v=flat[j];v.y+=settlement(v.x,-v.z);flat[j]=v
 var restored=ConcavePolygonShape3D.new();restored.set_faces(flat);shape_node.shape=restored
