extends SceneTree
func _initialize()->void:call_deferred('run')
func run()->void:
 var src=load('res://CopingFixture/PF_URB_Coping_Original_V7_Receiving_002.tscn');var ins=src.instantiate();root.add_child(ins);await process_frame;await physics_frame
 var w1:Node3D=ins.get_node('W_A_OriginalV7');var w2:Node3D=ins.get_node('W_B_OriginalV7');var c:Camera3D=ins.get_node('PlayerEye155');var mat:Material=ins.get_node('ThreeCastsWithTwoClosedJoints/ReturnedCasting/Near').material_override
 var deck:MeshInstance3D=ins.get_node('ROOF_DATUM_FIXTURE_ONLY');var top:float=deck.global_position.y+deck.mesh.get_aabb().end.y
 var aim:=Vector3(2.60,4.038,-.190);var diff:float=(-c.global_transform.basis.z).dot((aim-c.global_position).normalized());var actual_maps={}
 for role in ['albedo','roughness','normal','ao']:
  var tex:Texture2D=mat.get(role+'_texture');var data:Image=tex.get_image();actual_maps[role]={'width':data.get_width(),'height':data.get_height(),'native_mips':data.get_mipmap_count(),'res':tex.resource_path,'format':data.get_format()}
 var ok:bool=abs(c.global_position.y-top-1.55)<.00001 and diff>.9999 and w1.get_node('Near')!=null and w2.get_node('Near')!=null and mat.normal_enabled and mat.ao_enabled and mat.metallic==0. and mat.texture_repeat
 for ent in actual_maps.values():ok=ok and ent.width==2048 and ent.height==2048
 var report={'scene':src.resource_path,'native_version':Engine.get_version_info().string,'camera_height_above_deck_m':c.global_position.y-top,'aim_world_dot':diff,'native_pbr':actual_maps,'observed_window_driver':DisplayServer.get_name(),'observed_video_adapter':RenderingServer.get_video_adapter_name(),'meaning':'Reopened and instanced native project asset and programmable receiver in Godot; only headless data were measured. No native rendered pixels or GPU/framerate claim.','pass':ok}
 var f=FileAccess.open(OS.get_environment('ROOF_OUT')+'/actual-receiving-scene.json',FileAccess.WRITE);f.store_string(JSON.stringify(report,'  ')+'\n');print('REAL_RECEIVING_SCENE ',ok, ' eye above roof: ',c.global_position.y-top);quit(0 if ok else 2)
