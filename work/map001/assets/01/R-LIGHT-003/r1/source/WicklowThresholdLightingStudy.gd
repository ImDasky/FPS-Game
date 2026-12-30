extends RefCounted
## Detached validation/preview only. Never apply to live game or author new O asset.
const PROFILE={"asset":"R-LIGHT-003","revision":"R1","name":"Wicklow entry threshold neutral daylight bounce study","classification":"Preproduction study only, no production O lighting asset, no live map or gameplay edits. Actual source camera render CPU approximation, GL Compatibility live graphical gate held.","profiles":{"baseline":{"existing_practical_energy":0.78,"existing_practical_color":[1,0.8,0.64],"added_local_art_fill":false},"underfilled_negative":{"existing_practical_energy":0.18,"existing_practical_color":[1,0.8,0.64],"added_local_art_fill":false},"balanced_candidate":{"existing_practical_energy":0.94,"existing_practical_color":[1,0.9,0.78],"added_local_art_fill":true,"fill":{"position_m":[1.12,2.42,-1.64],"light_energy":0.23,"light_color":[0.9,0.94,1.0],"omni_range_m":3.25,"attenuation":1.4,"shadow_enabled":true}}},"original_fixture":"res://PF_WicklowStreetRoom_008.tscn","preserve_original_direct_sun_and_environment_exposure":true,"controlled_cameras":["Detached exact prior 1.62m source doorway camera geometry with horizontal 27mm equivalent at 5:3 raster","Actual original native InsideEye camera source transform and FOV"],"cpu_approximation_note":"Original source material geometry renderer, native settings drive relative point power and color. CPU Cycles physical point power scale 32W/.78 native property value established only as a visual source comparison convention. Omni range/attenuation and native tone response not modeled as exact Godot."}
func vec(a):return Vector3(a[0],a[1],a[2])
func col(a):return Color(a[0],a[1],a[2],1.)
func apply_to_detached_room(room:Node3D,mode:String):
 if not PROFILE.profiles.has(mode):return null
 if not room.has_meta("detached_lighting_study") or room.get_meta("detached_lighting_study")!=true:return null
 var p=room.get_node("PracticalRoomBounce") as OmniLight3D
 if not p:return null
 var cfg=PROFILE.profiles[mode]
 p.light_energy=cfg.existing_practical_energy
 p.light_color=col(cfg.existing_practical_color)
 if cfg.added_local_art_fill:
  var x=OmniLight3D.new();x.name="DetachedStudySoftThresholdFill";x.position=vec(cfg.fill.position_m)
  x.light_energy=cfg.fill.light_energy;x.light_color=col(cfg.fill.light_color)
  x.omni_range=cfg.fill.omni_range_m;x.omni_attenuation=cfg.fill.attenuation;x.shadow_enabled=cfg.fill.shadow_enabled
  room.add_child(x)
 return p
