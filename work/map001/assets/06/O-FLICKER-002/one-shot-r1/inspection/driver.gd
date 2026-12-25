extends Node3D
const ControllerScene=preload("../production/PF_URB_Local_ServiceReturn_002.tscn")
var controller
var practical
var light
var optics
func _ready():
 practical=$ActualServiceRecess/DetachedBatten;light=practical.get_node("BiasedShelfWash")
 optics=[practical.get_node("Near/04_OpalPrism"),practical.get_node("Far/04_OpalPrism")]
 controller=ControllerScene.instantiate();practical.add_child(controller)
func _unhandled_key_input(event):
 if not event is InputEventKey or not event.pressed or event.echo:return
 match event.physical_keycode:
  KEY_G:controller.start_on(practical,light,optics)
  KEY_R:controller.set_reduced_effects(not controller.reduced_effects)
  KEY_ESCAPE:controller.finish_to_static()
