extends SceneTree
var checks:Dictionary={};var statistics:Dictionary={}
func ck(k:String,v:bool)->void:checks[k]=v
func _initialize()->void:go.call_deferred()
func go()->void:
 var path:String=OS.get_cmdline_user_args()[0];var original:PackedScene=load("res://art/D-SIDEWALK-005.tscn");var first=original.instantiate();var untouched=original.instantiate()
 var world=Node3D.new();world.position=Vector3(21.3,.7,-9.6);world.rotation.y=.63;root.add_child(world);world.add_child(first);world.add_child(untouched);untouched.position.x=5.
 var act:PackedScene=load("res://adapter/PF_URB_Ashdown_OptionalSurfaceBinder.tscn");var adapter=act.instantiate();world.add_child(adapter);await physics_frame;await physics_frame
 var skin:PackedScene=load(path+"/PF_URB_Ashdown_GardenGrade.tscn");var nodes0={"Near":first.get_node("Near").mesh,"Far":first.get_node("Far").mesh};var shape=first.get_node("ActualGround/SoilAndStoneNotSolidLid").shape;var bod=first.get_node("ActualGround").get_instance_id()
 ck("two original instances actually share cached donor arrays",untouched.get_node("Near").mesh==nodes0.Near and untouched.get_node("Far").mesh==nodes0.Far)
 ck("wrong host rejected before any write",adapter.bind(world,skin)!=OK)
 ck("wrong unrelated packed scene rejected, originals unchanged",adapter.bind(first,act)!=OK and first.get_node("Near").mesh==nodes0.Near and not first.has_node("AshdownOptionalSurface"))
 ck("explicit local replacement returns OK",adapter.bind(first,skin)==OK)
 ck("second overlapping request correctly rejected",adapter.bind(first,skin)==ERR_ALREADY_IN_USE and first.get_node("AshdownOptionalSurface")!=null)
 var installed=first.get_node("AshdownOptionalSurface");ck("single fitted material only, global transformed anchor correct",installed.position==Vector3(.425,0,-.515) and installed.global_position.distance_to(first.to_global(Vector3(.425,0,-.515)))<.000002 and installed.find_children("*","CollisionObject3D").is_empty())
 for k in ["Near","Far"]:
  var kept:ArrayMesh=first.get_node(k).mesh;var before:ArrayMesh=nodes0[k];var control:ArrayMesh=untouched.get_node(k).mesh;var streams:=0;var mismatches:=0;var slots:=0
  for i in 3:
   if kept.surface_get_material(i)==before.surface_get_material(i):slots+=1
   var A=before.surface_get_arrays(i);var B=kept.surface_get_arrays(i)
   for j in Mesh.ARRAY_MAX:
    if A[j]==null:continue
    streams+=1
    if A[j]!=B[j]:mismatches+=1
  ck(k+" removes only old optical soil from renamed receiving mesh (four to three)",before.get_surface_count()==4 and kept.get_surface_count()==3 and control==before and control.get_surface_count()==4)
  ck(k+" every structural array bit-equivalent after reimport of original data",mismatches==0 and streams>=15 and slots==3)
  statistics[k]={"retained_source_attribute_streams":streams,"different_streams":mismatches,"exact_original_material_slots":slots,"original_surfaces":before.get_surface_count(),"active_structural_surfaces":kept.get_surface_count()}
 ck("preserves original physics resource/object and masks",first.get_node("ActualGround").get_instance_id()==bod and first.get_node("ActualGround/SoilAndStoneNotSolidLid").shape==shape and first.get_node("ActualGround").collision_layer==1)
 await physics_frame;await physics_frame
 var state=root.world_3d.direct_space_state;var count=0
 for i in 6:
  for t in 8:
   var a=first.to_global(Vector3(.446+i*.101,1.,-.535-t*.13));var b=first.to_global(Vector3(.446+i*.101,-.25,-.535-t*.13));var ray=state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
   if not ray.is_empty()and ray.collider.get_instance_id()==bod:count+=1
 ck("all 48 transformed boundary/soil physics rays hit the untouched original body",count==48);statistics["unchanged_actual_physics_rays"]=count
 ck("explicit unbind restores both original shared RIDs",adapter.unbind()==OK and first.get_node("Near").mesh==nodes0.Near and first.get_node("Far").mesh==nodes0.Far and not first.has_node("AshdownOptionalSurface"))
 ck("an unbound control safely refuses second removal",adapter.unbind()==ERR_UNCONFIGURED)
 var fail=[];for s in checks:if not checks[s]:fail.append(s)
 var f=FileAccess.open("res://actual-install-report.json",FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"K-DIRT_MUD-002 bounded optional native visual receiving fixture","engine":Engine.get_version_info().string,"basis":"Entirely local instance; a second live shared donor is identical through the bind/unbind; original resources and all physics preserved.","checks":checks,"passed":checks.size()-fail.size(),"total":checks.size(),"failed":fail,"measurements":statistics},"  ")+"\n");f.close();print("ASHDOWN_OPTIONAL_INSTANCE ",checks.size()-fail.size(),"/",checks.size()," ",fail);quit(0 if fail.is_empty()else 2)
