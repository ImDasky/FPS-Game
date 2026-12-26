extends SceneTree
const Base="res://Map001/Props/B-PLANTER-003/"
var ob;var tests=[];var fails=[];var parents=[]
func _initialize():call_deferred("run")
func req(b,n):
 tests.append([n,b]);if not b:fails.append(n)
func leader(x):
 while parents[x]!=x:
  parents[x]=parents[parents[x]];x=parents[x]
 return x
func merge(a,b):
 var la=leader(a);var lb=leader(b);if la!=lb:parents[lb]=la
func components(mm):
 # Weld the native imported positions only for connectivity, not for altering delivered data.
 # Coincident smooth-UV seam samples are one vertex; the real seated shell section and
 # saucer have different tessellation edges, so no spurious cross-component weld is allowed.
 var arr=mm.surface_get_arrays(0);var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv=arr[Mesh.ARRAY_TEX_UV];var ix=arr[Mesh.ARRAY_INDEX]
 req(v.size()==arr[Mesh.ARRAY_NORMAL].size() and arr[Mesh.ARRAY_TANGENT].size()==4*v.size(),"Full native normal/tangent arrays")
 req(mm.get("_surfaces")[0].get("lods",[]).is_empty(),"No hidden imported extra LOD")
 var lut={};var mapv=[];parents=[]
 for p in v:
  var k=Vector3i(roundi(p.x*1000000),roundi(p.y*1000000),roundi(p.z*1000000))
  if not lut.has(k):lut[k]=parents.size();parents.append(parents.size())
  mapv.append(lut[k])
 for i in range(0,ix.size(),3):
  merge(mapv[ix[i]],mapv[ix[i+1]]);merge(mapv[ix[i]],mapv[ix[i+2]])
 var lists={};var heights={};var mixed=0
 for i in range(0,ix.size(),3):
  var comp=leader(mapv[ix[i]]);var roles=[]
  if not lists.has(comp):lists[comp]=PackedVector3Array();heights[comp]=-1e6
  for j in range(3):
   var n=ix[i+j];var q=v[n];lists[comp].append(q*1000.);heights[comp]=maxf(heights[comp],q.y);roles.append(int(floorf((1-uv[n].y)*4)))
  if roles[0]!=roles[1] or roles[1]!=roles[2]:mixed+=1
 req(lists.size()==2,"Exactly two real welded connected shells, not a cup intersecting a filled plug")
 req(mixed==0,"Each source triangle stays within its own glaze/clay semantic atlas lane")
 var ans={};var counts={}
 for id in lists:
  var t=TriangleMesh.new();assert(t.create_from_faces(lists[id]));var key="pot"if heights[id]>.18 else"saucer";ans[key]=t;counts[key]=lists[id].size()/3
 return {"bvh":ans,"triangle_counts":counts,"total":ix.size()/3}
func trace_y(t,x,z,y0,y1):
 var r=t.intersect_segment(Vector3(x,y0,z),Vector3(x,y1,z));return null if r.is_empty()else r.position.y
func phys(from,to):
 var pq=PhysicsRayQueryParameters3D.create(from,to,1);pq.hit_back_faces=true
 return ob.get_world_3d().direct_space_state.intersect_ray(pq)
