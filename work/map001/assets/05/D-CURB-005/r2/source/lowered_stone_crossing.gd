@tool
extends Node3D
## Original Map 001 straight lowered crossing. Editable Godot modifier on the exact original
## R2 curb and R4 sidewalk. Native source geometry survives, with inserted sweep/ramp stations.
## Game-scale geometry only; no civil engineering/real accessibility certification.
@export var curb_near:PackedScene
@export var curb_far:PackedScene
@export var apron_near:PackedScene
@export var apron_far:PackedScene
@export var limestone:Material
@export var stone_bed:Material
@export var cast_panel:Material
@export var panel_bed:Material
@export var include_matching_apron:=true
@export var owns_walk_proxy:=true
@export_range(0.,1.) var lower_weight:=1.
static var cache:Dictionary={}
const T_NEAR:Array[float]=[.16,.24,.32,.42,.53,.64,.75,.86,.97,1.10,2.90,3.03,3.14,3.25,3.36,3.47,3.58,3.68,3.76,3.84]
const T_FAR:Array[float]=[.20,.36,.55,.74,.94,1.10,2.90,3.06,3.26,3.45,3.64,3.80]
const X_PEDESTRIAN:Array[float]=[.2,.34,.52,.72,.93,1.14,1.34,1.48,1.56]
const X_PHYS:Array[float]=[0.,.001,.006,.015,.027,.12,.2,.34,.52,.72,.93,1.14,1.34,1.48,1.56,1.80,2.]
func drop(t:float)->float:return .094*lower_weight*smoothstep(.16,1.10,t)*(1.-smoothstep(2.90,3.84,t))
func height(p:Vector3,apron:bool)->float:
    var d:=drop(-p.z);var w:=1.-smoothstep(.20,1.56,p.x)
    if apron:return p.y-d*w
    var radius:=1.-.85*(d/.094)*(1.-smoothstep(.035,.12,p.x))
    var crown:=.1-d
    if p.y>=0.:return crown+(p.y-.10)*radius
    # Keep the original buried base fixed while maintaining true physical face height.
    var zero:=crown-.1*radius;return zero+p.y*(.15+zero)/.15
func warp(p:Vector3,apron:bool)->Vector3:return Vector3(p.x,height(p,apron),p.z)
func warp_n(p:Vector3,n:Vector3,apron:bool)->Vector3:
    var h:=.00008;var x:=Vector3(h,0.,0.);var y:=Vector3(0.,h,0.);var z:=Vector3(0.,0.,h)
    var fx:=(height(p+x,apron)-height(p-x,apron))/(2.*h);var fy:=(height(p+y,apron)-height(p-y,apron))/(2.*h);var fz:=(height(p+z,apron)-height(p-z,apron))/(2.*h)
    var ny:=n.y/maxf(.04,fy);return Vector3(n.x-fx*ny,ny,n.z-fz*ny).normalized()
func sample(a0:Array,b0:Array,axis:int,cut:float)->Array:
    var a:Array=a0;var b:Array=b0;var pa:Vector3=a[0];var pb:Vector3=b[0]
    if pa.x>pb.x or (pa.x==pb.x and (pa.y>pb.y or (pa.y==pb.y and pa.z>pb.z))):
        a=b0;b=a0;pa=a[0];pb=b[0]
    var fd:float=(cut-float(pa[axis]))/(float(pb[axis])-float(pa[axis]))
    var point:=Vector3(lerpf(pa.x,pb.x,fd),lerpf(pa.y,pb.y,fd),lerpf(pa.z,pb.z,fd));point[axis]=cut
    return [point,a[1].lerp(b[1],fd).normalized(),a[2].lerp(b[2],fd)]
func split(poly:Array,axis:int,cut:float)->Array:
    # Convert plane coordinate once to the exact representation used by Vector3.
    var snap:=Vector3.ZERO;snap[axis]=cut;cut=float(snap[axis])
    var low:=[];var high:=[];var mn:=INF;var mx:=-INF
    for e in poly:mn=minf(mn,e[0][axis]);mx=maxf(mx,e[0][axis])
    if mn>=cut or mx<=cut:return [poly]
    for i in poly.size():
        var a:Array=poly[i];var b:Array=poly[(i+1)%poly.size()];var da:float=float(a[0][axis])-cut;var db:float=float(b[0][axis])-cut
        if da<=0.:low.append(a)
        if da>=0.:high.append(a)
        if (da<0. and db>0.) or (da>0. and db<0.):
            var w:=sample(a,b,axis,cut);low.append(w);high.append(w)
    var ans:=[]
    if low.size()>=3:ans.append(low)
    if high.size()>=3:ans.append(high)
    return ans
func childmesh(n:Node,cumulative:Transform3D,out:Array)->void:
    var xf:=cumulative
    if n is Node3D:xf=cumulative*(n as Node3D).transform
    if n is MeshInstance3D:out.append([(n as MeshInstance3D).mesh,xf])
    for ch in n.get_children():childmesh(ch,xf,out)
