extends RefCounted
# Opt-in material/atmosphere support only. This helper never mutates an existing
# Environment, Camera, game or WorldEnvironment. It returns an independent clone.
const FOG_KEYS: Array[String] = [
	"fog_mode","fog_light_color","fog_light_energy","fog_sun_scatter","fog_density",
	"fog_aerial_perspective","fog_sky_affect","fog_height","fog_height_density",
	"fog_depth_begin","fog_depth_end","fog_depth_curve"
]
static func variant_of(base:Environment,preset:Environment,enabled:bool=true)->Environment:
	if base==null or preset==null:
		return null
	var variant:Environment=base.duplicate() as Environment
	for key in FOG_KEYS:
		variant.set(key,preset.get(key))
	variant.fog_enabled=enabled and preset.fog_enabled
	return variant
