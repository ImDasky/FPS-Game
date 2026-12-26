extends SceneTree
var tests=0;var miss=[]
func ck(t:bool,label:String):tests+=1;if not t:miss.append(label)
func lum(c:Color)->float:var l=c.srgb_to_linear();return .2126*l.r+.7152*l.g+.0722*l.b
func rgb(c:Color)->Array:return [c.r,c.g,c.b]
func _initialize():call_deferred("go")
func go():
	var prefix=OS.get_environment("DRIFT_HOME")
	var kit=load(prefix+"/06/O-ILIGHT-005/production/O-ILIGHT-005.tscn")
	var effect=load(prefix+"/06/O-FLICKER-003/production/PF_URB_Local_ServiceWhite_003.tscn")
	var old_res=load(prefix+"/06/O-FLICKER-002/production/PF_URB_Local_ServiceReturn_002.tscn")
	var mug_res=load(prefix+"/02/Rook/C-PLATE_CUP_BOTTLE-001.tscn")
	if kit==null or effect==null or old_res==null or mug_res==null:push_error("Exact source package required");quit(2);return
	var stage=Node3D.new();root.add_child(stage)
	var fixture=kit.instantiate();stage.add_child(fixture);fixture.position=Vector3(.68,1.42,-.16)
	var by=kit.instantiate();stage.add_child(by);by.position=Vector3(-.71,1.42,-.16)
	var l:AreaLight3D=fixture.get_node("BiasedShelfWash");var other_l=by.get_node("BiasedShelfWash")
	var a=fixture.get_node("Near/04_OpalPrism");var b=fixture.get_node("Far/04_OpalPrism")
	var by_a=by.get_node("Near/04_OpalPrism");var by_color=other_l.light_color
	var orig_l=l.light_color;var orig_me=a.material_override;var orig_em=orig_me.emission
	var target=mug_res.instantiate();stage.add_child(target);target.position=Vector3(.68,1.18,-.14)
	var t=target.get_node("Near");var tf=target.get_node("Far");var tint=t.material_override
	var ctrl=effect.instantiate();fixture.add_child(ctrl)
	var old=old_res.instantiate();fixture.add_child(old)
	ck(not ctrl.active and not ctrl.is_processing() and l.light_cull_mask==0,"clean start no automatic event; actual shelf remains unbound")
	ck(not ctrl.begin(fixture,l,[a,b]),"does not start an invisible unbound zero-mask source")
	var bindtool=load(prefix+"/06/O-ILIGHT-005/production/ScopeShelfWash.gd")
	t.layers=1<<9;tf.layers=1<<9
	var binding=bindtool.bind(l,10,[t,tf],[by_a])
	ck(not binding.is_empty() and l.light_cull_mask==(1<<9),"exact existing receiving helper scopes the source to real near/far mug geometry")
	ck(t.mesh.get_aabb().size.y>.08 and t.mesh.get_aabb().size.y<.09 and t.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==7328,"actual 7,328-triangle ceramic subject")
	ck(not ctrl.begin(null,l,[a]) and not ctrl.begin(fixture,other_l,[a]) and not ctrl.begin(fixture,l,[]) and not ctrl.begin(fixture,l,[a,a]) and not ctrl.begin(fixture,l,[by_a]),"rejects null, outside, empty, duplicate, wrong-owner region")
	var profile=ctrl.profile
	ck(profile.valid() and is_equal_approx(profile.duration(),32.) and profile.phase(0)==0 and profile.phase(14)==1 and profile.phase(17)==1 and profile.phase(32)==0,"single 14s ease / 3s hold / 15s return")
	var last=-1.;var previous_phase=-1.;var toward=true;var home=true;var range_ok=true;var no_pulse=true
	for k in range(3201):
		var s=k*.01;var f=profile.phase(s)
		if k and s<=14.0 and f<last-1e-8:toward=false
		if k and s>=17.0 and f>last+1e-8:home=false
		if f<0. or f>1.:range_ok=false
		if k and abs(f-last)>.00137:no_pulse=false
		last=f
	ck(toward and home and range_ok and no_pulse,"all 3,201 independent chronological phase samples bounded, monotone on each side, no abrupt changes")
	var inactive_mat=orig_me
	ck(ctrl.begin(fixture,l,[a,b]),"opt-in actual lamp and both source lens tiers")
	ck(not old.start_on(fixture,l,[a,b]) and not ctrl.begin(fixture,l,[a,b]),"older dip and second drift fail while owned")
	ck(a.material_override!=orig_me and b.material_override!=orig_me and a.material_override!=b.material_override and by_a.material_override==orig_me,"private original emissive duplicates; neighbor does not change")
	var stable_power=l.light_energy;var stable_lux=orig_me.emission_energy_multiplier
	var samples=[];var Y=lum(orig_l);var Ye=lum(orig_em);var max_y=0.;var max_ye=0.;var max_lev=0.;var max_step=0.;var lc=orig_l;var peak_rgb=[];var peak_lens=[];var unchanged_energy=true;var unchanged_other=true;var active_frames=0;var finish_frame=-1
	for n in range(1,1981):
		await process_frame
		var e:Color=a.material_override.emission
		var v:Color=l.light_color
		max_y=maxf(max_y,absf(lum(v)-Y));max_ye=maxf(max_ye,absf(lum(e)-Ye))
		if ctrl.active:active_frames+=1
		elif finish_frame<0:finish_frame=n
		if n%30==0:samples.append({"t":n/60.0,"source":rgb(v),"lens":rgb(e),"source_power":l.light_energy,"lens_power":a.material_override.emission_energy_multiplier})
		max_step=maxf(max_step,maxf(absf(v.r-lc.r),maxf(absf(v.g-lc.g),absf(v.b-lc.b))));lc=v
		if n==930:peak_rgb=rgb(v);peak_lens=rgb(e)
		if not is_equal_approx(l.light_energy,stable_power) or not is_equal_approx(a.material_override.emission_energy_multiplier,stable_lux) or l.light_cull_mask!=1<<9:unchanged_energy=false
		if other_l.light_color!=by_color or orig_me.emission!=orig_em or by_a.material_override!=orig_me or t.material_override!=tint or not b.material_override.emission.is_equal_approx(e):unchanged_other=false
	ck(unchanged_energy and unchanged_other,"all 1,980 native process frames keep light power, material energy, cull scope, neighbor, original and mug intact")
	ck(max_y<.000005 and max_ye<.000005,"actual native-color readback retains linear-sRGB relative luminance at every frame for lamp and material")
	ck(peak_rgb.size()==3 and peak_rgb[0]<orig_l.r-.035 and peak_rgb[2]>orig_l.b+.05 and peak_lens[0]<orig_em.r-.02 and peak_lens[2]>orig_em.b+.04,"nontrivial slow warm-to-cool shift reached, both geometry and source")
	ck(max_step<.00035 and max_step>0.00005,"no binary switching or single-frame peak")
	ck(active_frames>=1918 and active_frames<=1923 and finish_frame>=1919 and finish_frame<=1924,"true 60-fps SceneTree dispatch finishes once in 32 seconds")
	ck(ctrl.last_finish=="complete" and not ctrl.active and not ctrl.is_processing() and l.light_color==orig_l and a.material_override==orig_me and b.material_override==orig_me,"source and exact shared material pointers restored; no ongoing frame process")
	ck(old.start_on(fixture,l,[a,b]) and not ctrl.begin(fixture,l,[a,b]),"already-active previous power-dip excludes the new drift, reverse direction")
	old.finish_to_static()
	ck(ctrl.begin(fixture,l,[a,b]),"can start afresh after older ownership")
	ctrl.advance(11);ctrl.set_reduced_effects(true)
	ck(not ctrl.active and ctrl.last_finish=="reduced" and not ctrl.begin(fixture,l,[a,b]) and l.light_color==orig_l and a.material_override==orig_me,"reduce-mode immediately restores exact static look and suppresses restarts")
	ctrl.set_reduced_effects(false)
	ck(ctrl.begin(fixture,l,[a,b]),"normal mode is opt in again")
	ctrl.advance(7);var foreign=Color(.74,.91,.82,1);l.light_color=foreign;ctrl.advance(.016)
	ck(not ctrl.active and ctrl.last_finish=="foreign_light" and l.light_color==foreign and a.material_override==orig_me,"foreign color not clobbered on teardown")
	l.light_color=orig_l;ctrl.begin(fixture,l,[a,b]);ctrl.advance(12)
	var outside=a.material_override;a.material_override.roughness=.239;ctrl.finish()
	ck(a.material_override==outside and is_equal_approx(outside.roughness,.239) and outside.emission.is_equal_approx(orig_em) and b.material_override==orig_me,"preserve independently edited private roughness while restoring only owned color")
	a.material_override=orig_me
	ctrl.begin(fixture,l,[a,b]);ctrl.advance(6);var external=orig_me.duplicate();external.emission=Color(.11,.92,.74);a.material_override=external
	ctrl.advance(.016);ck(not ctrl.active and ctrl.last_finish=="foreign_optic" and a.material_override==external and l.light_color==orig_l,"external material replacement never reverted")
	a.material_override=orig_me
	ctrl.begin(fixture,l,[a,b]);ctrl.advance(NAN);ck(not ctrl.active and ctrl.last_finish=="invalid_time","nonfinite elapsed input restores stable fixture")
	ctrl.begin(fixture,l,[a,b]);ctrl.advance(15);fixture.remove_child(ctrl);ck(a.material_override==orig_me and l.light_color==orig_l and not ctrl.active,"leaving tree restores unless overridden");ctrl.free()
	ck(bindtool.restore(binding) and l.light_cull_mask==0,"unrelated receiving scope can then restore itself")
	var result={"id":"O-FLICKER-003","revision":"R1","checks":tests,"failures":miss,"engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"scope":"Headless actual Godot SceneTree on real O-ILIGHT-005 shelf and fitted Rook mug with 1,980 dispatched fixed-60 frames; not wall-clock profiling or rendered light.","samples_on_actual_light_and_both_lens_materials":samples,"actual_frames_active":active_frames,"actual_first_finished_frame":finish_frame,"max_actual_lamp_Y_delta":max_y,"max_actual_lens_Y_delta":max_ye,"max_abs_per_frame_source_srgb_delta":max_step,"source_start_end":rgb(orig_l),"source_plateau":peak_rgb,"optic_start_end":rgb(orig_em),"optic_plateau":peak_lens,"actual_source_energy_constant":stable_power,"actual_lens_energy_constant":stable_lux,"exact_pilot_map_changed":false}
	var f=FileAccess.open(OS.get_environment("DRIFT_EVIDENCE"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("SOREL ",tests," ",miss," active ",active_frames," before ",finish_frame," delta ",max_step);stage.free();quit(0 if miss.is_empty() else 1)
