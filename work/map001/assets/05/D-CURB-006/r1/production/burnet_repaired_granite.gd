@tool
extends Node3D
## Map001 fictional straight curb with independently removable partial-height granite corner repair.
const OLD:=[preload("OldWorkedGranite-Near.obj"),preload("OldWorkedGranite-Far.obj")]
const INSERT:=[preload("CroppedDutchman-Near.obj"),preload("CroppedDutchman-Far.obj")]
const BEDS:=[preload("SeatedJoints-Near.obj"),preload("SeatedJoints-Far.obj")]
const STONE:=preload("MAT_URB_BurnetGraniteFinite.tres")
const MORTAR:=preload("res://MAT_URB_Curb_Joint.tres")
@export var include_insert:=true
@export var owns_collision:=true
@export var insert_lift_m:=0.
const ORIGINAL_CURB:=preload("res://D-CURB-001.tscn")
static var proxy:ConvexPolygonShape3D
func exact_original_walk_grade()->ConvexPolygonShape3D:
    if proxy:return proxy
    var st:=ORIGINAL_CURB.get_state()
    for j in st.get_node_count():
        if not str(st.get_node_path(j)).ends_with("CurbBody/GradeProfile"):continue
        for k in st.get_node_property_count(j):
            if st.get_node_property_name(j,k)==&"shape":
                proxy=st.get_node_property_value(j,k) as ConvexPolygonShape3D;return proxy
    push_error("Cannot substitute a flat toe for the original convex curb interface");return null
func setpart(root_:Node3D,which:String,source:Mesh,mat:Material,tier:int,lift:float=0.)->void:
    var n:=MeshInstance3D.new();n.name=which;n.mesh=source;n.material_override=mat;n.position.y=lift;n.visibility_range_begin=0. if tier==0 else 16.;n.visibility_range_end=16. if tier==0 else 88.;root_.add_child(n)
func _ready()->void:
    for i:int in 2:
        var tier:=Node3D.new();tier.name="Near" if i==0 else "Far";add_child(tier)
        setpart(tier,"OriginalGranite",OLD[i],STONE,i);setpart(tier,"SeamsAndActualMortarSeat",BEDS[i],MORTAR,i)
        if include_insert:setpart(tier,"IndividuallyCroppedInsert",INSERT[i],STONE,i,insert_lift_m)
    if owns_collision:
        var b:=StaticBody3D.new();b.collision_layer=1;b.collision_mask=0;b.name="OriginalCurbWalkGrade";add_child(b)
        var sh:=exact_original_walk_grade();if not sh:return
        var c:=CollisionShape3D.new();c.name="CurbBoundsNotMicroFracture";c.shape=sh;b.add_child(c)
