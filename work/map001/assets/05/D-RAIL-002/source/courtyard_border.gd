@tool
extends Node3D
## Original low ornamental stonework for visual game scenery only. No
## collision, safety/barrier specification, engineering or operational behavior.
@export var limestone:Material
@export var bed:Material
static var cache:Dictionary={}
var st:SurfaceTool
func _ready()->void:
    if limestone==null or bed==null:push_error("D-RAIL-002 requires original registered stone and joint resources.");return
    var key:=[limestone.get_rid(),bed.get_rid()]
    if not cache.has(key):cache[key]=[build(true),build(false)]
    var family:Array=cache[key]
    for i in 2:
        var id:="Near" if i==0 else "Far"
        var n:=get_node_or_null(id) as MeshInstance3D
        if n==null:n=MeshInstance3D.new();n.name=id;add_child(n)
        n.mesh=family[i];n.visibility_range_begin=0. if i==0 else 15.;n.visibility_range_end=15. if i==0 else 72.;n.visibility_range_begin_margin=.5 if i==1 else 0.;n.visibility_range_end_margin=.5 if i==0 else 0.
func uv(v:Vector3,n:Vector3,stripe:int,baluster:bool,role:int)->Vector2:
    if role==1:
        if absf(n.y)>maxf(absf(n.x),absf(n.z)):return Vector2(v.x,-v.z)/1.4
        if absf(n.x)>absf(n.z):return Vector2(-v.z,v.y)/1.4
        return Vector2(v.x,v.y)/1.4
    var u:float;var c:float
    if not baluster:
        u=clampf(-v.z-float(stripe%2),0.,1.)
        c=(v.x+.108)*(.20/.216) if absf(n.y)>maxf(absf(n.x),absf(n.z)) else fposmod(v.y,.16)+.008
        if absf(n.z)>maxf(absf(n.y),absf(n.x)):u=.10+(v.x+.10)*.8;c=fposmod(v.y,.17)+.008
    else:
        u=v.y+.13*(stripe%3)
        c=v.x+.1 if absf(n.z)>=absf(n.x) else fposmod(-v.z+.1,.5)
        if absf(n.x)>absf(n.z):c=clampf(-v.z-(.25+float(stripe)*.5)+.10,0.,.20)
        if absf(n.y)>maxf(absf(n.x),absf(n.z)):u=.11+(v.x+.1)*.73;c=clampf(-v.z-(.25+float(stripe)*.5)+.10,0.,.20)
    return Vector2(clampf(u,0.,1.),.25*stripe+25./1024.+clampf(c,0.,.20))
func tri(a:Vector3,b:Vector3,c:Vector3,outward:Vector3,role:int,stripe:int,pillar:bool)->void:
    var cp:=(b-a).cross(c-a)
    if cp.length_squared()<1.e-20:return
    if cp.dot(outward)>0.:
        var q:=b;b=c;c=q;cp=-cp
    var n:=-cp.normalized()
    for v:Vector3 in [a,b,c]:
        st.set_normal(n);st.set_uv(uv(v,n,stripe,pillar,role));st.add_vertex(v)
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3,role:int,s:int,pillar:bool)->void:
    tri(a,b,c,n,role,s,pillar);tri(a,c,d,n,role,s,pillar)
# Profiles deliberately distinguish plinth, projecting cap, and slender cut
# vertical carved ornament. They are visual metres, not real barrier specs.
const BASE:Array[Vector2]=[Vector2(-.108,0.),Vector2(-.108,.037),Vector2(-.104,.043),Vector2(-.097,.045),Vector2(-.097,.082),Vector2(-.087,.091),Vector2(-.071,.094),Vector2(.071,.094),Vector2(.087,.091),Vector2(.097,.082),Vector2(.097,.045),Vector2(.104,.043),Vector2(.108,.037),Vector2(.108,0.)]
const CAP:Array[Vector2]=[Vector2(-.082,.380),Vector2(-.095,.395),Vector2(-.098,.405),Vector2(-.098,.438),Vector2(-.092,.447),Vector2(-.082,.450),Vector2(.082,.450),Vector2(.092,.447),Vector2(.098,.438),Vector2(.098,.405),Vector2(.095,.395),Vector2(.082,.380)]
const BASE_BED:Array[Vector2]=[Vector2(-.103,0.),Vector2(-.103,.037),Vector2(-.092,.044),Vector2(-.092,.079),Vector2(-.084,.086),Vector2(.084,.086),Vector2(.092,.079),Vector2(.092,.044),Vector2(.103,.037),Vector2(.103,0.)]
const CAP_BED:Array[Vector2]=[Vector2(-.079,.383),Vector2(-.093,.401),Vector2(-.093,.434),Vector2(-.087,.442),Vector2(.087,.442),Vector2(.093,.434),Vector2(.093,.401),Vector2(.079,.383)]
func along_member(a:float,b:float,profile:Array[Vector2],role:int,stripe:int,near:bool,bottom:bool)->void:
    var stations:Array[float]=[]
    var steps:=1 if role==1 else (22 if near else 6)
    for i in steps+1:stations.append(lerpf(a,b,float(i)/steps))
    if role==0 and near:
        # Preserve a small isolated physical loss at the outer moulding.
        for off:float in [-.038,-.02,0.,.02,.038]:
            var center:=float(stripe%2)+(.37 if bottom else .72)
            if center+off>a and center+off<b:stations.append(center+off)
    stations.sort();var ss:Array[float]=[]
    for p in stations:
        if ss.is_empty() or p-ss[-1]>.0001:ss.append(p)
    var rings:Array=[]
    for p in ss:
        var row:Array[Vector3]=[]
        for i in profile.size():
            var q:=profile[i]
            if role==0 and near:
                var z0:=float(stripe%2)+(.37 if bottom else .72)
                var affected:=absf(p-z0)<.038 and (i==2 or i==3) and q.x<0.
                if affected:
                    var f:=.0028*pow(cos(.5*PI*(p-z0)/.038),2.)
                    q.x+=f;q.y-=f*.30
            row.append(Vector3(q.x,q.y,-p))
        rings.append(row)
    for j in range(ss.size()-1):
        for i in profile.size():
            var k:=(i+1)%profile.size()
            var delta:=profile[k]-profile[i]
            # Profile order is clockwise in the local XY plane, outward -
            # rotate its direction to the physical cross-section exterior.
            var desired:=Vector3(-delta.y,delta.x,0.).normalized()
            quad(rings[j][i],rings[j+1][i],rings[j+1][k],rings[j][k],desired,role,stripe,false)
    for j:int in [0,rings.size()-1]:
        var pts:=PackedVector2Array()
        for p:Vector3 in rings[j]:pts.append(Vector2(p.x,p.y))
        var idx:=Geometry2D.triangulate_polygon(pts)
        for i in range(0,idx.size(),3):tri(rings[j][idx[i]],rings[j][idx[i+1]],rings[j][idx[i+2]],Vector3(0,0,1. if j==0 else -1.),role,stripe,false)
