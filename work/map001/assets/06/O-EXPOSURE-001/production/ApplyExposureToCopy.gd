extends RefCounted
# Static exposure profile only. Leaves the host's tonemapper, white point,
# adjustments, fog, light settings, camera attributes and original intact.
static func variant_of(base:Environment,preset:Environment)->Environment:
	if base==null or preset==null:
		return null
	var variant:Environment=base.duplicate() as Environment
	variant.tonemap_exposure=preset.tonemap_exposure
	return variant
