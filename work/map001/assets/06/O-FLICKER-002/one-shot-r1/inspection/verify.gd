extends SceneTree
var n=0;var failed=[]
func ck(t:bool, name:String):
 n+=1
 if not t:failed.append(name)
func eq(a,b):return absf(a-b)<.0000021
func _initialize():call_deferred("inspect")
func inspect():
 var pref=OS.get_environment("SAG_PATH");var scene=load(pref+"/inspection/real_service_return.tscn")
 if scene==null:quit(1);return
 var stage=scene.instantiate();root.add_child(stage);await process_frame
 var c=stage.controller;var scope=stage.practical;var lamp=stage.light;var op=stage.optics
 var profile=c.profile;var base=lamp.light_energy;var m=op[0].material_override;var oe=m.emission_energy_multiplier
 var mask=lamp.light_cull_mask;var back=stage.get_node("ActualServiceRecess/LogbookWall/Near/ClosedBack");var outside=stage.get_node("ActualServiceRecess/LogbookWall/Near/FrontBoard");var fill=stage.get_node("ActualServiceRecess/BenchFill")
 var receiver_bit=1<<11;var neutral=fill.light_energy;var color=lamp.light_color
 ck(lamp is AreaLight3D and mask==receiver_bit and back.layers&mask and not outside.layers&mask,"actual previously bound linear source on original shelf and real reported wall classes")
 ck(not c.active and not c.is_processing() and not c.reduced_effects and eq(base,.56) and eq(oe,.46) and m==op[1].material_override,"silent unarmed default and authentic native shared opal")
 ck(eq(profile.duration_s(),18.65) and profile.is_valid(),"native static profile opens and lasts finite 18.65 seconds")
 var csc=c.scene_file_path;var alt=load(csc).instantiate();scope.add_child(alt)
 ck(not c.start_on(scope,fill,op) and not c.start_on(scope,lamp,[]) and not c.start_on(scope,lamp,[op[0],op[0]]) and not c.start_on(scope,lamp,[back]),"wrong light, empty, duplicate or foreign mesh decline with no edits")
 ck(not c.start_on(scope,lamp,[scope.get_node("Near/01_PowderCarcass")]),"incompatible/nonemissive original material refused")
 c.set_reduced_effects(true);ck(not c.start_on(scope,lamp,op) and op[0].material_override==m and eq(lamp.light_energy,base),"reduced-effects is static before a start");c.set_reduced_effects(false)
 var malformed=profile.duplicate(true);malformed.relative_output=PackedFloat32Array([1.,.9,1.]);c.profile=malformed;ck(not c.start_on(scope,lamp,op),"array mismatch reject")
 malformed=profile.duplicate(true);var vals=malformed.relative_output.duplicate();vals[2]=.3;malformed.relative_output=vals;c.profile=malformed;ck(not c.start_on(scope,lamp,op),"oversized dip rejected")
 malformed=profile.duplicate(true);var times=malformed.seconds.duplicate();times[1]=.25;malformed.seconds=times;c.profile=malformed;ck(not c.start_on(scope,lamp,op),"sub-second step refused")
 malformed=profile.duplicate(true);malformed.lens_lag_s=NAN;c.profile=malformed;ck(not c.start_on(scope,lamp,op),"NaN lag refused")
 c.profile=profile
 # Another actual instance uses the identical immutable opal but must not dim until explicitly targeted.
 var detached=load(scope.scene_file_path).instantiate();stage.add_child(detached);var neighbor=detached.get_node("BiasedShelfWash");var no=detached.get_node("Near/04_OpalPrism")
 ck(no.material_override==m and eq(neighbor.light_energy,base),"second native instance really shares material before event")
 ck(c.start_on(scope,lamp,op) and not alt.start_on(scope,lamp,op) and c.active and c.is_processing(),"local owner acquired and competing writer rejected")
 var snapshot_ok=c.profile_snapshot!=profile;ck(snapshot_ok and c.current_mats[0]!=m and c.current_mats[1]!=m and c.current_mats[0]!=c.current_mats[1],"separately owned Near/Far cloned optics and pinned profile")
 var wave=[];var low=2.;var lo2=2.;var min_at=0.;var omin_at=0.;var maximum=0.;var max_slope=0.;var prev=base;var seen_coast=false;var checkpoints={}
 for i in range(1,1201):
  c.advance(1./60.);var t=float(i)/60.;var a=lamp.light_energy/base;var b=op[0].material_override.emission_energy_multiplier/oe
  if a<low:low=a;min_at=t
  if b<lo2:lo2=b;omin_at=t
  maximum=max(maximum,a);max_slope=max(max_slope,abs(lamp.light_energy-prev)/base*60.);prev=lamp.light_energy
  if i%15==0 or i in [222,261,1119,1120]:wave.append([t,a,b])
  if i in [1,120,222,261,474,636,1119,1120,1200]:checkpoints[str(i)]=[t,a,b,c.active]
  if i==1119 or i==1120:seen_coast=seen_coast or not c.active
  if i%120==0:ck(eq(op[0].material_override.emission_energy_multiplier,op[1].material_override.emission_energy_multiplier) and no.material_override==m and eq(neighbor.light_energy,base) and eq(fill.light_energy,neutral) and lamp.light_color==color and lamp.light_cull_mask==mask,"two target optics track but neighbor/fill/color/cull unchanged "+str(i))
 ck(seen_coast and not c.active and not c.is_processing() and c.last_finish=="complete" and op[0].material_override==m and op[1].material_override==m and eq(lamp.light_energy,base),"automatic finite complete, exact resource restored, no replay")
 ck(absf(low-.916)<.000004 and absf(lo2-.94288)<.000004 and absf(min_at-3.7)<.05 and absf(omin_at-4.35)<.06 and eq(maximum,1.) and max_slope<.07,"1200 actual native ticks: bounded asymmetric sag and delayed smaller lens response")
 ck(eq(profile.relative_output[2],.916) and eq(profile.lens_fraction,.68) and eq(m.emission_energy_multiplier,oe),"static shared profile/source stayed unchanged throughout")
 ck(c.start_on(scope,lamp,op),"restart finite event explicitly");c.advance(3.7);var a37=lamp.light_energy/base;var o37=op[0].material_override.emission_energy_multiplier/oe;ck(absf(a37-low)<.000005 and absf(o37-wave[0][2])>.001,"hitch/seek to 3.7 seconds reproduces native minimum")
 c.set_reduced_effects(true);ck(not c.active and op[0].material_override==m and eq(lamp.light_energy,base) and c.last_finish=="reduced_effects","switch reduced at minimum immediately releases static baseline");c.set_reduced_effects(false)
 c.start_on(scope,lamp,op);c.advance(4.1);lamp.light_energy=.731; c.advance(.01)
 ck(not c.active and c.last_finish=="foreign_light_change" and eq(lamp.light_energy,.731) and op[0].material_override==m,"foreign energy value preserved, unaffected optics released");lamp.light_energy=base
 c.start_on(scope,lamp,op);c.advance(4.1);var foreign=m.duplicate();foreign.emission_energy_multiplier=.37;op[0].material_override=foreign;c.advance(.01)
 ck(not c.active and op[0].material_override==foreign and op[1].material_override==m and eq(lamp.light_energy,base),"foreign assigned resource not clobbered");op[0].material_override=m
 c.start_on(scope,lamp,op);c.advance(4.1);var changed=op[0].material_override;changed.emission_energy_multiplier=.38;c.advance(.01)
 ck(not c.active and op[0].material_override==changed and eq(changed.emission_energy_multiplier,.38) and op[1].material_override==m,"foreign in-place gain preserved");op[0].material_override=m
 c.start_on(scope,lamp,op);c.advance(4.1);var different=op[1].material_override;different.roughness=.77;c.finish_to_static()
 ck(op[1].material_override==different and eq(different.roughness,.77) and eq(different.emission_energy_multiplier,oe) and op[0].material_override==m,"foreign unrelated roughness on clone survives, our gain restored");op[1].material_override=m
 for v in [-1.,NAN,INF]:
  ck(c.start_on(scope,lamp,op),"fresh after invalid/foreign release");c.advance(v);ck(not c.active and eq(lamp.light_energy,base) and op[0].material_override==m and c.last_finish=="invalid_time","invalid clock restores baseline")
 c.start_on(scope,lamp,op);c.advance(43.);ck(not c.active and eq(lamp.light_energy,base) and eq(m.emission_energy_multiplier,oe),"43s frame jump ends without repeating or overshoot")
 c.start_on(scope,lamp,op);c.advance(2.1);c.free();ck(op[0].material_override==m and eq(lamp.light_energy,base) and alt.start_on(scope,lamp,op),"runtime removal cleans locks, next valid local owner can acquire");alt.finish_to_static()
 var d={"asset":"O-FLICKER-002","engine":Engine.get_version_info().string,"checks":n,"failed":failed,"native_1200ticks_over_s":20,"native_source_min_ratio":low,"native_optic_min_ratio":lo2,"source_min_time_s":min_at,"optic_min_time_s":omin_at,"max_source_relative_slope_per_s":max_slope,"native_area_source_and_opal_base":[base,oe],"static_neighbor":[neighbor.light_energy,no.material_override.emission_energy_multiplier],"real_native_scope_inside_outside":[back.layers,outside.layers,mask],"captured_temporal_rows_t_src_optic":wave,"checkpoints":checkpoints,"gpu_frames":false,"status":"PASS_NATIVE_ONE_SHOT" if failed.is_empty() else "FAIL"}
 var f=FileAccess.open(OS.get_environment("SAG_EVIDENCE"),FileAccess.WRITE);f.store_string(JSON.stringify(d,"  ")+"\n");f.close();print("SAG_NATIVE ",n," ",failed);stage.free();quit(0 if failed.is_empty() else 1)
