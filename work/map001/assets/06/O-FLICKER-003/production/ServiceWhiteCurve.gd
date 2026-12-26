extends Resource
## Single authored, monotonic-out / hold / monotonic-home color excursion.
## Does not change power, repeat, flash or imply a real-world equipment design.
@export_range(8.,25.,.1) var to_cool_s:float=14.
@export_range(1.,8.,.1) var hold_s:float=3.
@export_range(8.,25.,.1) var to_original_s:float=15.
@export_range(.02,.20,.001) var transfer_red_linear:float=.115
@export_range(.02,.19,.001) var transfer_blue_linear:float=.145
func valid()->bool:
	return is_finite(to_cool_s) and is_finite(hold_s) and is_finite(to_original_s) and is_finite(transfer_red_linear) and is_finite(transfer_blue_linear) and to_cool_s>=8. and to_cool_s<=25. and hold_s>=1. and hold_s<=8. and to_original_s>=8. and to_original_s<=25. and transfer_red_linear>=.02 and transfer_red_linear<=.2 and transfer_blue_linear>=.02 and transfer_blue_linear<=.19
func duration()->float:return to_cool_s+hold_s+to_original_s
func smoother(t:float)->float:
	t=clampf(t,0.,1.);return t*t*t*(t*(6.*t-15.)+10.)
func phase(seconds:float)->float:
	if seconds<=0 or seconds>=duration():return 0.
	if seconds<to_cool_s:return smoother(seconds/to_cool_s)
	if seconds<to_cool_s+hold_s:return 1.
	return 1.-smoother((seconds-to_cool_s-hold_s)/to_original_s)
func linear_shift(base:Color)->Vector3:
	# Offset rather than tint-to-blue interpolation: preserve linear sRGB
	# relative luminance. Gamut is limited along one shared vector, not clipped.
	var a:=base.srgb_to_linear()
	var dv:=Vector3(-transfer_red_linear, (.2126*transfer_red_linear-.0722*transfer_blue_linear)/.7152, transfer_blue_linear)
	var gain:=1.
	for i in 3:
		if dv[i]>0.:gain=minf(gain,(1.-a[i])/dv[i])
		elif dv[i]<0.:gain=minf(gain,a[i]/-dv[i])
	return dv*clampf(gain,0.,1.)
func sample_rgb(base:Color,weight:float)->Color:
	if weight<=0.:return base
	var a:=base.srgb_to_linear();var v:=linear_shift(base)*clampf(weight,0.,1.)
	return Color(a.r+v.x,a.g+v.y,a.b+v.z,base.a).linear_to_srgb()
