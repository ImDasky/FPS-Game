extends RefCounted
## CPU-side instrument for inspection of the native shader. No runtime callback or fake GPU proof.
static func density(q:Vector3)->float:
	if absf(q.x)>1 or absf(q.y)>1 or absf(q.z)>1:return 0.0
	var a:=1.0-pow(absf(q.x),4); var b:=1.0-pow(absf(q.z),4)
	var lift:=q.y+.16*q.x-.12*q.z+.085*pow(q.x+.3*q.z,2)
	return a*a*b*b*smoothstep(-1.0,-.73,q.y)*(1.0-smoothstep(-.61,.82,lift))
static func optical(origin:Vector3, direction:Vector3, hit_m:float, field:Transform3D, sigma:float, cap:float, fade:Vector2, fine_samples:int=0)->float:
	if hit_m<=0 or direction.length_squared()<1e-12:return 0.0
	var ti:=field.affine_inverse()
	var p:=ti*origin
	var v:=ti.basis*direction.normalized()
	var near_t:=0.0
	var far_t:=hit_m
	for i in range(3):
		if absf(v[i])<.0000001:
			if absf(p[i])>1:return 0.0
		else:
			var a:float=(-1.0-p[i])/v[i]
			var b:float=(1.0-p[i])/v[i]
			near_t=maxf(near_t,minf(a,b)); far_t=minf(far_t,maxf(a,b))
	if far_t<=near_t:return 0.0
	var integral:=0.0
	if fine_samples>0:
		var w:=(far_t-near_t)/float(fine_samples)
		for i in range(fine_samples):
			integral+=density(p+v*(near_t+(i+.5)*w))*w
	else:
		var w:=(far_t-near_t)*.25
		for i in range(4):
			var t:=near_t+(i+.5)*w
			integral+=(density(p+v*(t-w*.288675134595))+density(p+v*(t+w*.288675134595)))*.5*w
	var distant:=1.0-smoothstep(fade.x,fade.y,origin.distance_to(field.origin))
	return minf(cap,1.0-exp(-sigma*integral))*distant
