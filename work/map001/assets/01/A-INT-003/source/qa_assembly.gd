extends SceneTree
const FIX=preload("res://WallFixture/PF_URB_Door_and_Service_Alcove_003.tscn")
func _initialize()->void:call_deferred("run")
func dump(m:Mesh,path:String)->void:
 var a=m.surface_get_arrays(0);var pp=[];var nn=[];var uv=[]
 for j in a[Mesh.ARRAY_VERTEX].size():
  var v:Vector3=a[Mesh.ARRAY_VERTEX][j];var n:Vector3=a[Mesh.ARRAY_NORMAL][j];var t:Vector2=a[Mesh.ARRAY_TEX_UV][j]
  pp.append([v.x,v.y,v.z]);nn.append([n.x,n.y,n.z]);uv.append([t.x,t.y])
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify({'p':pp,'n':nn,'uv':uv,'idx':Array(a[Mesh.ARRAY_INDEX])}));f.close()
func run()->void:
 var a:Node3D=FIX.instantiate();root.add_child(a);await process_frame;await physics_frame
 var out=OS.get_environment('WALL_OUT');var dr=a.get_node('ExistingDoorAnd150mmHost');var ac=a.get_node('AdjacentServiceRoomAlcove');var ca:Camera3D=a.get_node('InstalledEye1550mm');var errors=[];var materials=[]
 for typ in ['Frame','Buffers']:
  var node:MeshInstance3D=dr.get_node('Frame/Near/'+typ);dump(node.mesh,out+'/PriorDoor'+typ+'.readback.json')
  if node.material_override==null:errors.append('missing prior '+typ)
 for tag in ['FrontBoard','CastSill']:
  var n:MeshInstance3D=ac.get_node('Near/'+tag);var m:StandardMaterial3D=n.material_override;var tex={}
  for k in ['albedo_texture','normal_texture','roughness_texture','ao_texture']:
   var t:Texture2D=m.get(k);if t==null or t.get_width()!=2048 or t.get_height()!=2048:errors.append(tag+' '+k);continue
   tex[k]={'source':t.resource_path,'w':t.get_width(),'h':t.get_height()}
  materials.append({'component':tag,'material':m.resource_path,'maps':tex})
 if dr.get_node('Frame/Near').get_child_count()!=2 or ac.get_node('Near').get_child_count()!=6 or ac.get_node('Far').get_child_count()!=6:errors.append('assembly count')
 if absf(dr.global_position.x+2.624)>.000001 or ac.global_position.length()>.000001 or not ca.is_current() or absf(ca.global_position.y-1.55)>.000001:errors.append('wrong rooted transform/camera')
 var q={'scope':'actual Godot detached assembly; no framebuffer, map placement or target performance claim','door_scene':dr.scene_file_path,'alcove_scene':ac.scene_file_path,'door_x':dr.global_position.x,'eye_height_m':ca.global_position.y,'owner_source_maps':materials,'native_renderer':RenderingServer.get_current_rendering_method(),'errors':errors,'pass':errors.is_empty()}
 var f=FileAccess.open(out+'/native-combined-assembly.json',FileAccess.WRITE);f.store_string(JSON.stringify(q,'  ')+'\n');f.close();print('COMBINED_ORIGINAL_FIXTURE ',q.pass,' ',errors);quit(0 if errors.is_empty() else 7)
