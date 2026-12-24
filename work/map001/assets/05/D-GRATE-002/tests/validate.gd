extends SceneTree
const SCENE=preload("res://source/SM_URB_SquareInsetGrate_002.tscn")
var fails:Array[String]=[]
func check(cond:bool, msg:String) -> bool:
    if not cond: fails.append(msg)
    return cond
func v3(p:Vector3) -> Array: return [p.x,p.y,p.z]
func geom(mesh:ArrayMesh) -> Dictionary:
    var a:=mesh.surface_get_arrays(0)
    var out={"p":[],"n":[],"c":[],"u":[],"idx":Array(a[Mesh.ARRAY_INDEX])}
    for p:Vector3 in a[Mesh.ARRAY_VERTEX]: out.p.append(v3(p))
    for n:Vector3 in a[Mesh.ARRAY_NORMAL]: out.n.append(v3(n))
    for c:Color in a[Mesh.ARRAY_COLOR]: out.c.append([c.r,c.g,c.b])
    for uv:Vector2 in a[Mesh.ARRAY_TEX_UV]: out.u.append([uv.x,uv.y])
    return out
func signature(mesh:ArrayMesh)->Dictionary:
    var a:=mesh.surface_get_arrays(0)
    var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
    var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
    var norms:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
    var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
    var posbad:=0; var normalbad:=0; var uvbad:=0; var deg:=0; var badcw:=0
    for p in verts:
        if not p.is_finite(): posbad+=1
    for n in norms:
        if not n.is_finite() or absf(n.length()-1.)>.001: normalbad+=1
    for t in uv:
        if not t.is_finite() or t.x<-.004 or t.y<-.004 or t.x>1.004 or t.y>1.004: uvbad+=1
    var apertures:=0;var solid:=0
    for j in range(0,ix.size(),3):
        var na:=(verts[ix[j+1]]-verts[ix[j]]).cross(verts[ix[j+2]]-verts[ix[j]])
        if na.length_squared()<1e-20: deg+=1
        elif na.normalized().dot(norms[ix[j]])>-.98: badcw+=1
    var aabb:=mesh.get_aabb()
    return {"triangles":floori(float(ix.size())/3.),"surfaces":mesh.get_surface_count(),"vertices":verts.size(),"material":mesh.surface_get_material(0).resource_name,"posbad":posbad,"normalbad":normalbad,"uvbad":uvbad,"degenerate":deg,"windingbad":badcw,"min":v3(aabb.position),"max":v3(aabb.end),"size":v3(aabb.size)}
# Raycast the recovered native triangle geometry, not the continuous player proxy.
func visual_cast(m:ArrayMesh,x:float,z:float)->bool:
    var a:=m.surface_get_arrays(0)
    var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
    var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
    var top:=Vector3(x,.08,z);var bot:=Vector3(x,-.08,z)
    for j in range(0,ix.size(),3):
        var hit=Geometry3D.segment_intersects_triangle(top,bot,vs[ix[j]],vs[ix[j+1]],vs[ix[j+2]])
        if hit!=null: return true
    return false
