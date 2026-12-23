extends SceneTree
## Make the real Godot PackedScene from exact local visual GLBs. No game scene or extra modules.
const DIR := "res://map001/architecture/A-WALL-001/"
const ASSET := "A-WALL-001"
const LOD := 18.0
const BOX := AABB(Vector3(0,0,-.25),Vector3(4,3,.25))
func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var wall:=Node3D.new()
	wall.name="A_WALL_001"
	root.add_child(wall)
	wall.set_meta("map001_visual_asset","A-WALL-001")
	wall.set_meta("collision_scope","Static solid-bay proxy; only independent art prefab/isolated proof")
	for j:int in range(2):
		var suffix: String = "Near" if j==0 else "Far"
		var model:=load(DIR+ASSET+"-"+suffix+".glb") as PackedScene
		if not model:
			printerr("missing visual GLB")
			quit(2)
			return
		var o:=model.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
		o.name=suffix
		wall.add_child(o)
		o.owner=wall
		wall.set_editable_instance(o,true)
		var M:=o.find_children("*","MeshInstance3D",true,false)
		if M.size()!=3:
			printerr("wrong exact visual group")
			quit(2)
			return
		for child:Node in M:
			var g:=child as MeshInstance3D
			g.custom_aabb=BOX
			g.visibility_range_begin=0.0 if j==0 else LOD
			g.visibility_range_end=LOD if j==0 else 0.0
			g.visibility_range_begin_margin=0.0
			g.visibility_range_end_margin=0.0
			g.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			# Inherited editable children are serialized as property overrides, not duplicate geometry.
	var solid:=StaticBody3D.new()
	solid.name="StaticSolidWall"
	solid.collision_layer=1
	solid.collision_mask=0
	wall.add_child(solid)
	solid.owner=wall
	var c:=CollisionShape3D.new()
	c.name="NominalMasonryEnvelope"
	solid.add_child(c)
	c.owner=wall
	var box:=BoxShape3D.new()
	box.size=BOX.size
	c.position=BOX.get_center()
	c.shape=box
	var scene:=PackedScene.new()
	var k:=scene.pack(wall)
	var out:=ResourceSaver.save(scene,DIR+ASSET+".tscn")
	if k!=OK or out!=OK:
		printerr("failed prefab ",k," ",out)
		quit(2)
		return
	print("A-WALL-001 prefab wrote with two imported visual groups and one separate BoxShape3D")
	quit(0)
