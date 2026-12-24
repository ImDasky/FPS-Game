@tool
extends Node3D
## I-ROCK-002. A new original cluster of low, weather-split slate-like pieces.
## All broad fracture ledges, chipped contours, and bed interfaces are geometry.
## Native cached meshes; no moving rigidbodies, collision or world system changes.
const MAT=preload("SlateFragment.tres")
static var cache:Dictionary={}
var st:SurfaceTool
var dense:=true
# Outlines are independent, not scaled copies of the first stone.
const A:Array[Vector2]=[Vector2(-.182,-.047),Vector2(-.118,-.098),Vector2(-.037,-.105),Vector2(.056,-.088),Vector2(.151,-.044),Vector2(.169,.012),Vector2(.116,.073),Vector2(.022,.098),Vector2(-.055,.082),Vector2(-.121,.071),Vector2(-.170,.030)]
const B:Array[Vector2]=[Vector2(-.079,-.024),Vector2(-.047,-.046),Vector2(-.006,-.051),Vector2(.067,-.032),Vector2(.075,-.005),Vector2(.049,.043),Vector2(-.019,.046),Vector2(-.071,.025)]
const C:Array[Vector2]=[Vector2(-.058,-.018),Vector2(-.019,-.043),Vector2(.038,-.021),Vector2(.060,.007),Vector2(.028,.047),Vector2(-.041,.034)]
func _ready()->void:
    for i in 2:
        if not cache.has(i):cache[i]=build_mesh(i==0)
        var key:="Near" if i==0 else "Far"
        var node:=get_node_or_null(key) as MeshInstance3D
        if node==null:
            node=MeshInstance3D.new();node.name=key;add_child(node)
        node.mesh=cache[i]
        node.visibility_range_begin=0. if i==0 else 9.
        node.visibility_range_end=9. if i==0 else 40.
        node.visibility_range_end_margin=.4 if i==0 else 0.
        node.visibility_range_begin_margin=0. if i==0 else .4

func local_to_piece(p:Vector3,yaw:float,off:Vector3)->Vector3:
    return p.rotated(Vector3.UP,yaw)+off
func scarp(t:float,w:float)->float:
    return smoothstep(-w,w,t)
func crest(p:Vector2,half_extent:Vector2,height:float,seed:float)->float:
    var x:=p.x/half_extent.x
    var z:=p.y/half_extent.y
    # Slate-like cleavage terraces should not repeat around all three pieces.
    # Distinct oblique intersecting fracture planes and an eroded exposed lip.
    var q:=float(seed)
    var main:=x*.54-z*.73+.16
    var second:=x*.88+z*.39-.48
    if q>3.0:main=x*.31+z*.88-.03;second=x*.70-z*.44+.37
    if q>6.0:main=-x*.46+z*.68+.30;second=-x*.78-z*.51+.53
    var base:=height*(.88+.15*x-.11*z)
    var jump:=.0090*scarp(main+.045*sin(z*5.+q),.055)-.0072*scarp(second,.072)
    var chip:=.0054*exp(-((x-.70)*(x-.70)*36.+(z+.26)*(z+.26)*9.))
    var texture:=.0012*sin(x*16.3+z*6.7+q)*cos(z*11.9-x*7.4)
    texture+=.0008*sin(x*37.4+z*22.7+q)*cos(z*29.8-x*6.3)
    return base+(jump-chip+texture)*clampf(height/.06,.28,1.)
func sampled_outline(outline:Array[Vector2],seed:float,divisions:int)->Array[Vector2]:
    var arr:Array[Vector2]=[]
    for j in outline.size():
        var a:=outline[j];var b:=outline[(j+1)%outline.size()]
        var out:=Vector2(b.y-a.y,-(b.x-a.x)).normalized()
        for k in divisions:
            var t:=float(k)/divisions
            var q:=a.lerp(b,t)
            # Isolated broken edges along individual outlined fracture faces.
            # Continuous contour, not independent displacement on each face.
            var chip:=sin(PI*t)*(.0031*sin(PI*t*2.+float(j)*1.83+seed)-.0050*exp(-pow((t-(.28+.19*sin(j*1.7+seed)))/.12,2.)))
            q+=out*chip*clampf((b-a).length()/.065,.30,1.0)
            arr.append(q)
    return arr
func vertex_color(p:Vector3,n:Vector3,seed:float,top_height:float)->Color:
    # Slaty bedding follows tilted mineral strata throughout the volume,
    # sheltered veins darker than exposed weathered ledges.
    var bedding:=p.y+.131*p.x-.082*p.z+.00085*sin(p.x*80.+p.z*31.+seed)
    var seam:=pow(.5+.5*sin(bedding*275.+.65*sin(p.x*45.+seed)),12.)
    var vein:=exp(-pow((bedding-.019-.0013*sin(p.x*36.-p.z*31.))/.0015,2.))
    var oxidation:=.44*exp(-((p.x+.033)*(p.x+.033)*90.+(p.z-.024)*(p.z-.024)*190.))*(.5+.5*clampf(n.y,0.,1.))
    var patina:=.13*sin(p.x*43.+p.z*16.+seed)+.09*sin(p.x*82.-p.z*49.+seed*.63)
    var lam:=clampf(.20+.43*clampf(n.y,.0,1.)+.15*sin(p.x*18.8+p.z*11.+seed)+patina-.35*seam-.25*vein,0.,1.)
    return Color(lam,oxidation,clampf(seam*.75+vein*.65,0.,1.),1.)
