@tool
extends Node3D
## Original 1.8 x 4m decorative shopfront threshold sidewalk.
## Compatible existing origin (the .2m road-curb pocket is not duplicated).
@export var concrete:Material
@export var limestone:Material
@export var bed:Material
@export var create_walk_proxy:=true
static var cache:Dictionary={}
# Staggered large concrete panels with a visibly narrower four-piece stone edge.
const RANGES:Array[Vector2]=[Vector2(.2,1.01),Vector2(1.01,1.825),Vector2(1.825,2.)]
const ROWS:Array=[[[0.,1.02,2.42,4.]],[[0.,.62,1.92,3.23,4.]],[[0.,1.,2.,3.,4.]]]
var st:SurfaceTool
func _ready()->void:
    if concrete==null or limestone==null or bed==null:
        push_error("D-SIDEWALK-003 requires the original verified concrete, limestone and joint resources.");return
    var key:=[concrete.get_rid(),limestone.get_rid(),bed.get_rid()]
    if not cache.has(key):cache[key]=[build(true),build(false)]
    var family:Array=cache[key]
    for i in 2:
        var label:="Near" if i==0 else "Far"
        var m:=get_node_or_null(label) as MeshInstance3D
        if m==null:m=MeshInstance3D.new();m.name=label;add_child(m)
        m.mesh=family[i];m.visibility_range_begin=0. if i==0 else 16.;m.visibility_range_end=16. if i==0 else 95.;m.visibility_range_begin_margin=0. if i==0 else .5;m.visibility_range_end_margin=.5 if i==0 else 0.
    if create_walk_proxy and not has_node("WalkGrade"):
        var b:=StaticBody3D.new();b.name="WalkGrade";b.collision_layer=1;b.collision_mask=0;add_child(b)
        var c:=CollisionShape3D.new();c.name="ContinuousDetachedGrade";var box:=BoxShape3D.new();box.size=Vector3(1.8,.13,4.)
        c.shape=box;c.position=Vector3(1.1,.035,-2.);b.add_child(c)
func uv_for(p:Vector3,n:Vector3,role:int,lane:int,piece:int)->Vector2:
    # Exactly the existing 1.4m world triplanar concrete and bed sources.
    # Limestone uses the actual registered 4-band stone atlas at metric pitch.
    if role!=1:
        if absf(n.y)>=maxf(absf(n.x),absf(n.z)):return Vector2(p.x,-p.z)/1.4
        if absf(n.x)>=absf(n.z):return Vector2(-p.z,p.y)/1.4
        return Vector2(p.x,p.y)/1.4
    var stripe:=piece;var length:=clampf(-p.z-float(piece),0.,1.);var cross:=clampf(p.x-1.825,0.,.18)
    if absf(n.x)>maxf(absf(n.y),absf(n.z)):cross=clampf(.10+p.y,0.,.20)
    if absf(n.z)>maxf(absf(n.x),absf(n.y)):length=.14+clampf(p.x-1.825,0.,.2)*.8;cross=clampf(.10+p.y,0.,.2)
    return Vector2(length,.25*stripe+25./1024.+cross)
func tri(a:Vector3,b:Vector3,c:Vector3,outward:Vector3,role:int,lane:int,piece:int)->void:
    var cp:=(b-a).cross(c-a)
    if cp.length_squared()<1e-20:return
    if cp.dot(outward)>0.:
        var q:=b;b=c;c=q;cp=-cp
    var n:=-cp.normalized()
    for v:Vector3 in [a,b,c]:
        st.set_normal(n);st.set_uv(uv_for(v,n,role,lane,piece));st.add_vertex(v)
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,outward:Vector3,role:int,lane:int,piece:int)->void:
    tri(a,b,c,outward,role,lane,piece);tri(a,c,d,outward,role,lane,piece)
func boundary(a:float,b:float,c:float,d:float,steps:int)->Array[Vector2]:
    var corners:Array[Vector2]=[Vector2(a,c),Vector2(b,c),Vector2(b,d),Vector2(a,d)]
    var pts:Array[Vector2]=[]
    for i in 4:
        var aa:=corners[i];var bb:=corners[(i+1)%4]
        for k in steps:pts.append(aa.lerp(bb,float(k)/steps))
    return pts
