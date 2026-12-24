extends SceneTree
func _initialize()->void:
	var e=Environment.new()
	var vals={}
	for p in e.get_property_list():
		var n=str(p.name)
		if n.begins_with("fog"):
			vals[n]={"default":str(e.get(n)),"type":p.type,"hint":p.hint,"hint_string":p.hint_string}
	var payload={"engine":Engine.get_version_info()["string"],"display":DisplayServer.get_name(),"project_renderer":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"native_class_environment_fog_properties":vals}
	print(JSON.stringify(payload,"  "))
	quit()
