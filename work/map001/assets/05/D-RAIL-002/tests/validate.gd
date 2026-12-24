extends SceneTree
const C=preload("res://source/D-RAIL-002.tscn")
var failures:Array[String]=[]
func ck(q:bool,s:String)->void:if not q:failures.append(s)
func _initialize()->void:call_deferred("run")
func v3(p:Vector3)->Array:return [p.x,p.y,p.z]
func dump(m:ArrayMesh)->Array:
    var out=[]
    for i in m.get_surface_count():
        var a:=m.surface_get_arrays(i);var q={"p":[],"n":[],"u":[],"ix":Array(a[Mesh.ARRAY_INDEX])}
        for p:Vector3 in a[Mesh.ARRAY_VERTEX]:q.p.append(v3(p))
        for p:Vector3 in a[Mesh.ARRAY_NORMAL]:q.n.append(v3(p))
        for p:Vector2 in a[Mesh.ARRAY_TEX_UV]:q.u.append([p.x,p.y])
        out.append(q)
    return out
func stat(m:ArrayMesh)->Array:
    var out=[]
    for role in m.get_surface_count():
        var a:=m.surface_get_arrays(role);var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
        var dg=0;var un=0;var wn=0
        for i in range(0,ix.size(),3):
            var cp:=(verts[ix[i+1]]-verts[ix[i]]).cross(verts[ix[i+2]]-verts[ix[i]]);var proj:=(uv[ix[i+1]]-uv[ix[i]]).cross(uv[ix[i+2]]-uv[ix[i]])
            if cp.length_squared()<1e-21:dg+=1
            elif cp.normalized().dot(normals[ix[i]])>-.95:wn+=1
            if absf(proj)<1e-10:un+=1
        ck(dg==0 and wn==0 and un==0 and tan.size()==4*verts.size(),"actual mesh/UV/tangent:"+str([role,dg,wn,un]))
        out.append({"role":role,"triangles":ix.size()/3,"vertices":verts.size(),"geometry_degenerate":dg,"winding_errors":wn,"uv_degenerate":un,"material":m.surface_get_material(role).resource_path})
    return out
func vertical_projection(m:ArrayMesh,p:Vector2,axis:int)->Array:
    var hits=[]
    for role in m.get_surface_count():
        var a:=m.surface_get_arrays(role);var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        for i in range(0,ix.size(),3):
            var a0:=vs[ix[i]];var b:=vs[ix[i+1]];var c:=vs[ix[i+2]]
            # axis 0: through actual X opening on plane YZ. axis 1: seat at Y.
            var v0:=Vector2(a0.y,a0.z) if axis==0 else Vector2(a0.x,a0.z);var v1:=Vector2(b.y,b.z) if axis==0 else Vector2(b.x,b.z);var v2:=Vector2(c.y,c.z) if axis==0 else Vector2(c.x,c.z)
            var u:=v1-v0;var w:=v2-v0;var d:float=u.cross(w)
            if absf(d)<1e-14:continue
            var q:=p-v0;var aa:float=q.cross(w)/d;var bb:float=u.cross(q)/d
            if aa<-.000002 or bb<-.000002 or aa+bb>1.000002:continue
            var h:float=(a0.x+aa*(b.x-a0.x)+bb*(c.x-a0.x)) if axis==0 else (a0.y+aa*(b.y-a0.y)+bb*(c.y-a0.y))
            var seen=false
            for v in hits:if absf(h-v)<.00001:seen=true
            if not seen:hits.append(h)
    hits.sort();return hits
func cap(m:ArrayMesh,z:float)->Dictionary:
    var u={}
    var v:PackedVector3Array=m.surface_get_arrays(1)[Mesh.ARRAY_VERTEX]
    for q in v:
        if absf(q.z-z)<.000002:u[Vector2i(roundi(q.x*100000.),roundi(q.y*100000.))]=true
    return u