func rounded_square(w:float,chamfer:float,near:bool)->Array[Vector2]:
    var a:Array[Vector2]=[]
    var points:Array[Vector2]=[Vector2(-w+chamfer,-w),Vector2(w-chamfer,-w),Vector2(w,-w+chamfer),Vector2(w,w-chamfer),Vector2(w-chamfer,w),Vector2(-w+chamfer,w),Vector2(-w,w-chamfer),Vector2(-w,-w+chamfer)]
    var m:=2 if near else 1
    for j in points.size():
        for k in m:a.append(points[j].lerp(points[(j+1)%points.size()],float(k)/m))
    return a
func baluster(s:float,i:int,near:bool)->void:
    # More square at the two plinth shoulders; rounded taper and receding
    # waist cut from the stone. Not a real structural baluster specification.
    var prof:Array[Vector2]=[Vector2(.060,.094),Vector2(.060,.108),Vector2(.054,.114),Vector2(.047,.117),Vector2(.044,.131),Vector2(.050,.144),Vector2(.050,.159),Vector2(.044,.166),Vector2(.037,.190),Vector2(.029,.230),Vector2(.028,.252),Vector2(.034,.283),Vector2(.044,.314),Vector2(.047,.328),Vector2(.045,.339),Vector2(.049,.352),Vector2(.057,.365),Vector2(.058,.380)]
    if not near:prof=[Vector2(.060,.094),Vector2(.060,.108),Vector2(.044,.131),Vector2(.050,.159),Vector2(.029,.230),Vector2(.030,.265),Vector2(.045,.339),Vector2(.058,.380)]
    var rings:Array=[]
    for pt in prof:
        var shrink:=pt.x
        var chamfer:=clampf(.007+(1.-clampf((pt.x-.028)/.032,0.,1.))*.010,.005,.018)
        var loop:=rounded_square(shrink,chamfer,near)
        var row:Array[Vector3]=[]
        for p:Vector2 in loop:
            # Local individual attrition of one stone's shoulder, no repeated
            # global damage. Base/seat exact and matching.
            var chip:=0.
            if i==2 and pt.y>.145 and pt.y<.174 and p.x<-.030 and p.y>0.:chip=.0013
            row.append(Vector3(p.x+chip,pt.y,-s+p.y))
        rings.append(row)
    for j in range(rings.size()-1):
        for i2 in rings[j].size():
            var k:int=(i2+1)%rings[j].size()
            var mid:Vector3=(rings[j][i2]+rings[j][k])*.5-Vector3(0.,prof[j].y,-s)
            var outward:=Vector3(mid.x,0.,mid.z).normalized()
            var d:Vector3=(rings[j+1][i2]+rings[j+1][k]-rings[j][i2]-rings[j][k])*.5
            outward=(outward*d.y-Vector3.UP*outward.dot(d)).normalized()
            quad(rings[j][i2],rings[j][k],rings[j+1][k],rings[j+1][i2],outward,0,i,true)
    for j:int in [0,rings.size()-1]:
        var center:=Vector3(0.,prof[j].y,-s)
        for k in rings[j].size():tri(rings[j][k],rings[j][(k+1)%rings[j].size()],center,Vector3.UP*(-1. if j==0 else 1.),0,i,true)
func build(near:bool)->ArrayMesh:
    var m:=ArrayMesh.new()
    for role in 2:
        st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(limestone if role==0 else bed)
        if role==0:
            for s in 2:
                along_member(s+.0035,s+1.-.0035,BASE,0,s,near,true)
                along_member(s+.0035,s+1.-.0035,CAP,0,s+2,near,false)
            for i in 4:baluster(.25+.50*i,i,near)
        else:
            for i in 3:
                var a:=maxf(0.,i-.0035);var b:=minf(2.,i+.0035)
                along_member(a,b,BASE_BED,1,0,false,true);along_member(a,b,CAP_BED,1,0,false,false)
        st.index();st.generate_tangents();st.optimize_indices_for_cache();st.commit(m)
    m.resource_name="D-RAIL-002 original low carved border near" if near else "D-RAIL-002 original low carved border far"
    return m
