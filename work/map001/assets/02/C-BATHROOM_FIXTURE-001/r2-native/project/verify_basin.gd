extends SceneTree
const P="res://Map001/Props/C-BATHROOM_FIXTURE-001/C-BATHROOM_FIXTURE-001.tscn"
const DC=Vector2(-28.5,159.5)
var checks=0
var errors=[]
func ck(cond:bool,k:String):checks+=1;if not cond:errors.append(k)
func _initialize():call_deferred("run")
func geom(f:PackedVector3Array,trans:=Vector3.ZERO):
 var ff=f.duplicate();for i in range(ff.size()):ff[i]=ff[i]*1000.+trans
 var t=TriangleMesh.new();ck(t.create_from_faces(ff),"triangle readback");return t
func probe(t:TriangleMesh,a:Vector3,b:Vector3,axis:int)->float:
 var h=t.intersect_segment(a,b);return -999. if h.is_empty() else h.position[axis]
func hgt(t:TriangleMesh,x:float,z:float,a:float,b:float)->float:return probe(t,Vector3(x,a,z),Vector3(x,b,z),1)
func fwd(t:TriangleMesh,x:float,y:float,z1:float,z2:float)->float:return probe(t,Vector3(x,y,z1),Vector3(x,y,z2),2)
func select(f,uv,ind,lo:float,hi:float):
 var verts=PackedVector3Array()
 for j in range(0,ind.size(),3):
  var i0=ind[j];var i1=ind[j+1];var i2=ind[j+2];var U=(uv[i0].x+uv[i1].x+uv[i2].x)/3.
  if U>=lo and U<hi:verts.append(f[i0]);verts.append(f[i1]);verts.append(f[i2])
 return geom(verts)
