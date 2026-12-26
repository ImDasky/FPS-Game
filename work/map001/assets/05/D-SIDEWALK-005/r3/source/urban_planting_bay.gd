@tool
extends Node3D
## D-SIDEWALK-005, one original municipal planting-bay stone setting.
## The soil is below, not painted over, the clear 570×970 mm opening. Meters, Y-up, −Z.
@export var cast_material: Material
@export var stone_material: Material
@export var joint_material: Material
@export var soil_material: Material
@export var soil_source: Texture2D
@export var owns_collision:=true
@export_range(0.,1.) var scan_relief:=1.
static var caches:Dictionary={}
var tools:Array[SurfaceTool]=[];var img:Image
const A:=Vector2(.357,.442)
const B:=Vector2(1.063,1.558)
const I0:=Vector2(.425,.515)
const I1:=Vector2(.995,1.485)
const OUTER:Array[Vector2]=[Vector2(.357,.442),Vector2(1.063,.442),Vector2(1.063,1.558),Vector2(.357,1.558)]
const INNER:Array[Vector2]=[Vector2(.425,.515),Vector2(.995,.515),Vector2(.995,1.485),Vector2(.425,1.485)]
func _ready()->void:
    if not cast_material or not stone_material or not joint_material or not soil_material or not soil_source:
        push_error("Tree pit needs the four actual registered materials and physical soil height");return
    var k:=[cast_material.get_rid(),stone_material.get_rid(),joint_material.get_rid(),soil_material.get_rid(),soil_source.get_rid(),scan_relief]
    if not caches.has(k):
        img=soil_source.get_image();if not img or img.is_compressed():push_error("Lossless registered soil source unavailable");return
        var a:=build(true);var b:=build(false);caches[k]=[a,b,b.create_trimesh_shape()]
    var p:Array=caches[k]
    for i in 2:
        var n:=MeshInstance3D.new();n.name="Near" if i==0 else "Far";n.mesh=p[i];n.visibility_range_begin=0. if i==0 else 15.;n.visibility_range_end=15. if i==0 else 85.;add_child(n)
    if owns_collision:
        var b:=StaticBody3D.new();b.name="ActualGround";b.collision_layer=1;b.collision_mask=0;add_child(b);var s:=CollisionShape3D.new();s.name="SoilAndStoneNotSolidLid";s.shape=p[2];b.add_child(s)
func v(p:Vector2,y:float)->Vector3:return Vector3(p.x,y,-p.y)
func grade(p:Vector2)->float:
    var q:=Vector2(maxf(maxf(A.x-p.x,p.x-B.x),0.),maxf(maxf(A.y-p.y,p.y-B.y),0.))
    return .1-.0045*(1.-smoothstep(0.,.115,q.length()))
func blend_grid(a:float,b:float,n:int)->PackedFloat32Array:
    var p:=PackedFloat32Array();for i in n+1:p.append(lerpf(a,b,float(i)/n))
    return p
func outline_normal(p:Vector2)->Vector3:
    var e:=.0005;return Vector3(-(grade(p+Vector2(e,0))-grade(p-Vector2(e,0)))/(2*e),1.,(grade(p+Vector2(0,e))-grade(p-Vector2(0,e)))/(2*e)).normalized()
func uv(p:Vector3,n:Vector3,role:int,stripe:int=0,u0:float=0.,cross:float=0.)->Vector2:
    if role==1:return Vector2(clampf(u0,0.,1.),float(stripe)*.25+25./1024.+clampf(cross,0.,.2))
    if role==3:
        if absf(n.y)<.25:return Vector2(clampf((p.x-I0.x)/(I1.x-I0.x),0.,1.),clampf(.51+p.y,0.,1.)) if absf(n.z)>absf(n.x) else Vector2(clampf(.53+p.y,0.,1.),clampf((-p.z-I0.y)/(I1.y-I0.y),0.,1.))
        return Vector2(clampf((p.x-I0.x)/(I1.x-I0.x),0.,1.),clampf((-p.z-I0.y)/(I1.y-I0.y),0.,1.))
    if absf(n.y)>=maxf(absf(n.x),absf(n.z)):return Vector2(p.x,-p.z)/1.4
    if absf(n.x)>absf(n.z):return Vector2(-p.z,p.y)/1.4
    return Vector2(p.x,p.y)/1.4
