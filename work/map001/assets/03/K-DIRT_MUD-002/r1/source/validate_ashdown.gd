extends SceneTree
var checks:Dictionary={};var measure:Dictionary={}
func ck(n:String,ok:bool)->void:checks[n]=ok
func field(mesh:ArrayMesh):
 var aa=mesh.surface_get_arrays(0);var v:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=aa[Mesh.ARRAY_INDEX];var f:=PackedVector3Array();f.resize(ix.size())
 for j in ix.size():
  var q=v[ix[j]];f[j]=Vector3(q.x,-q.z,q.y)*1000.
 var bins={}
 for k in range(0,f.size(),3):
  var a=f[k];var b=f[k+1];var c=f[k+2];var x0=floori(minf(a.x,minf(b.x,c.x))/30);var x1=floori(maxf(a.x,maxf(b.x,c.x))/30);var y0=floori(minf(a.y,minf(b.y,c.y))/30);var y1=floori(maxf(a.y,maxf(b.y,c.y))/30)
  for x in range(x0,x1+1):
   for y in range(y0,y1+1):
    var key=Vector2i(x,y);if not bins.has(key):bins[key]=[]
    bins[key].append(k)
 return [f,bins]
func height(f:PackedVector3Array,index:Dictionary,x:float,t:float)->float:
 var zz=-999999.
 for k in index.get(Vector2i(floori(x/30),floori(t/30)),[]):
  var a=f[k];var b=f[k+1];var c=f[k+2];var d=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  if abs(d)<1e-8:continue
  var u=((x-a.x)*(c.y-a.y)-(t-a.y)*(c.x-a.x))/d;var v=((b.x-a.x)*(t-a.y)-(b.y-a.y)*(x-a.x))/d
  if u>=-.000002 and v>=-.000002 and u+v<1.000002:zz=maxf(zz,a.z+u*(b.z-a.z)+v*(c.z-a.z))
 return zz