func tri(a:Vector3,b:Vector3,c:Vector3,d:Vector3,pivot:Vector3,yaw:float,seed:float,ht:float)->void:
    var cp:=(b-a).cross(c-a)
    if cp.length_squared()<1e-20:return
    if cp.dot(d)>0.:
        var q:=b;b=c;c=q;cp=-cp
    var n:=-cp.normalized()
    var w:=n.rotated(Vector3.UP,yaw)
    for v:Vector3 in [a,b,c]:
        var pt:=local_to_piece(v,yaw,pivot)
        var uv:Vector2
        if absf(n.y)>=maxf(absf(n.x),absf(n.z)):uv=Vector2(v.x,v.z)
        elif absf(n.x)>absf(n.z):uv=Vector2(v.z,v.y)
        else:uv=Vector2(v.x,v.y)
        st.set_uv((uv+Vector2(.28,.28))/.56)
        st.set_color(vertex_color(v,n,seed,ht))
        st.set_normal(w);st.add_vertex(pt)
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3,pivot:Vector3,yaw:float,seed:float,ht:float)->void:
    # Alternate quad diagonals by segment to avoid repeating directional shading.
    if a.distance_squared_to(c)>b.distance_squared_to(d):
        tri(a,b,d,n,pivot,yaw,seed,ht);tri(b,c,d,n,pivot,yaw,seed,ht)
    else:
        tri(a,b,c,n,pivot,yaw,seed,ht);tri(a,c,d,n,pivot,yaw,seed,ht)

# A single specific corner of the main slate has a hard oblique cleaved face.
# Project toward one slanted cleavage plane rather than shaving each ring
# by the same amount; crown and side break at the same physical boundary.
func diagonal_face(p:Vector3,seed:float)->Vector3:
    if seed>2.0:return p
    var plane:=Vector3(.70,1.32,.72)
    var signed:=plane.dot(p)-.145
    if signed<=0.:return p
    # Retain a very small spread of original intersections so compressed
    # triangular material cells do not collapse onto identical coordinates.
    return p-plane*(signed*.94/plane.length_squared())
func fragment(outline:Array[Vector2],ext:Vector2,pivot:Vector3,yaw:float,seed:float,ht:float)->void:
    var rim:=sampled_outline(outline,seed,7 if dense else 3)
    var rings:Array=[]
    # A low bed and real irregular exposed ledges across sidewall layers.
    # Top border is softer, the narrower undercut layers remain sharply legible.
    var stages:Array[Vector2]=[Vector2(.78,-.015),Vector2(.94,-.008),Vector2(1.0,.10),Vector2(1.025,.19),Vector2(.990,.25),Vector2(.948,.30),Vector2(.982,.35),Vector2(1.010,.43),Vector2(.972,.52),Vector2(.963,.57),Vector2(.998,.65),Vector2(.987,.75),Vector2(.951,.87),Vector2(.919,.955),Vector2(.884,1.)]
    if not dense:stages=[Vector2(.78,-.015),Vector2(.97,-.005),Vector2(1.01,.18),Vector2(.960,.30),Vector2(1.,.49),Vector2(.980,.67),Vector2(.919,.955),Vector2(.884,1.)]
    for r:Vector2 in stages:
        var row:Array[Vector3]=[]
        for p:Vector2 in rim:
            var frac:=clampf(r.y,0.,1.)
            var qscale:=r.x
            if r.y>=0.0 and r.y<1.0:
                var baseline:=1.-.085*pow(frac,2.)
                var az:=atan2(p.y/ext.y,p.x/ext.x)
                var strong:=.23+.52*pow(.5+.5*cos(az*1.0+seed*.44),4.)
                # One intermittent slipped bedding ledge, never identical full
                # circumferential cake layers. Fresh side fractures cut the
                # bands at different angles on each of the three stones.
                var only_one:=exp(-pow((frac-(.34+.12*sin(az+seed)))/.14,2.))
                if seed>3.0:strong*=.62
                if seed>6.0:strong*=.35
                qscale=baseline +(r.x-baseline)*strong*(.32+.68*only_one)
                if frac<.15:qscale=lerpf(r.x,qscale,.55)
                if frac>.87:qscale=lerpf(qscale,r.x,smoothstep(.87,1.,frac))
            var q:=p*qscale
            var undulation:=.0017*sin(p.x*37.9+p.y*51.7+seed*1.9)*sin(p.y*91.+p.x*23.4)
            var crest_y:=crest(p,ext,ht,seed)
            var yy:=r.y*crest_y+undulation*(sin(PI*clampf(r.y,0.,1.))*.67)
            if r.y>0. and r.y<1.:
                var tilt:=sin(PI*r.y)
                yy+=.0065*tilt*(p.x/ext.x*.38+p.y/ext.y*.47)*clampf(ht/.07,.34,1.)
            if r.y<0.:yy=r.y
            if r.y<.95 and r.y>0.:q+=p.normalized()*(undulation*clampf(ht/.06,.3,1.))
            if r.y==1.:yy=crest(q,ext,ht,seed)
            row.append(diagonal_face(Vector3(q.x,yy,q.y),seed))
        rings.append(row)
    # Wide crest actually consists of irregular close-meshed erosion/fracture fields.
    var count:=11 if dense else 4
    for i in range(1,count):
        var scale:float=.884*(1.-float(i)/count)
        var row:Array[Vector3]=[]
        for p in rim:
            var q:=p*scale
            row.append(diagonal_face(Vector3(q.x,crest(q,ext,ht,seed),q.y),seed))
        rings.append(row)
    for j in range(rings.size()-1):
        for k in rim.size():
            var kk:=(k+1)%rim.size()
            var a:Vector3=rings[j][k];var b:Vector3=rings[j][kk]
            var c:Vector3=rings[j+1][kk];var d:Vector3=rings[j+1][k]
            var mid:Vector2=(rim[k]+rim[kk])*.5
            var norm:=Vector3(mid.x,0.,mid.y).normalized()
            var cproj:=(a+b)*.5;var dproj:=(c+d)*.5;var rise:=dproj-cproj
            var outward:Vector3=norm*rise.y-Vector3.UP*norm.dot(rise)
            if j>=stages.size()-1:outward=Vector3.UP
            quad(a,b,c,d,outward,pivot,yaw,seed,ht)
    var cp:=diagonal_face(Vector3(0,crest(Vector2.ZERO,ext,ht,seed),0),seed)
    var bot:=Vector3(0,-.015,0)
    for k in rim.size():
        var kk:=(k+1)%rim.size()
        tri(rings[-1][k],rings[-1][kk],cp,Vector3.UP,pivot,yaw,seed,ht)
        tri(rings[0][k],rings[0][kk],bot,Vector3.DOWN,pivot,yaw,seed,ht)