func run():
 ob=load(Base+"PF_OstraCourtyardPlanter.tscn").instantiate();root.add_child(ob);await physics_frame;await physics_frame
 var summary={}
 for tier in ["Near","Far"]:
  var m=ob.get_node(tier).mesh;var d=components(m);var p=d.bvh.pot;var sau=d.bvh.saucer
  req(d.total==(18720 if tier=="Near"else 5120),tier+" actual native expected tier triangle count")
  var gaps=[];var lifted=[];var drains=[];var ground=[];var lower_air=[];var genuine_basin=[]
  for i in range(45):
   var t=TAU*(i+.197)/45;var c=cos(t);var s=sin(t)
   var sx=95.23*c;var sz=95.23*s;var base=trace_y(p,sx,sz,-10,22);var st=trace_y(sau,sx,sz,22,-10)
   if base!=null and st!=null:gaps.append(base-st);lifted.append(base+6-st)
   var fy=trace_y(sau,116.97*c,116.97*s,-8,3);if fy!=null:ground.append(fy)
   var x=6.1*c;var z=6.1*s;var through=trace_y(p,x,z,315,-10);var h=trace_y(sau,x,z,30,-7);if through==null and h!=null:drains.append(h)
   var tx=46.53*c;var tz=46.53*s;var lower=trace_y(p,tx,tz,-7,29);var plate=trace_y(sau,tx,tz,22,-1);var upper=trace_y(p,tx,tz,315,-1)
   if lower!=null and plate!=null:lower_air.append(lower-plate)
   if upper!=null:genuine_basin.append(upper)
  req(gaps.size()==45 and absf(gaps.min())<.025 and absf(gaps.max())<.025,tier+" 45 original pot foot to real shallow receiver stations")
  req(lifted.size()==45 and lifted.min()>5.96 and lifted.max()<6.04,tier+" 6mm lift known unsupported")
  req(ground.size()==45 and absf(ground.max())<.02 and absf(ground.min())<.02,tier+" separate saucer ring rests at grade")
  req(drains.size()==45 and drains.min()>11 and drains.max()<13,tier+" 45 rays through real center drain reach only saucer, not pot")
  req(lower_air.size()==45 and lower_air.min()>11 and lower_air.max()<15,tier+" actual separate ceramic undersurface void above dish")
  req(genuine_basin.size()==45 and genuine_basin.min()>31 and genuine_basin.max()<35,tier+" physical hollow interior inside deep rolled pot, no hidden top face")
  summary[tier]={"source_connected_shells":2,"triangles_by_shell":d.triangle_counts,"minimum_maximum_seat_gap_mm":[gaps.min(),gaps.max()],"underpot_air_mm":[lower_air.min(),lower_air.max()],"through_drain_saucer_height_mm":[drains.min(),drains.max()]}
 var ma=ob.get_node("Near").material_override;req(ma==ob.get_node("Far").material_override and ma.metallic==0.0,"Both tiers share one actual dielectric ceramic material")
 var bytecount=0
 for imt in [ma.albedo_texture,ma.normal_texture,ma.roughness_texture]:
  var im=imt.get_image();var raw=Image.load_from_file(ProjectSettings.globalize_path(imt.resource_path));req(im.get_size()==Vector2i(1024,1024) and im.get_mipmap_count()==10,imt.resource_path+" actual 1K with ten additional mips")
  im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);raw.convert(Image.FORMAT_RGB8);req(im.get_data()==raw.get_data(),imt.resource_path+" all imported base image bytes equal original");bytecount+=im.get_data_size()
 var co=ob.get_node("StaticMovement/HollowPotAndSaucer").shape;req(co is ConcavePolygonShape3D and co.backface_collision and co.get_faces().size()>1000,"Simplified hollow static collision is actually resident, two-sided")
 var seen={}
 for z in [[.0054,.0018,.0124,.008,.014], [.0412,.009,.033,.030,.036], [.1602,.0,.215,.170,.26]]:
  var hit=phys(Vector3(z[0],.355,z[1]),Vector3(z[0],-.01,z[1]));var y=hit.position.y if not hit.is_empty()else -1.;seen[str(z[0])]=y
  req(y>z[3] and y<z[4],"Static collision provides separate actual drain-floor / interior / shoulder at X="+str(z[0]))
 var outside=phys(Vector3(.24,.153,0),Vector3(0,.153,0));req(not outside.is_empty() and outside.position.x>.13 and outside.position.x<.16,"Actual exterior side blocks approach")
 ob.get_node("StaticMovement").collision_layer=0;await physics_frame;await physics_frame;req(phys(Vector3(.24,.153,0),Vector3(0,.153,0)).is_empty(),"Removing only physical collision makes previously blocked cross-side negative truly clear")
 ob.get_node("StaticMovement").collision_layer=1;await physics_frame;await physics_frame;req(not phys(Vector3(.24,.153,0),Vector3(0,.153,0)).is_empty(),"Reset original physical body restores exterior")
 var result={"asset":"B-PLANTER-003 R1 Ostra","passed":fails.is_empty(),"failures":fails,"tests":tests,"native":Engine.get_version_info().string,"tiers":summary,"actual_resolved_texture_base_RGB8":bytecount,"measured_physics_vertical_hits":seen,"native_static_collision_triangles":co.get_faces().size()/3,"target_game":false,"rendered_in_godot":false,"hardware":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("OSTRA_NATIVE ",JSON.stringify({"passed":result.passed,"failures":fails,"tests":tests.size(),"tiers":summary,"rgb8":bytecount,"physics":seen}));ob.free();quit(0 if fails.is_empty()else 4)
