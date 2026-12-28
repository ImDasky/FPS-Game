extends "res://original_tests.gd"
func go()->void:
 var args:=OS.get_cmdline_user_args();var anchor:String=args[0];var save:String=args[1]
 var old:PackedScene=load(anchor+"/clean-course/production/PF_URB_Oriel_FourStoneFacadeCourse.tscn")
 var now:PackedScene=load(anchor+"/corner-cleave/production/PF_URB_Oriel_CornerCleaveCourse.tscn")
 var i=old.instantiate();var j=now.instantiate();root.add_child(i);root.add_child(j)
 ck("both true scenes resolved",i.get_meta("asset_id")=="K-STONE-003" and j.get_meta("asset_id")=="K-STONE-003")
 var ma=i.get_node("FirstSocket/Near").material_override;var mb=j.get_node("FirstSocket/Near").material_override
 ck("intentionally no altered finish: native same resource reference and all three actual PBR map identity",ma==mb and ma.albedo_texture==mb.albedo_texture and ma.normal_texture==mb.normal_texture and ma.roughness_texture==mb.roughness_texture)
 ck("whole B instance reuses exact scene and off-main four-stone placement",i.get_node("StaggeredSocket").scene_file_path==j.get_node("StaggeredSocket").scene_file_path and i.get_node("StaggeredSocket").transform==j.get_node("StaggeredSocket").transform)
 for tier in ["Near","Far","Distant"]:
  var F=geom(i.get_node("FirstSocket/"+tier).mesh);var G=geom(j.get_node("FirstSocket/"+tier).mesh);var m=bins(F);var n=bins(G)
  var over_mm:=0.;var saved_same:=0;var removed:=0;var max_remove:=0.;var max_noop:=0.;var support:=0;var counter:=0;var count:=0
  for a in 43:
   var x:=418.03+a*2.16
   for b in 37:
    var y:=161.11+b*2.06;var before:=top(F,m,x,y);var after:=top(G,n,x,y)
    var z1:=15.+.145*(511.-x)+.206*(237.-y);var z2:=16.+.208*(511.-x)+.111*(237.-y);var expected:=minf(before,minf(z1,z2));var delta:=before-after
    if before>14. and after>13.:
     count+=1;max_remove=maxf(max_remove,delta);over_mm=maxf(over_mm,absf(expected-after))
     if delta>.15:removed+=1
     if absf(before-after)<.002:saved_same+=1
     if before-expected>.25 and delta>.249:counter+=1
  for a in 22:
   for b in 14:
    var x:=13.+35.65*a;var y:=6.7+15.0*b
    if x>376. and x<514. and y>117.:continue
    var oldz:=top(F,m,x,y);var newz:=top(G,n,x,y)
    if oldz>14 and newz>14:
     support+=1;max_noop=maxf(max_noop,absf(oldz-newz))
  ck(tier+" real before/after + two plane intersections agree in all 1591 rays",count==1591 and over_mm<.018 and removed>78 and max_remove>4.)
  ck(tier+" broad uncut section and separate second short original stay identical",saved_same>650 and support>230 and max_noop<.002)
  ck(tier+" old uncut front fails precise chip-depth control",counter>75)
  ck(tier+" same source back aperture and distinct new triangle data",F.size()!=G.size() and top(G,n,514.,225.)< -99900.)
  measure[tier]={"corner_grid_actual_samples":count,"geometric_removed_over_0_15mm":removed,"true_max_depth_removed_mm":max_remove,"clip_plane_max_match_error_mm":over_mm,"inside_grid_unchanged":saved_same,"untouched_other_surface_samples":support,"largest_untouched_change_mm":max_noop,"no_new_chip_wrong_old_mesh_rejected":counter}
 var bad=[];for key in tests:
  if not tests[key]:bad.append(key)
 var output={"asset":"K-STONE-003 same-slot R1.2 two-plane fracture of A long top-right only, no new PBR/texture","engine":Engine.get_version_info().string,"native_data_not_gpu":true,"checks":tests,"passed":tests.size()-bad.size(),"total":tests.size(),"failed":bad,"measurements":measure}
 var f=FileAccess.open(save,FileAccess.WRITE);f.store_string(JSON.stringify(output,"  ")+"\n");f.close();print("ORIEL_R12_CORNER ",output.passed,"/",output.total,": ",bad);quit(0 if bad.is_empty()else 2)
