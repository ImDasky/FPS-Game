extends SceneTree
const SCENE=preload("res://source/SM_URB_FlatSlateFragments_002.tscn")
var fails:Array[String]=[]
func ck(cond:bool,msg:String)->void:if not cond:fails.append(msg)
func v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func _initialize()->void:call_deferred("run")
func dump(m:ArrayMesh)->Dictionary:
    var a:=m.surface_get_arrays(0);var o={"p":[],"n":[],"c":[],"u":[],"idx":Array(a[Mesh.ARRAY_INDEX])}
    for p:Vector3 in a[Mesh.ARRAY_VERTEX]:o.p.append(v3(p))
    for n:Vector3 in a[Mesh.ARRAY_NORMAL]:o.n.append(v3(n))
    for c:Color in a[Mesh.ARRAY_COLOR]:o.c.append([c.r,c.g,c.b])
    for u:Vector2 in a[Mesh.ARRAY_TEX_UV]:o.u.append([u.x,u.y])
    return o
func stats(m:ArrayMesh)->Dictionary:
    var a:=m.surface_get_arrays(0);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
    var deg:=0;var bad_wind:=0;var bad_n:=0;var bad_uv:=0
    for j in range(0,ix.size(),3):
        var cross:Vector3=(p[ix[j+1]]-p[ix[j]]).cross(p[ix[j+2]]-p[ix[j]]);var us:float=(uv[ix[j+1]]-uv[ix[j]]).cross(uv[ix[j+2]]-uv[ix[j]])
        if cross.length_squared()<1e-20:deg+=1
        elif cross.normalized().dot(n[ix[j]])>-.58:bad_wind+=1
        if absf(us)<1e-12:bad_uv+=1
    for i in p.size():
        if not p[i].is_finite() or not n[i].is_finite() or absf(n[i].length()-1.)>.001:bad_n+=1
    ck(deg==0 and bad_n==0 and bad_wind==0,"geometry normals and winding "+str([deg,bad_n,bad_wind]))
    ck(bad_uv==0,"nondegenerate projected UV "+str(bad_uv))
    var b:=m.get_aabb()
    return {"triangles":ix.size()/3,"verts":p.size(),"degenerate":deg,"normal_bad":bad_n,"winding_bad":bad_wind,"uv_degenerate":bad_uv,"min":v3(b.position),"max":v3(b.end),"size":v3(b.size)}
func heights(mesh:ArrayMesh,at:Vector2)->Array:
    var a:=mesh.surface_get_arrays(0);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
    var ys=[]
    for j in range(0,ix.size(),3):
        var v0:=p[ix[j]];var v1:=p[ix[j+1]];var v2:=p[ix[j+2]]
        # Double precision scalar barycentrics avoid the generic segment
        # epsilon discarding the very small near fracture triangles.
        var u0:float=v1.x-v0.x;var u1:float=v1.z-v0.z;var w0:float=v2.x-v0.x;var w1:float=v2.z-v0.z
        var den:float=u0*w1-u1*w0
        if absf(den)<1.e-14:continue
        var q0:float=at.x-v0.x;var q1:float=at.y-v0.z
        var aa:float=(q0*w1-q1*w0)/den;var bb:float=(u0*q1-u1*q0)/den
        if aa<-.00001 or bb<-.00001 or aa+bb>1.00001:continue
        var ht:float=v0.y+aa*(v1.y-v0.y)+bb*(v2.y-v0.y)
        var found:=false
        for h in ys:
            if absf(h-ht)<.00001:found=true
        if not found:ys.append(ht)
    ys.sort();return ys
func run()->void:
    var a=SCENE.instantiate();root.add_child(a);var b=SCENE.instantiate();root.add_child(b)
    var n:ArrayMesh=a.get_node("Near").mesh;var f:ArrayMesh=a.get_node("Far").mesh
    var near=stats(n);var far=stats(f)
    ck(far.triangles<near.triangles*.4,"far simplification")
    ck(n==b.get_node("Near").mesh and f==b.get_node("Far").mesh,"reusable cached visual meshes")
    var m:ShaderMaterial=n.surface_get_material(0);var t:Texture2D=m.get_shader_parameter("slate_micro");var i:=t.get_image()
    ck(i.get_size()==Vector2i(384,384) and i.has_mipmaps(),"native periodic material image and mip chain")
    var mip:=i.get_mipmap_count();i=i.duplicate();i.clear_mipmaps();i.convert(Image.FORMAT_RGB8)
    var orig:=Image.new();ck(orig.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path))==OK,"actual source skin decodes");orig.convert(Image.FORMAT_RGB8)
    ck(orig.get_data()==i.get_data(),"exact packed source channel bytes")
    var samples=[]
    for center:Vector2 in [Vector2(-.034,-.008),Vector2(.198,.080),Vector2(-.126,.153)]:
        for p in [center,center+Vector2(.009,0),center+Vector2(0,.009)]:
            var ns:=heights(n,p);var fs:=heights(f,p)
            var ok:bool=ns.size()>=2 and fs.size()>=2 and ns[0]<-.010 and ns[-1]>.015 and fs[0]<-.010 and fs[-1]>.014 and absf(ns[-1]-fs[-1])<.005
            ck(ok,"real ground through each component and similar LOD crest "+str(p)+" "+str([ns,fs]))
            var raised_neg:bool=ns.size()>=2 and ns[0]+.052>.025
            ck(raised_neg,"deliberately moved support should be above grade")
            samples.append({"position":[p.x,p.y],"near_levels":ns,"far_levels":fs,"raised_52mm_clears_ground":raised_neg})
    var ps:=PackedScene.new();ps.pack(a);ResourceSaver.save(ps,"res://runtime/small-authoring-reopen.tscn")
    var data:=FileAccess.get_file_as_string("res://runtime/small-authoring-reopen.tscn");var reopen=load("res://runtime/small-authoring-reopen.tscn").instantiate();root.add_child(reopen)
    ck(data.length()<1200 and not data.contains("PackedByteArray") and reopen.get_node("Near").mesh==n,"small editable repack")
    var proof={"asset":"I-ROCK-002","engine":Engine.get_version_info().string,"near":near,"far":far,"ground_samples":samples,"cached_meshes":n==b.get_node("Near").mesh and f==b.get_node("Far").mesh,"repacked_bytes":data.length(),"texture":{"size":[384,384],"mips":mip,"source_bytes_match":orig.get_data()==i.get_data()},"collision":"none; cosmetic near-ground cluster, place only outside actual walk/contact volume unless explicitly integrated elsewhere","fails":fails}
    var ff:=FileAccess.open("res://evidence/native.json",FileAccess.WRITE);ff.store_string(JSON.stringify(proof,"  ")+"\n");ff.close()
    var fd:=FileAccess.open("res://runtime/native-meshes.json",FileAccess.WRITE);fd.store_string(JSON.stringify({"near":dump(n),"far":dump(f)})+"\n");fd.close()
    print(JSON.stringify(proof));quit(0 if fails.is_empty() else 1)
