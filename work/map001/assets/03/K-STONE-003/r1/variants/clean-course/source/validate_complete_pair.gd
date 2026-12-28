extends "res://validate_A.gd"
func go()->void:
 var a:=OS.get_cmdline_user_args()
 var p:PackedScene=load(a[0]+"/PF_URB_Oriel_FourStoneFacadeCourse.tscn")
 var out=p.instantiate();root.add_child(out);var host=out.get_node("FirstSocket");var other=out.get_node("StaggeredSocket")
 ck("single material inventory entry",out.get_meta("asset_id")=="K-STONE-003")
 ck("two real sockets registered",host is Node3D and other is Node3D and is_equal_approx(other.transform.basis.determinant(),1.0) and other.transform.origin.is_equal_approx(Vector3(1.60,.24,0)))
 var ma=host.get_node("Near").material_override;var mb=other.get_node("Near").material_override;var diff:=0
 for k in ["albedo_texture","normal_texture","roughness_texture"]:
  if ma[k]!=mb[k]:diff+=1
 ck("two genuinely independently bound finishes, no reused material bitmap references",diff==3)
 for key in ["Near","Far","Distant"]:
  var A=host.get_node(key);var B=other.get_node(key);var ta=geom(A.mesh);var tb=geom(B.mesh);var ia=bins(ta);var ib=bins(tb)
  var quiet:=0;var edge:=0;var decoy:=0;var delta:Array=[]
  for j in 23:
   var y:=9.+9.92*j
   for x in [514.,800.,1086.]:
    for u in [-2.55,-1.,0.,1.,2.55]:
     var wx:float=x+u;var z1:=top(ta,ia,wx,y);var z2:=top(tb,ib,1600.-wx,240.-y)
     if maxf(z1,z2)<-99900:quiet+=1
    for u in [-4.8,4.8]:
     var wx:float=x+u;var z1:=top(ta,ia,wx,y);var z2:=top(tb,ib,1600.-wx,240.-y)
     if maxf(z1,z2)>18.:edge+=1
   # A duplicate untranslated 0.8m mesh would place its center seam here. Actual B must instead be continuous.
   if top(tb,ib,1600.-1314.,240.-y)>18.:decoy+=1
   for i in 28:
    var xx:=18.+27.6*i
    var za:=top(ta,ia,xx,y);var zb:=top(tb,ib,xx,y)
    if za>19 and zb>19:delta.append(absf(za-zb))
  delta.sort();var rms_=0.;for d in delta:rms_+=d*d
  rms_=sqrt(rms_/delta.size());var p90:float=delta[floori(.90*(delta.size()-1))]
  ck(key+" actually empty mounting joints at all 3 registered locations",quiet==345 and edge==138)
  ck(key+" rejected wrong duplicated-joint location at 23 of 23 heights",decoy==23)
  ck(key+" four-stone source relief is not one copied height field",delta.size()>580 and rms_>.85 and p90>1.3 and A.mesh.resource_path!=B.mesh.resource_path)
  measure[key]={"3_joint_open_rays":quiet,"edge_contacts":edge,"rejected_repeated_location":decoy,"independent_depth_pairs":delta.size(),"different_quarry_relief_rms_mm":rms_,"different_quarry_relief_p90_mm":p90}
 var ff=FileAccess.open(a[1],FileAccess.WRITE);var failures=[];for n in tests:
  if not tests[n]:failures.append(n)
 var doc={"basis":"Actual Godot imported three LODs of both distinct sandstone meshes. Closed geometry, separate holes, wrong-position controls. No new asset count and no native GPU claim.","engine":Engine.get_version_info().string,"checks":tests,"passed":tests.size()-failures.size(),"total":tests.size(),"failed":failures,"measurements":measure}
 ff.store_string(JSON.stringify(doc,"  ")+"\n");ff.close();print("ORIEL_FOUR_REAL_STONES ",doc.passed,"/",doc.total,": ",failures);quit(0 if failures.is_empty()else 2)
