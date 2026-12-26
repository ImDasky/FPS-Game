extends SceneTree
const Base="res://Map001/Props/C-CHAIR-003/"
var tests=[];var failures=[];var ob
func _initialize():call_deferred("run")
func req(b:bool,n):
 tests.append([n,b]);if not b:failures.append(n)
func data(mm:Mesh):
 var a=mm.surface_get_arrays(0)
 return {"v":a[Mesh.ARRAY_VERTEX],"i":a[Mesh.ARRAY_INDEX],"u":a[Mesh.ARRAY_TEX_UV],"n":a[Mesh.ARRAY_NORMAL],"t":a[Mesh.ARRAY_TANGENT]}
func hits(a,point:Vector3,axis_index:int,low:float,hi:float):
 var v:PackedVector3Array=a.v;var ids:PackedInt32Array=a.i;var result=[]
 var axes=[0,1,2];axes.erase(axis_index);var u:int=axes[0];var w:int=axes[1]
 var start=point;start[axis_index]=low-.03;var dir=Vector3.ZERO;dir[axis_index]=1.
 for i in range(0,ids.size(),3):
  var p=v[ids[i]];var q=v[ids[i+1]];var r=v[ids[i+2]]
  if point[u]<minf(p[u],minf(q[u],r[u]))-.000001 or point[u]>maxf(p[u],maxf(q[u],r[u]))+.000001 or point[w]<minf(p[w],minf(q[w],r[w]))-.000001 or point[w]>maxf(p[w],maxf(q[w],r[w]))+.000001:continue
  # Avoid cancellation on true 12mm-socket cap microtriangles: identical world ray and tested vertices, expressed in millimetres only.
  var h=Geometry3D.ray_intersects_triangle(start*1000.,dir,p*1000.,q*1000.,r*1000.)
  if h is Vector3:h=h*.001
  if h is Vector3 and h[axis_index]>=low-.000003 and h[axis_index]<=hi+.000003:
   var duplicate=false
   for a0 in result:
    if absf(h[axis_index]-a0)<.000008:duplicate=true
   if not duplicate:result.append(h[axis_index])
 result.sort();return result
func phys(a,b):
 return ob.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func tex_equal(t,xx,yy,mm):
 var im=t.get_image();var src=Image.load_from_file(ProjectSettings.globalize_path(t.resource_path));var levels=im.get_mipmap_count()
 req(im.get_width()==xx and im.get_height()==yy and levels==mm,t.resource_path+" expected size and explicit mip levels")
 im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);src.convert(Image.FORMAT_RGB8);req(im.get_data()==src.get_data(),t.resource_path+" actual native base pixels match checked original")
 return im.get_data_size()
