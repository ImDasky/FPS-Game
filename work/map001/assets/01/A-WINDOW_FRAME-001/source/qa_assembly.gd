extends SceneTree
const SC=preload('res://WindowFixture/PF_URB_Window_150mm_and_ServiceRoom_001.tscn')
func _initialize()->void:call_deferred('run')
func dump(m:Mesh,path:String)->void:
 var a=m.surface_get_arrays(0);var pp=[];var nn=[];var uv=[]
 for j in a[0].size():
  var v:Vector3=a[Mesh.ARRAY_VERTEX][j];var n:Vector3=a[Mesh.ARRAY_NORMAL][j];var t:Vector2=a[Mesh.ARRAY_TEX_UV][j];pp.append([v.x,v.y,v.z]);nn.append([n.x,n.y,n.z]);uv.append([t.x,t.y])
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify({'p':pp,'n':nn,'uv':uv,'idx':Array(a[Mesh.ARRAY_INDEX])}));f.close()
func ray(s:PhysicsDirectSpaceState3D,x:float,y:float)->Dictionary:
 return s.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y,.73),Vector3(x,y,-2.55),1))
func run()->void:
 var a=SC.instantiate();root.add_child(a);await process_frame;await physics_frame;await physics_frame;var out:=OS.get_environment('WINDOW_OUT');var e=[]
 var win:Node3D=a.get_node('Frame');var old:Node3D=a.get_node('EarlierServiceWall')
 for n in ['Left','Right','SillHost','Lintel']:
  var m:MeshInstance3D=a.get_node('Host/'+n);dump(m.mesh,out+'/Host-'+n+'.readback.json')
 for n in old.get_node('Near').get_children():dump(n.mesh,out+'/PriorRoom-'+String(n.name)+'.readback.json')
 var ss=a.get_world_3d().direct_space_state;var opens=0;var coat=0;var shell=0;var closed=0;var restored=0
 for x in [.53,.72,.99,1.27,1.47]:
  for y in [1.08,1.27,1.52,1.78,1.97]:
   var hit=ray(ss,x,y);if !hit.is_empty() and old.is_ancestor_of(hit.collider):opens+=1
 for p in [Vector2(.402,1.45),Vector2(1.597,1.45),Vector2(1.,.929),Vector2(1.,2.095)]:
  var hit=ray(ss,p.x,p.y);if !hit.is_empty() and win.is_ancestor_of(hit.collider):coat+=1
 for p in [Vector2(.25,1.42),Vector2(1.76,1.42),Vector2(.96,.69),Vector2(.96,2.27)]:
  var hit=ray(ss,p.x,p.y);if !hit.is_empty() and hit.collider==a.get_node('Host'):shell+=1
 var neg=StaticBody3D.new();var cc=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(1.16,1.13,.008);cc.shape=box;neg.add_child(cc);neg.position=Vector3(1,1.512,.07);root.add_child(neg);await physics_frame;await physics_frame
 for x in [.53,.72,.99,1.27,1.47]:
  for y in [1.08,1.27,1.52,1.78,1.97]:
   var hit=ray(ss,x,y);if !hit.is_empty() and hit.collider==neg:closed+=1
 neg.queue_free();await process_frame;await physics_frame;await physics_frame
 for x in [.53,.72,.99,1.27,1.47]:
  for y in [1.08,1.27,1.52,1.78,1.97]:
   var hit=ray(ss,x,y);if !hit.is_empty() and old.is_ancestor_of(hit.collider):restored+=1
 if [opens,coat,shell,closed,restored]!=[25,4,4,25,25]:e.append('actual receiving rays')
 if win.get_node('FrameOnly').get_child_count()!=12:e.append('collision count')
 var rec={'pass':e.is_empty(),'errors':e,'window':win.scene_file_path,'actual_preexisting_room':old.scene_file_path,'rough_size_m':[1.248,1.224],'wall_thickness_m':.15,'sill_datum_m':.9,'view_height_m':a.get_node('PlayerEye1550mm').position.y,'through_to_actual_back_room':opens,'metal_stops':coat,'host_wings_stop':shell,'deliberate_inert_test_pane_stops':closed,'remove_diagnostic_blank_original_clear':restored,'no_credited_glass':true,'no_map_or_performance_claim':true}
 var f=FileAccess.open(out+'/joined-service-room.json',FileAccess.WRITE);f.store_string(JSON.stringify(rec,'  ')+'\n');print('NATIVE_FITTED_WINDOW ',rec.pass,' ',[opens,coat,shell,closed,restored]);quit(0 if e.is_empty() else 8)
