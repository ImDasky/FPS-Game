@tool
extends Node3D
## D-GRATE-002. Original square pavement insert for a fictional game.
## Geometry, edge contours and material finish are editable below in metres.
## One mesh per LOD cached across instantiated copies; no per-frame processing.
const SURFACE = preload("CastGrate.tres")
static var _cache: Dictionary = {}
var st: SurfaceTool
var detail := true

func _ready() -> void:
    # Unowned visual children are runtime/editor preview objects only: saving
    # this editable scene must never embed hundreds of kilobytes of mesh cache.
    for i in 2:
        if not _cache.has(i):
            _cache[i] = build_model(i == 0)
        var label:="Near" if i==0 else "Far"
        var lod:=get_node_or_null(label) as MeshInstance3D
        if lod==null:
            lod=MeshInstance3D.new();lod.name=label;add_child(lod)
        lod.mesh=_cache[i]
        lod.visibility_range_begin=0.0 if i==0 else 12.0
        lod.visibility_range_end=12.0 if i==0 else 55.0
        lod.visibility_range_begin_margin=0.0 if i==0 else .5
        lod.visibility_range_end_margin=.5 if i==0 else 0.0

func attrs(p:Vector3, n:Vector3, finish:float, tint:float) -> Color:
    # Wear belongs to exposed ridges; remnant mineral bloom belongs to captured
    # joints. Smooth asymmetrical masks avoid spraying arbitrary damage.
    var foot := exp(-pow((p.z+.57*p.x+.035)/.098,2.0))
    var contact := .25 + .69*foot + .14*exp(-pow((p.x-.18)/.055,2.0))
    var bloom := 0.64*exp(-((p.x+.131)*(p.x+.131)*470.0+(p.z-.183)*(p.z-.183)*380.0))
    bloom += 0.4*exp(-((p.x-.195)*(p.x-.195)*650.0+(p.z+.201)*(p.z+.201)*440.0))
    return Color(clampf(finish*contact,0.0,1.0),clampf((1.0-finish)*tint*(.26+1.44*bloom+.33*clampf(-p.y/.035,0.,1.)),0.0,1.0),clampf(.43+0.18*sin(8.0*p.x-3.0*p.z)+0.14*cos(12.0*p.z),0.,1.),1)

func emit(a:Vector3,b:Vector3,c:Vector3,desired:Vector3,finish:float,tint:float) -> void:
    var cp := (b-a).cross(c-a)
    if cp.length_squared()<1.0e-21: return
    # Godot front faces are clockwise when viewed from outside. Explicit vertex
    # normals are physical, not synthetic normal-map normals.
    if cp.dot(desired)>0.0:
        var tmp:=b; b=c; c=tmp; cp=-cp
    var n := -cp.normalized()
    for p:Vector3 in [a,b,c]:
        var uv:Vector2
        if abs(n.y)>=max(abs(n.x),abs(n.z)): uv=Vector2(p.x,p.z)
        elif abs(n.x)>abs(n.z): uv=Vector2(p.z,p.y)
        else: uv=Vector2(p.x,p.y)
        st.set_uv((uv+Vector2(.27,.27))/.54)
        st.set_color(attrs(p,n,finish,tint))
        st.set_normal(n)
        st.add_vertex(p)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3,finish:float,tint:float) -> void:
    emit(a,b,c,n,finish,tint)
    emit(a,c,d,n,finish,tint)

