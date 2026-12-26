extends SceneTree
const Base="res://Map001/Props/B-BENCH-003/"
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
 ob=load(Base+"PF_SilvoCourtyardBench.tscn").instantiate();root.add_child(ob);await physics_frame;await physics_frame
 var D={};var rgb=0
 for tier in["Near","Far"]:
  var W=ob.get_node(tier+"wood");var F=ob.get_node(tier+"steel");var w=data(W.mesh);var f=data(F.mesh);var n=(w.i.size()+f.i.size())/3
  req(n==(23560 if tier=="Near"else 7880),tier+" exact 2 source surfaces/triangles")
  req(w.t.size()==4*w.v.size() and f.t.size()==4*f.v.size(),tier+" actual imported tangent + normal data both materials")
  req(W.mesh.get("_surfaces")[0].get("lods",[]).is_empty() and F.mesh.get("_surfaces")[0].get("lods",[]).is_empty(),tier+" explicit handbuilt tiers do not stack extra automatic lods")
  var mf=0;var zinc=0;var plain=0;var mixed=0
  for j in range(0,f.i.size(),3):
   var k0=0
   for k in range(3):k0+=int(absf(f.u[f.i[j+k]].y)>24.)
   if k0==0:plain+=1
   elif k0==3:zinc+=1
   else:mf+=1
  for j in range(0,w.i.size(),3):
   var k0=0
   for k in range(3):k0+=int(absf(w.u[w.i[j+k]].y)>90.)
   if k0!=0 and k0!=3:mixed+=1
  req(mf==0 and zinc>48 and plain>800 and mixed==0,tier+" no mixed UV roles across individual faces; separated bottom fasteners and timber cut ends")
  var seats=[];var backs=[];var open=0;var blocked=0;var wood_ends=[];var positive=0;var nested_shoes=0
  for side in[-1.,1.]:
   for y in[.37,.377,.48,.52]:
    for z in[-.032,.005,.038]:
     var c=hits(f,Vector3(0,y,z),0,side*.788-.016,side*.788+.016)
     if c.is_empty():open+=1
   for y in[.399,.405]:
    for z in[-.032,.005,.038]:
     var c=hits(f,Vector3(0,y,z),0,side*.788-.018,side*.788+.018)
     # This is the COMBINED actual mesh: a deliberately intersecting shoe can supply a third exposed ordinate between the two exact casting planes.
     var lower=false;var upper=false;var lug=false
     for hit in c:
      lower=lower or absf(absf(hit)-.7745)<.000009
      upper=upper or absf(absf(hit)-.8015)<.000009
      lug=lug or absf(absf(hit)-.79430)<.00025
     if lower and upper and (c.size()==2 or (c.size()==3 and lug)):
      blocked+=1
      if c.size()==3:nested_shoes+=1
   for zmm in[-144.,-72.,0.,72.,144.]:
    var y0=(417.+5.2*pow(zmm/155.,2)+.043*zmm)*.001
    for x in[.7473,.7531,.7608]:
     for dz in[-.0048,.00241]:
      var z=zmm*.001+dz;var y=y0+dz*(.043+2*5.2*zmm/155./155.);var q=Vector3(side*x,0,z)
      var wh=hits(w,q,1,y-.011,y-.0079);var fh=hits(f,q,1,y-.011,y-.0079)
      if wh.size()==1 and fh.size()==1:seats.append((wh[0]-fh[0])*1000.)
    var ends=hits(w,Vector3(0,y0,zmm*.001),0,side*.7675-.006,side*.7675+.006)
    var form=hits(f,Vector3(0,y0,zmm*.001),0,side*.788-.018,side*.788+.018)
    if ends.size()==1 and form.size()==2:wood_ends.append((minf(absf(form[0]),absf(form[1]))-absf(ends[0]))*1000.)
   for yy in[506.,613.,719.]:
    var z0=(-199.-(yy-472.)*.247)*.001
    for x in[.7473,.7531,.7608]:
     for dy in[-.0048,.00241]:
      var pos=Vector3(side*x,yy*.001+dy,0);var z=z0-.247*dy-.0135*(1-pow(x/.797,2))
      var wh=hits(w,pos,2,z-.0106,z-.0070);var fh=hits(f,pos,2,z-.0106,z-.0070)
      if wh.size()==1 and fh.size()==1:backs.append((wh[0]-fh[0])*1000.)
  req(open==24 and blocked==12 and nested_shoes==4,tier+" through two source casting apertures, both exact 27mm web faces and four identified mounting-shoe intersections")
  req(seats.size()==60 and seats.min()>-.42 and seats.max()<-.28,tier+" five removable seat slats truly bear on opposite metal lugs")
  req(backs.size()==36 and backs.min()>-1.14 and backs.max()<-.25,tier+" all three corrected back slats attach to both sides")
  req(seats.size()==60 and backs.size()==36 and minf(seats.min(),backs.min())+5.>3.83,tier+" withdrawing only wood by 5mm rejects original mounting")
  req(wood_ends.size()==10 and wood_ends.min()>6.98 and wood_ends.max()<7.025,tier+" seat ends physically stop short of cast faces (not passing through)")
  D[tier]={"triangles":n,"seat_positions":seats.size(),"seat_wood_metal_signed_mm":([seats.min(),seats.max()]if seats.size()else []),"back_positions":backs.size(),"back_wood_metal_signed_mm":([backs.min(),backs.max()]if backs.size()else []),"open_cast":open,"solid_cast":blocked,"third_known_mount_lug_intersections":nested_shoes,"ten_wood_end_to_frame_mm":wood_ends}
 var wo=ob.get_node('Nearwood').material_override;var mt=ob.get_node('Nearsteel').material_override
 req(wo is ShaderMaterial and mt is ShaderMaterial and wo==ob.get_node('Farwood').material_override and mt==ob.get_node('Farsteel').material_override,"both native tiers use the exact two existing materials")
 for k in["face_color","face_rough","face_normal","end_color"]:
  var im=wo.get_shader_parameter(k);req(im.resource_path.begins_with("res://Map001/Props/C-TABLE-003/textures/"),"real registered donor "+k)
  var size=256 if k=="end_color"else 1024;rgb+=tex_equal(im,size,size,8 if size==256 else 10)
 for k in["metal_color","metal_normal","metal_rough"]:rgb+=tex_equal(mt.get_shader_parameter(k),512,1024,10)
 req(ob.get_node('StaticMovement').get_child_count()==14,"two actual cast aperture shapes, four soles, five seat & three back proxies")
 var through=0;var rib=0
 for s in[-1.,1.]:
  for pair in[[.503,.015],[.373,.015],[.502,-.037],[.378,-.037]]:
   var q=phys(Vector3(s*.851,pair[0],pair[1]),Vector3(s*.736,pair[0],pair[1]));if q.is_empty():through+=1
  for z in[-.022,.023]:
   var q=phys(Vector3(s*.851,.405,z),Vector3(s*.736,.405,z));if not q.is_empty():rib+=1
 req(through==8 and rib==4,"Jolt confirms two actual side cut-outs against solid rib controls on both end frames")
 var solid_seats=0;var empty_slots=0
 for z in[-.144,-.072,0.,.072,.144]:
  if not phys(Vector3(.07,.51,z),Vector3(.07,.35,z)).is_empty():solid_seats+=1
 for z in[-.108,-.036,.036,.108]:
  if phys(Vector3(.07,.51,z),Vector3(.07,.35,z)).is_empty():empty_slots+=1
 req(solid_seats==5 and empty_slots==4,"five distinct collision-bearing seat members with four actual through gaps")
 req(phys(Vector3(.01,.25,.48),Vector3(.01,.25,-.49)).is_empty(),"open center under frames and seat")
 ob.get_node('StaticMovement').collision_layer=0;await physics_frame;await physics_frame;req(phys(Vector3(0,.53,0),Vector3(0,.37,0)).is_empty(),"switching off only Silvo clears seat")
 ob.get_node('StaticMovement').collision_layer=1;await physics_frame;await physics_frame;req(not phys(Vector3(0,.53,0),Vector3(0,.37,0)).is_empty(),"restoring physical bench restores center")
 var output={"asset":"B-BENCH-003 original Silvo corrected back attachment","native":Engine.get_version_info().string,"passed":failures.is_empty(),"failures":failures,"tests":tests,"tiers":D,"original_and_existing_shared_RGB8_bytes":rgb,"actual_physics":{"apertures_passed":through,"solid_web_hits":rib,"solid_seats":solid_seats,"passable_slots":empty_slots},"target_gpu":false,"game_graphics":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var file=FileAccess.open(args[0],FileAccess.WRITE);file.store_string(JSON.stringify(output,"  ")+"\n");file.close()
 print("SILVO_NATIVE ",JSON.stringify({"pass":output.passed,"failure":failures,"tests":tests.size(),"tiers":D}));ob.free();quit(0 if failures.is_empty()else 4)
