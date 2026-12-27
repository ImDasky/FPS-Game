extends RefCounted
## Analytic field in the native profile. Independent CPU/native-data convention: world metres, native +Y.
const DEFAULT_RADII=Vector3(8.,3.1,10.0)
const TINT=Color(.64,.675,.70)
const DEFAULT_EXTINCTION=.0105
const DEFAULT_MAX_ALPHA=.19
const CULL_BEGIN=44.
const CULL_END=60.
static func primitive(u:float)->float:
 return u*(1.+u*u*(-2./3.+.2*u*u))
static func optical_interval(origin:Vector3,direction:Vector3,limit:float,transform:Transform3D)->Array:
 if direction.length_squared()<1e-12 or limit<=0.:return [0.,0.,0.]
 var inverse=transform.affine_inverse()
 var q0=inverse*origin
 var v=inverse.basis*direction.normalized()
 var A=v.dot(v)
 var mid=-q0.dot(v)/A
 var closest=q0+v*mid
 var R2=1.-closest.dot(closest)
 if R2<=0.:return [0.,0.,0.]
 var wid=sqrt(R2/A)
 var t0=maxf(mid-wid,0.)
 var t1=minf(mid+wid,limit)
 if t1<=t0:return [0.,0.,0.]
 var u0=clampf((t0-mid)/wid,-1.,1.)
 var u1=clampf((t1-mid)/wid,-1.,1.)
 return [t0,t1,maxf(0.,R2*R2*wid*(primitive(u1)-primitive(u0)))]
static func cull_weight(d:float,begin:float=CULL_BEGIN,end:float=CULL_END)->float:
 var u=clampf((d-begin)/(end-begin),0.,1.)
 return 1.-u*u*(3.-2.*u)
static func alpha(origin:Vector3,direction:Vector3,limit:float,transform:Transform3D,ext:float=DEFAULT_EXTINCTION,cap:float=DEFAULT_MAX_ALPHA,factor:float=1.)->float:
 var k=clampf(ext,0.,.020)*clampf(factor,0.,1.)
 return minf(1.-exp(-k*optical_interval(origin,direction,limit,transform)[2]),clampf(cap,0.,.24))*cull_weight(origin.distance_to(transform.origin))
