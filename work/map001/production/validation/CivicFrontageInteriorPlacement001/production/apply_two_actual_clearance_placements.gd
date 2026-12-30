extends Node3D
## Three original detached instance transforms only: keep the two physically
## matching quarter-civic surrounds as one paired assembly. No actual receiver,
## original source mesh, collision shape, material, architecture or game change.
func _ready()->void:
 var bin=get_node("ExistingFrontage/Context/Bin") as Node3D
 assert(bin.position.is_equal_approx(Vector3(1.73,.1,-3.24)))
 bin.position=Vector3(1.73,.1,-3.6)
 for n in ["Marshfold0","Marshfold1"]:
  var part=get_node("ExistingFrontage/Street/"+n) as Node3D
  assert(part.position.is_equal_approx(Vector3(.82,.099,-1.)))
  part.position=Vector3(.82,.099,1.)