func run()->void:
    var a=C.instantiate();root.add_child(a);var b=C.instantiate();root.add_child(b);b.position.z=-2.
    var n:ArrayMesh=a.get_node("Near").mesh;var f:ArrayMesh=a.get_node("Far").mesh
    var nr:=stat(n);var fr:=stat(f)
    ck(n==b.get_node("Near").mesh and f==b.get_node("Far").mesh,"reused native resources for adjoining module")
    ck(a.get_child_count()==2 and b.get_child_count()==2,"no gameplay collision/body in decorative scenery")
    var mates=[]
    for mm:ArrayMesh in [n,f]:
        for nn:ArrayMesh in [n,f]:
            var send:=cap(mm,-2.);var recv:=cap(nn,0.)
            ck(send.size()==18 and send==recv,"exact shared end cross-section points "+str([send.size(),recv.size()]))
            mates.append({"all_geometric_profile_points":send.size(),"matched":send==recv})
    var openings=[];var solids=[];var seat=[]
    for m:ArrayMesh in [n,f]:
        var open_count=0;var closed_count=0
        for s:float in [.50,1.0,1.50]:
            for y:float in [.18,.25,.33]:
                var h:=vertical_projection(m,Vector2(y,-s),0);ck(h.is_empty(),"actual opening ray "+str([s,y]));if h.is_empty():open_count+=1
        for s:float in [.25,.75,1.25,1.75]:
            for y:float in [.15,.25,.35]:
                var h:=vertical_projection(m,Vector2(y,-s),0);ck(h.size()>=2 and h[0]<0. and h[-1]>0.,"actual ornament silhouette "+str([s,y]));if h.size()>=2:closed_count+=1
        openings.append(open_count);solids.append(closed_count)
        var ground=0
        for s:float in [.12,.37,.63,.95,1.05,1.42,1.73,1.94]:
            var q:=vertical_projection(m,Vector2(0.,-s),1)
            ck(q.size()>=2 and absf(q[0])<1e-5 and q[0]+.015>.01,"actual seated base and rigid +15mm wrong lift")
            if q.size()>=2 and absf(q[0])<1e-5:ground+=1
        seat.append(ground)
    var shifted_negative:=vertical_projection(n,Vector2(0.,-2.01),1).is_empty()
    ck(shifted_negative,"known 20mm longitudinal shifted gap is empty in candidate")
    # A real mesh negative in the detached fixture (not the actual asset):
    # a plane fills the whole aperture region, so all 9 rays hit triangles.
    var array:=[];array.resize(Mesh.ARRAY_MAX)
    array[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(0,.10,-.10),Vector3(0,.10,-1.90),Vector3(0,.38,-1.90),Vector3(0,.38,-.10)])
    array[Mesh.ARRAY_INDEX]=PackedInt32Array([0,1,2,0,2,3])
    var fill:=ArrayMesh.new();fill.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,array)
    var negfilled=0
    for s:float in [.50,1.,1.5]:
        for y:float in [.18,.25,.33]:
            if not vertical_projection(fill,Vector2(y,-s),0).is_empty():negfilled+=1
    ck(negfilled==9,"actual deliberately filled negative control")
    var bounds:=n.get_aabb();ck(absf(bounds.position.y)<1e-6 and absf(bounds.end.y-.45)<.00001,"defined visual height and grade")
    var ps:=PackedScene.new();ps.pack(a);ResourceSaver.save(ps,"res://runtime/reopen.tscn")
    var source:=FileAccess.get_file_as_string("res://runtime/reopen.tscn");var z=load("res://runtime/reopen.tscn").instantiate();root.add_child(z)
    ck(source.length()<1500 and not source.contains("ArrayMesh") and z.get_node("Near").mesh==n,"native small scene safe round trip")
    var d={"asset":"D-RAIL-002","engine":Engine.get_version_info().string,"native_near":nr,"native_far":fr,"near_far_end_profiles":mates,"physical_empty_apertures_near_far":openings,"physical_ornament_rays_near_far":solids,"physical_grade_contact_near_far":seat,"known_translated_gap":shifted_negative,"wrong_filled_actual_mesh_openings_blocked":negfilled,"actual_bounds":[v3(bounds.position),v3(bounds.end)],"no_game_collision":true,"native_repack_bytes":source.length(),"fails":failures}
    var report:=FileAccess.open("res://evidence/native.json",FileAccess.WRITE);report.store_string(JSON.stringify(d,"  ")+"\n");report.close()
    var mesh_data:=FileAccess.open("res://runtime/native-meshes.json",FileAccess.WRITE);mesh_data.store_string(JSON.stringify({"near":dump(n),"far":dump(f)})+"\n");mesh_data.close()
    print(JSON.stringify(d));quit(0 if failures.is_empty() else 1)
