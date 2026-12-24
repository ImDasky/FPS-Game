@tool
extends Node3D
## Original fictional low crossing edge. P(s,x,h) shared by the two true ends,
## generated visual stone and optional detached game-foot proxy.
## Shared material resources belong to the existing D-CURB-001 receiving host;
## there is no alternate baked stone texture or hidden default material here.
@export var stone:Material
@export var bed:Material
@export var create_walk_proxy:=true
static var _cache:Dictionary={}
const FULL:Array[Vector2]=[Vector2(0,-.15),Vector2(0,.066),Vector2(.001,.076),Vector2(.006,.087),Vector2(.015,.095),Vector2(.027,.100),Vector2(.048,.100),Vector2(.075,.100),Vector2(.105,.100),Vector2(.135,.100),Vector2(.163,.100),Vector2(.182,.100),Vector2(.20,.100),Vector2(.20,-.15)]
const BED:Array[Vector2]=[Vector2(0,-.15),Vector2(0,0),Vector2(.007,0),Vector2(.007,.069),Vector2(.029,.093),Vector2(.20,.093),Vector2(.20,-.15)]
const WOUNDS:Array[Vector3]=[Vector3(.39,.056,.0027),Vector3(1.16,.034,.002),Vector3(2.73,.063,.0042),Vector3(3.44,.05,.0027)]
var st:SurfaceTool

func top(s:float)->float:
    # Deliberate shallow central landing; both ends keep the full .100m datum.
    return .100-.075*smoothstep(.24,1.52,s)*(1.-smoothstep(2.48,3.76,s))
func origin_x(s:float)->float:
    return .021*pow(sin(PI*s/4.),2)
func across(s:float)->Vector3:
    return Vector3.RIGHT
func along(s:float)->Vector3:
    var x:=across(s);return Vector3(x.z,0,-x.x)
func place(s:float,x:float,h:float)->Vector3:
    # The exposed shoulder bows *within* the fixed 0.2m envelope.
    # Both outside edges stay seated; no proposed fixture fills a made-up gap.
    var k:=clampf(x/.2,0.,1.)
    return Vector3(x+origin_x(s)*(4.*k*(1.-k)),h,-s)
func point(s:float,p:Vector2,idx:int,isbed:bool,chip:bool)->Vector2:
    var q:=p;var k:=0.
    if chip and not isbed and idx in [2,3,4]:
        for c in WOUNDS:
            if absf(s-c.x)<c.y:k+=.5*(1.+cos(PI*(s-c.x)/c.y))*c.z
        q.x+=k*(1. if idx==3 else .54);q.y-=k*(1. if idx==3 else .42)
    if q.y>0.:q.y*=lerpf(top(s),.10,smoothstep(.033,.182,q.x))/.10
    return q
func uv_for(s:float,p:Vector2,block:int,which:int,isbed:bool)->Vector2:
    if isbed:
        if which==2:return Vector2(p.x/1.4,p.y/1.4)
        if which==1:return Vector2(p.x/1.4,s/1.4)
        return Vector2(p.y/1.4,s/1.4)
    var localu:=clampf(s-float(block),0.,1.)
    var cr:=place(s,p.x,p.y).x if which==1 else .1+(p.y if p.y>=0. else p.y*(.10/.15))
    if which==2:localu=.15+clampf(p.x,0.,.20)*.8
    return Vector2(localu,.25*block+25./1024.+clampf(cr,0.,.20))
func tri(a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,desired:Vector3)->void:
    var cp:=(b-a).cross(c-a)
    if cp.length_squared()<1.e-20:return
    if cp.dot(desired)>0.:
        var tmp:=b;b=c;c=tmp;var tu:=ub;ub=uc;uc=tu;cp=-cp
    var n:=-cp.normalized()
    for pair in [[a,ua],[b,ub],[c,uc]]:
        st.set_normal(n);st.set_uv(pair[1]);st.add_vertex(pair[0])
func stations(a:float,b:float,steps:int,chip:bool)->PackedFloat32Array:
    var vs:Array[float]=[]
    for i in range(steps+1):vs.append(lerpf(a,b,float(i)/steps))
    if chip:
        for q in WOUNDS:
            for f:float in [-1.,-.5,0.,.5,1.]:
                var v:=q.x+q.y*f
                if v>a+.0002 and v<b-.0002:vs.append(v)
    vs.sort();var out:=PackedFloat32Array()
    for v in vs:
        if out.is_empty() or v-out[-1]>.0001:out.append(v)
    return out
