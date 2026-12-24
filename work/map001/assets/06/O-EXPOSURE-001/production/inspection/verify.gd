extends SceneTree
const H=preload("../ApplyExposureToCopy.gd")
const P=preload("../ENV_URB_InteriorExposure_001.tres")
var failures:Array=[]
var checks=0
func check(c:bool,k:String):
 checks+=1
 if not c:failures.append(k)
func properties(e:Environment)->Dictionary:
 var a={}
 for p in e.get_property_list():
  var k:String=p.name
  if p.usage & PROPERTY_USAGE_STORAGE and k.begins_with("tonemap_") or (p.usage & PROPERTY_USAGE_STORAGE and k not in ["resource_path","resource_name","resource_local_to_scene","script"]):
   a[k]=e.get(k)
 return a
func changed(a:Dictionary,b:Dictionary)->Array:
 var out=[]
 for key in a:
  if a[key]!=b.get(key):out.append(key)
 return out
func _initialize():call_deferred("run")
func run():
 var observations={}
 var host_path="res://inspection/host_GrayboxDay_fixture.tscn"
 check(FileAccess.file_exists(host_path),"exact archived host scene staged")
 var host=load(host_path).instantiate()
 root.add_child(host)
 var we:WorldEnvironment=host.get_node("Environment")
 var original:Environment=we.environment
 var initial=properties(original)
 check(original.tonemap_mode==Environment.TONE_MAPPER_FILMIC and is_equal_approx(original.tonemap_exposure,1.0) and is_equal_approx(original.ambient_light_energy,.71),"actual native current source filmic+default exposure and ambient")
 check(H.variant_of(null,P)==null and H.variant_of(original,null)==null,"invalid copy input fails closed")
 var intended=H.variant_of(original,P)
 check(intended!=original and original!=P and is_equal_approx(intended.tonemap_exposure,1.25),"native distinct clone + 1.25 exposure")
 var change=changed(initial,properties(intended));check(change==["tonemap_exposure"],"only actual tonemap_exposure changed")
 check(changed(initial,properties(original)).is_empty() and we.environment==original,"actual source environment and world ownership unchanged")
 var control:Environment=P.duplicate();control.tonemap_exposure=2.4
 var over=H.variant_of(original,control);check(is_equal_approx(over.tonemap_exposure,2.4) and changed(initial,properties(over))==["tonemap_exposure"] and not is_equal_approx(over.tonemap_exposure,intended.tonemap_exposure),"exaggerated positive brightness negative")
 observations.actual_locked_host={"native_unchanged_property_count":initial.size()-1,"actual_exact_changed_keys":change,"host_exposure":original.tonemap_exposure,"candidate":intended.tonemap_exposure,"wrong_candidate":over.tonemap_exposure,"filmic_mode":original.tonemap_mode,"ambient":original.ambient_light_energy}
 # Real camera-specific application is optional and never modifies the existing host scene.
 # Temporary inspection camera on the detached original native instance only.
 var camera=Camera3D.new();host.add_child(camera);camera.position=Vector3(0,1.55,0)
 var ca=CameraAttributesPractical.new();ca.auto_exposure_enabled=false;ca.exposure_multiplier=.94;camera.attributes=ca
 check(camera.environment==null and camera.attributes==ca,"camera starts with unchanged attributes")
 camera.environment=intended;check(camera.environment==intended and camera.attributes==ca and is_equal_approx(camera.attributes.exposure_multiplier,.94) and not camera.attributes.auto_exposure_enabled and we.environment==original,"actual Camera3D local override only preserves existing attributes/world")
 camera.environment=null
 check(camera.environment==null and we.environment==original and changed(initial,properties(original)).is_empty(),"local camera reset restores host exposure")
 host.free()
 var fixture=load("res://inspection/interior_exposure.tscn").instantiate()
 root.add_child(fixture)
 await process_frame
 var eye:Camera3D=fixture.get_node("Eye155")
 check(is_equal_approx(eye.position.y,1.55) and is_equal_approx(eye.fov,52.0),"actual player-eye camera fixture")
 var plates={}
 for p in ["DarkTile","MidTile","WhiteTile","CreamTile","SteelStrip"]:
  var node:MeshInstance3D=fixture.get_node(p)
  var m:StandardMaterial3D=node.get_active_material(0)
  var a=node.get_aabb();var visible=eye.is_position_in_frustum(node.global_position)
  for i in range(8):visible=visible and eye.is_position_in_frustum(node.global_transform*a.get_endpoint(i))
  check(visible and a.size.x>0. and a.size.y>.6 and a.size.z>=.099 and m!=null,"actual framed material bounds "+p)
  plates[p]={"in_frustum":visible,"color":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b],"roughness":m.roughness,"metallic":m.metallic}
 var n=fixture.get_node("BroadKey");var f=fixture.get_node("SoftFill")
 check(n is OmniLight3D and f is OmniLight3D and n.light_energy>f.light_energy and n.shadow_enabled and f.shadow_enabled,"actual distinct key and fill")
 observations.diagnostic={"plates":plates,"near_eye_height":eye.position.y,"fov":eye.fov,"key_energy":n.light_energy,"fill_energy":f.light_energy}
 fixture.free()
 var d={"asset_id":"O-EXPOSURE-001","native_engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"renderer":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"checks":checks,"failures":failures,"pass":failures.is_empty(),"observations":observations,"scope":"Native exact original detached host Environment + clone/restore/local camera property and original neutral fixture positions only. No actual Godot display pixels, eye adaptation, auto-exposure, photometry, map visuals or performance claim."}
 var p=OS.get_environment("EXPOSURE_RECEIPT")
 if p!="":
  var out=FileAccess.open(p,FileAccess.WRITE);out.store_string(JSON.stringify(d,"  ")+"\n")
 print(JSON.stringify(d))
 quit(0 if failures.is_empty() else 1)
