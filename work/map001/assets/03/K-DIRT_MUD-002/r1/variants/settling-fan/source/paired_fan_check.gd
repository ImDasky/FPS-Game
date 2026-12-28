extends "res://original.gd"
func go()->void:
 var p:PackedScene=load("res://r11/PF_URB_Ashdown_GardenGrade.tscn");var q:PackedScene=load("res://other/deposit/PF_URB_Ashdown_GardenGrade.tscn");var old=p.instantiate();var revised=q.instantiate();root.add_child(old);root.add_child(revised)
 var reference=JSON.parse_string(FileAccess.get_file_as_string("res://reference.json"))
 ck("same asset slot & two distinct actual native materials",old.get_meta("asset_id")==revised.get_meta("asset_id") and old.get_node("Near").material_override!=revised.get_node("Near").material_override)
 var mat0=old.get_node("Near").material_override;var mat1=revised.get_node("Near").material_override;var oldimg=mat0.albedo_texture.get_image();var newimg=mat1.albedo_texture.get_image()
 var clusters={"filling":0,"untouched":0};var count_color={"filling":0,"untouched":0}
 for s in reference.stations:
  var x=s[0];var t=s[1];var group=s[4];var uv=Vector2i(clampi(floori(x/570.*1167),0,1166),clampi(floori(t/970.*1986),0,1985));var c0:Color=oldimg.get_pixelv(uv);var c1:Color=newimg.get_pixelv(uv)
  var diff=maxf(absf(c0.r-c1.r),maxf(absf(c0.g-c1.g),absf(c0.b-c1.b)));clusters[group]+=1
  if (group=="untouched" and diff<.003) or (group=="filling" and diff>.012):count_color[group]+=1
 ck("exposed real base remains byte-equivalent at almost all outside source UV samples",count_color.untouched>.98*clusters.untouched)
 ck("genuinely buried material at actual high deposited native photo sites",count_color.filling>.88*clusters.filling)
 for tier in ["Near","Far","Distant"]:
  var a=field(old.get_node(tier).mesh);var b=field(revised.get_node(tier).mesh);var dpos=[];var unchanged=[];var errsum=0.;var neg=0.;var N=0
  for s in reference.stations:
   var z0=height(a[0],a[1],s[0],s[1]);var z1=height(b[0],b[1],s[0],s[1]);var actual=z1-z0;var truth=s[3]-s[2]
   if s[4]=="filling":dpos.append(actual);errsum+=abs(actual-truth);neg+=abs(truth);N+=1
   else:unchanged.append(abs(actual))
  dpos.sort();unchanged.sort();var pmed=dpos[floori(.5*dpos.size())];var remain=unchanged[floori(.95*unchanged.size())]
  ck(tier+" deep fissures actually filled, not solely recolored",pmed>2. and errsum<neg*(.22 if tier=="Near" else (.49 if tier=="Far" else .78)))
  ck(tier+" unused original fringe geometrically unchanged to that tier's working tolerance",remain<(.63 if tier=="Near" else (1.75 if tier=="Far" else 3.8)))
  measure[tier]={"deep_fill_probes":N,"median_true_deposited_mm":pmed,"outside_p95_difference_mm":remain,"mean_absolute_delta_error_mm":errsum/N,"wrong_texture_only_error_mm_per_point":neg/N}
 measure["actual_texture_coverage_probes"]={"by_group":clusters,"observed_as_expected":count_color}
 var failed=[];for k in checks:
  if not checks[k]:failed.append(k)
 var f=FileAccess.open("res://paired-result.json",FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"Ashdown original versus R2 sediment fan, genuine native fields not flat photos","checks":checks,"passed":checks.size()-failed.size(),"total":checks.size(),"failed":failed,"measurements":measure},"  ")+"\n");f.close();print("ASHDOWN_FAN_PAIR ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 2)