func aperture_frame(profile:Array,base:float,radius:float,outer:bool) -> void:
    var tags:Array[Vector2] = []
    var steps:=5 if detail else 2
    for k in 4:
        for j in range(steps+1):
            tags.append(Vector2(k,float(j)/steps))
        # Extra straight-run stations permit local cast-edge irregularities
        # without dividing a perfectly flat side into artificial decoration.
        var extra:=6 if detail else 2
        for j in range(1,extra):
            tags.append(Vector2(k,1.0+float(j)/extra))
    var rings:Array=[]
    for pp:Vector2 in profile:
        var ring:Array[Vector3]=[]
        for t in tags:
            var k:=int(t.x)
            var a:=t.y
            var corner:=Vector2(1 if k==0 or k==3 else -1,1 if k<2 else -1)
            var angle:=float(k)*PI*.5+minf(a,1.)*PI*.5
            var bcenter:=corner*(base-radius)
            var vec:=Vector2(cos(angle),sin(angle))
            var xy:=bcenter+vec*(radius+pp.x-base)
            if a>1.:
                var nxt:Vector2=Vector2(1 if ((k+1)%4)==0 or ((k+1)%4)==3 else -1,1 if ((k+1)%4)<2 else -1)*(base-radius)+vec*(radius+pp.x-base)
                xy=xy.lerp(nxt,a-1.)
            var localcut:=0.
            if detail and outer and pp.x > base-.005:
                localcut = .0018*exp(-pow((xy.x-.087)/.012,2.))*exp(-pow((xy.y+.266)/.009,2.))
            xy -= vec*localcut
            ring.append(Vector3(xy.x,pp.y-.35*localcut,xy.y))
        rings.append(ring)
    for i in profile.size():
        var ii:=(i+1)%profile.size()
        var delta:Vector2=profile[ii]-profile[i]
        for j in tags.size():
            var jj:=(j+1)%tags.size()
            var mid:Vector3=(rings[i][j]+rings[i][jj])*.5
            var dir := Vector3(mid.x,0.,mid.z).normalized()
            var face := dir*delta.y+Vector3.UP*(-delta.x)
            var upward := clampf((-delta.x)/maxf(delta.length(),.000001),0.,1.)
            var shininess := .16+.46*upward
            if i==2 or i==4: shininess+=.20
            quad(rings[i][j],rings[i][jj],rings[ii][jj],rings[ii][j],face,shininess,1.0 if pp_height(profile[i])<-.013 else .54)

func pp_height(p:Vector2) -> float: return p.y

func bar(centerline:Array[Vector2], width:float, top:float, bottom:float, seed:float, upper:bool) -> void:
    var prof:Array[Vector2]
    if detail:
        prof=[Vector2(-.39,bottom),Vector2(-.50,bottom+.0017),Vector2(-.49,top-.0024),Vector2(-.43,top-.00075),Vector2(-.29,top),Vector2(.02,top+.00055),Vector2(.32,top-.00010),Vector2(.44,top-.00085),Vector2(.50,top-.0025),Vector2(.49,bottom+.0018),Vector2(.39,bottom)]
    else:
        prof=[Vector2(-.44,bottom),Vector2(-.50,top-.002),Vector2(-.32,top),Vector2(.32,top),Vector2(.50,top-.002),Vector2(.44,bottom)]
    var rings:Array=[];var sides:Array[Vector2]=[]
    for j in centerline.size():
        var along := (centerline[mini(j+1,centerline.size()-1)]-centerline[maxi(j-1,0)]).normalized()
        var side := Vector2(-along.y,along.x)
        sides.append(side)
        var cs:=sin(float(j)/(centerline.size()-1)*PI)
        var row:Array[Vector3]=[]
        for p:Vector2 in prof:
            var nick:=0.
            if detail and upper and j==3 and seed>4.0 and seed<6.0 and p.x<-.2 and p.y>top-.003: nick=.00095
            var off:=p.x*width*(1.+(.025*cs if detail else 0.))+nick
            var xy:=centerline[j]+side*off
            row.append(Vector3(xy.x,p.y + (.0012*cs if upper else 0.)-.32*nick,xy.y))
        rings.append(row)
    for j in range(centerline.size()-1):
        var side:Vector2=(sides[j]+sides[j+1]).normalized()
        for i in prof.size():
            var ii:=(i+1)%prof.size()
            var delta:=prof[ii]-prof[i]
            var dir:=Vector3(-side.x*delta.y,delta.x*width,-side.y*delta.y)
            var up:=clampf(dir.normalized().y,0.,1.)
            var finish:=.12+.62*up if upper else .07+.13*up
            quad(rings[j][i],rings[j+1][i],rings[j+1][ii],rings[j][ii],dir,finish,.47 if upper else .95)
    # End caps deliberately buried in the frame/spine.
    for j:int in [0,centerline.size()-1]:
        var d:Vector2=(centerline[j]-centerline[1 if j==0 else j-1]).normalized()
        for k in range(1,prof.size()-1): emit(rings[j][0],rings[j][k],rings[j][k+1],Vector3(d.x,0.,d.y),.1,.73)