func build_mesh(near:bool)->ArrayMesh:
    dense=near
    st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(MAT)
    fragment(A,Vector2(.182,.106),Vector3(-.034,0.,-.008),-.27,1.2,.074)
    fragment(B,Vector2(.079,.051),Vector3(.198,0.,.080),.39,4.1,.035)
    fragment(C,Vector2(.060,.047),Vector3(-.126,0.,.153),-.51,7.2,.024)
    # Exact same material is used for all pieces. Weld compatible corners
    # without destroying natural fracture shading or UV discontinuities.
    st.index()
    var m:=weld(st.commit())
    m.resource_name="I-ROCK-002 full fracture" if near else "I-ROCK-002 distance fracture"
    return m
func weld(mesh:ArrayMesh)->ArrayMesh:
    var a:=mesh.surface_get_arrays(0)
    var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var c:PackedColorArray=a[Mesh.ARRAY_COLOR];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
    var groups:Dictionary={};var pp:=PackedVector3Array();var normals0:=PackedVector3Array();var normals:=PackedVector3Array();var colors:=PackedColorArray();var mask0:=PackedColorArray();var uv:=PackedVector2Array();var ct:=PackedInt32Array()
    var rem:=PackedInt32Array();rem.resize(p.size())
    for i in p.size():
        var key:=Vector3i((p[i]*1.0e7).round())
        if not groups.has(key):groups[key]=[]
        var near_ids:Array=groups[key];var found:=-1
        for j:int in near_ids:
            if normals0[j].dot(n[i])>.82 and uv[j].distance_squared_to(u[i])<1e-10 and absf(mask0[j].r-c[i].r)<.21:
                found=j;break
        if found<0:
            found=pp.size();near_ids.append(found);pp.append(p[i]);normals.append(n[i]);normals0.append(n[i]);colors.append(c[i]);mask0.append(c[i]);uv.append(u[i]);ct.append(1)
        else:
            normals[found]+=n[i];colors[found]+=c[i];ct[found]+=1
        rem[i]=found
    for i in pp.size():normals[i]=normals[i].normalized();colors[i]/=float(ct[i])
    for j in ix.size():ix[j]=rem[ix[j]]
    var output:=[];output.resize(Mesh.ARRAY_MAX);output[Mesh.ARRAY_VERTEX]=pp;output[Mesh.ARRAY_NORMAL]=normals;output[Mesh.ARRAY_TEX_UV]=uv;output[Mesh.ARRAY_COLOR]=colors;output[Mesh.ARRAY_INDEX]=ix
    var result:=ArrayMesh.new();result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,output);result.surface_set_material(0,MAT);return result
