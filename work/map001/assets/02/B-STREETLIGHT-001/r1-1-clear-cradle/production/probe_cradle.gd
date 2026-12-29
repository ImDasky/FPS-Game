extends SceneTree
const U="res://Map001/Props/B-STREETLIGHT-001/"
func rr(a,r,h):return Vector3(r*cos(a),h,r*sin(a))
func tri(m):
 var q=m.mesh.get_faces();var s=PackedVector3Array();s.resize(q.size());for j in q.size():s[j]=q[j]*1000.
 var tree=TriangleMesh.new();tree.create_from_faces(s);return tree
func radial(t,a,y,rs,re):
 var h=t.intersect_segment(rr(a,rs,y)*1000.,rr(a,re,y)*1000.);return NAN if h.is_empty() else Vector2(h.position.x,h.position.z).length()
func _initialize():call_deferred("go")
func go():
 var v=load(U+"PF_ThornmerePassageStreetLight.tscn").instantiate();root.add_child(v);var data={};var good=true
 for k in ["Near","Far"]:
  var e=tri(v.get_node(k+"_enamel"));var o=tri(v.get_node(k+"_optic"));var result=[];var diff=[];var invalid=0
  for j in 3:
   var a=(.14+j)*TAU/3.
   for i in 33:
    var y=3.215+i*.010;var io=radial(o,a,y,.300,.055);var yi=radial(e,a,y,.060,.270);var yo=radial(e,a,y,.270,.060);
    if not is_finite(io) or not is_finite(yi) or not is_finite(yo):invalid+=1;continue
    var gap=yi-io;diff.append(gap);result.append([j,i,y,yi,io,yo,gap]);
  var negative=0;for x in diff:if x<0:negative+=1
  data[k]={"stations":result.size(),"rays_failed":invalid,"inner_support_minus_outer_globe_mm_range":[diff.min(),diff.max()],"actual_negative_overlaps":negative,"data_support_inner_globe_outer_support_outer_gap":result};if invalid>0 or diff.min()<=1.0:good=false
 var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);out.store_string(JSON.stringify({"asset":"B-STREETLIGHT-001","design_question":"Does the true inward side of each external support physically clear the ribbed outer globe, not merely make its endpoint? Bounds from real imported native near/far triangles sampled through bearing of each actual rib arm.","native":Engine.get_version_info().string,"measured":data,"all_clear_minimum_1mm":good},"  ")+"\n");out.close();print("ACTUAL_CRADLE_CLEAR: ",good," ",data.Near.inner_support_minus_outer_globe_mm_range," ",data.Near.actual_negative_overlaps," ",data.Far.inner_support_minus_outer_globe_mm_range," ",data.Far.actual_negative_overlaps);v.free();quit()