func run():
 var ps=load(P);ck(ps is PackedScene,"native scene loads");var b=ps.instantiate();root.add_child(b);var findings={};var tx_report={}
 var m=b.get_node("Near").get_active_material(0);var txs={"base":m.albedo_texture,"normal":m.normal_texture,"roughness":m.roughness_texture,"metal":m.metallic_texture}
 ck(m is StandardMaterial3D and m.normal_enabled and m.metallic==1 and m.roughness_texture_channel==0 and m.metallic_texture_channel==0,"actual shared PBR channel binding")
 for role in txs:
  var tx=txs[role];var co=ConfigFile.new()
  ck(co.load(tx.resource_path+".import")==OK and co.get_value("params","mipmaps/generate",false),"real mipped sidecar "+role)
  var raw=Image.new();var rawerr=raw.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path));var img:Image=tx.get_image();var mm=img.get_mipmap_count()
  ck(rawerr==OK and mm>=10 and img.get_width()==1536 and img.get_height()==1024,"native texture dimensions+mips "+role)
  if img.is_compressed():img.decompress()
  if img.has_mipmaps():img.clear_mipmaps()
  raw.convert(Image.FORMAT_RGB8);img.convert(Image.FORMAT_RGB8);var p=raw.get_data();var q=img.get_data()
  ck(p==q and p.size()==1536*1024*3,"all native cooked base pixels match sources "+role);tx_report[role]={"native_base_rgb_bytes":q.size(),"match":p==q,"additional_mips":mm}
  if role=="metal":ck(img.get_pixel(300,500).r8==0 and img.get_pixel(1320,500).r8==255 and img.get_pixel(1430,500).r8==255 and img.get_pixel(1480,500).r8==0,"ceramic dielectric, spout and waste metal, rear seal dielectric")
 ck(b.get_script()==null and b.find_children("*","AnimationPlayer").is_empty() and b.find_children("*","GPUParticles3D").is_empty(),"environment fixture only: no plumbing, water, interaction or network behavior")
 var props=b.find_children("*","CollisionShape3D");ck(props.size()==1 and props[0].shape is ConvexPolygonShape3D,"one broad body collision, no interaction or small hole proxies")
 for lod in ["Near","Far"]:
  var node=b.get_node(lod);var mesh=node.mesh;var ar=mesh.surface_get_arrays(0);var ii=ar[Mesh.ARRAY_INDEX];var uv=ar[Mesh.ARRAY_TEX_UV];var vv=ar[Mesh.ARRAY_VERTEX]
  ck(node.get_active_material(0)==m and mesh.get_surface_count()==1 and node.transform==Transform3D.IDENTITY,"one identical shared surface, both native tiers world units "+lod)
  ck(vv.size()==uv.size() and vv.size()==ar[Mesh.ARRAY_NORMAL].size() and ar[Mesh.ARRAY_TANGENT].size()==4*vv.size(),"full native position/normal/tangent/UV "+lod)
  var impl=ConfigFile.new();ck(impl.load(mesh.resource_path+".import")==OK and impl.get_value("params","generate_lods",true)==false,"hand-authored LOD not an uninspected additional simplify "+lod)
  ck(ii.size()/3==(16242 if lod=="Near" else 6534),"exact original geometry budget "+lod)
  var bb=mesh.get_aabb();ck(abs(bb.size.x-.48521)<.00003 and abs(bb.position.z)<.00001 and abs(bb.size.z-.3605)<.00002 and bb.end.y>.2674 and bb.end.y<.2678,"metric native footprint and rear datum "+lod)
  var all=geom(mesh.get_faces());var ceramic=select(vv,uv,ii,0,.688);var gasket=select(vv,uv,ii,.955,.979)
  # Classify the actual four separate rear castings from decoded vertex stations and identities.
  # This deliberately accepts R1 and R2 station values in the classifier so the unchanged final
  # suite can be applied to the defective R1. Count must match the independently reopened originals.
  var seat_faces=PackedVector3Array();var not_seat=PackedVector3Array()
  var lev=[0.,.75,35.8,36.5,36.55,39.,64.9,67.4,70.5,73.]
  for ai in range(0,ii.size(),3):
   var ids=[ii[ai],ii[ai+1],ii[ai+2]];var is_seat=true
   for vi in ids:
    var pt=vv[vi]*1000.;var u=uv[vi].x;var on_z=false
    for v in lev:
     if abs(pt.z-v)<.09:on_z=true;break
    if not on_z or abs(pt.x)<59 or abs(pt.x)>180 or pt.y<119 or pt.y>168 or u<.603 or u>.773:is_seat=false;break
   for vi in ids:
    if is_seat:seat_faces.append(vv[vi])
    else:not_seat.append(vv[vi])
  ck(seat_faces.size()/3==(768 if lod=="Near" else 512),"decoded split uniquely identifies the four closed mounting pieces "+lod)
  var actual_seats=geom(seat_faces);var wet_and_rest=geom(not_seat)
  var verified_wet=0;var offending=0;var worst=0.0;var worst_xy=Vector2.ZERO
  for ix in range(93):
   var x=-161.2+ix*3.5
   for iy in range(20):
    var y=125.1+iy*1.9
    var wet=fwd(wet_and_rest,x,y,193.11,2.1)
    if wet<0:continue
    var rear=fwd(actual_seats,x,y,193.11,2.1);var dif=rear-wet;verified_wet+=1
    if dif>.09:offending+=1
    if dif>worst:worst=dif;worst_xy=Vector2(x,y)
  ck(verified_wet>=1750 and offending==0,"no decorative support visible through true wet ceramic across native back-wall sweep "+lod)
  var drain_open=[];for deg in [60,90,180,210,300,330]:
   var th=deg_to_rad(deg);drain_open.append(hgt(all,DC.x+9*cos(th),DC.y+9*sin(th),207.,20.))
  var hub=hgt(all,DC.x,DC.y,205.,28.);var trim=hgt(all,DC.x+19.7,DC.y,205.,28.)
  ck(drain_open.all(func(s):return s==-999.),"six true through-drain witnesses between physical strainer bars "+lod)
  ck(hub>61.0 and hub<61.6 and trim>62.9 and trim<63.7,"real retained strainer centre and metal return cap adjacent to empty rays "+lod)
  var profile=[];for rr in [30.,69.,112.,156.,200.]:profile.append(hgt(ceramic,DC.x+rr,DC.y,210.,35.))
  ck(profile[0]>62 and profile[0]<66 and profile[4]-profile[0]>93 and profile[0]<profile[1] and profile[1]<profile[2] and profile[2]<profile[3] and profile[3]<profile[4],"actual curved vitreous-bowl depth, not a flat plane "+lod)
  var recess=[];for x in [-24.,-16.,-8.]:recess.append(fwd(ceramic,x,132.5,140.,33.))
  # The back of the blind overflow has an explicit darker glazed face with its own UV region, so
  # geometric hold values must use the FULL native drawable rather than a single selected subset.
  var recess_full=[];for x in [-24.,-16.,-8.]:recess_full.append(fwd(all,x,132.5,140.,33.))
  var flanks=[];for x in [-54.,19.]:flanks.append(fwd(all,x,132.5,140.,33.))
  var ctrl=BoxMesh.new();ctrl.size=Vector3(.036,.016,.001);var cap=geom(ctrl.get_faces(),Vector3(-16.,132.5,78.8));var bad=fwd(cap,-16.,132.5,140.,33.)
  ck(recess_full.all(func(a):return a>58 and a<75) and flanks.all(func(a):return a>76 and a<88) and bad>recess_full[1]+4.0,"actual blind overflow recessed from near ceramic and false-filled face "+lod)
  var seat=[];var seal=[];var radii=[]
  for j in range(24):
   var aa=TAU*j/24.;var x=63.+20.40*cos(aa);var z=43.+20.40*sin(aa);seat.append(hgt(ceramic,x,z,245.,162.));seal.append(hgt(gasket,x,z,172.,188.))
  ck(seat.min()>182.59 and seat.max()<182.99 and seat.max()-seat.min()<.28,"continuous molded ceramic tap landing subtends the entire ring "+lod)
  ck(seal.all(func(v):return v>182.2 and v<182.7) and seat.min()>=seal.max()-.12,"passive lower seal reaches genuine deck around all 24 samples "+lod)
  var s1=fwd(all,-117.,145.,-12.,85.);var s2=fwd(all,117.,145.,-12.,85.);var behind=fwd(all,0.,138.,-12.,160.)
  ck(abs(s1)<.03 and abs(s2)<.03 and behind>6 and behind<155,"two structural rear contact islands, recessed surrounding shell "+lod)
  var noz=Vector3(63,239.6,136.55);var dir=Vector3(0,-.6,.85).normalized();var ns=all.intersect_segment(noz+dir*12.,noz-dir*8.);var lip=all.intersect_segment(noz+Vector3(10.9,0,0)+dir*12.,noz+Vector3(10.9,0,0)-dir*8.)
  var nd=(ns.position-noz).dot(dir) if not ns.is_empty() else -999.;var ld=(lip.position-noz-Vector3(10.9,0,0)).dot(dir) if not lip.is_empty() else -999.
  ck(nd> -3.8 and nd< -2.4 and ld> -.8 and ld<.6,"passive spout-end blind inset has genuine physical return "+lod)
  var wrong=BoxMesh.new();wrong.size=Vector3(.031,.001,.031);var wg=geom(wrong.get_faces(),Vector3(DC.x,62.5,DC.y));var closed=hgt(wg,DC.x+4.5,DC.y+7.794,200.,25.)
  ck(closed>62.5 and drain_open[0]==-999.,"negative closed metal insert blocks former open ray "+lod)
  var lift=geom(mesh.get_faces(),Vector3(0,0,4.));var gap=fwd(lift,117.,145.,-12.,70.);ck(abs(gap-4.)<.035 and abs(s2)<.03,"intentional floating 4mm rear foot is not accepted "+lod)
  findings[lod]={"decoded_mount_triangles":seat_faces.size()/3,"back_wet_samples":verified_wet,"mount_intrusion_count":offending,"max_wet_side_intrusion_mm":worst,"worst_sample_xy_if_positive":str(worst_xy),"triangles":ii.size()/3,"native_vertices":vv.size(),"open_drain_y_mm":drain_open,"hub_rim_y_mm":[hub,trim],"wet_bowl_profile_y_mm":profile,"overflow_back_z_mm":recess_full,"overflow_surround_z_mm":flanks,"false_overflow_capped_z_mm":bad,"minmax_tap_landing_y_mm":[seat.min(),seat.max()],"minmax_gasket_seat_y_mm":[seal.min(),seal.max()],"wallpads_and_void_z_mm":[s1,s2,behind],"spout_blind_inset_and_lip_mm":[nd,ld],"closed_drain_control_y_mm":closed,"floating_wall_control_z_mm":gap}
 ck(b.get_node("Near").visibility_range_end==5.5 and b.get_node("Far").visibility_range_begin==5.5 and b.get_node("Far").visibility_range_end==32.,"hand-authored visual ranges")
 await physics_frame;await physics_frame
 var w=b.get_world_3d().direct_space_state;var body=w.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0,.151,.41),Vector3(0,.151,.1),1))
 var spout=w.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(.063,.24,.26),Vector3(.063,.24,0),1))
 ck(not body.is_empty() and body.collider==b.get_node("BroadCeramicBody") and body.position.z>.29 and body.position.z<.34,"Jolt broad player-blocking outer bowl")
 ck(spout.is_empty(),"no spurious player collision at the decorative spout")
 print(JSON.stringify({"asset":"C-BATHROOM_FIXTURE-001","checks":checks,"pass":errors.is_empty(),"errors":errors,"native_measurements":findings,"four_native_textures":tx_report,"Jolt_approximate_bowl_z_mm":body.get("position",Vector3.ZERO).z*1000.,"scope":"Real geometry and detached headless Godot runtime, no GPU-pixel, actual Map001 placement, target perf or real plumbing claim."}))
 b.free();quit(0 if errors.is_empty() else 1)
