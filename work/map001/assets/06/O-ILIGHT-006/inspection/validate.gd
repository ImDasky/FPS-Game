extends SceneTree
var fail:Array=[];var checks:=0
func ck(c:bool,id:String)->void:
 checks+=1
 if not c:fail.append(id);printerr("FAIL "+id)
func v3(x:Vector3)->Array:return [x.x,x.y,x.z]
func arrays(m:ArrayMesh)->Array:
 var out:Array=[]
 for s in m.get_surface_count():out.append(m.surface_get_arrays(s))
 return out
# Godot Geometry3D uses an absolute tolerance. Its unscaled short ray missed
# the millimetre edges in the R1 test. Transform BOTH the true mesh and ray by
# the same similarity before calling it, then report scene metres. Compare to
# an independent relative-area, two-sided analytic plane/barycentric routine.
func rel_hit(a:Vector3,b:Vector3,t0:Vector3,t1:Vector3,t2:Vector3)->Variant:
 var e:=t1-t0;var f:=t2-t0;var ray:=b-a;var n:=e.cross(f);var denom:=n.dot(ray);var normden:=n.length()*ray.length()
 if normden<=0. or absf(denom)<=1.e-7*normden:return null
 var t:=n.dot(t0-a)/denom
 if t<0. or t>1.:return null
 var q:=a+t*ray;var v:=q-t0;var ee:=e.dot(e);var ff:=f.dot(f);var ef:=e.dot(f);var xy:=ee*ff-ef*ef
 if xy<=1.e-12*ee*ff:return null
 var u:float=(ff*e.dot(v)-ef*f.dot(v))/xy;var w:float=(ee*f.dot(v)-ef*e.dot(v))/xy
 return q if u>=-.00002 and w>=-.00002 and u+w<=1.00002 else null
