extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func run():
 var p=load("res://ExteriorLightReceiving.tscn");need(p!=null,"scene loads")
 var fixture=p.instantiate();root.add_child(fixture);await process_frame
 need(fixture.get_node("Street").get_child_count()==5,"actual five-child street receiving scene")
 var l=fixture.get_node("LightPlacement/Lamp") as SpotLight3D
 need(l!=null and l.global_position.is_equal_approx(Vector3(8.6,5.1,-2.0)) and (-l.global_basis.z).normalized().is_equal_approx(Vector3.DOWN),"actual local mounting")
 var cam=fixture.get_node("EyeCamera")
 need(cam.current and is_equal_approx(cam.global_position.y,1.55) and is_equal_approx(cam.fov,75),"eye-height fixed camera")
 need(fixture.get_node("ShadowWitness_NotAsset").mesh!=null,"actual test render mesh")
 var env=fixture.get_node("WorldEnvironment").environment
 need(env.ambient_light_source==Environment.AMBIENT_SOURCE_COLOR and absf(env.ambient_light_energy-.18)<.0001 and env.ambient_light_color.is_equal_approx(Color(.43,.50,.62,1)),"fixed explicit color ambient source")
 need(DisplayServer.get_name()=="headless","headless integration test only")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"scope":"actual receiving fixture scene, native light mount, camera and visual blocker resources load; no framebuffer rendered/no captures in headless."}))
 fixture.free();await process_frame;quit(0 if fails.is_empty() else 1)