func _initialize()->void: call_deferred("run")
func run()->void:
    var inst:Node3D=SCENE.instantiate();root.add_child(inst)
    var second:Node3D=SCENE.instantiate();root.add_child(second);second.position.x=2.
    var n:ArrayMesh=inst.get_node("Near").mesh
    var f:ArrayMesh=inst.get_node("Far").mesh
    if n==null or f==null: printerr("NO_MESH");quit(2);return
    var ns:=signature(n);var fs:=signature(f)
    var skin:Texture2D=n.surface_get_material(0).get_shader_parameter("cast_micro")
    check(skin!=null and skin.get_size()==Vector2(256,256),"actual 256px periodic micro resource")
    var texel:=skin.get_image()
    check(texel!=null and not texel.is_empty(),"native micro image decodes")
    check(texel.has_mipmaps() and texel.get_mipmap_count()==8,"complete eight-level 256px mip chain")
    var native_mips:=texel.get_mipmap_count()
    texel=texel.duplicate()
    var orig:=Image.new()
    check(orig.load_png_from_buffer(FileAccess.get_file_as_bytes(skin.resource_path))==OK,"explicit source PNG for diagnostic")
    texel.clear_mipmaps();texel.convert(Image.FORMAT_RGB8);orig.convert(Image.FORMAT_RGB8)
    var exact_rgb:bool=texel.get_data()==orig.get_data()
    check(exact_rgb,"all 196608 packed source channel bytes survive clean import")


    for row:Dictionary in [ns,fs]:
        for key in ["posbad","normalbad","uvbad","degenerate","windingbad"]: check(row[key]==0,str(key)+"="+str(row[key]))
        check(row.surfaces==1,"one material")
        check(abs(row.size[0]-.538)<.0003 and abs(row.size[2]-.538)<.0003,"width/depth")
        check(row.min[1]<-.035 and abs(row.max[1])<.002,"real depth and contact")
    check(n==second.get_node("Near").mesh and f==second.get_node("Far").mesh,"two instances must share exact LOD resources")
    check(fs.triangles<.55*ns.triangles,"far triangle reduction")
    var spaces=0;var hits=0;var wrong_fill=0;var seen=[];var samples_match=0
    for row in range(8):
        for signx in [-1,1]:
            var x:float=.084*signx
            var t:float=(abs(x)-.004)/.221
            var arch:=.029*sin(t*PI*.76)-.004*t+(.005*t if signx<0 else 0.)
            var zcenter:float=(row-4)*.041+arch
            var open:=not visual_cast(n,x,zcenter+.020)
            var closed:=visual_cast(n,x,zcenter)
            spaces+=int(open);hits+=int(closed)
            samples_match+=int(not visual_cast(f,x,zcenter+.020) and visual_cast(f,x,zcenter))
            if open and closed: seen.append([x,zcenter])
    check(spaces==16 and hits==16 and samples_match==16,"true holes and solids in both LODs")
    var checks:Dictionary={"outer_ring":visual_cast(n,.258,.083),"insert_ring":visual_cast(n,.231,.083),"split_seam":not visual_cast(n,.2441,.083),"center_spine":visual_cast(n,0.,.042),"outside_empty":not visual_cast(n,.275,.011)}
    for k in checks: check(checks[k],k)
    await physics_frame;await physics_frame
    var state:=root.get_world_3d().direct_space_state
    var proxy_hit:=state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(.083,.06,-.077),Vector3(.083,-.06,-.077)))
    check(not proxy_hit.is_empty() and absf(proxy_hit.position.y)<.0001,"detached surface-level walking proxy")
    # Negative control: an added top-plane on the 2nd instance seals every aperture
    # for visual ray tests. No wrong-control geometry enters the production scene.
    var plane:=ArrayMesh.new();var a:=[];a.resize(Mesh.ARRAY_MAX)
    a[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(-.27,.001,-.27),Vector3(.27,.001,-.27),Vector3(.27,.001,.27),Vector3(-.27,.001,.27)])
    a[Mesh.ARRAY_INDEX]=PackedInt32Array([0,1,2,0,2,3]);plane.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
    for pair in seen:
        if visual_cast(plane,pair[0],pair[1]+.020): wrong_fill+=1
    check(wrong_fill==16,"wrong filled plane must destroy feature")
    var proof={"game_asset":"D-GRATE-002","godot":Engine.get_version_info().string,"role":"detached original decorative game environment art, not a real installation","native_skin":{"size":[skin.get_width(),skin.get_height()],"path":skin.resource_path,"mip_levels":native_mips,"all_packed_rgb_bytes_identical":exact_rgb},"native_near":ns,"native_far":fs,"asset_cache_two_instances":n==second.get_node("Near").mesh and f==second.get_node("Far").mesh,"aperture_rays":spaces,"rib_rays":hits,"both_lod_match":samples_match,"wrong_fill_closed":wrong_fill,"profile_controls":checks,"walk_proxy_height":null if proxy_hit.is_empty() else proxy_hit.position.y,"tests_failed":fails}
    var fp:=FileAccess.open("res://evidence/native-validation.json",FileAccess.WRITE); fp.store_string(JSON.stringify(proof,"  ")+"\n");fp.close()
    var tmp:=FileAccess.open("res://runtime/native-mesh.json",FileAccess.WRITE);tmp.store_string(JSON.stringify(geom(n))+"\n");tmp.close()
    print(JSON.stringify(proof));quit(0 if fails.is_empty() else 1)