func edge_chip(p:Vector2,rect:Vector4,lane:int,piece:int,scale:float)->float:
    # Named isolated repair-age edge bruises on a few different panels.
    # Their physical extents are local to the real edge, not a noise texture.
    var which:=(piece+lane*2)%4
    var x0:=lerpf(rect.x,rect.y,.27+.11*float(piece%3));var s0:=lerpf(rect.z,rect.w,.51-.10*float(piece%3))
    var delta:float=0.
    if which==0:delta=pow((p.x-x0)/.027,2.)+pow((p.y-rect.z)/.008,2.)
    if which==1:delta=pow((p.x-x0)/.034,2.)+pow((p.y-rect.w)/.008,2.)
    if which==2:delta=pow((p.y-s0)/.036,2.)+pow((p.x-rect.x)/.007,2.)
    if which==3:delta=pow((p.y-s0)/.028,2.)+pow((p.x-rect.y)/.008,2.)
    if absf(p.x-.2)<1e-5 or absf(p.x-2.)<1e-5:return 0.
    return (.0015+.0010*float((piece+lane)%3))*exp(-delta)*scale
func panel(a:float,b:float,c:float,d:float,lane:int,piece:int,role:int,near:bool)->void:
    var pts:=boundary(a,b,c,d,14 if near else 4);var center:=Vector2((a+b)*.5,(c+d)*.5)
    var out:Array=[];var rect:=Vector4(a,b,c,d)
    var be:=.0032 if role==1 else .0027
    # Actual eased edge silhouette: closed vertical face, two thin geometry
    # bevel strips, inner planar dressed/slab top. No puffed corner rounding.
    for k in 4:
        var row:Array[Vector3]=[]
        for p in pts:
            var x:=p.x;var z:=p.y
            var fixed:=absf(x-.2)<1e-6 or absf(x-2.)<1e-6
            var f:float=0. if k<2 else (.47 if k==2 else 1.)
            var q:=Vector2(clampf(x,a+be*f,b-be*f),clampf(z,c+be*f,d-be*f))
            if fixed:q=Vector2(x,z)
            var y:= -.03 if k==0 else (.1-be if k==1 else .10-be*.30 if k==2 else .10)
            if k>0 and fixed:y=.10
            if k>0 and not fixed:y-=edge_chip(q,rect,lane,piece,1. if k==1 else .66 if k==2 else .22)
            row.append(Vector3(q.x,y,-q.y))
        out.append(row)
    for j in 3:
        for i in pts.size():
            var k:=(i+1)%pts.size()
            var front:Vector2=((pts[i]+pts[k])*.5-center)
            var desired:=Vector3(front.x,0.,-front.y).normalized()
            if j>0:desired=(desired+Vector3.UP*.8).normalized()
            quad(out[j][i],out[j][k],out[j+1][k],out[j+1][i],desired,role,lane,piece)
    var peak:=Vector3(center.x,.1,-center.y);var bottom:=Vector3(center.x,-.03,-center.y)
    for i in pts.size():
        var k:=(i+1)%pts.size()
        tri(out[-1][i],out[-1][k],peak,Vector3.UP,role,lane,piece)
        tri(out[0][i],out[0][k],bottom,Vector3.DOWN,role,lane,piece)
func box(a:float,b:float,c:float,d:float,role:int)->void:
    var pts=[Vector3(a,-.03,-c),Vector3(b,-.03,-c),Vector3(b,-.03,-d),Vector3(a,-.03,-d),Vector3(a,.092,-c),Vector3(b,.092,-c),Vector3(b,.092,-d),Vector3(a,.092,-d)]
    for i in 4:
        var j:=(i+1)%4;var mid:Vector3=(pts[i]+pts[j])*.5-Vector3((a+b)*.5,-.03,-(c+d)*.5)
        quad(pts[i],pts[j],pts[j+4],pts[i+4],mid.normalized(),role,0,0)
    quad(pts[4],pts[5],pts[6],pts[7],Vector3.UP,role,0,0);quad(pts[0],pts[1],pts[2],pts[3],Vector3.DOWN,role,0,0)
func build(near:bool)->ArrayMesh:
    var m:=ArrayMesh.new();var mats=[concrete,limestone,bed]
    var gap:=.0035
    for role in 3:
        st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mats[role])
        for lane in 3:
            var ab:=RANGES[lane];var a:float=ab.x+(gap if lane>0 else 0.);var b:float=ab.y-(gap if lane<2 else 0.)
            var arr:Array=ROWS[lane][0]
            if role<2 and ((role==1)==(lane==2)):
                for i in range(arr.size()-1):
                    panel(a,b,arr[i]+gap,arr[i+1]-gap,lane,i,role,near)
            elif role==2:
                for z:float in arr:
                    box(a,b,maxf(0.,z-gap),minf(4.,z+gap),role)
        if role==2:
            for x:float in [1.01,1.825]:box(x-gap,x+gap,0.,4.,role)
        st.index();st.generate_tangents();st.optimize_indices_for_cache();st.commit(m)
    m.resource_name="D-SIDEWALK-003 shopfront threshold near" if near else "D-SIDEWALK-003 shopfront threshold far"
    return m
