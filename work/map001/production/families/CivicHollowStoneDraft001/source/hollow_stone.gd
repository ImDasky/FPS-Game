extends "res://civic-layered-stone-drafts/layered_stone_family.gd"
## Original inert natural stone sculpture with broad irregular weather-eroded hollow. Not a fluid vessel/system.
## True macro hollow is maintained in zero-photorelief control; authentic stone-derived surface provided by exact prior helper.
const SCULPT=[Vector2(.94,.08),Vector2(.73,.70),Vector2(-.09,1.0),Vector2(-.85,.67),Vector2(-1.0,-.05),Vector2(-.72,-.69),Vector2(.16,-.96),Vector2(.84,-.62)]
func _offset()->float:return .867
func _height()->float:return .182
func _section(row:Array,j:float)->Vector3:
 var v=j*float(SCULPT.size());var i=floori(v)%SCULPT.size()
 var o=SCULPT[i].lerp(SCULPT[(i+1)%SCULPT.size()],v-floorf(v))
 var t=float(row[0])
 var r=lerpf(.73,.99,smoothstep(0.0,.33,t))-.135*smoothstep(.57,1.0,t)
 var yy=t*(_height()+.013*o.x+.007*o.y)
 return Vector3(.191*o.x*r+.006*t,yy,.161*o.y*r-.004*t)
func _actual_relief(p:Vector3)->Vector3:
 # This macro depression is physical geometry independent of assigned material or photosource detail.
 # Broad asymmetrical erosion rim stays intact. Function identically evaluated in all LODs and controls.
 var q=p
 var d=Vector2((p.x-.012)/.142,(p.z+.007)/.125)
 var t=maxf(0.0,1.0-d.length_squared())
 q.y-=.056*pow(t,1.32)*smoothstep(.105,.162,p.y)
 return super._actual_relief(q)
func _ready()->void:
 super._ready()
 # Inert game art only. Exact existing Far triangle mesh used by a static scene collider to preserve
 # actual concavity; not a convex approximation that fills the large modeled hollow.
 if has_static_game_collision:
  var m:MeshInstance3D=get_node("Far")
  var shape:CollisionShape3D=get_node("StaticRockSceneProxy").get_child(0)
  shape.shape=m.mesh.create_trimesh_shape()
