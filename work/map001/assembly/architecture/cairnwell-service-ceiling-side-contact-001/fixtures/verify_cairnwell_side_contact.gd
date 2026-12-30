extends SceneTree
var tests:Dictionary={}
var failures:Array=[]
func ck(n:String,v:bool):
 tests[n]=v
 if not v:failures.append(n)
func _initialize():run.call_deferred()
func proxy(r:Node3D,m:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0
 var q=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;q.shape=sh;b.add_child(q);r.add_child(b);b.global_transform=m.global_transform
func ray(x:float,z:float,a:float,b:float,l:int):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,a,z),Vector3(x,b,z),l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func rg(a:Array):return [a.min(),a.max()] if a.size()else []
func run():
 var r=load("res://PF_CairnwellServiceCeilingSideContact001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var ceilings=[r.get_node("Ceiling0"),r.get_node("Ceiling1")]
 for i in range(2):
  var c=ceilings[i];ck("exact original corrected ceiling and 4m socket %d"%i,c.position==Vector3(0,0,4*i)and c.scene_file_path.contains("Cairnwell") and c.get_node("StaticCeiling").has_node("SlopedShoulder") and c.get_node("StaticCeiling").has_node("WebAndLowerArris"))
  for t in range(2):
   var p="Near"if t==0 else"Far";proxy(r,c.get_node(p+"/Slab"),2<<t);proxy(r,c.get_node(p+"/Beam"),8<<t)
  c.get_node("StaticCeiling").collision_layer=32
 var walls=[]
 for s in ["West","East"]:
  for i in range(4):
   var w=r.get_node("%s%d"%[s,i]);walls.append(w)
   ck("exact side-wall prefab source, vertical datum and intentional open length %s%d"%[s,i],w.scene_file_path.contains("Briarwell")and w.position.y==-3.)
   proxy(r,w.get_node("Visual/Core"),64);w.get_node("Collision").collision_layer=128
 for i in range(2):
  for j in range(4):
   var f=r.get_node("Floor%d_%d"%[i,j]);ck("exact floor grid and original source %d%d"%[i,j],f.position==Vector3(2*i,-3,2*j) and f.scene_file_path.contains("Rowan"))
   proxy(r,f.get_node("NearParquet"),256);proxy(r,f.get_node("FarParquet"),512);f.get_node("FloorContact").collision_layer=1024
 await physics_frame;await physics_frame
 var ceiling_vis=[[],[]];var floor_vis=[[],[]];var ceiling_col=[];var floor_col=[];var beam_seams=[];var beam_clear=[];var beam_collider=[];var measured=[]
 for i in range(walls.size()):
  var w=walls[i]
  for xloc in [.11,.42,.79,1.18,1.55,1.88]:
   for zloc in [.025,.075,.105]:
    var p=w.to_global(Vector3(xloc,3.,zloc));var x=p.x;var z=p.z
    var a=ray(x,z,.06,-.1,64);var b=ray(x,z,-3.08,-2.9,64);var ac=ray(x,z,.06,-.1,128);var bc=ray(x,z,-3.08,-2.9,128);var cc=ray(x,z,-.15,.15,32);var fc=ray(x,z,-2.9,-3.12,1024)
    var good=not a.is_empty()and not b.is_empty()and not ac.is_empty()and not bc.is_empty()and not cc.is_empty()and not fc.is_empty()
    ck("actual nominal side core/floor/ceiling static contact %d %.2f %.3f"%[i,xloc,zloc],good and absf(ac.position.y-cc.position.y)<.0005 and absf(bc.position.y-fc.position.y)<.0005)
    if good:ceiling_col.append((cc.position.y-ac.position.y)*1000.);floor_col.append((bc.position.y-fc.position.y)*1000.)
    for t in range(2):
     var v=ray(x,z,-.15,.15,2<<t);var f=ray(x,z,-2.9,-3.12,256<<t)
     var ok=not v.is_empty()and not f.is_empty()and good
     if ok:ceiling_vis[t].append((v.position.y-a.position.y)*1000.);floor_vis[t].append((b.position.y-f.position.y)*1000.);measured.append([i,xloc,zloc,t,x,z,v.position.y,a.position.y,b.position.y,f.position.y])
     # Require actual source contact within 3mm near/far height relief and floor variation ≤1mm; no light-leak assertion follows.
     ck("actual mixed tier side wall and ceiling/floor surface contact %d %.2f %.3f %d"%[i,xloc,zloc,t],ok and absf(v.position.y-a.position.y)<.003 and absf(b.position.y-f.position.y)<.001)
 # Real two original ceiling sockets preserving downstand, including combinations of independently selected mesh tiers.
 for x in [1.783,1.798,1.84,1.92,2.0,2.08,2.16,2.202,2.217]:
  for lt in [0,1]:
   for rt in [0,1]:
    var a=ray(x,3.999,-.3,.1,8<<lt);var b=ray(x,4.001,-.3,.1,8<<rt)
    var ca=ray(x,3.999,-.3,.1,32);var cb=ray(x,4.001,-.3,.1,32)
    var good=not a.is_empty()and not b.is_empty()and not ca.is_empty()and not cb.is_empty()
    if good:beam_seams.append(absf(a.position.y-b.position.y)*1000.);beam_collider.append(maxf(absf(a.position.y-ca.position.y),absf(b.position.y-cb.position.y))*1000.)
    ck("actual continuous beam near/far across 4m socket %.3f %d%d"%[x,lt,rt],good and absf(a.position.y-b.position.y)<.0007 and absf(ca.position.y-cb.position.y)<.0005)
 for z in [.25,1.32,2.9,3.75,4.25,5.32,6.9,7.75]:
  var q=ray(2.,z,-2.9,.2,32);var fc=ray(2.05,z,-2.9,-3.12,1024)
  var ok=not q.is_empty()and not fc.is_empty()
  if ok:beam_clear.append((q.position.y-fc.position.y)*1000.)
  ck("actual nominal downstand-to-floor interior vertical distance %.2f"%z,ok and absf((q.position.y-fc.position.y)-2.819)<.0005)
 ck("intentional open beam-end faces do not introduce false enclosed wall",ray(2.,-.1,-2.,-1.,128).is_empty()and ray(2.,8.1,-2.,-1.,128).is_empty())
 var result={"scope":"Actual open-ended 4×8m two Cairnwell downstand ceiling modules, eight Briarwell side-wall and eight Rowan original parquets. Existing fixture only; no complete enclosure, new inventory, real construction, gameplay, native GPU or performance claim. Native masks relabeled to isolate original colliders. Acceptance thresholds for geometric contact only, not light leaks.","engine":Engine.get_version_info().string,"checks":tests,"failed":failures,"metrics":{"ceiling_near_far_signed_contact_mm":[rg(ceiling_vis[0]),rg(ceiling_vis[1])],"floor_near_far_signed_contact_mm":[rg(floor_vis[0]),rg(floor_vis[1])],"native_ceiling_contact_mm":rg(ceiling_col),"native_floor_contact_mm":rg(floor_col),"actual_beam_joint_nearfar_difference_mm":rg(beam_seams),"actual_beam_collision_comparison_mm":rg(beam_collider),"native_floor_to_beam_lowest_distance_mm":rg(beam_clear),"actual_side_contact_samples_per_side_wall":18,"actual_per_tier_contact_pairs":measured.size()},"measured_surface_rays":measured}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("CAIRNWELL_SIDE ",tests.size()-failures.size(),"/",tests.size()," ",failures," ",result.metrics);quit(0 if failures.is_empty()else 6)
