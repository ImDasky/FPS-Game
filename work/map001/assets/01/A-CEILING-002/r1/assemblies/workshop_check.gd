extends SceneTree
var checks=[];var faults=[]
func _init():call_deferred("run")
func test(n,k,o):
 checks.append({"name":n,"pass":k,"observed":o});if not k:faults.append(n)
func hit(a,b,l):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func run():
 var sc=load('res://PF_URB_RibbonWorkshopSupportBay_002.tscn')
 if not sc:push_error("Original three-asset assembly does not resolve");quit(3);return
 var room=sc.instantiate();root.add_child(room);var soff:Node3D=room.get_node('MerrinOverhead');var south=room.get_node('OriginalSouthServicePartition');var north=room.get_node('OriginalNorthGlazedFrontage');var cap:StaticBody3D=soff.get_node('StaticCeiling');cap.collision_layer=2
 for s in 4:await physics_frame
 test('three actual IDs, no duplicate/model substitute',soff.get_meta('asset_id')=='A-CEILING-002' and south.get_meta('asset_id')=='A-INT-005' and north.get_meta('asset_id')=='A-WALL-006',[soff.get_meta('asset_id'),south.get_meta('asset_id'),north.get_meta('asset_id')])
 var joined=[];var lift=[];var unsupported=0;var complete=0
 for z0 in [0.,3.93]:
  for x in [.064,.18,.347,.736,1.036,1.319,1.776,2.03,2.45,2.83,3.25,3.79,3.936]:
   for offset in [.006,.017,.039,.064]:
    var z=z0+offset;var wh=hit(Vector3(x,4.18,z),Vector3(x,3.78,z),1);var sh=hit(Vector3(x,3.76,z),Vector3(x,4.18,z),2)
    if wh and sh:var dist=(sh.position.y-wh.position.y)*1000.;joined.append(dist);if absf(dist)<.06:complete+=1
 test('opposite real wall heads seat under exact perimeter band, 52 locations per 70mm bearing',complete==104,{'count':complete,'minmax_mm':[joined.min(),joined.max()] if joined else []})
 for z in [.083,3.917]:
  for x in [.3,.95,1.6,2.5,3.25]:
   var w=hit(Vector3(x,4.18,z),Vector3(x,3.75,z),1);var s=hit(Vector3(x,3.76,z),Vector3(x,4.18,z),2);if not w and s:unsupported+=1
 test('field immediately beyond both plates is not falsely treated as wall-bearing',unsupported==10,unsupported)
 var before=0;var mainopen=0;var cavity=0
 for x in [.62,1.62,2.11,3.22]:
  for y in [1.53,1.78,2.05,2.31]:
   var h=hit(Vector3(x,y,3.3),Vector3(x,y,4.4),1)
   if h and absf(h.position.z-(3.93+.128))<.00013:before+=1
 for x in [1.70,1.88,2.01,2.20]:
  for y in [1.19,1.49,1.89,2.18]:
   var h=hit(Vector3(x,y,.68),Vector3(x,y,-.44),1)
   if h and absf(h.position.z-(.2528-.18))<.00014:cavity+=1
 for j in 16:
  var x=2+.051*cos(TAU*j/16);var z=2+.051*sin(TAU*j/16)
  if not hit(Vector3(x,3.58,z),Vector3(x,4.30,z),2):mainopen+=1
 test('actual installed north glazing/south closed leaf/overhead bore still behave',before==16 and cavity==16 and mainopen==16,[before,cavity,mainopen])
 soff.position.y+=.008
 for s in 4:await physics_frame
 for z0 in [0.,3.93]:
  for x in [.18,.627,1.25,1.92,2.703,3.25,3.79]:
   for offset in [.008,.031,.059]:
    var z=z0+offset;var wh=hit(Vector3(x,4.18,z),Vector3(x,3.78,z),1);var sh=hit(Vector3(x,3.76,z),Vector3(x,4.18,z),2)
    if wh and sh:lift.append((sh.position.y-wh.position.y)*1000.)
 test('8mm raised soffit loses both real support planes at 42 negative stations',lift.size()==42 and lift.min()>7.93 and lift.max()<8.07,{'minmax_mm':[lift.min(),lift.max()] if lift else []})
 var result={'asset':'A-CEILING-002','scope':'three genuine independent architecture sources in an open-sided detached receiving bay. Native scale/fit only; not a complete room/map, target-device graphics, player, photometry or networking.','engine':Engine.get_version_info().string,'pass':faults.is_empty(),'assertions':checks,'failed':faults}
 var f=FileAccess.open(OS.get_environment('OCULUS_OUT')+'/actual-three-asset-workshop-fit.json',FileAccess.WRITE);f.store_string(JSON.stringify(result,'  ')+'\n');f.close();print('WORKSHOP_BAY ',checks.size(), ' fail ',faults);quit(0 if faults.is_empty() else 4)
