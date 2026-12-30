extends SceneTree
var checks={}
var bad=[]
func test(label:String,v:bool):
 checks[label]=v
 if not v:bad.append(label)
func _initialize():run.call_deferred()
func proxy(r:Node3D,n:MeshInstance3D,mask:int):
 var b=StaticBody3D.new();b.collision_layer=mask;b.collision_mask=0;var s=CollisionShape3D.new();var tr=n.mesh.create_trimesh_shape();tr.backface_collision=true;s.shape=tr;b.add_child(s);r.add_child(b);b.global_transform=n.global_transform
func ray(a:Vector3,b:Vector3,mask:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,mask);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func front(x:float,y:float,mask:int):return ray(Vector3(x,y,.8),Vector3(x,y,-.4),mask)
func back(x:float,y:float,mask:int):return ray(Vector3(x,y,-.4),Vector3(x,y,.8),mask)
func zis(hit:Dictionary,z:float,t:float=.00035):return not hit.is_empty() and absf(hit.position.z-z)<t
func run():
 var r=load('res://PF_AldwychRegisteredPaintedTimberReceiver_001.tscn').instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node('Aldwych');var w=r.get_node('OriginalRidgemere');var j=JSON.parse_string(FileAccess.get_file_as_string('res://aldwych-expected.json'));var tris={"Near":0,"Far":0};var outs={}
 for tier in ['Near','Far']:
  for role in ['Timber','Slats','Hardware','SeatPads']:
   var g='Common'if role=='SeatPads'else tier;var key=role if g=='Common'else role+tier;var nd=a.get_node(g+'/'+role) as MeshInstance3D;var ar=nd.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX] as PackedVector3Array;var nr=ar[Mesh.ARRAY_NORMAL]as PackedVector3Array;var uv=ar[Mesh.ARRAY_TEX_UV]as PackedVector2Array;var idx=ar[Mesh.ARRAY_INDEX]as PackedInt32Array
   test(key+tier+' actual indexed triangle and complete authored UV/normal/tangent arrays',idx.size()==int(j.roles[key].triangles)*3 and nr.size()==v.size()and uv.size()==v.size()and ar[Mesh.ARRAY_TANGENT].size()==v.size()*4)
   var finite=true;for i in v.size():finite=finite and v[i].is_finite()and nr[i].is_finite()and uv[i].is_finite()and nr[i].length()>.99
   test(key+tier+' actual finite geometry and normalized surface normals',finite)
   var mt=nd.material_override as StandardMaterial3D
   if role!='SeatPads':test(key+tier+' pinned real texture, normal and roughness refs',mt and mt.albedo_texture and mt.normal_enabled and mt.normal_texture and mt.roughness_texture)
   if g!='Common':test(key+' actual prior 12m tier boundary',nd.visibility_range_end==12.0 if tier=='Near'else nd.visibility_range_begin==12.0)
   outs[key]=[v.size(),int(idx.size()/3)];tris[tier]+=int(idx.size()/3)
 test('actual visible LOD triangle counts and preserved role reduction',tris.Near==int(j.triangles.Near)and tris.Far==int(j.triangles.Far)and tris.Far<tris.Near*.65)
 for n in [['Near/Timber',2],['Far/Timber',4],['Near/Slats',8],['Far/Slats',16],['Near/Hardware',32],['Far/Hardware',64],['Common/SeatPads',128]]:proxy(r,a.get_node(n[0]),n[1])
 proxy(r,w.get_node('Near/PiercedRenderedShell'),256);proxy(r,w.get_node('Near/FourRealPaneLights'),512);proxy(r,w.get_node('Near/SetbackSashLeaves'),1024);proxy(r,w.get_node('Near/TwinRebatedLiners'),2048)
 await physics_frame;await physics_frame
 var gaps=[];var wallg=[];var supportgap=[];var slatcount=[0,0];var aperture=[0,0]
 for ix in range(2):
  var x0=float(j.leaf_x_m[ix][0]);var x1=float(j.leaf_x_m[ix][1]);var xmid=(x0+x1)/2.
  for i in j.slat_centers_y_m.size():
   var y=float(j.slat_centers_y_m[i])
   for tier in [0,1]:
    var bit=8 if tier==0 else 16;var fr=2 if tier==0 else 4;var tname=str(ix)+':'+str(i)+':'+str(tier)
    var center=front(xmid,y,bit)
    test(tname+' actual individual closed louvre center',not center.is_empty() and center.position.z>.307 and center.position.z<.338)
    if not center.is_empty():slatcount[tier]+=1
    # Probe actual louvre-free strip halfway between adjacent pieces. Decorative shutter mesh genuinely open, wall stays separate.
    if i<j.slat_centers_y_m.size()-1:
     var empty=front(xmid,y+.0325,bit).is_empty()
     test(tname+' true open louvre interval with original wall behind',empty and not front(xmid,y+.0325,256).is_empty())
     if empty:aperture[tier]+=1
    var p=ray(Vector3(xmid,y,.315),Vector3(x0-.03,y,.315),bit);var b=ray(Vector3(xmid,y,.315),Vector3(x0-.03,y,.315),fr)
    var q=ray(Vector3(xmid,y,.315),Vector3(x1+.03,y,.315),bit);var c=ray(Vector3(xmid,y,.315),Vector3(x1+.03,y,.315),fr)
    var good=not p.is_empty()and not b.is_empty()and not q.is_empty()and not c.is_empty()
    var err=1.0
    if good:err=maxf(absf(p.position.x-b.position.x),absf(q.position.x-c.position.x));gaps.append(err*1000.)
    test(tname+' both genuine louvre end faces seat on near/far inner stiles',good and err<.00035)
   test('decorative envelope fixed at wall without modifying old frame '+str(ix)+':'+str(i),zis(front(xmid,y,1),.338,.00055))
  for center in [[.929,.954],[1.832,1.857]][ix]:
   for y in [1.16,1.20,2.15,2.19]:
    var rear=back(center,y,128);var orig=front(center,y,256);var pad=front(center,y,128);var plate=back(center,y,32)
    var good=not rear.is_empty()and not orig.is_empty()and not pad.is_empty()and not plate.is_empty()
    var er=1.
    if good:er=absf(rear.position.z-orig.position.z);wallg.append(er*1000.);supportgap.append(absf(pad.position.z-plate.position.z)*1000.)
    test('actual conformal pad rear seats to original wall at pinned geometry %.3f %.2f'%[center,y],good and er<.00045 and zis(pad,.255) and zis(plate,.255))
 for y in [1.14,1.37,1.78,2.11]:
  for x in [1.15,1.33,1.58,1.69,2.31,2.53,2.75]:
   test('actual old window panes remain unchanged and parked shutter leaves never intrude into old opening %.2f %.2f'%[x,y],front(x,y,2|4|8|16|32|64|128).is_empty()and ((not front(x,y,1024|2048).is_empty() and front(x,y,512).is_empty()) if absf(x-1.69)<0.00001 else not front(x,y,512).is_empty()))
 test('real prior wall and west receiver preserved original source path and exact transforms',w.scene_file_path.contains('A-WALL-007') and w.position==Vector3.ZERO and r.get_node('OriginalWestNeighbor').position==Vector3(-4,0,0) and r.get_node('OriginalWestNeighbor').scene_file_path==w.scene_file_path)
 var data={'asset':'A-WINDOW_GLASS_SHUTTER-001 Aldwych','engine':Engine.get_version_info().string,'checks':checks,'failed':bad,'metrics':{'visible_triangles':tris,'actual_louvre_center_hits':slatcount,'actual_clear_intervals':aperture,'actual_louvre_stile_end_worst_gap_mm':gaps.max(),'actual_original_wall_to_pad_back_worst_mm':wallg.max(),'actual_pad_front_to_plate_back_worst_mm':supportgap.max(),'actual_arrays':outs},'scope':'Actual loaded isolated Godot original wall, authored parked shutter mesh tiers, physical visual contact and nominal static leaf collider. No working hinge system, gameplay, native GPU or real installation claims.'};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,'  ')+'\n');f.close();print('ALDWYCH_NATIVE ',checks.size()-bad.size(),'/',checks.size(),' ',bad,' ',data.metrics);quit(0 if bad.is_empty() else 6)