func compile_tier(near_mesh:bool)->ArrayMesh:
    var out:=ArrayMesh.new();var intervals:Array=T_NEAR if near_mesh else T_FAR
    var materials:Array=[limestone,stone_bed,cast_panel,panel_bed]
    var rs:Array=[curb_near if near_mesh else curb_far]
    if include_matching_apron:rs.append(apron_near if near_mesh else apron_far)
    for part in rs.size():
        var src:Node=(rs[part] as PackedScene).instantiate();var pieces:Array=[];childmesh(src,Transform3D.IDENTITY,pieces)
        for piece in pieces:
            var mesh:Mesh=piece[0];var xf:Transform3D=piece[1]
            for surface in mesh.get_surface_count():
                var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(materials[part*2+surface])
                var a:=mesh.surface_get_arrays(surface);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
                var vtx:=[];vtx.resize(vv.size())
                for i in vv.size():vtx[i]=[xf*vv[i],(xf.basis.inverse().transposed()*nn[i]).normalized(),uv[i]]
                for j in range(0,ii.size(),3):
                    var polygons:Array=[[vtx[ii[j]],vtx[ii[j+1]],vtx[ii[j+2]]]]
                    for t:float in intervals:
                        var next:=[]
                        for p in polygons:next.append_array(split(p,2,-t))
                        polygons=next
                    if part==1:
                        for x:float in X_PEDESTRIAN:
                            var next:=[]
                            for p in polygons:next.append_array(split(p,0,x))
                            polygons=next
                    for p in polygons:
                        var vv2:=[]
                        for e in p:vv2.append([warp(e[0],part==1),warp_n(e[0],e[1],part==1),e[2]])
                        for k in range(1,vv2.size()-1):
                            var a0:Vector3=vv2[0][0];var b0:Vector3=vv2[k][0];var c0:Vector3=vv2[k+1][0]
                            if (b0-a0).cross(c0-a0).length_squared()<1e-20:continue
                            for e:Array in [vv2[0],vv2[k],vv2[k+1]]:st.set_uv(e[2]);st.set_normal(e[1]);st.add_vertex(e[0])
                st.generate_tangents();st.index();st.commit(out)
        src.free()
    out.resource_name="D-CURB-005 "+("Near" if near_mesh else "Far");return out
func top_original(x:float)->float:
    var xz:Array[Vector2]=[Vector2(0.,.066),Vector2(.001,.076),Vector2(.006,.087),Vector2(.015,.095),Vector2(.027,.100),Vector2(2.,.100)]
    for i in xz.size()-1:
        if x<=xz[i+1].x:return lerpf(xz[i].y,xz[i+1].y,inverse_lerp(xz[i].x,xz[i+1].x,x))
    return .1
func proxy()->ConcavePolygonShape3D:
    var points:=PackedVector3Array();var zz:Array[float]=[0.]
    for t:float in T_NEAR:zz.append(t)
    zz.append(4.)
    for j in zz.size()-1:
        for i in X_PHYS.size()-1:
            if not include_matching_apron and X_PHYS[i]>=.20:continue
            var x0:=X_PHYS[i];var x1:=X_PHYS[i+1];var t0:=zz[j];var t1:=zz[j+1]
            var a:=warp(Vector3(x0,top_original(x0),-t0),x0>.20);var b:=warp(Vector3(x1,top_original(x1),-t0),x1>.20)
            var c:=warp(Vector3(x1,top_original(x1),-t1),x1>.20);var d:=warp(Vector3(x0,top_original(x0),-t1),x0>.20)
            points.append_array(PackedVector3Array([a,c,b,a,d,c]))
    var sh:=ConcavePolygonShape3D.new();sh.set_faces(points);return sh
func _ready()->void:
    if not curb_near or not curb_far or not apron_near or not apron_far or not limestone or not stone_bed or not cast_panel or not panel_bed:push_error("D-CURB-005 missing exact donor meshes/materials");return
    var key:=[curb_near.resource_path,curb_far.resource_path,apron_near.resource_path,apron_far.resource_path,limestone.get_rid(),stone_bed.get_rid(),cast_panel.get_rid(),panel_bed.get_rid(),include_matching_apron,lower_weight]
    if not cache.has(key):cache[key]=[compile_tier(true),compile_tier(false),proxy()]
    var p:Array=cache[key]
    for i in 2:
        var m:=MeshInstance3D.new();m.name="Near" if i==0 else "Far";m.mesh=p[i];m.visibility_range_begin=0. if i==0 else 16.;m.visibility_range_end=16. if i==0 else 90.;add_child(m)
    if owns_walk_proxy:
        var b:=StaticBody3D.new();b.name="CrossingGrade";b.collision_layer=1;b.collision_mask=0;add_child(b);var sh:=CollisionShape3D.new();sh.name="ContinuousNativeSurface";sh.shape=p[2];b.add_child(sh)
