extends Resource
## Artist profile for a local, static *Filmic* Environment variant.
## Apply once to a pristine Environment source when preparing the room.
## No camera, timer, WorldEnvironment, process callback or gameplay dependencies.
@export_range(0.1, 1.0, 0.001) var lift_ev: float = 0.5849625
const PRIVATE_MARK: StringName = &"_urban001_dim_interior_pair"
func variant_of(base: Environment, strength: float = 1.0) -> Environment:
	if base == null or base.has_meta(PRIVATE_MARK): return null
	if base.tonemap_mode != Environment.TONE_MAPPER_FILMIC: return null
	if not is_finite(strength) or strength < 0.0 or strength > 1.0: return null
	if not is_finite(lift_ev) or lift_ev < 0.1 or lift_ev > 1.0: return null
	# Godot clamps effective Filmic white to at least one internally; a lower
	# stored value would not be the actual reference, so don't silently use it.
	if not is_finite(base.tonemap_exposure) or not is_finite(base.tonemap_white) or base.tonemap_exposure <= 0.0 or base.tonemap_white < 1.0: return null
	var factor := pow(2.0, lift_ev * strength)
	if not is_finite(base.tonemap_exposure * factor) or not is_finite(base.tonemap_white * factor): return null
	var output: Environment = base.duplicate(false) as Environment
	if output == null: return null
	output.tonemap_exposure = base.tonemap_exposure * factor
	output.tonemap_white = base.tonemap_white * factor
	# Keep the receiver-light value that reaches white exactly where it was.
	# Reversibility / blending: always make fresh variants from the same base.
	output.set_meta(PRIVATE_MARK, true)
	return output
