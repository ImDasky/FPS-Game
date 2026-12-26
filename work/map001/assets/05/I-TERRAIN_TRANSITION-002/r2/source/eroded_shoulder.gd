@tool
extends Node3D
## I-TERRAIN_TRANSITION-002 · 2×2 m eroded service lane shoulder. Y up, forward -Z.
## The single weathered asphalt edge rolls over a damped, scan-displaced shoulder.
## The perimeter is fixed at nominal game grade; use once as a distinct transition, not a seamless citywide quilt.
@export var asphalt_material: Material
@export var aggregate_material: Material
@export var registered_height: Texture2D
@export var owns_ground_collision := true
@export_range(0.,1.) var aggregate_relief := 1.
@export_range(0.,1.) var edge_relief := 1.
# Matched inspection only: restore the constant-band R1 section when this is zero.
@export_range(0.,1.) var breakout_weight := 1.
static var cache := {}
var hi: Image
var context: Array[SurfaceTool] = []
const HARD_NEAR: Array[float]=[0.,.18,.39,.58,.75,.86,.93,.968,.988,1.]
const HARD_FAR: Array[float]=[0.,.32,.64,.86,.964,1.]
# Survey-style positions of the retained old paving edge, in metres. Distinct finger nips
# and two shallow undercuts are hand-shaped, not noise or a periodic wave.
const X_EDGE:Array[float]=[1.235,1.231,1.217,1.239,1.251,1.249,1.211,1.202,1.197,1.210,1.242,1.251,1.271,1.267,1.249,1.191,1.179,1.210,1.223,1.212,1.184,1.176,1.198,1.208,1.218,1.266,1.279,1.260,1.238,1.229,1.246,1.240,1.235]
func _ready()->void:
    if asphalt_material==null or aggregate_material==null or registered_height==null:
        push_error("Missing pinned asphalt, bounded mineral material or source height");return
    var key:=[asphalt_material.get_rid(),aggregate_material.get_rid(),registered_height.get_rid(),aggregate_relief,edge_relief,breakout_weight]
    if not cache.has(key):
        hi=registered_height.get_image()
        if hi==null or hi.is_compressed():
            push_error("Single bounded height must decode losslessly");return
        var near_mesh:=build(true);var far_mesh:=build(false)
        cache[key]=[near_mesh,far_mesh,far_mesh.create_trimesh_shape()]
    var pack:Array=cache[key]
    for tier in 2:
        var obj:=MeshInstance3D.new();obj.name="Near" if tier==0 else "Far";obj.mesh=pack[tier]
        obj.visibility_range_begin=0. if tier==0 else 13.;obj.visibility_range_end=13. if tier==0 else 80.
        obj.visibility_range_begin_margin=0. if tier==0 else .5;obj.visibility_range_end_margin=.5 if tier==0 else 0.;add_child(obj)
    if owns_ground_collision:
        var body:=StaticBody3D.new();body.name="Grade";body.collision_layer=1;body.collision_mask=0;add_child(body)
        var sh:=CollisionShape3D.new();sh.name="SharedFarGrade";sh.shape=pack[2];body.add_child(sh)
const BREAK_STATIONS:Array[float]=[.831,.839,.847,.858,.865,.878,.888,.898,.907,.917,.923]
const BREAK_INSET:Array[float]=[0.,.0016,.0078,.0122,.0242,.0305,.0236,.0254,.0123,.0039,0.]
func bite(t:float)->float:
    if t<=BREAK_STATIONS[0] or t>=BREAK_STATIONS[-1]:return 0.
    for i in BREAK_STATIONS.size()-1:
        if t<=BREAK_STATIONS[i+1]:return breakout_weight*edge_relief*lerpf(BREAK_INSET[i],BREAK_INSET[i+1],inverse_lerp(BREAK_STATIONS[i],BREAK_STATIONS[i+1],t))
    return 0.
func edge_x(t:float)->float:return intact_edge_x(t)-bite(t)
func intact_edge_x(t:float)->float:
    var a:=clampf(t*16.,0.,32.);var i:=mini(31,floori(a));var v:=a-i
    # Fritsch-like limited interpolation: terminate local slopes at extrema.
    var b:=X_EDGE[i];var c:=X_EDGE[i+1]
    var dm:=b-X_EDGE[maxi(0,i-1)];var d:=c-b;var dp:=X_EDGE[mini(32,i+2)]-c
    var m:float=2.*dm*d/(dm+d) if dm*d>0. else 0.
    var n:float=2.*d*dp/(d+dp) if d*dp>0. else 0.
    return (2.*v*v*v-3.*v*v+1.)*b+(v*v*v-2.*v*v+v)*m+(-2.*v*v*v+3.*v*v)*c+(v*v*v-v*v)*n