func build_model(near_mesh:bool) -> ArrayMesh:
    detail=near_mesh
    st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(SURFACE)
    var outer:Array=[Vector2(.269,-.037),Vector2(.269,-.0042),Vector2(.2683,-.0022),Vector2(.266,-.0006),Vector2(.2635,0.),Vector2(.251,0.),Vector2(.2478,-.0011),Vector2(.246,-.0034),Vector2(.246,-.037)]
    var insert:Array=[Vector2(.2423,-.023),Vector2(.2423,-.0052),Vector2(.2413,-.0030),Vector2(.2390,-.0019),Vector2(.2345,-.0015),Vector2(.224,-.0015),Vector2(.221,-.0029),Vector2(.219,-.0065),Vector2(.219,-.023)]
    aperture_frame(outer,.269,.051,true)
    aperture_frame(insert,.2423,.032,false)
    # An original paired swept-arc silhouette sized for a small square bay.
    # The slender lower ties are deliberately below the direct sightline.
    for bank in [-1,1]:
        for row in range(9):
            var z0:float=(row-4)*.041
            var line:Array[Vector2]=[]
            var seg:=8 if near_mesh else 3
            for j in range(seg+1):
                var t:=float(j)/seg
                var arch:=.029*sin(t*PI*.76)-.004*t + (.005*t if bank<0 else 0.)
                line.append(Vector2(bank*(.004+.221*t),z0+arch))
            bar(line,.0117 if row%3!=0 else .0135,-.0036,-.0235,float(row)+(.3 if bank<0 else 0.),true)
    var spine:Array[Vector2]=[Vector2(0,-.222),Vector2(0,-.11),Vector2(0,0),Vector2(0,.11),Vector2(0,.222)]
    bar(spine,.018,-.0033,-.027,-1.,true)
    for x:float in [-.124,.124]:
        var tie:Array[Vector2]=[Vector2(x,-.220),Vector2(x,0),Vector2(x,.220)]
        bar(tie,.012,-.0238,-.034,-2.,false)
    st.index()
    var mesh:=weld_shading(st.commit())
    mesh.resource_name="D-GRATE-002 Near" if near_mesh else "D-GRATE-002 Far"
    return mesh

# Editing an individual profile should not require shipping six copies of every
# smooth triangle corner. Preserve real creases/UV seams; weld only compatible
# normals, tint and UVs at positions identical to a tenth of a micrometre.
func weld_shading(raw:ArrayMesh)->ArrayMesh:
    var a:=raw.surface_get_arrays(0)
    var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
    var c:PackedColorArray=a[Mesh.ARRAY_COLOR];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
    var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
    var groups:Dictionary={};var pos:=PackedVector3Array();var nr:=PackedVector3Array();var ns:=PackedVector3Array()
    var cols:=PackedColorArray();var cs:=PackedColorArray();var uv:=PackedVector2Array();var nums:=PackedInt32Array()
    var remap:=PackedInt32Array();remap.resize(p.size())
    for i in p.size():
        var key:=Vector3i((p[i]*1.0e7).round())
        if not groups.has(key):groups[key]=[]
        var choices:Array=groups[key]
        var dst:=-1
        for j:int in choices:
            if nr[j].dot(n[i])>.988 and uv[j].distance_squared_to(u[i])<1.0e-11 and absf(cols[j].r-c[i].r)<.085 and absf(cols[j].g-c[i].g)<.07:
                dst=j;break
        if dst<0:
            dst=pos.size();choices.append(dst);pos.append(p[i]);nr.append(n[i]);ns.append(n[i]);cols.append(c[i]);cs.append(c[i]);uv.append(u[i]);nums.append(1)
        else:
            ns[dst]+=n[i];cs[dst]+=c[i];nums[dst]+=1
        remap[i]=dst
    for i in pos.size():ns[i]=ns[i].normalized();cs[i]=cs[i]/float(nums[i])
    for i in ix.size():ix[i]=remap[ix[i]]
    var o:=[];o.resize(Mesh.ARRAY_MAX);o[Mesh.ARRAY_VERTEX]=pos;o[Mesh.ARRAY_NORMAL]=ns;o[Mesh.ARRAY_COLOR]=cs;o[Mesh.ARRAY_TEX_UV]=uv;o[Mesh.ARRAY_INDEX]=ix
    var result:=ArrayMesh.new();result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,o);result.surface_set_material(0,SURFACE)
    return result
