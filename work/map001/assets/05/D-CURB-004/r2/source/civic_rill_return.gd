@tool
extends Node3D
## D-CURB-004: original dressed-limestone shallow dogleg with blind heel recess.
## Meters, Y up, travel toward -Z. Near/far are authored meshes, not a shader effect.
@export var stone_material:Material
@export var bed_material:Material
# Inspection-only control: set to zero to remove the blind cut, without moving the camera.
@export_range(0.,1.) var recess_weight:=1.
static var surface_cache:Dictionary={}
var st:SurfaceTool
const CHIP:Array[Vector4]=[Vector4(.58,.048,.0035,.2),Vector4(1.38,.033,.0027,.73),Vector4(2.85,.060,.0042,.4),Vector4(3.62,.041,.0028,.81)]
const BED:Array[Vector2]=[Vector2(0,-.15),Vector2(0,0),Vector2(.007,0),Vector2(.007,.069),Vector2(.029,.093),Vector2(.20,.093),Vector2(.20,-.15)]
const RING:Array[Vector2]=[Vector2(0,-.15),Vector2(0,0),Vector2(0,.014),Vector2(0,.018),Vector2(0,.022),Vector2(0,.027),Vector2(0,.036),Vector2(0,.043),Vector2(0,.048),Vector2(0,.052),Vector2(0,.059),Vector2(0,.066),Vector2(.001,.076),Vector2(.006,.087),Vector2(.015,.095),Vector2(.027,.100),Vector2(.182,.100),Vector2(.20,.100),Vector2(.20,-.15),Vector2(.049,.100)]
func _ready()->void:
    if stone_material==null or bed_material==null:
        push_error("D-CURB-004 requires both pinned shared limestone and bed materials");return
    var key:=[stone_material.get_rid(),bed_material.get_rid(),recess_weight]
    if not surface_cache.has(key):surface_cache[key]=[build(true),build(false)]
    for tier in 2:
        var m:=MeshInstance3D.new();m.name="Near" if tier==0 else "Far"
        m.mesh=surface_cache[key][tier]
        m.visibility_range_begin=0. if tier==0 else 16.;m.visibility_range_end=16. if tier==0 else 95.
        m.visibility_range_begin_margin=0. if tier==0 else .5;m.visibility_range_end_margin=.5 if tier==0 else 0.
        add_child(m)
func centre(t:float)->float:
    var a:=clampf((t-.25)/3.5,0.,1.);return .5*a*a*a*(a*(6.*a-15.)+10.)
func slope(t:float)->float:
    var a:=clampf((t-.25)/3.5,0.,1.);return (.5/3.5)*30.*a*a*(a-1.)*(a-1.)
func world(t:float,q:Vector2)->Vector3:
    var curve:=slope(t);var inv:=1./sqrt(1.+curve*curve)
    return Vector3(centre(t)+q.x*inv,q.y,-t+q.x*curve*inv)
func brow(t:float)->float:
    # Blind elongated inlet carving cut into one curb block. Not a drain opening.
    # Flat cheeks in the middle; shallow ellipses ease the terminal points.
    var w:=smoothstep(2.235,2.326,t)*(1.-smoothstep(2.687,2.794,t))
    return w*(.0175+.0016*smoothstep(2.37,2.62,t))*recess_weight
func shape(t:float,j:int,bed:bool)->Vector2:
    if bed:return BED[j]
    var q:=RING[j]
    if j>=2 and j<=10:
        var cross:=smoothstep(.014,.027,q.y)*(1.-smoothstep(.041,.052,q.y))
        q.x+=brow(t)*cross
    if j>=12 and j<=15:
        var chip:=0.
        for p in CHIP:
            var a:= (t-p.x)/p.y
            if absf(a)<1.:
                var bell:=pow(1.-a*a,2.);var skew:=1.+p.w*a*.62
                chip+=p.z*bell*skew
        var u:=[.31,1.,.72,.17]
        q.x+=chip*float(u[j-12]);q.y-=chip*.62*float(u[j-12])
    return q
func uv(t:float,q:Vector2,n:Vector3,role:int,stripe:int,cap:bool)->Vector2:
    if role==1:
        var v:=world(t,q)
        if absf(n.y)>=maxf(absf(n.x),absf(n.z)):return Vector2(v.x,-v.z)/1.4
        if absf(n.x)>=absf(n.z):return Vector2(-v.z,v.y)/1.4
        return Vector2(v.x,v.y)/1.4
    var u:=clampf(t-stripe,0.,1.)
    var ordinate:=q.x if absf(n.y)>=maxf(absf(n.x),absf(n.z)) else .10+q.y*(1. if q.y>=0 else 2./3.)
    if cap:u=.15+clampf(q.x,0.,.2)*.8;ordinate=.10+q.y*(1. if q.y>=0 else 2./3.)
    return Vector2(u,.25*stripe+25./1024.+clampf(ordinate,0.,.2))
