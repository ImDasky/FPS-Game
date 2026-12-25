extends RefCounted
# Default refusal prevents silently discarding a LIVE existing grade. All writes
# are limited to a private clone. Neither host nor source LUT is edited.
static func variant_of(base: Environment, lut: GradientTexture1D, allow_replace_active_grade: bool = false) -> Environment:
	if base == null or lut == null or lut.gradient == null or lut.width < 32:
		return null
	if base.adjustment_enabled and base.adjustment_color_correction != null and not allow_replace_active_grade:
		return null
	var variant: Environment = base.duplicate() as Environment
	if not base.adjustment_enabled:
		# Do not accidentally turn old DORMANT exposure-like B/C/S settings on
		# while enabling only this grade. The original resource keeps its values.
		variant.adjustment_brightness = 1.0
		variant.adjustment_contrast = 1.0
		variant.adjustment_saturation = 1.0
	variant.adjustment_color_correction = lut
	variant.adjustment_enabled = true
	return variant