func tri(a:Vector3,b:Vector3,c:Vector3,face:Vector3,role:int,override_norm:Array=[],stone_uv:Array=[])->void:
    var cr:=(b-a).cross(c-a);if cr.length_squared()<1e-20:return
    var n:=cr.normalized();var p:Array=[a,b,c];var idx:Array=[0,1,2] if cr.dot(face)<0. else [0,2,1]
    if n.dot(face)<0:n=-n
    var st:=tools[role]
    for j in idx:
        st.set_normal(n if override_norm.is_empty() else override_norm[j])
        st.set_uv(uv(p[j],n,role) if stone_uv.is_empty() else stone_uv[j]);st.add_vertex(p[j])
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,dir:Vector3,role:int,uvs:Array=[])->void:
    if uvs.is_empty():tri(a,b,c,dir,role);tri(a,c,d,dir,role)
    else:tri(a,b,c,dir,role,[],[uvs[0],uvs[1],uvs[2]]);tri(a,c,d,dir,role,[],[uvs[0],uvs[2],uvs[3]])
func rectangular_panel(rect:Vector4,role:int,near_mesh:bool)->void:
    var x0:=rect.x;var t0:=rect.y;var x1:=rect.z;var t1:=rect.w;var size:=Vector2(x1-x0,t1-t0)
    # Basis stations keep the small inward grade geometric. Rectangular slabs have true vertical
    # returns and a small rolled edge, but the original outer snap boundaries are left exact.
    var nx:=maxi(2,ceili(size.x/(.070 if near_mesh else .18)));var nt:=maxi(2,ceili(size.y/(.072 if near_mesh else .18)))
    var bv:=.0025 if role==0 else 0.;var lx:=bv if x0>.201 else 0.;var rx:=bv if x1<1.999 else 0.;var lz:=bv if t0>.001 else 0.;var rz:=bv if t1<1.999 else 0.
    var bx:=blend_grid(x0+lx,x1-rx,nx);var bt:=blend_grid(t0+lz,t1-rz,nt);var top:Array=[]
    for j in nt+1:
        var row:=PackedVector3Array()
        for i in nx+1:
            var xy:=Vector2(bx[i],bt[j]);row.append(v(xy,grade(xy)-(.006 if role==2 else 0.)))
        top.append(row)
    for j in nt:
        for i in nx:
            var a:Vector3=top[j][i];var b:Vector3=top[j][i+1];var c:Vector3=top[j+1][i+1];var d:Vector3=top[j+1][i]
            var an:=outline_normal(Vector2(a.x,-a.z));var bn:=outline_normal(Vector2(b.x,-b.z));var cn:=outline_normal(Vector2(c.x,-c.z));var dn:=outline_normal(Vector2(d.x,-d.z))
            tri(a,b,c,Vector3.UP,role,[an,bn,cn]);tri(a,c,d,Vector3.UP,role,[an,cn,dn])
    var ring:=PackedVector3Array()
    for i in nx:ring.append(top[0][i])
    for j in nt:ring.append(top[j][nx])
    for i in range(nx,0,-1):ring.append(top[nt][i])
    for j in range(nt,0,-1):ring.append(top[j][0])
    var mid:=Vector2((x0+x1)*.5,(t0+t1)*.5)
    var shoulders:=PackedVector3Array();var bottoms:=PackedVector3Array()
    for i in ring.size():
        var a:=ring[i]
        if role==2:
            # No bevel here: exact top endpoint, not an approximate remapping across a 4mm joint.
            shoulders.append(a);bottoms.append(Vector3(a.x,-.03,a.z));continue
        var xx:=x0+(a.x-bx[0])/(bx[-1]-bx[0])*size.x;var tz:=t0+(-a.z-bt[0])/(bt[-1]-bt[0])*size.y;var dif:=Vector2(xx-a.x,tz+a.z).length()
        shoulders.append(v(Vector2(xx,tz),a.y-minf(.0021,dif*.88)));bottoms.append(v(Vector2(xx,tz),-.03))
    for i in ring.size():
        var j:=(i+1)%ring.size();var dir:=Vector3((ring[i].x+ring[j].x)*.5-mid.x,0.,(ring[i].z+ring[j].z)*.5+mid.y).normalized()
        quad(ring[i],ring[j],shoulders[j],shoulders[i],(dir+Vector3.UP).normalized(),role)
        quad(shoulders[i],shoulders[j],bottoms[j],bottoms[i],dir,role)
        tri(bottoms[i],bottoms[j],v(mid,-.03),Vector3.DOWN,role)