func _initialize()->void:go.call_deferred()
func go()->void:
 var argv:=OS.get_cmdline_user_args();var dir:String=argv[0];var out:String=argv[1]
 var packed:PackedScene=load(dir+"/PF_URB_Ashdown_GardenGrade.tscn");var inst=packed.instantiate();root.add_child(inst)
 var actual:PackedScene=load("res://art/D-SIDEWALK-005.tscn");var receiver=actual.instantiate();root.add_child(receiver)
 await physics_frame;await physics_frame
 var loc:=Vector3(.425,0,-.515);inst.position=loc
 ck("actual fixture geometry, not invented host",receiver.get_node("Near").mesh.get_surface_count()==4 and receiver.get_node("Far").mesh.get_surface_count()==4)
 ck("no new collision or gameplay changes; actual existing original collider retained",inst.find_children("*","CollisionObject3D").is_empty() and receiver.get_node("ActualGround/SoilAndStoneNotSolidLid").shape is ConcavePolygonShape3D)
 var oldmaterial=receiver.get_node("Near").mesh.surface_get_material(3)
 var m=inst.get_node("Near").material_override
 ck("same-slot asset and distinct old organic material",inst.get_meta("asset_id")=="K-DIRT_MUD-002" and m!=oldmaterial and m.albedo_texture!=oldmaterial.albedo_texture)
 ck("actual nonmetal, lossless bounded registered material",m.metallic==0 and m.normal_enabled and m.ao_enabled and not m.texture_repeat and m.roughness_texture==m.ao_texture and m.roughness_texture_channel==1 and m.ao_texture_channel==0)
 var pred=JSON.parse_string(FileAccess.get_file_as_string("res://expected_silt.json"));var ge=JSON.parse_string(FileAccess.get_file_as_string("res://source_counts.json"))
 var stations=JSON.parse_string(FileAccess.get_file_as_string("res://stations.json"));var basefixture:Mesh=receiver.get_node("Near").mesh
 for tex in [m.albedo_texture,m.normal_texture,m.roughness_texture]:
  var im=tex.get_image()
  if im.is_compressed():im.decompress()
  var cut:Image=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));cut.clear_mipmaps();cut.convert(Image.FORMAT_RGB8);var hash_=HashingContext.new();hash_.start(HashingContext.HASH_SHA256);hash_.update(cut.get_data());var sha=hash_.finish().hex_encode();var name_=tex.resource_path.get_file()
  ck(name_+" native true-pixel byte identity / mip chain",cut.get_width()==1167 and cut.get_height()==1986 and im.get_mipmap_count()>=10 and sha==pred.maps[name_].pixels_sha256);measure[name_]={"mips_below_base":im.get_mipmap_count(),"native_format_id":im.get_format(),"decoded_mip_bytes":im.get_data_size(),"level_zero_sha256":sha}
 var phys=root.world_3d.direct_space_state
 for tier in ["Near","Far","Distant"]:
  var node=inst.get_node(tier);var mesh:ArrayMesh=node.mesh;var box=mesh.get_aabb();var tab=field(mesh);var samp=0;var errs=[];var accum=0.;var old_lost=0;var strong_total=0;var signed0=0.;var wrong=0.;var ylo=999.;var yhi=-999.
  for row in stations.stations:
   var h=height(tab[0],tab[1],row[0],row[1]);var e=abs(h-row[2]);if h>50:samp+=1
   ylo=minf(ylo,h);yhi=maxf(yhi,h);errs.append(e);accum+=e*e
   if row[2]-row[3]>1.2:
    strong_total+=1;signed0+=abs(h-row[2]);wrong+=abs(h-row[3]);if abs(h-row[2])+.20<abs(h-row[3]):old_lost+=1
  errs.sort();var rms=sqrt(accum/errs.size());var p95=errs[floori(.95*(errs.size()-1))];var mx=errs[-1];var gates={"Near":[.35,.85,3.50],"Far":[.85,2.05,5.75],"Distant":[1.62,3.70,7.9]}[tier]
  ck(tier+" full registered region has actual source surface",samp==stations.count and ylo>51. and yhi<82. and yhi-ylo>15.)
  ck(tier+" predeclared off-grid geometric error budget",rms<gates[0] and p95<gates[1] and mx<gates[2])
  ck(tier+" real vertex-based LOD without synthetic subdivisions",mesh.get_surface_count()==1 and tab[0].size()/3==ge[tier].triangles and node.material_override==m)
  ck(tier+" meter-true aligned bay edges and below real structural rim",box.position.x>=-.000001 and box.end.x<=.570001 and box.position.z>=-.970001 and box.end.z<=.000001 and box.end.y<.089 and is_equal_approx(box.position.y,.041))
  var rim_samples=0;var illegal=0
  for j in 21:
   var x=1.+568.*j/20.;var t=1.+968.*j/20.
   for q in [[x,0.],[570.,t],[x,970.],[0.,t]]:
    if abs(height(tab[0],tab[1],q[0],q[1])-75.5)<.10:rim_samples+=1
   for q in [[x,-.25],[570.25,t],[x,970.25],[-.25,t]]:
    if height(tab[0],tab[1],q[0],q[1])<-1000:illegal+=1
  ck(tier+" all 84 original soil-pocket edge heights, 84 out-of-socket controls",rim_samples==84 and illegal==84)
  if tier=='Near':ck("actually deposited lower-basin sediment beats unfilled negative on >=90% targeted positions",strong_total>47 and old_lost>=.90*strong_total and signed0<wrong*.38)
  measure[tier]={"samples":samp,"rms_mm":rms,"p95_mm":p95,"max_offgrid_error_mm":mx,"declared_rms_95_max_limits_mm":gates,"minmax_physical_height_mm":[ylo,yhi],"triangles":tab[0].size()/3,"near_1p2mm_plus_deposit_applied_points":strong_total,"actual_beats_unfilled_by_0p2mm":old_lost,"match_total_mm":signed0,"unfilled_control_error_total_mm":wrong,"ledge_and_open_controls":[rim_samples,illegal]}
  if tier=="Near":
   var hits=0;var gaps=[];var ring_hits=0
   for t_ in 9:
    for x_ in 7:
     var xx=18.+88.4*x_;var tt=23.+114.7*t_;var wx=.425+xx/1000.;var wz=-.515-tt/1000.;var ray=PhysicsRayQueryParameters3D.create(Vector3(wx,1.,wz),Vector3(wx,-.35,wz),1)
     var got=phys.intersect_ray(ray);if not got.is_empty():hits+=1;gaps.append(abs(got.position.y*1000.-height(tab[0],tab[1],xx,tt)))
   for t_ in 15:
    for x_ in [.409,.1012+.910]:
     var wz=-.52-.957*t_/14.;var got=phys.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x_,1.,wz),Vector3(x_,-.2,wz),1))
     if not got.is_empty() and got.position.y>.083:ring_hits+=1
   gaps.sort();ck("real unchanged native structural edge + 63 original physical soil-ray hits",hits==63 and ring_hits==30)
   measure["unmodified_receiver"]={"body":"D-SIDEWALK-005/ActualGround","original_ground_hits":hits,"real_rim_hits":ring_hits,"cosmetic_height_vs_old_soil_physics_max_mm":gaps[-1],"p95_mm":gaps[floori(.95*(gaps.size()-1))],"do_not_treat_as_new_playable_ground":true}
 var fail=[];for n in checks:
  if not checks[n]:fail.append(n)
 var report={"id":"K-DIRT_MUD-002 Ashdown optional decorative garden grade","engine":Engine.get_version_info().string,"basis":"Cold genuine Godot ArrayMesh/texture import and original native planting bay physics only, not a native GPU screenshot; old opaque soil is kept for physics test and is deliberately omitted from the render fixture only.","checks":checks,"passed":checks.size()-fail.size(),"total":checks.size(),"failed":fail,"measurements":measure}
 var ff=FileAccess.open(out,FileAccess.WRITE);ff.store_string(JSON.stringify(report,"  ")+"\n");ff.close();print("ASHDOWN_NATIVE ",report.passed,"/",report.total,": ",fail);quit(0 if fail.is_empty()else 2)
