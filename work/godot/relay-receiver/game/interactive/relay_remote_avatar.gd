extends Node3D
## Readable diagnostic bodies, not finished character art. Spectator replicas have no colliders.
var slot := -1
var style := ""
var cloth: StandardMaterial3D

func build(index:int) -> void:
	slot=index
	style="coral" if index==0 else "teal"
	cloth=StandardMaterial3D.new()
	cloth.albedo_color=Color("#cc552d") if index==0 else Color("#247b8d")
	cloth.roughness=0.82
	var neutral:=StandardMaterial3D.new();neutral.albedo_color=Color("#42484b");neutral.roughness=0.85
	var trim:=StandardMaterial3D.new();trim.albedo_color=Color("#ddd4b5");trim.roughness=0.72
	var head:=SphereMesh.new();head.radius=.16;head.height=.32;head.radial_segments=20;head.rings=12
	_place("Head",head,neutral,Vector3(0,1.52,0),Vector3.ONE)
	var torso:=CapsuleMesh.new();torso.radius=.24;torso.height=.76;torso.radial_segments=24;torso.rings=10
	_place("Jacket",torso,cloth,Vector3(0,1.04,0),Vector3(1,.98,.78))
	for side in [-1,1]:
		var arm:=CapsuleMesh.new();arm.radius=.08;arm.height=.47;arm.radial_segments=12;arm.rings=6
		_place("Sleeve"+str(side),arm,cloth,Vector3(side*.245,1.03,.005),Vector3.ONE)
		var leg:=CapsuleMesh.new();leg.radius=.097;leg.height=.8;leg.radial_segments=12;leg.rings=6
		_place("Leg"+str(side),leg,neutral,Vector3(side*.12,.4,0),Vector3.ONE)
	var band:=BoxMesh.new();band.size=Vector3(.38,.06,.31)
	_place("IDBand",band,trim,Vector3(0,1.05,0),Vector3.ONE)
	if index==1:
		_place("SecondBand",band,trim,Vector3(0,.955,0),Vector3.ONE)

func _place(label:String, mesh:Mesh, mat:Material, at:Vector3, size_scale:Vector3) -> void:
	var item:=MeshInstance3D.new();item.name=label;item.mesh=mesh;item.material_override=mat
	item.position=at;item.scale=size_scale;add_child(item)
