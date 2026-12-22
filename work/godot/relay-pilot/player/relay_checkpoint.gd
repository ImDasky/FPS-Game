extends RefCounted
## Stateless placement for a prior-validated Relay checkpoint. There is no network
## or input ownership here: call only for the player that this simulation owns.

const MARKER_TOLERANCE := 0.0001

## Place one existing Relay player at a world-space, unit-scale, upright feet
## transform. Run in a physics callback instead of that player's usual step.
## This does not choose a slot, test spacing or validate level occupancy.
## Invalid inputs return false before changing anything.
static func apply(player: CharacterBody3D, feet_world: Transform3D) -> bool:
	if not Engine.is_in_physics_frame() or not is_instance_valid(player) or not player.is_inside_tree():
		return false
	var head := player.get_node_or_null("Head") as Node3D
	if head == null or not _valid_marker(feet_world):
		return false

	player.global_transform = feet_world
	head.rotation = Vector3.ZERO
	player.velocity = Vector3.ZERO

	# Godot remembers the previous slide/platform even when global_transform is set.
	# Refresh contacts at the new point without carrying the previous platform.
	var floor_layers := player.platform_floor_layers
	var wall_layers := player.platform_wall_layers
	var on_leave := player.platform_on_leave
	player.platform_floor_layers = 0
	player.platform_wall_layers = 0
	player.platform_on_leave = CharacterBody3D.PLATFORM_ON_LEAVE_DO_NOTHING
	player.move_and_slide()
	player.platform_floor_layers = floor_layers
	player.platform_wall_layers = wall_layers
	player.platform_on_leave = on_leave
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	return true

static func _valid_marker(feet_world: Transform3D) -> bool:
	if not feet_world.is_finite():
		return false
	var basis := feet_world.basis
	return (
		basis.y.distance_to(Vector3.UP) <= MARKER_TOLERANCE
		and absf(basis.x.length_squared() - 1.0) <= MARKER_TOLERANCE
		and absf(basis.z.length_squared() - 1.0) <= MARKER_TOLERANCE
		and absf(basis.x.dot(basis.y)) <= MARKER_TOLERANCE
		and basis.x.cross(basis.y).distance_to(basis.z) <= MARKER_TOLERANCE
	)
