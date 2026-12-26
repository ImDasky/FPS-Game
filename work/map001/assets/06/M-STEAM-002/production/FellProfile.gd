extends Resource
## Original decorative frost-air wisps. All dimensions are local game metres.
@export_range(0.03, 0.24, 0.005) var max_opacity:float=0.165
@export_range(0.5, 2.0, 0.02) var drift_scale:float=1.0
@export_range(0.5, 1.5, 0.02) var tempo:float=1.0
@export_range(2, 15, 0.25) var near_distance:float=7.0
@export_range(8, 30, 0.25) var end_distance:float=14.0
@export_range(0.15, 1.5, 0.05) var hysteresis:float=0.70
@export var local_socket_a:Vector3=Vector3(.084,.001,.03865)
@export var local_socket_b:Vector3=Vector3(-.084,.001,-.04154)
@export var daylight_tint:Color=Color(.83,.872,.88,1)
func valid()->bool:
 return is_finite(max_opacity) and max_opacity>=.03 and max_opacity<=.24 and drift_scale>=.5 and drift_scale<=2 and tempo>=.5 and tempo<=1.5 and near_distance>=2 and end_distance>near_distance+2*hysteresis and hysteresis>=.15 and local_socket_a.is_finite() and local_socket_b.is_finite() and local_socket_a.distance_to(local_socket_b)>.03