func vert(p:Vector3,q:Vector2,t:float,n:Vector3,role:int,stripe:int,cap:bool)->void:
    st.set_normal(n);st.set_uv(uv(t,q,n,role,stripe,cap));st.add_vertex(p)
func tri(t0:float,q0:Vector2,t1:float,q1:Vector2,t2:float,q2:Vector2,outward:Vector3,role:int,stripe:int,cap:bool)->void:
    var a:=world(t0,q0);var b:=world(t1,q1);var c:=world(t2,q2)
    var cr:=(b-a).cross(c-a)
    if cr.length_squared()<1e-21:return
    if cr.dot(outward)>0.:
        var n:=cr.normalized();vert(a,q0,t0,n,role,stripe,cap);vert(c,q2,t2,n,role,stripe,cap);vert(b,q1,t1,n,role,stripe,cap)
    else:
        var n:=-cr.normalized();vert(a,q0,t0,n,role,stripe,cap);vert(b,q1,t1,n,role,stripe,cap);vert(c,q2,t2,n,role,stripe,cap)
func component(lo:float,hi:float,stripe:int,role:int,near:bool)->void:
    var is_bed:=role==1
    # Uncarved units keep only real arris corners; no invisible cut-profile bands.
    var profile:Array=range(BED.size()) if is_bed else ([0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,19,16,17,18] if stripe==2 else [0,11,12,13,14,15,19,16,17,18])
    var rings:=profile.size()
    var steps:=1 if is_bed else (27 if near else 7)
    var ts:Array[float]=[]
    for i in steps+1:ts.append(lerpf(lo,hi,float(i)/steps))
    if not is_bed:
        # Lock the outer sweep, both cheek returns and grade datums independent of LOD.
        for t:float in [.25,.5,.75,1.25,1.5,1.75,2.235,2.266,2.30,2.326,2.37,2.56,2.62,2.687,2.72,2.76,2.794,3.25,3.5,3.75]:
            if t>lo+.0004 and t<hi-.0004 and not ts.has(t):ts.append(t)
        if near:
            for c in CHIP:
                for k:float in [-1.,-.58,-.24,0.,.33,.66,1.]:
                    var s:=c.x+c.y*k
                    if s>lo and s<hi and not ts.has(s):ts.append(s)
    ts.sort()
    var filtered:Array[float]=[]
    for s in ts:
        if filtered.is_empty() or s-filtered[-1]>.00008:filtered.append(s)
    ts=filtered
    for i in range(ts.size()-1):
        var a:=ts[i];var b:=ts[i+1];var mid:=(a+b)*.5
        for j in rings:
            var k:=(j+1)%rings;var qa:=shape(a,profile[j],is_bed);var qb:=shape(a,profile[k],is_bed);var qc:=shape(b,profile[k],is_bed);var qd:=shape(b,profile[j],is_bed)
            var qdiff:=(qb+qc-qa-qd)*.5
            var norm:=Vector3(-qdiff.y,qdiff.x,-qdiff.y*slope(mid))
            tri(a,qa,a,qb,b,qc,norm,role,stripe,false);tri(a,qa,b,qc,b,qd,norm,role,stripe,false)
    for end_i in 2:
        var e:=lo if end_i==0 else hi
        var pts:=PackedVector2Array()
        for j in rings:pts.append(shape(e,profile[j],is_bed))
        var ids:=Geometry2D.triangulate_polygon(pts)
        var n:=Vector3(-slope(e),0.,1.).normalized()*(1. if end_i==0 else -1.)
        for i in range(0,ids.size(),3):tri(e,pts[ids[i]],e,pts[ids[i+1]],e,pts[ids[i+2]],n,role,stripe,true)
func build(near:bool)->ArrayMesh:
    var m:=ArrayMesh.new()
    for role in 2:
        st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(stone_material if role==0 else bed_material)
        if role==0:
            for i in 4:component(i+.003,i+.997,i,role,near)
        else:
            for i in 5:component(maxf(0.,i-.003),minf(4.,i+.003),mini(i,3),role,near)
        st.index();st.generate_tangents();st.optimize_indices_for_cache();st.commit(m)
    m.resource_name="SM_URB_RillReturn_004_Near" if near else "SM_URB_RillReturn_004_Far"
    return m
