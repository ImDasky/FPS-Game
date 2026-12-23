extends Node3D
# Detached local receiving example. No map zone, networking, real acoustics or global game override.
const SUM_BUS: StringName = &"Map001Ambience"
const OUT_BUS: StringName = &"Map001Outdoor"
const IN_BUS: StringName = &"Map001Interior"
const HUM_BUS: StringName = &"Map001Utility"
var active=false
var weights=Vector2(1.0,0.0)
func ensure_bus(n:StringName,send:StringName)->int:
 var i=AudioServer.get_bus_index(n)
 if i<0:
  AudioServer.add_bus();i=AudioServer.bus_count-1;AudioServer.set_bus_name(i,n);AudioServer.set_bus_send(i,send)
 return i
func _ready():
 ensure_bus(SUM_BUS,&"Master");ensure_bus(OUT_BUS,SUM_BUS);ensure_bus(IN_BUS,SUM_BUS);ensure_bus(HUM_BUS,SUM_BUS)
 $Hum.bus=HUM_BUS;$Outdoor.bus=OUT_BUS;$Interior.bus=IN_BUS
 set_zone(0.)
func set_zone(interior:float):
 var w=clampf(interior,0.,1.);weights=Vector2(1.-w,w)
 for p in [[OUT_BUS,weights.x],[IN_BUS,weights.y]]:
  var i=AudioServer.get_bus_index(p[0]);AudioServer.set_bus_mute(i,p[1]<=0.);AudioServer.set_bus_volume_db(i,linear_to_db(maxf(.00001,p[1])))
func activate_local(owned:bool,interior:float)->bool:
 if not owned:return false
 set_zone(interior)
 if active:return true
 $Listener.make_current();$Hum.play();$Outdoor.play();$Interior.play();active=true
 return true
func shutdown():
 $Hum.stop();$Outdoor.stop();$Interior.stop();active=false;$Listener.clear_current()
