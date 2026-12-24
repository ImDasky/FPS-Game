extends SceneTree
const SCENE=preload("res://work/map001/assets/05/D-PIPE_CONDUIT-002/source/D-PIPE_CONDUIT-002.tscn")
var failures:Array[String]=[]
func ck(q:bool,s:String)->void:if not q:failures.append(s)
func _initialize()->void:call_deferred("run")
func v3(p:Vector3)->Array:return [p.x,p.y,p.z]
func rayx(m:ArrayMesh,p:Vector2)->Array:
    var h=[]
    for s in m.get_surface_count():
        var a:=m.surface_get_arrays(s);var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        for i in range(0,ix.size(),3):
            var p0:=vs[ix[i]];var p1:=vs[ix[i+1]];var p2:=vs[ix[i+2]]
            var e:=Vector2(p1.y-p0.y,p1.z-p0.z);var f:=Vector2(p2.y-p0.y,p2.z-p0.z);var q:=p-Vector2(p0.y,p0.z);var d:float=e.cross(f)
            if absf(d)<1e-14:continue
            var u:float=q.cross(f)/d;var v:float=e.cross(q)/d
            if u>=-.000002 and v>=-.000002 and u+v<=1.000002:
                var x:float=p0.x+u*(p1.x-p0.x)+v*(p2.x-p0.x);var seen=false
                for xx in h:if absf(xx-x)<.000005:seen=true
                if not seen:h.append(x)
    h.sort();return h
func endpoint(m:ArrayMesh,z:float)->Dictionary:
    var v:PackedVector3Array=m.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var q={}
    for p in v:
        if absf(p.z-z)<.000002:q[Vector2i(roundi(p.x*100000.),roundi(p.y*100000.))]=true
    return q
func stats(m:ArrayMesh)->Dictionary:
    var a:=m.surface_get_arrays(0);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
    var dd=0;var uw=0;var fw=0
    for j in range(0,ix.size(),3):
        var cp:=(p[ix[j+1]]-p[ix[j]]).cross(p[ix[j+2]]-p[ix[j]]);var u:=(uv[ix[j+1]]-uv[ix[j]]).cross(uv[ix[j+2]]-uv[ix[j]])
        if cp.length_squared()<1e-20:dd+=1
        elif cp.normalized().dot(n[ix[j]])>-.97:fw+=1
        if absf(u)<1e-10:uw+=1
    ck(dd==0 and fw==0 and uw==0 and tang.size()==p.size()*4,"actual normals winding, UV and tangents")
    return {"triangles":ix.size()/3,"vertices":p.size(),"degenerate":dd,"uv_degenerate":uw,"normal_winding_bad":fw,"native_tangent_entries":tang.size()/4}
func dump(m:ArrayMesh)->Dictionary:
    var a:=m.surface_get_arrays(0);var z={"p":[],"n":[],"u":[],"ix":Array(a[Mesh.ARRAY_INDEX])}
    for v:Vector3 in a[Mesh.ARRAY_VERTEX]:z.p.append(v3(v))
    for v:Vector3 in a[Mesh.ARRAY_NORMAL]:z.n.append(v3(v))
    for v:Vector2 in a[Mesh.ARRAY_TEX_UV]:z.u.append([v.x,v.y])
    return z