func endexact(a:Vector2,b:Vector2,u:float)->Vector2:
    if u<=0.:return a
    if u>=1.:return b
    return a.lerp(b,u)
func rim_profile(i:int,u:float,row:int,bed:bool)->Vector3:
    var outer:=endexact(OUTER[i],OUTER[(i+1)%4],u);var inner:=endexact(INNER[i],INNER[(i+1)%4],u);var dist:=outer.distance_to(inner)
    var heal:=0.
    # One particular planted-street side rub and a different smaller corner nib.
    if not bed and (i==0 or i==3):
        var center:=.69 if i==0 else .41;var amp:=.0027 if i==0 else .0018;var a:=(u-center)/(.047 if i==0 else .032)
        if absf(a)<1.:heal=amp*pow(1-a*a,2)*(1.+.46*a)
    var qq:Array
    if bed:qq=[[0.,-.030],[0.,.0897],[1.,.0897],[1.,-.030]]
    else:qq=[[0.,-.030],[0.,.0923],[.0012/dist,.0944],[.0035/dist,.0955],[1.-(.0042+heal)/dist,.0947-heal*.54],[1.-(.0011+heal*.8)/dist,.0934-heal],[1.,.0909-heal*.7],[1.,.0813],[1.,-.030]]
    var f:float=qq[row][0] # inner return stays vertical at the physical soil contact
    return v(endexact(outer,inner,f),qq[row][1])
func rim_side(i:int,a:float,b:float,bed:bool,near_mesh:bool)->void:
    var length:=OUTER[i].distance_to(OUTER[(i+1)%4]);var steps:=1 if bed else ceili((b-a)*length/(.039 if near_mesh else .108));var us:=blend_grid(a,b,maxi(steps,1))
    var idx:=4 if bed else 9;var role:=2 if bed else 1;var outp:=(OUTER[i]+OUTER[(i+1)%4]-INNER[i]-INNER[(i+1)%4])*.5;var outward:=Vector3(outp.x,0,-outp.y).normalized()
    for k in us.size()-1:
        var lo:=us[k];var hi:=us[k+1]
        for j in idx:
            var l:=(j+1)%idx;var v0:=rim_profile(i,lo,j,bed);var v1:=rim_profile(i,hi,j,bed);var v2:=rim_profile(i,hi,l,bed);var v3:=rim_profile(i,lo,l,bed)
            var normal:Vector3
            if bed:normal=[outward,Vector3.UP,-outward,Vector3.DOWN][j]
            else:normal=[outward,(outward+Vector3.UP).normalized(),(Vector3.UP+outward*.35).normalized(),Vector3.UP,(Vector3.UP-outward*.5).normalized(),(-outward+Vector3.UP*.35).normalized(),-outward,-outward,Vector3.DOWN][j]
            var xy:=[]
            if not bed:
                for item in [[v0,lo],[v1,hi],[v2,hi],[v3,lo]]:
                    var pp:Vector3=item[0];var u:float=item[1];var outer:=endexact(OUTER[i],OUTER[(i+1)%4],u)
                    var h:=Vector2(pp.x,-pp.z).distance_to(outer) if absf(normal.y)>.65 else .1+pp.y
                    xy.append(uv(pp,normal,1,i,minf(u*length,.999),h))
            quad(v0,v1,v2,v3,normal,role,xy)
    for endi in 2:
        var u:=a if endi==0 else b
        if bed and (u<=0. or u>=1.):continue # paired miter halves join here; no coincident hidden caps.
        var n:=Vector3(OUTER[(i+1)%4].x-OUTER[i].x,0,-(OUTER[(i+1)%4].y-OUTER[i].y)).normalized()*(1. if endi==1 else -1.)
        var cen:=v(endexact(OUTER[i],OUTER[(i+1)%4],u).lerp(endexact(INNER[i],INNER[(i+1)%4],u),.51),.050);for j in idx:
            var v0:=rim_profile(i,u,j,bed);var v1:=rim_profile(i,u,(j+1)%idx,bed)
            var uvs:=[]
            if not bed:
                for pp:Vector3 in [v0,v1,cen]:uvs.append(uv(pp,n,1,i,clampf(.12+minf(pp.distance_to(cen),.14),0.,1.),.1+pp.y))
            tri(v0,v1,cen,n,role,[],uvs)
