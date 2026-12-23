extends Node3D
## Solid original art with off-by-default collision for detached shop review only.

@onready var detail: Node3D = get_node("ChunkArt").find_child("DetailLOD0",true,false) as Node3D
@onready var reduced: Node3D = get_node("ChunkArt").find_child("ReducedLOD1",true,false) as Node3D
@onready var proxy: StaticBody3D = get_node("PrivateArtProbe")
var lod := 0
var private_probe := false

func _ready() -> void:
    if detail==null or reduced==null:
        push_error("F-CONCRETE-001 packed visual levels did not resolve.")
        return
    set_review_mesh_lod(0)

func set_review_mesh_lod(level: int) -> bool:
    if (level!=0 and level!=1) or detail==null or reduced==null:
        return false
    lod=level
    detail.visible=level==0
    reduced.visible=level==1
    return true

func set_private_probe_enabled(enabled: bool) -> void:
    # No external or ordinary collision layer is ever enabled.
    private_probe=enabled
    proxy.collision_layer=16 if enabled else 0
    proxy.collision_mask=0
