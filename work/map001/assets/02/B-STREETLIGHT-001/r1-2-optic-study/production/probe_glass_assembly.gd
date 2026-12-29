extends SceneTree
const URL="res://Map001/Props/B-STREETLIGHT-001/PF_ThornmerePassageStreetLight.tscn"
func tri(m):
 var q=m.mesh.get_faces();var a=PackedVector3Array();a.resize(q.size());for j in q.size():a[j]=q[j]*1000.
 var g=TriangleMesh.new();g.create_from_faces(a);return g
func yrr(y,rr,az):return Vector3(rr*cos(az),y,rr*sin(az))
func r(t,y,lo,hi,a):
 var h=t.intersect_segment(yrr(y,lo,a)*1000.,yrr(y,hi,a)*1000.);if h.is_empty():return NAN
 return Vector2(h.position.x,h.position.z).length()
func _initialize():call_deferred("go")
func go():
 var v=load(URL).instantiate();root.add_child(v);var result={};var good=true;for tier in ["Near","Far"]:
  var optic=tri(v.get_node(tier+"_optic"));var opal=tri(v.get_node(tier+"_opal"));var rr=[];var thick=[];var cavity=[];var invalid=0;for iz in 15:
   var y=3.24+.020*iz;for j in 16:
    var az=(j+.23+iz*.123)*TAU/16.;var outer=r(optic,y,.30,.015,az);var inner=r(optic,y,.015,.30,az);var cue=r(opal,y,.30,.015,az)
    if is_finite(outer)and is_finite(inner)and is_finite(cue):thick.append(outer-inner);cavity.append(inner-cue);rr.append([iz,j,outer,inner,cue]);
    else:invalid+=1
  result[tier]={"genuine_radial_cross_sections":rr.size(),"invalid":invalid,"measured_outer_wall_mm_range":[thick.min(),thick.max()],"real_air_gap_to_separate_opal_core_mm_range":[cavity.min(),cavity.max()],"raw_mm_count":rr};if invalid>0 or thick.min()<.25 or cavity.min()<2.:good=false
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Isolated physical truth for the optical comparison; shape unchanged from accepted bracket repair. The opal silhouette actually exists, with air between it and a closed shell. This alone does not prove players can see the layers.","all_good":good,"engine":Engine.get_version_info().string,"measurements":result},"  ")+"\n");f.close();print("TWO_REAL_OPTICAL_WALLS ",good," ",result.Near.measured_outer_wall_mm_range," ",result.Near.real_air_gap_to_separate_opal_core_mm_range," ",result.Far.measured_outer_wall_mm_range," ",result.Far.real_air_gap_to_separate_opal_core_mm_range);v.free();quit(0 if good else 3)
