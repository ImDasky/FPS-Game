extends Node3D
# Fictional visual-only slow dips, not real electrical guidance or photosensitivity certification.
const PERIOD=12.0
const EVENTS=[Vector3(2.5,.75,.12),Vector3(6.9,.90,.17),Vector3(10.7,.65,.09)] # center, halfwidth, amplitude
const BASE=1.25
var phase=0.0
var active=false
var reduced=false
func valid(es:Array)->bool:
 var end=0.
 for e in es:
  if not e is Vector3 or not e.is_finite():return false
  if e.y<.60 or e.z<0. or e.z>Vector3(0,0,.17).z or e.x-e.y<end or e.x+e.y>PERIOD:return false
  end=e.x+e.y
 return true
func factor(at:float)->float:
 var t=fposmod(at,PERIOD);var s=1.
 for event in EVENTS:
  var d=t-event.x
  if absf(d)<=event.y:s-=minf(event.z,.17)*(.5+.5*cos(PI*d/event.y))
 return s
func _ready():
 set_process(false);$Practical.light_energy=BASE
func start_owned(owned:bool,light:Light3D)->bool:
 if not owned or light!=$Practical or reduced or not valid(EVENTS):return false
 phase=0.;active=true;$Practical.light_energy=BASE;set_process(true);return true
func disable_effect():
 active=false;phase=0.;set_process(false);$Practical.light_energy=BASE
func reduce_effects(on:bool):
 reduced=on
 if on:disable_effect()
func _process(delta):tick(delta)
func tick(delta:float):
 if not active or reduced:return
 if not is_finite(delta) or delta<0.:disable_effect();return
 phase=fposmod(phase+delta,PERIOD);$Practical.light_energy=BASE*factor(phase)