func run():
 ob=load(Base+"PF_IdraOccasionalChair.tscn").instantiate();root.add_child(ob);await physics_frame;await physics_frame
 var report={};var rgb=0
 for tier in ["Near","Far"]:
  var w0=ob.get_node(tier+"wood");var c0=ob.get_node(tier+"cloth");var w=data(w0.mesh);var c=data(c0.mesh)
  var target=13840 if tier=="Near"else 4744
  req((w.i.size()+c.i.size())/3==target,tier+" explicit imported triangle count")
  req(w0.mesh.get_surface_count()==1 and c0.mesh.get_surface_count()==1 and w.n.size()==w.v.size() and c.n.size()==c.v.size(),tier+" two normalized genuine source mesh roles")
  req(w.t.size()==4*w.v.size() and c.t.size()==4*c.v.size(),tier+" actual tangent arrays for original images")
  req(w0.mesh.get("_surfaces")[0].get("lods",[]).is_empty() and c0.mesh.get("_surfaces")[0].get("lods",[]).is_empty(),tier+" no extra automatic LOD on handbuilt visual tiers")
  var mixed=0;var n_end=0;var n_face=0
  for j in range(0,w.i.size(),3):
   var mark=0
   for k in range(3):mark+=int(absf(w.u[w.i[j+k]].y)>90.)
   if mark==3:n_end+=1
   elif mark==0:n_face+=1
   else:mixed+=1
  req(mixed==0 and n_end>10 and n_face>100,tier+" separated cut-end/face grain roles in imported UV triangles")
  var cloth_mixed=0;var roles={0:0,1:0,2:0}
  for j in range(0,c.i.size(),3):
   var keys=[]
   for k in range(3):
    var v=absf(c.u[c.i[j+k]].y);keys.append(2 if v>74 else 1 if v>25 else 0)
   if keys[0]!=keys[1]or keys[0]!=keys[2]:cloth_mixed+=1
   else:roles[keys[0]]+=1
  req(cloth_mixed==0 and roles[0]>0 and roles[1]>0 and roles[2]>0,tier+" native flagged cushion, cord and foot with no mixed-role triangles")
  var socket=[];var shoulder=[];var seat=[];var floor=[]
  for sx in[-1.,1.]:
   for signz in[-1.,1.]:
    var z=.169 if signz>0 else -.165;var y=.557 if signz>0 else .559
    for dx in[-.00319,.0014,.00436]:
     for dz in[-.00267,.00141]:
      var pt=Vector3(sx*.263+dx,0,z+dz);var hi=hits(w,pt,1,y+.010,y+.0144)
      if hi.size()==2:socket.append((hi[1]-hi[0])*1000.)
    for dx in[-.01016,.01016]:
     for dz in[-.0031,.00127]:
      var p=Vector3(sx*.263+dx,0,z+dz);var h=hits(w,p,1,y-.00008,y+.00026)
      if h.size()==2:shoulder.append((h[0]-h[1])*1000.)
    for delta in[-.00228,.00247]:
     var fd=Vector3(sx*.27785+delta,0,(.2403 if signz>0 else -.2532)+delta*.7)
     var fc=hits(c,fd,1,-.0002,.0036);var fl=hits(w,fd,1,.002,.0034)
     if fc.size()==2 and fl.size()==1:floor.append([fc[0]*1000.,(fl[0]-fc[1])*1000.])
  req(socket.size()==24 and socket.min()>.96 and socket.max()<1.12,tier+" original blind-mortise roof and tenon end remain separate")
  req(socket.size()==24 and socket.max()-2.2< -1.,tier+" raising only tip by 2.2mm hits real cavity roof")
  req(shoulder.size()==16 and shoulder.min()>-.15 and shoulder.max()<-.105,tier+" imported real arm-to-stile shoulders actually seated")
  req(floor.size()==8,tier+" four actual soles and posts resolved by independent rays")
  for f in floor:if abs(f[0])>.008 or f[1]<-.32 or f[1]>-.22:req(false,tier+" wrong actual foot seat")
  for z in[-.121,0.,.121]:
   for x in[-.13,-.08,-.02,.04,.12]:
    for jitter in[-.00577,.00891]:
     var zz=z+jitter;var origin=.359+.035*zz;var v=Vector3(x,0,zz);var wh=hits(w,v,1,origin-.0004,origin+.00045);var ch=hits(c,v,1,origin-.0004,origin+.00045)
     if wh.size()==1 and ch.size()==1:seat.append((ch[0]-wh[0])*1000.)
  req(seat.size()==30 and seat.min()>-.224 and seat.max()<-.176,tier+" genuine pitched slat-to-cushion bearing underneath")
  req(seat.size()==30 and seat.min()+4.>3.74,tier+" lifting only cushion 4mm releases its actual supports")
  report[tier]={"triangles":target,"wood_cut_end_faces":n_end,"cloth_role_faces":roles,"socket_stations":socket.size(),"physical_tip_clearance_mm":([socket.min(),socket.max()]if socket.size()else []),"shoulder_stations":shoulder.size(),"seated_mm":([shoulder.min(),shoulder.max()]if shoulder.size()else []),"underseat_stations":seat.size(),"fabric_to_cross_slat_mm":([seat.min(),seat.max()]if seat.size()else []),"source_floor_stations":floor}
 var wood=ob.get_node("Nearwood").material_override;var cl=ob.get_node("Nearcloth").material_override
 req(wood is ShaderMaterial and wood==ob.get_node("Farwood").material_override and wood.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres","original shared wood matched both tiers, not counted again")
 req(cl is ShaderMaterial and cl==ob.get_node("Farcloth").material_override and cl.shader.code.contains("bool binding"),"original registered upholstery material, three resolved construction roles")
 for k in["face_color","face_rough","face_normal","end_color"]:
  var z=256 if k=="end_color"else 1024;rgb+=tex_equal(wood.get_shader_parameter(k),z,z,8 if z==256 else 10)
 for k in["weave_color","weave_rough","weave_normal"]:rgb+=tex_equal(cl.get_shader_parameter(k),1024,1024,10)
 req(ob.get_node('StaticMovement').get_child_count()==12,"12 static proxies ship with chair, no enclosing single box")
 var p=phys(Vector3(0,.88,.037),Vector3(0,.16,.037));req(not p.is_empty()and p.position.y>.42 and p.position.y<.44,"actual Jolt cushion top")
 req(phys(Vector3(0,.19,.43),Vector3(0,.19,-.42)).is_empty(),"true underseat lane through center below frame")
 req(phys(Vector3(0,.552,.41),Vector3(0,.552,-.41)).is_empty(),"open space between seat and back at center")
 req(not phys(Vector3(.265,.69,.01),Vector3(.265,.49,.01)).is_empty(),"side palm rest intercepted")
 req(not phys(Vector3(0,.666,.10),Vector3(0,.666,-.36)).is_empty(),"separate high rear back rail intercepted")
 ob.get_node('StaticMovement').collision_layer=0;await physics_frame;await physics_frame;req(phys(Vector3(0,.89,.037),Vector3(0,.16,.037)).is_empty(),"turning off only static receiver clears seat test");ob.get_node('StaticMovement').collision_layer=1;await physics_frame;await physics_frame;req(not phys(Vector3(0,.89,.037),Vector3(0,.16,.037)).is_empty(),"restoring collision restores seat")
 var result={"asset":"C-CHAIR-003 Idra R1","passed":failures.is_empty(),"failures":failures,"tests":tests,"tiers":report,"total_original_plus_shared_imported_texture_base_RGB8":rgb,"Godot":Engine.get_version_info().string,"native_graphical":false,"target_hardware_or_game":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("IDRA_NATIVE ",JSON.stringify({"pass":result.passed,"tests":tests.size(),"error":failures,"details":report,"rgb":rgb}));ob.free();quit(0 if failures.is_empty()else 4)