func gate(t:float)->float:return smoothstep(0.,.116,minf(t,2.-t))
func pressure(t:float)->float:
    var a:=(t-.94)/.23;var b:=(t-1.47)/.14;var c:=(t-.39)/.096
    return .26+.63*exp(-a*a)+.34*exp(-b*b)+.20*exp(-c*c)
func toe_x(t:float)->float:
    var w:=bite(t);return intact_edge_x(t)-.20*w-edge_relief*gate(t)*(.0015+.0051*pressure(t))*(1.-.72*smoothstep(0.,.019,w))
func broken_shelf(t:float,top:Vector3,toe:Vector3)->Vector3:
    var w:=bite(t);return Vector3(lerpf(top.x,toe.x,.52)+.42*w,lerpf(top.y,toe.y,.52)+.0013*smoothstep(0.,.02,w),top.z)
func face_drop(t:float)->float:return edge_relief*gate(t)*(.0036+.0148*pressure(t))
func hard_y(x:float,t:float)->float:
    var dist:=maxf(0.,edge_x(t)-x)
    return -gate(t)*.00325*pressure(t)*exp(-pow(dist/.046,1.65))
func height_at(i:int,j:int)->float:
    var c:=hi.get_pixel(i,j);return float(c.r8*256+c.g8)/65535.
func scanned(x:float,t:float)->float:
    var u:=clampf(x-1.,0.,1.)*(hi.get_width()-1);var v:=clampf(t*.5,0.,1.)*(hi.get_height()-1)
    var i:=floori(u);var j:=floori(v);var ii:=mini(i+1,hi.get_width()-1);var jj:=mini(j+1,hi.get_height()-1)
    return lerpf(lerpf(height_at(i,j),height_at(ii,j),u-i),lerpf(height_at(i,jj),height_at(ii,jj),u-i),v-j)
func soil_y(x:float,t:float)->float:
    var toe:=toe_x(t);var a:=clampf((x-toe)/(2.-toe),0.,1.);var g:=gate(t);var p:=pressure(t)
    # The old broken lip physically hangs above its receiving stone/earth.
    # Final outer 90 mm and both snap ends return precisely to the neighboring grade.
    var start:=hard_y(edge_x(t),t)-face_drop(t)
    var roll:=start*(1.-a)*(1.-a) - g*(.010+.014*p)*pow(sin(PI*a),1.4)*(1.-.3*a)
    var fade:=g*smoothstep(0.,.043,a)*smoothstep(0.,.11,1.-a)
    # 21mm is the chosen full-range terrain amplitude, NOT measured geological calibration.
    return roll+.021*aggregate_relief*fade*(scanned(x,t)-.5)
func point(q:float,t:float,soil:bool)->Vector3:
    var x:=lerpf(toe_x(t),2.,q) if soil else edge_x(t)*q
    return Vector3(x,soil_y(x,t) if soil else hard_y(x,t),-t)
func uv_for(p:Vector3,role:int,n:Vector3)->Vector2:
    if absf(n.y)<.5:
        if absf(n.x)>absf(n.z):return Vector2(.52+p.y,-p.z*.5) if role==1 else Vector2(-p.z,p.y)*.4
        return Vector2(clampf(p.x-1.,0.,1.),.47+p.y) if role==1 else Vector2(p.x,p.y)*.4
    if role==1:return Vector2(clampf(p.x-1.,0.,1.),clampf(-p.z*.5,0.,1.))
    return Vector2(p.x,-p.z)*.4 # native asphalt material uses world triplanar, not a random UV offset
func emit(pos:Array,role:int,direction:Vector3,norm:Array=[]) ->void:
    var a:Vector3=pos[0];var b:Vector3=pos[1];var c:Vector3=pos[2];var cr:=(b-a).cross(c-a)
    if cr.length_squared()<1e-18:return
    var face:=cr.normalized()
    var idx:Array=[0,1,2] if cr.dot(direction)<0. else [0,2,1]
    if face.dot(direction)<0.:face=-face
    var st:=context[role]
    for j in idx:
        st.set_normal(face if norm.is_empty() else norm[j]);st.set_uv(uv_for(pos[j],role,face));st.add_vertex(pos[j])
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,role:int,dir:Vector3)->void:
    emit([a,b,c],role,dir);emit([a,c,d],role,dir)