func hread(i:int,j:int)->float:
    var p:=img.get_pixel(i,j);return float(p.r8)/255.
func soil_h(a:float,b:float)->float:
    var x:=a*(img.get_width()-1);var y:=b*(img.get_height()-1);var i:=floori(x);var j:=floori(y);var ii:=mini(i+1,img.get_width()-1);var jj:=mini(j+1,img.get_height()-1)
    var h:=lerpf(lerpf(hread(i,j),hread(ii,j),x-i),lerpf(hread(i,jj),hread(ii,jj),x-i),y-j)
    var e:=minf(minf(a,1.-a)*.57,minf(b,1.-b)*.97);var wet:=smoothstep(0.,.04,e)
    # Shallow localized depression from watering, not fake random specks.
    var bowl:=pow(maxf(0.,sin(PI*a)*sin(PI*b)),1.15);var east:=pow(sin(PI*a),2.)*smoothstep(.05,.83,b)*(1.-smoothstep(.85,1.,b))
    return .0755-.0125*bowl-.0037*east+.015*(h-.5)*wet*scan_relief
func soil(near_mesh:bool)->void:
    var nx:=58 if near_mesh else 12;var nz:=98 if near_mesh else 22;var p:Array=[];var n:Array=[]
    for j in nz+1:
        var row:=PackedVector3Array();var rn:=PackedVector3Array()
        for i in nx+1:
            var a:=float(i)/nx;var b:=float(j)/nz;row.append(v(Vector2(lerpf(I0.x,I1.x,a),lerpf(I0.y,I1.y,b)),soil_h(a,b)));rn.append(Vector3.ZERO)
        p.append(row);n.append(rn)
    for j in nz+1:
        for i in nx+1:
            var dx:Vector3=p[j][mini(i+1,nx)]-p[j][maxi(0,i-1)];var dt:Vector3=p[mini(j+1,nz)][i]-p[maxi(0,j-1)][i];n[j][i]=dx.cross(dt).normalized()
    for j in nz:
        for i in nx:
            tri(p[j][i],p[j][i+1],p[j+1][i+1],Vector3.UP,3,[n[j][i],n[j][i+1],n[j+1][i+1]]);tri(p[j][i],p[j+1][i+1],p[j+1][i],Vector3.UP,3,[n[j][i],n[j+1][i+1],n[j+1][i]])
    var border:=PackedVector3Array()
    for i in nx:border.append(p[0][i])
    for j in nz:border.append(p[j][nx])
    for i in range(nx,0,-1):border.append(p[nz][i])
    for j in range(nz,0,-1):border.append(p[j][0])
    for j in border.size():
        var a:=border[j];var b:=border[(j+1)%border.size()];var c:=Vector3(b.x,-.03,b.z);var d:=Vector3(a.x,-.03,a.z);var m:=v((I0+I1)*.5,-.03);var o:=((a+b)*.5-m);o.y=0.
        quad(a,b,c,d,o,3);tri(d,c,m,Vector3.DOWN,3)
func build(near_mesh:bool)->ArrayMesh:
    tools=[]
    for m:Material in [cast_material,stone_material,joint_material,soil_material]:
        var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(m);tools.append(st)
    for rec:Vector4 in [Vector4(.2,0.,2.,.438),Vector4(.2,1.562,2.,2.),Vector4(.2,.442,.353,1.558),Vector4(1.067,.442,2.,1.558)]:rectangular_panel(rec,0,near_mesh)
    for rec:Vector4 in [Vector4(.2,.438,2.,.442),Vector4(.2,1.558,2.,1.562),Vector4(.353,.442,.357,1.558),Vector4(1.063,.442,1.067,1.558)]:rectangular_panel(rec,2,near_mesh)
    for i in 4:
        var g:=.0018/OUTER[i].distance_to(OUTER[(i+1)%4]);rim_side(i,0.,g,true,near_mesh);rim_side(i,g,1.-g,false,near_mesh);rim_side(i,1.-g,1.,true,near_mesh)
    soil(near_mesh)
    var mesh:=ArrayMesh.new();for st:SurfaceTool in tools:st.generate_tangents();st.index();st.commit(mesh)
    mesh.resource_name="D-SIDEWALK-005 "+("Near" if near_mesh else "Far");return mesh
