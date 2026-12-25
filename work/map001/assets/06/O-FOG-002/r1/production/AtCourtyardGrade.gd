extends RefCounted
# Reuse O-FOG-001/production/ApplyFogToCopy.gd rather than duplicating its
# property whitelist. Don't hardcode the target game's directory hierarchy.
# The base's grade is an explicit world +Y coordinate, not the camera height.
static func variant_at_grade(base: Environment, profile: Environment, world_grade_y: float, existing_fog_copy_helper: Script, enabled: bool = true) -> Environment:
	if base == null or profile == null or existing_fog_copy_helper == null or not is_finite(world_grade_y):
		return null
	if profile.fog_mode != Environment.FOG_MODE_DEPTH or profile.fog_height_density <= 0.0:
		return null
	if not existing_fog_copy_helper.has_method("variant_of"):
		return null
	var variant: Environment = existing_fog_copy_helper.call("variant_of", base, profile, enabled) as Environment
	if variant == null or variant == base or variant == profile:
		return null
	variant.fog_height = profile.fog_height + world_grade_y
	return variant