func prism(sts:PackedFloat32Array,prof:Array[Vector2],block:int,isbed:bool,chip:bool)->void:
    var rings:Array=[];var phys:Array=[]
    for s in sts:
        var pts:Array[Vector2]=[];var q:Array[Vector3]=[]
        for i in prof.size():
            var v:=point(s,prof[i],i,isbed,chip);pts.append(v);q.append(place(s,v.x,v.y))
        rings.append(q);phys.append(pts)
    for j in range(sts.size()-1):
        var mid:float=(sts[j]+sts[j+1])*.5
        for i in prof.size():
            var k:=(i+1)%prof.size()
            var dv:Vector2=phys[j][k]-phys[j][i]
            var desired:Vector3=-across(mid)*dv.y+Vector3.UP*dv.x
            var which:=1 if absf(dv.x)>=absf(dv.y) else 0
            var a:Vector3=rings[j][i];var b:Vector3=rings[j+1][i];var c:Vector3=rings[j+1][k];var d:Vector3=rings[j][k]
            var ua:=uv_for(sts[j],phys[j][i],block,which,isbed);var ub:=uv_for(sts[j+1],phys[j+1][i],block,which,isbed)
            var uc:=uv_for(sts[j+1],phys[j+1][k],block,which,isbed);var ud:=uv_for(sts[j],phys[j][k],block,which,isbed)
            tri(a,b,c,ua,ub,uc,desired);tri(a,c,d,ua,uc,ud,desired)
    for j:int in [0,sts.size()-1]:
        var cap:=PackedVector2Array()
        # Triangulate in the actual warped cross section. Triangulating the
        # undeformed profile can invert an ear near the low center joint.
        for wp:Vector3 in rings[j]:cap.append(Vector2(wp.x,wp.y))
        var ix:=Geometry2D.triangulate_polygon(cap)
        var outward:=along(sts[j])*(-1. if j==0 else 1.)
        for i in range(0,ix.size(),3):
            var ids:Array[int]=[ix[i],ix[i+1],ix[i+2]]
            var uu:Array[Vector2]=[]
            for k in ids:uu.append(uv_for(sts[j],phys[j][k],block,2,isbed))
            tri(rings[j][ids[0]],rings[j][ids[1]],rings[j][ids[2]],uu[0],uu[1],uu[2],outward)
func create_visual(near:bool)->ArrayMesh:
    var out:=ArrayMesh.new()
    for role in 2:
        st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(stone if role==0 else bed)
        if role==0:
            for j in 4:prism(stations(j+.003,j+1.-.003,22 if near else 6,near),FULL,j,false,near)
        else:
            for j in 5:
                var a:=maxf(0.,j-.003);var b:=minf(4.,j+.003)
                var inner:Array[Vector2]=BED
                if j>0 and j<4:
                    inner=[Vector2(0,-.15),Vector2(0,0),Vector2(.007,0),Vector2(.007,.069),Vector2(.029,.093),Vector2(.052,.093),Vector2(.087,.093),Vector2(.132,.093),Vector2(.165,.093),Vector2(.20,.093),Vector2(.20,-.15)]
                prism(stations(a,b,1,false),inner,mini(j,3),true,false)
        st.index();st.generate_tangents();st.optimize_indices_for_cache();st.commit(out)
    out.resource_name="D-CURB-003 dressed low transition near" if near else "D-CURB-003 dressed low transition far"
    return out
func create_proxy()->ConcavePolygonShape3D:
    st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
    prism(stations(0.,4.,48,false),FULL,0,false,false)
    var shape:=st.commit().create_trimesh_shape();return shape
func _ready()->void:
    if stone==null or bed==null:push_error("D-CURB-003 requires both original D-CURB-001 material resources; do not substitute a flat fallback.");return
    var key:=[stone.get_rid(),bed.get_rid()]
    if not _cache.has(key):_cache[key]=[create_visual(true),create_visual(false),create_proxy()]
    var family:Array=_cache[key]
    for i in 2:
        var label:="Near" if i==0 else "Far"
        var lod:=get_node_or_null(label) as MeshInstance3D
        if lod==null:lod=MeshInstance3D.new();lod.name=label;add_child(lod)
        lod.mesh=family[i];lod.visibility_range_begin=0. if i==0 else 16.;lod.visibility_range_end=16. if i==0 else 80.;lod.visibility_range_end_margin=.5 if i==0 else 0.;lod.visibility_range_begin_margin=0. if i==0 else .5
    if create_walk_proxy and not has_node("WalkProxy"):
        var body:=StaticBody3D.new();body.name="WalkProxy";body.collision_layer=1;body.collision_mask=0;add_child(body)
        var shape:=CollisionShape3D.new();shape.name="ContinuousGrade";shape.shape=family[2];body.add_child(shape)