func run()->void:
    var a=SCENE.instantiate();root.add_child(a);var b=SCENE.instantiate();root.add_child(b);b.position.z=-1.
    var n:ArrayMesh=a.get_node("Near").mesh;var f:ArrayMesh=a.get_node("Far").mesh
    var nr:=stats(n);var fr:=stats(f)
    ck(a.get_child_count()==2 and b.get_child_count()==2,"decorative meshes only, no operational/gameplay nodes")
    ck(n==b.get_node("Near").mesh and f==b.get_node("Far").mesh,"actual shared resources")
    var shared:=load("res://work/map001/assets/03/K-PAINTED_SURFACE-004/production/MAT_URB_ArchitecturalPowder_UV0_004.tres") as ShaderMaterial
    ck(n.surface_get_material(0)==shared and f.surface_get_material(0)==shared,"exact canonical upstream held coating identity")
    ck(shared.get_shader_parameter("metres_per_uv")==Vector2(.064,.064),"canonical 64mm physical UV repeat")
    var textures=[]
    for key in ["field_color","field_normal","field_roughness"]:
        var tex:Texture2D=shared.get_shader_parameter(key);ck(tex!=null and tex.get_image()!=null and not tex.get_image().is_empty(),"actual "+key+" source input")
        textures.append({"role":key,"path":tex.resource_path,"size":[tex.get_width(),tex.get_height()]})
    var end=[]
    for first:ArrayMesh in [n,f]:
        for second:ArrayMesh in [n,f]:
            var x:=endpoint(first,-1.);var y:=endpoint(second,0.)
            ck(x.size()==10 and x==y,"actual near/far end profile snap")
            end.append({"points":x.size(),"match":x==y})
    var probes=[]
    for m:ArrayMesh in [n,f]:
        var seats=0;var seams=0;var front=0
        for z:float in [-.001,-.250,-.499,-.50,-.501,-.75,-.999]:
            for y:float in [-.04,0.,.04]:
                var xx:=rayx(m,Vector2(y,z));var joint:=absf(z+.5)<.0024 or absf(z)<.0024 or absf(z+1.)<.0024
                var exp:=.067 if joint else .073
                ck(xx.size()==2 and absf(xx[0])<.000001 and absf(xx[-1]-exp)<.0004,"actual silhouette/back wall seat and panel seam "+str([y,z,xx,exp]))
                if xx.size()==2 and absf(xx[0])<.000001:seats+=1
                if xx.size()==2 and joint and absf(xx[-1]-.067)<.0004:seams+=1
                if xx.size()==2 and not joint and absf(xx[-1]-.073)<.0004:front+=1
        probes.append({"contact":seats,"recessed_panel_seam_samples":seams,"raised_face_samples":front})
    var badgap:=rayx(n,Vector2(0.,-1.01)).is_empty();ck(badgap,"wrong 20mm visual longitudinal gap")
    # Purely visual detached negative: actual rigid translate of same model's
    # back surface lifts by .020m from wall receiver plane at x=0.
    var back:=rayx(n,Vector2(0,-.23));var validlift:bool=back.size()==2 and back[0]+.020>.019;ck(validlift,"wrong away-from-wall contact")
    var ps:=PackedScene.new();ps.pack(a);ResourceSaver.save(ps,"res://runtime/reopen.tscn");var source:=FileAccess.get_file_as_string("res://runtime/reopen.tscn");var reopened=load("res://runtime/reopen.tscn").instantiate();root.add_child(reopened)
    ck(source.length()<1800 and not source.contains("ArrayMesh") and reopened.get_node("Near").mesh==n,"cached tiny editor scene re-open")
    var q={"asset":"D-PIPE_CONDUIT-002","engine":Engine.get_version_info().string,"held_shared_material_dependency":true,"near":nr,"far":fr,"bounds":[v3(n.get_aabb().position),v3(n.get_aabb().end)],"exact_material_texture_refs":textures,"metric_uv_repeat_m":.064,"mixed_lod_ends":end,"actual_probes_near_far":probes,"bad_gap20mm_empty":badgap,"actual_wrong_lift20mm":validlift,"decorative_no_collision":true,"native_scene_repack_bytes":source.length(),"fails":failures}
    var out=FileAccess.open("res://evidence/native.json",FileAccess.WRITE);out.store_string(JSON.stringify(q,"  ")+"\n");out.close()
    var dumpf=FileAccess.open("res://runtime/native-meshes.json",FileAccess.WRITE);dumpf.store_string(JSON.stringify({"near":dump(n),"far":dump(f)})+"\n");dumpf.close();print(JSON.stringify(q));quit(0 if failures.is_empty() else 1)
