extends Resource
# Dimensionless art envelope for one fictional indoor service practical, not real equipment.
@export var seconds:PackedFloat32Array = PackedFloat32Array([0.0,1.4,3.7,7.9,10.6,15.8,18.0])
@export var relative_output:PackedFloat32Array = PackedFloat32Array([1.0,0.990,0.916,0.935,0.928,0.992,1.0])
@export_range(0.,1.5,0.05) var lens_lag_s:float=.65
@export_range(.2,.85,.01) var lens_fraction:float=.68
func is_valid()->bool:
 if seconds.size()!=relative_output.size() or seconds.size()<4 or seconds.size()>14:return false
 if not is_finite(lens_lag_s) or lens_lag_s<0. or lens_lag_s>1.5 or not is_finite(lens_fraction) or lens_fraction<.20 or lens_fraction>.85:return false
 if not is_equal_approx(seconds[0],0.) or not is_equal_approx(relative_output[0],1.) or not is_equal_approx(relative_output[-1],1.) or seconds[-1]<8 or seconds[-1]>40:return false
 var low=1.
 for j in seconds.size():
  if not is_finite(seconds[j]) or not is_finite(relative_output[j]) or relative_output[j]<.89 or relative_output[j]>1.:return false
  low=min(low,relative_output[j])
  if j>0:
   var duration=seconds[j]-seconds[j-1]
   if duration<1.0:return false
   # Smootherstep's maximum slope is 1.875. Reject a jump that would turn the gentle sag into rapid flashing.
   if 1.875*abs(relative_output[j]-relative_output[j-1])/duration>.075:return false
 return low<=.97
func duration_s()->float:return seconds[-1]+lens_lag_s
func source_factor(t:float)->float:
 if t<=0. or t>=seconds[-1]:return 1.
 for j in range(1,seconds.size()):
  if t<=seconds[j]:
   var x=clampf((t-seconds[j-1])/(seconds[j]-seconds[j-1]),0.,1.)
   var u=x*x*x*(x*(6.*x-15.)+10.)
   return lerpf(relative_output[j-1],relative_output[j],u)
 return 1.
func optic_factor(t:float)->float:return 1.0-lens_fraction*(1.0-source_factor(maxf(0.,t-lens_lag_s)))
