@tool
extends Node3D
## Purely visual inert wall cover art. Solid closed model, no service cavity,
## wiring/plumbing/fasteners/working components or collision. Game art only.
@export var powder:Material
static var cache:Dictionary={}
var st:SurfaceTool
# Cross section is in illustrative visual metres; back x=0 is literal contact.
const BODY:Array[Vector2]=[Vector2(0,-.065),Vector2(0,.065),Vector2(.003,.072),Vector2(.015,.075),Vector2(.052,.075),Vector2(.064,.071),Vector2(.071,.064),Vector2(.073,.056),Vector2(.073,-.056),Vector2(.071,-.064),Vector2(.064,-.071),Vector2(.052,-.075),Vector2(.015,-.075),Vector2(.003,-.072)]
const BED:Array[Vector2]=[Vector2(0,-.065),Vector2(0,.065),Vector2(.003,.070),Vector2(.051,.070),Vector2(.063,.064),Vector2(.067,.056),Vector2(.067,-.056),Vector2(.063,-.064),Vector2(.051,-.070),Vector2(.003,-.070)]
func _ready()->void:
    if powder==null:push_error("D-PIPE_CONDUIT-002 requires the canonical existing K-PAINTED_SURFACE-004 native material.");return
    var id:=powder.get_rid()
    if not cache.has(id):cache[id]=[build(true),build(false)]
    var fam:Array=cache[id]
    for i in 2:
        var label:="Near" if i==0 else "Far"
        var o:=get_node_or_null(label) as MeshInstance3D
        if o==null:o=MeshInstance3D.new();o.name=label;add_child(o)
        o.mesh=fam[i];o.visibility_range_begin=0. if i==0 else 10.;o.visibility_range_end=10. if i==0 else 60.;o.visibility_range_begin_margin=.5 if i==1 else 0.;o.visibility_range_end_margin=.5 if i==0 else 0.
# Canonical 64mm per UV repeat is required by unchanged upstream powder UV0
# shader. Authored metric UV goes continuously around rounded cross-section
# instead of a dominant-axis projection that changes at a bevel.
func length_along(profile:Array[Vector2])->Array[float]:
    var result:Array[float]=[0.]
    for i in range(1,profile.size()):result.append(result[-1]+profile[i].distance_to(profile[i-1]))
    result.append(result[-1]+profile[-1].distance_to(profile[0]));return result
func emit(a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,n:Vector3)->void:
    var cp:=(b-a).cross(c-a)
    if cp.length_squared()<1e-20:return
    if cp.dot(n)>0.:
        var q:=b;b=c;c=q;var t:=ub;ub=uc;uc=t;cp=-cp
    var w:=-cp.normalized()
    for item in [[a,ua],[b,ub],[c,uc]]:
        st.set_uv(item[1]);st.set_normal(w);st.add_vertex(item[0])
func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,ud:Vector2,n:Vector3)->void:
    emit(a,b,c,ua,ub,uc,n);emit(a,c,d,ua,uc,ud,n)
func prism(a:float,b:float,base_profile:Array[Vector2],near:bool,isbed:bool)->void:
    var profile:Array[Vector2]=[]
    for q in base_profile:
        profile.append(q)
        # A few measured local geometry stations in the wide visual face
        # prevent a shoulder indentation interpolating down the full height.
        if near and not isbed and absf(q.x-.073)<.00001 and q.y>.05:
            for y:float in [.052,.046,.034,.020,0.,-.020,-.034,-.046,-.052]:profile.append(Vector2(.073,y))
    var steps:=1 if isbed else (22 if near else 4)
    var ss:Array[float]=[]
    for i in steps+1:ss.append(lerpf(a,b,float(i)/steps))
    # Only two local pressed-shell dents on the outer visual profile; no
    # realistic engineering or internal shape added. End profiles never move.
    if near and not isbed:
        for c:float in [.214,.77]:
            for d:float in [-.032,-.018,0.,.018,.032]:
                if c+d>a+.0003 and c+d<b-.0003:ss.append(c+d)
    ss.sort();var clean:Array[float]=[]
    for v in ss:
        if clean.is_empty() or v-clean[-1]>.0001:clean.append(v)
    var inds:=length_along(profile);var rings:Array=[]
    for s:float in clean:
        var ring:Array[Vector3]=[]
        for i in profile.size():
            var p:=profile[i]
            if near and not isbed and p.x>.06:
                var f:=.0018*exp(-pow((s-.214)/.014,2.)-pow((p.y+.047)/.009,2.))
                f+=.0011*exp(-pow((s-.77)/.018,2.)-pow((p.y-.046)/.009,2.))
                p.x-=f
            ring.append(Vector3(p.x,p.y,-s))
        rings.append(ring)
    for j in range(clean.size()-1):
        for i in profile.size():
            var k:=(i+1)%profile.size();var d:=profile[k]-profile[i]
            var normal:=Vector3(-d.y,d.x,0.).normalized()
            var uva:=Vector2(clean[j],inds[i])/.064;var uvb:=Vector2(clean[j+1],inds[i])/.064
            var uvc:=Vector2(clean[j+1],inds[i+1])/.064;var uvd:=Vector2(clean[j],inds[i+1])/.064
            quad(rings[j][i],rings[j+1][i],rings[j+1][k],rings[j][k],uva,uvb,uvc,uvd,normal)
    for j:int in [0,rings.size()-1]:
        var p2:=PackedVector2Array()
        for p:Vector3 in rings[j]:p2.append(Vector2(p.x,p.y))
        if near and not isbed:
            var center:=Vector3(.033,0.,rings[j][0].z)
            var cu:=Vector2(center.x,center.y)/.064
            for i in p2.size():
                var j0:=(i+1)%p2.size()
                emit(rings[j][i],rings[j][j0],center,p2[i]/.064,p2[j0]/.064,cu,Vector3(0.,0.,1. if j==0 else -1.))
        else:
            var idx:=Geometry2D.triangulate_polygon(p2)
            for i in range(0,idx.size(),3):
                var f0:=idx[i];var f1:=idx[i+1];var f2:=idx[i+2]
                emit(rings[j][f0],rings[j][f1],rings[j][f2],p2[f0]/.064,p2[f1]/.064,p2[f2]/.064,Vector3(0.,0.,1. if j==0 else -1.))
func build(near:bool)->ArrayMesh:
    st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(powder)
    for i in 2:prism(.5*i+.0025,.5*(i+1)-.0025,BODY,near,false)
    for i in 3:prism(maxf(0.,i*.5-.0025),minf(1.,i*.5+.0025),BED,near,true)
    st.index();st.generate_tangents();st.optimize_indices_for_cache()
    var m:=st.commit();m.resource_name="D-PIPE_CONDUIT-002 decorative closed casing near" if near else "D-PIPE_CONDUIT-002 decorative closed casing far"
    return m