func first_ray(data:Array,a:Vector3,b:Vector3,guard:float=320.)->Array:
 var best:=INF;var sidx:=-1;var point:=Vector3.ZERO
 for k in data.size():
  var s:Array=data[k];var ps:PackedVector3Array=s[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=s[Mesh.ARRAY_INDEX]
  for j in range(0,ix.size(),3):
   var q:Variant=rel_hit(a,b,ps[ix[j]],ps[ix[j+1]],ps[ix[j+2]]) if guard==0. else Geometry3D.segment_intersects_triangle(a*guard,b*guard,ps[ix[j]]*guard,ps[ix[j+1]]*guard,ps[ix[j+2]]*guard)
   if q!=null and guard!=0.:q=(q as Vector3)/guard
   if q!=null:
    var dd:=a.distance_squared_to(q)
    if dd<best:best=dd;sidx=k;point=q
 return [sidx,v3(point)]
func mesh_data(m:ArrayMesh)->Dictionary:
 var o:Dictionary={}
 for k in m.get_surface_count():
  var a=m.surface_get_arrays(k);var v:Array=[];var n:Array=[];var uv:Array=[]
  for p:Vector3 in a[Mesh.ARRAY_VERTEX]:v.append(v3(p))
  for p:Vector3 in a[Mesh.ARRAY_NORMAL]:n.append(v3(p))
  for p:Vector2 in a[Mesh.ARRAY_TEX_UV]:uv.append([p.x,p.y])
  o[m.surface_get_name(k)]={"v":v,"n":n,"uv":uv,"ix":Array(a[Mesh.ARRAY_INDEX])}
 return o
func dump(path:String,data:Variant)->void:
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(data,"",false,true));f.close()
func _initialize():call_deferred("go")
func go()->void:
 var base:=OS.get_environment("CALDER_HOME");var fx:PackedScene=load(base+"/production/PF_URB_Calder_RecessedDownlight_006.tscn");var src=fx.instantiate();root.add_child(src)
 var other=fx.instantiate();root.add_child(other);other.position.x=2
 var coupon_source:Script=load(base+"/inspection/SocketCoupon.gd")
 var cut=coupon_source.new();root.add_child(cut);var solid=coupon_source.new();solid.cut=false;root.add_child(solid)
 var cm:ArrayMesh=cut.get_node("ActualNativeCoupon").mesh;var blank:ArrayMesh=solid.get_node("ActualNativeCoupon").mesh
 var hole:=arrays(cm);var closed:=arrays(blank);var totals:Array=[];var opt:Array=[];var seat_worst:=0.;var rd_min:=INF;var geom:Array=[];var holes_clear:=0;var wrong_solid:=0;var raw_original:Array=[];var crosschecks:=0
 for s in 32:
  var angle:float=TAU*(s+.38)/32.;var dir:=Vector3(cos(angle),0,sin(angle));var origin:=dir*.05545
  holes_clear+=int(first_ray(hole,origin+Vector3.DOWN*.005,origin+Vector3.UP*.023)[0]==-1)
  wrong_solid+=int(first_ray(closed,origin+Vector3.DOWN*.005,origin+Vector3.UP*.023)[0]==0)
 ck(holes_clear==32 and wrong_solid==32,"true 116mm aperture opens socket; wrong solid ceiling blocks every insertion station")
 var optical_angles:=[0,14,28,38,52,65];var alias_names:=["Near","Far"]
 for lod in alias_names:
  var md:ArrayMesh=src.get_node(lod).mesh;var data:=arrays(md);var sz:=md.get_aabb();var tr:=0;var badnormal:=0;var bad_tri:=0;var flipped:=0;var baduv:=0;var many:Array=[];var stack:Array=[]
  for s in md.get_surface_count():
   var sa:Array=data[s];var ps:PackedVector3Array=sa[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=sa[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=sa[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=sa[Mesh.ARRAY_INDEX]
   many.append(ix.size()/3);tr+=ix.size()/3
   for n in ns:badnormal+=int(not n.is_finite() or absf(n.length()-1.)>.001)
   for u in uv:baduv+=int(not u.is_finite())
   for j in range(0,ix.size(),3):
    var cp:Vector3=(ps[ix[j+1]]-ps[ix[j]]).cross(ps[ix[j+2]]-ps[ix[j]])
    if cp.length_squared()<1.e-22:bad_tri+=1
    else:flipped+=int(cp.normalized().dot(ns[ix[j]]+ns[ix[j+1]]+ns[ix[j+2]])>.01)
   ck(md.surface_get_material(s)!=null,"material present "+lod+str(s))
  ck(md.get_surface_count()==5 and badnormal==0 and bad_tri==0 and flipped==0 and baduv==0,"native mesh normals, winding, UVs and triangles "+lod)
  ck(absf(sz.position.y+.00584)<.0004 and absf(sz.end.y-.063)<.0001 and absf(sz.size.x-.14706)<.0003,"outer physical envelope "+lod)
  ck(md==other.get_node(lod).mesh,"shared immutable native geometry "+lod)
  # Analytical side-clearance bound for all shell vertices above the socket plane.
  for s in data.size():
   var vs:PackedVector3Array=data[s][Mesh.ARRAY_VERTEX]
   for p in vs:
    if p.y>.00010 and p.y<.0171:rd_min=minf(rd_min,.058*cos(PI/96.)-Vector2(p.x,p.z).length())
  # Eight independent true facing contacts around the top of the resilient annulus.
  var seat:Array=[data[2]];var raw_seat_hits:=0
  for i in 12:
   var angle:=TAU*(i+.37)/12.;var loc:=Vector3(cos(angle),0,sin(angle))*.064
   var f=first_ray(seat,loc+Vector3.UP*.003,loc+Vector3.DOWN*.005)
   var q=first_ray(hole,loc+Vector3.DOWN*.004,loc+Vector3.UP*.022)
   var independent=first_ray(seat,loc+Vector3.UP*.003,loc+Vector3.DOWN*.005,0.)
   var raw=first_ray(seat,loc+Vector3.UP*.003,loc+Vector3.DOWN*.005,1.)
   raw_seat_hits+=int(raw[0]==0)
   if f[0]==0 and independent[0]==0 and absf(float(f[1][1])-float(independent[1][1]))<.0000015:crosschecks+=1
   ck(f[0]==0 and q[0]==0,"opposed actual seat/coupon "+lod+str(i))
   if f[0]==0 and q[0]==0:seat_worst=maxf(seat_worst,absf(float(f[1][1])-float(q[1][1])))
  var raw_optics:Array=[]
  for angle in optical_angles:
   var contact:=Vector3(0,.0418,0);var rayfrom:=contact+Vector3(.16*tan(deg_to_rad(float(angle))),-.16,.000031);var hit:=first_ray(data,rayfrom,contact+Vector3(0,.003,0));stack.append(hit[0])
   var independent=first_ray(data,rayfrom,contact+Vector3(0,.003,0),0.)
   var original_raw=first_ray(data,rayfrom,contact+Vector3(0,.003,0),1.);raw_optics.append(original_raw[0]);crosschecks+=int(hit[0]==independent[0] and hit[0]>=0)
  raw_original.append({"seat_hits_of_12":raw_seat_hits,"optical_hit_surfaces":raw_optics})
  var wrong=first_ray(closed,Vector3(0,-.09,0),Vector3(0,.045,0))
  ck(stack[0]==3 and stack[1]==3 and stack[2]==3,"actual central opal visible through the bore "+lod)
  ck(stack[4]!=3 and stack[5]!=3 and stack[4]>=0 and stack[5]>=0,"grazing rays cannot falsely see opal through baffle "+lod)
  ck(wrong[0]==0 and absf(float(wrong[1][1]))<.0001,"uncut installed panel occludes optical axis "+lod)
  opt.append(stack);totals.append(tr);geom.append({"triangles":many,"natural_bounds_min":v3(sz.position),"natural_bounds_max":v3(sz.end)})
 ck(crosschecks==36,"conditioned native query and independent true metre-plane/barycentric agree on all 24 seats and 12 optical first hits")
 ck(totals[0]>3*totals[1] and totals[0]<14500 and totals[1]<2350,"near-far complexity ratio")
 ck(rd_min>=.00235 and rd_min<.0034 and seat_worst<.00002,"radial fit and supported underside contact on true coupon")
 var spot:SpotLight3D=src.get_node("LocalDownwash");var lightaxis:Vector3=(-spot.transform.basis.z).normalized()
 ck(lightaxis.dot(Vector3.DOWN)>.999999 and is_equal_approx(spot.spot_angle,38.) and spot.spot_range>3.5 and spot.spot_range<3.7,"independent warm native downlight direction/range")
 ck(spot.light_cull_mask==0,"no silent whole-map lighting edits");src.receiver_mask=8
 ck(spot.light_cull_mask==8 and other.get_node("LocalDownwash").light_cull_mask==0,"opt-in light receiver is isolated per instance")
 ck(is_equal_approx(src.get_node("Far").visibility_range_begin,src.get_node("Near").visibility_range_end) and src.get_node("OptionalEnvelopeQuery").collision_layer==0 and src.get_node("OptionalEnvelopeQuery").collision_mask==0,"matched LOD exchange and inert optional envelope")
 var demo_pack:PackedScene=load(base+"/inspection/CalderCutShowcase.tscn");var demo=demo_pack.instantiate();root.add_child(demo);var actual_st=demo.get_node("Calder/LocalDownwash") as SpotLight3D;var inc=demo.get_node("InReceiverSet");var exc=demo.get_node("ExcludedWitness")
 ck((actual_st.light_cull_mask&inc.layers)!=0 and (actual_st.light_cull_mask&exc.layers)==0 and inc.mesh==exc.mesh and demo.get_node("Environment").environment.tonemap_mode==Environment.TONE_MAPPER_FILMIC,"editable actual showcase includes matched receiver/control on exclusive layers and local Filmic environment")
 ck(demo.get_node("Coupon/ActualNativeCoupon").mesh!=null and demo.get_node("ViewingCamera").is_current(),"detached showcase loads true cut mesh and current camera; no graphical claim")
 var outfile=OS.get_environment("CALDER_SOURCE")
 if outfile!="":
  dump(outfile+"/calder-geometry.json",{"near":mesh_data(src.get_node("Near").mesh),"far":mesh_data(src.get_node("Far").mesh),"coupon":mesh_data(cm),"uncut":mesh_data(blank),"source_spot":{"color":v3(Vector3(spot.light_color.r,spot.light_color.g,spot.light_color.b)),"relative_energy":spot.light_energy,"half_angle":spot.spot_angle,"origin":v3(spot.position),"axis":v3(lightaxis)}})
 dump(OS.get_environment("CALDER_JSON"),{"asset":"O-ILIGHT-006","host":"Godot 4.8 detached, GL Compatibility headless. Real manufactured coupon only; no original production ceiling acceptance or device frame.","checks":checks,"failures":fail,"totals_near_far":totals,"surface_metrics":geom,"optical_degrees":optical_angles,"optical_first_hit_surfaces":opt,"zero_based_surface_order":["ivory trim","deep graphite baffle","compression ring","recessed opal","burnished mouth"],"worst_seat_gap_mm":1000.*seat_worst,"minimum_shell_to_cut_radial_clearance_mm":1000.*rd_min,"coupon_clear_rays":holes_clear,"crosschecks_conditioned_vs_independent":crosschecks,"unconditioned_native_triangle_query":raw_original,"wrong_solid_hits":wrong_solid})
 quit(0 if fail.is_empty() else 1)