func top_grid(s:Array,tgrid:PackedFloat32Array,soil:bool)->Array:
    var grid:=[];var norms:=[];var nx:=s.size();var nz:=tgrid.size()
    for j in nz:
        var row:=PackedVector3Array();var rn:=PackedVector3Array()
        for i in nx:row.append(point(s[i],tgrid[j],soil));rn.append(Vector3.ZERO)
        grid.append(row);norms.append(rn)
    for j in nz:
        for i in nx:
            var dx:Vector3=grid[j][mini(nx-1,i+1)]-grid[j][maxi(0,i-1)]
            var dt:Vector3=grid[mini(nz-1,j+1)][i]-grid[maxi(0,j-1)][i]
            norms[j][i]=dx.cross(dt).normalized()
    var role:=1 if soil else 0
    for j in nz-1:
        for i in nx-1:
            var a:Vector3=grid[j][i];var b:Vector3=grid[j][i+1];var c:Vector3=grid[j+1][i+1];var d:Vector3=grid[j+1][i]
            var an:Vector3=norms[j][i];var bn:Vector3=norms[j][i+1];var cn:Vector3=norms[j+1][i+1];var dn:Vector3=norms[j+1][i]
            if (j+i)%2:
                emit([a,b,d],role,Vector3.UP,[an,bn,dn]);emit([b,c,d],role,Vector3.UP,[bn,cn,dn])
            else:
                emit([a,b,c],role,Vector3.UP,[an,bn,cn]);emit([a,c,d],role,Vector3.UP,[an,cn,dn])
    return grid
func lower(a:Vector3)->Vector3:return Vector3(a.x,-.135,a.z)
func rim(a:Vector3,b:Vector3,dir:Vector3,role:int)->void:
    var c:=lower(b);var d:=lower(a);quad(a,b,c,d,role,dir)
    # Fan shares every outer edge; no tessellation-dependent T joins.
    emit([d,c,Vector3(.94,-.135,-.93)],0,Vector3.DOWN)
func build(near_mesh:bool)->ArrayMesh:
    context=[]
    for mat:Material in [asphalt_material,aggregate_material]:
        var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat);context.append(st)
    var nz:=160 if near_mesh else 32;var nx:=72 if near_mesh else 14;var tz:=PackedFloat32Array();var q:=[];var s:Array=HARD_NEAR if near_mesh else HARD_FAR
    for j in nz+1:tz.append(2.*j/nz)
    for t:float in BREAK_STATIONS:
        var near_existing:=false
        for tt in tz:
            if absf(tt-t)<.00008:near_existing=true;break
        if not near_existing:tz.append(t)
    tz.sort();nz=tz.size()-1
    for i in nx+1:q.append(float(i)/nx)
    var left:=top_grid(s,tz,false);var right:=top_grid(q,tz,true)
    for j in nz:
        var t0:=tz[j];var t1:=tz[j+1]
        if t1<=BREAK_STATIONS[0]+.00001 or t0>=BREAK_STATIONS[-1]-.00001:
            quad(left[j][-1],left[j+1][-1],right[j+1][0],right[j][0],0,Vector3.RIGHT)
        else:
            var m0:=broken_shelf(t0,left[j][-1],right[j][0]);var m1:=broken_shelf(t1,left[j+1][-1],right[j+1][0])
            # Collapse the split exactly onto one end of the original edge at the two transition tips.
            # This prevents a split-point T-junction against the neighboring unsplit vertical face.
            if absf(t0-BREAK_STATIONS[0])<.00005:m0=left[j][-1]
            if absf(t1-BREAK_STATIONS[-1])<.00005:m1=left[j+1][-1]
            quad(left[j][-1],left[j+1][-1],m1,m0,0,Vector3.RIGHT)
            quad(m0,m1,right[j+1][0],right[j][0],0,Vector3.RIGHT)
        rim(left[j][0],left[j+1][0],Vector3.LEFT,0);rim(right[j+1][-1],right[j][-1],Vector3.RIGHT,1)
    for j in [0,nz]:
        var dir:=Vector3.BACK if j==0 else Vector3.FORWARD
        for grid:Array in [left,right]:
            for i in grid[j].size()-1:rim(grid[j][i],grid[j][i+1],dir,0 if grid[0][0].x==0. else 1)
    var mesh:=ArrayMesh.new()
    for st:SurfaceTool in context:
        st.generate_tangents();st.index();st.commit(mesh)
    mesh.resource_name="I-TERRAIN_TRANSITION-002 "+("Near" if near_mesh else "Far");return mesh
