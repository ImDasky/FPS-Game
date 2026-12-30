extends SceneTree
func _initialize(): go.call_deferred()
func proxy(p:Node3D,m:MeshInstance3D,layer:int):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0
 var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);p.add_child(b);b.global_transform=m.global_transform
func add_scene(path:String,pos:Vector3,yaw:float)->Node3D:
 var n=load(path).instantiate();root.add_child(n);n.position=pos;n.rotation.y=yaw;return n
func hit(a:Vector3,b:Vector3,layer:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func samples(key:String,xs:Array,zs:Array,layer:int,base:Vector3)->Dictionary:
 var rows=[];var mn=INF;var mx=-INF;var h=0
 for x in xs:
  for z in zs:
   var p=base+Vector3(x,0,z);var r=hit(p+Vector3(0,-.5,0),p+Vector3(0,.12,0),layer)
   if r.is_empty():rows.append([x,z,null]);continue
   mn=minf(mn,r.position.y);mx=maxf(mx,r.position.y);h+=1;rows.append([x,z,r.position.y])
 return {"key":key,"min_y":mn if h>0 else null,"max_y":mx if h>0 else null,"hits":h,"count":rows.size(),"rows":rows}
func go():
 var RP="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn"
 var WP="res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn"
 var W=add_scene(RP,Vector3.ZERO,0.0);proxy(W,W.get_node("Near/PiercedRenderedShell"),1024)
 var entry=add_scene(WP,Vector3(8,0,0),0.);proxy(entry,entry.get_node("Near/SplayedOpeningShell"),1024)
 for m in entry.find_children("*","MeshInstance3D",true,false):
  if m.mesh and m.mesh.resource_path.contains("WicklowThreeWeatherstones_008.obj"):
   proxy(entry,m,2048)
 var cornerfront=add_scene(RP,Vector3(16,0,0),0.0);proxy(cornerfront,cornerfront.get_node("Near/PiercedRenderedShell"),1024)
 var cornerside=add_scene(RP,Vector3(20,0,0),PI/2.);proxy(cornerside,cornerside.get_node("Near/PiercedRenderedShell"),1024)
 # Same authorized original 4m sidewalk fixture, native rotated as original archived receiver.
 var sidewalk=add_scene("res://D-SIDEWALK-001.tscn",Vector3(0,-.1,.05),-PI/2.)
 var ct=0
 for m in sidewalk.get_node("Near").find_children("*","MeshInstance3D",true,false):
  if m.mesh:proxy(sidewalk,m,4096);ct+=1
 await physics_frame;await physics_frame
 var xs=[];for i in range(1,40):xs.append(i*.1)
 var d={}
 d["straight_wall_underside"]=samples("straight_wall_underside",xs,[.025,.075,.125,.175,.225],1024,Vector3.ZERO)
 d["entry_left_wing"]=samples("entry_left_wing",[.08,.2,.35,.5,.65,.78],[.02,.08,.14,.2,.235],1024,Vector3(8,0,0))
 d["entry_right_wing"]=samples("entry_right_wing",[3.22,3.36,3.5,3.64,3.78,3.92],[.02,.08,.14,.2,.235],1024,Vector3(8,0,0))
 d["threshold_left"]=samples("threshold_left",[.89,1.0,1.12,1.23,1.34],[-.01,.035,.09,.145,.2,.245],2048,Vector3(8,0,0))
 d["threshold_walk"]=samples("threshold_walk",[1.38,1.57,1.81,2.,2.21,2.47,2.66],[-.012,.03,.09,.145,.2,.245],2048,Vector3(8,0,0))
 d["threshold_right"]=samples("threshold_right",[2.71,2.82,2.94,3.09],[-.01,.035,.09,.145,.2,.245],2048,Vector3(8,0,0))
 d["corner_front_wing"]=samples("corner_front_wing",[3.53,3.62,3.73,3.84,3.97],[.02,.075,.125,.175,.225],1024,Vector3(16,0,0))
 d["corner_side_wing"]=samples("corner_side_wing",[4.025,4.075,4.125,4.175,4.225],[-.465,-.37,-.26,-.16,-.035],1024,Vector3(16,0,0))
 d["corner_outer_patch_empty_observation"]=samples("corner_outer_patch_empty_observation",[4.05,4.125,4.20],[.05,.125,.20],1024,Vector3(16,0,0))
 var sw=[]
 for x in xs:
  for y in [-.105,-.075,-.035]:
   var r=hit(Vector3(x,y,.15),Vector3(x,y,.5),4096);sw.append([x,y,r.position.z if not r.is_empty()else null])
 d["sidewalk_inner_face"]={"mesh_proxy_count":ct,"samples":sw}
 var floor=[]
 for x in xs:
  for z in [.29,.35,.42]:
   var r0=hit(Vector3(x,.4,z),Vector3(x,-.3,z),4096);floor.append([x,z,r0.position.y if not r0.is_empty()else null])
 d["sidewalk_grade"]=floor
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(d,"  ")+"\n");f.close();print("ORIGINAL_SUPPORT ",d.keys());quit()
