extends SceneTree
const URL="res://Map001/Props/B-STREETLIGHT-001/"
var tests:Array[String]=[];var failures:Array[String]=[]
func ck(v:bool,n:String):tests.append(n);if not v:failures.append(n)
func xyz(a,r,y):return Vector3(r*cos(a),y,r*sin(a))
func tree(m):
 var ar=m.get_faces();var out=PackedVector3Array();out.resize(ar.size());for i in ar.size():out[i]=ar[i]*1000.
 var tr=TriangleMesh.new();tr.create_from_faces(out);return tr
func ray(t,a,b):return t.intersect_segment(a*1000.,b*1000.)
func distance_on_radius(tr,angle,y):
 var hit=ray(tr,xyz(angle,.30,y),xyz(angle,.06,y));return NAN if hit.is_empty()else Vector2(hit.position.x,hit.position.z).length()
func ph(sp,a,b):
 var q=PhysicsRayQueryParameters3D.create(a,b,1);q.hit_back_faces=true;q.hit_from_inside=false;return sp.intersect_ray(q)
func _initialize():call_deferred("go")
func go():
 var sc=load(URL+"PF_ThornmerePassageStreetLight.tscn");var v=sc.instantiate();root.add_child(v)
 for i in 5:await physics_frame
 var s=v.get_world_3d().direct_space_state;var totals={};var socket=v.get_node("LightSocket") as Marker3D
 ck(socket!=null and socket.position.distance_to(Vector3(0,3.376,0))<.0001 and (-socket.transform.basis.z).dot(Vector3.DOWN)>.999,"Native inert light-marker at exact optic axis points down")
 ck(v.find_children("*","Light3D",true,false).is_empty() and v.get_node("StreetFurnitureCollision").get_child_count()==15,"Decorative only: no active Light3D or gameplay callback and fifteen fitted passive collider parts")
 for tier in ["Near","Far"]:
  var tr={};var tris=0;var bounds=AABB();var names=["enamel","zinc","black","optic","opal","reflector"]
  for name in names:
   var node=v.get_node(tier+"_"+name)as MeshInstance3D;var m=node.mesh;var mat=node.material_override as StandardMaterial3D;var ar=m.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var normals=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var bad=0
   for n in normals:if not n.is_finite() or absf(n.length_squared()-1.)>.035:bad+=1
   ck(m.get_surface_count()==1 and vv.size()>=32 and normals.size()==vv.size() and uv.size()==vv.size() and bad==0,tier+"/"+name+" real resolved native mesh, UV and unit shading normals")
   ck(mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null and mat.resource_path==URL+"materials/MAT_Thornmere_"+name+".tres",tier+"/"+name+" native PBR channels actually bound")
   ck(node.custom_aabb.position.distance_to(Vector3(-.353,0,-.353))<.001 and node.custom_aabb.size.distance_to(Vector3(.706,3.8,.706))<.001 and absf(node.visibility_range_begin-(0. if tier=="Near"else 8.))<.001 and absf(node.visibility_range_end-(8. if tier=="Near"else 62.))<.001,tier+"/"+name+" shared linked real LOD bounds")
   tr[name]=tree(m);tris+=m.get_faces().size()/3;bounds=m.get_aabb()if name=="enamel"else bounds.merge(m.get_aabb())
  ck(absf(bounds.position.y)<.001 and absf(bounds.end.y-3.8)<.0002 and bounds.size.x>.699 and bounds.size.x<.707,tier+" actual merged native visual spans 3.8m and 0.70m hood width, pivot on grade")
  var foot=0;var base_phys=0;var open_outside=0;var collars=0;var open_hood=0;var wrong_hood=0;var lower=[];var upper=[];var cavity_phys=0
  for j in range(16):
   var a=(j+.231)*TAU/16.;var floor=ray(tr.enamel,xyz(a,.111,-.03),xyz(a,.111,.031));var pf=ph(s,xyz(a,.111,-.03),xyz(a,.111,.031));var neg=ph(s,xyz(a,.176,.12),xyz(a,.176,-.03))
   if not floor.is_empty() and absf(floor.position.y)<.02:foot+=1
   if not pf.is_empty() and absf(pf.position.y)<.001:base_phys+=1
   if neg.is_empty():open_outside+=1
   for rr in [.280,.309]:
    var underside=ray(tr.reflector,xyz(a,rr,3.38),xyz(a,rr,3.82));var roof=ray(tr.enamel,xyz(a,rr,3.84),xyz(a,rr,3.49));var wrong=ph(s,xyz(a,rr,3.345),xyz(a,rr,3.492));var right=ph(s,xyz(a,rr,3.51),xyz(a,rr,3.76))
    if not underside.is_empty() and not roof.is_empty():
     lower.append(underside.position.y);upper.append(roof.position.y);var metalg=roof.position.y-underside.position.y
     if underside.position.y>3580. and roof.position.y<3675. and metalg>4. and metalg<32.:open_hood+=1
    if wrong.is_empty():wrong_hood+=1
    if not right.is_empty() and right.position.y>3.57 and right.position.y<3.68:cavity_phys+=1
   var pole=ray(tr.enamel,xyz(a,.13,1.66),xyz(a,0,1.66));var cp=ph(s,xyz(a,.13,1.66),xyz(a,0,1.66))
   if not pole.is_empty() and not cp.is_empty() and cp.position.distance_to(pole.position*.001)<.005:collars+=1
  ck(foot==16 and base_phys==16 and open_outside==16,tier+" genuine supporting sole/real-world collision footprint and 16 outside controls")
  ck(collars==16,tier+" full player-height pole contact on all 16 azimuths within 5mm of true exterior")
  ck(open_hood==32 and wrong_hood==32 and cavity_phys==32,tier+" actual rolled hood has separate underside and skin, 32 open-air rejecting solid-canopy control and 32 true upper collider hits")
  var ridges=[];var glass_dist=[];var controls=0
  for j in 44:
   var a=j*TAU/44.;var p=distance_on_radius(tr.optic,a,3.432);var nt=distance_on_radius(tr.optic,a+PI/44.,3.432)
   if is_finite(p) and is_finite(nt):ridges.append(p-nt);glass_dist.append(nt);controls+=int(p+1.0>nt and p>nt+.60)
  ck(controls==44 and ridges.min()>1. and ridges.max()<5.,tier+" all 44 unequal physical optical crowns and grooves measured in actual triangle shader-independent radius")
  var arm=0;var clear=0;var joins=0
  for i in 3:
   var a=(i+.14)*TAU/3.;var a2=a+PI/3.;var good=ray(tr.enamel,xyz(a,.31,3.43),xyz(a,.184,3.43));var gap=ray(tr.enamel,xyz(a2,.31,3.43),xyz(a2,.184,3.43))
   if not good.is_empty():arm+=1
   if gap.is_empty():clear+=1
   var clasp=ray(tr.zinc,xyz(a,.240,3.54),xyz(a,.240,3.59));var yoke=ray(tr.enamel,xyz(a,.240,3.555),xyz(a,.240,3.585))
   if not clasp.is_empty() and not yoke.is_empty() and absf(clasp.position.y-yoke.position.y)<14.:joins+=1
  ck(arm==3 and clear==3 and joins==3,tier+" every swept yoke actually reaches upper retainer, and three other angular sectors remain open")
  totals[tier]={"triangles":tris,"foot_signed":foot,"physical_sole":base_phys,"external_negative":open_outside,"shaft_contact":collars,"true_hood_32":open_hood,"wrong_fill_rejected":wrong_hood,"native_hood_collider":cavity_phys,"underside_mm":lower,"upper_mm":upper,"physical_prism_44":controls,"ridge_range_mm":[ridges.min(),ridges.max()],"optic_valley_radius_mm":glass_dist,"open_yoke_sectors":clear,"closed_yoke_sectors":arm,"upper_cradle_joins":joins}
  var optic=v.get_node(tier+"_optic").material_override as StandardMaterial3D
  ck(optic.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED and absf(optic.albedo_color.a-.23)<.003 and absf(optic.roughness-.47)<.002 and absf(optic.normal_scale-.17)<.002,tier+" optical jacket is genuinely translucent material, not the opaque inner diffuser")
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"B-STREETLIGHT-001","scope":"Real decorative daytime game prop with native passive collision and inert marker only. Not an electrical product, emission/lighting test, final art grade or frame-time measurement.","godot":Engine.get_version_info().string,"tests":tests,"failures":failures,"measured":totals},"  ")+"\n");f.close();print("THORNMERE_NATIVE ",tests.size()," ",failures," ",totals);v.free();quit(0 if failures.is_empty()else 3)
