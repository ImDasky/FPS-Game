extends SceneTree
var failures:Array[String]=[]
var checks:Array[String]=[]
var out:={}
func check(ok:bool,txt:String)->void:
    if ok:checks.append(txt)
    else:failures.append(txt);push_error(txt)
func _initialize()->void:call_deferred("run")
func snap(m:Mesh)->Array:
    var surfs:Array=[]
    for s in m.get_surface_count():
        var ar:=m.surface_get_arrays(s);var pos:Array=[];var normal:Array=[];var uv:Array=[];var ind:Array=[]
        for v:Vector3 in ar[Mesh.ARRAY_VERTEX]:pos.append([v.x,v.y,v.z])
        for v:Vector3 in ar[Mesh.ARRAY_NORMAL]:normal.append([v.x,v.y,v.z])
        for v:Vector2 in ar[Mesh.ARRAY_TEX_UV]:uv.append([v.x,v.y])
        for j:int in ar[Mesh.ARRAY_INDEX]:ind.append(j)
        surfs.append({"p":pos,"n":normal,"uv":uv,"i":ind,"material":m.surface_get_material(s).resource_path})
    return surfs
func write_json(path:String,obj:Variant)->void:
    var f:=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(obj));f.close()
func run()->void:
    var host:=Node3D.new();root.add_child(host)
    var art:=load("res://art/D-CURB-004.tscn") as PackedScene;check(art!=null,"asset loads")
    if not art:quit(1);return
    var candidate:=art.instantiate() as Node3D;host.add_child(candidate)
    var negative:=art.instantiate() as Node3D;negative.recess_weight=0.;host.add_child(negative)
    var repeat:=art.instantiate() as Node3D;host.add_child(repeat)
    var dirs:=OS.get_cmdline_user_args();var target:=dirs[0] if not dirs.is_empty() else "user://"
    for label:String in ["Near","Far"]:
        var node:=candidate.get_node_or_null(label) as MeshInstance3D;check(node!=null,label+" exists")
        if node==null:continue
        var m:=node.mesh;var point_count:=0;var count:=0
        var repeat_node:=repeat.get_node(label) as MeshInstance3D;check(m.get_rid()==repeat_node.mesh.get_rid(),label+" instanced shared ArrayMesh")
        check(m.get_surface_count()==2,label+" two actual native material roles")
        for s in 2:
            var ar:=m.surface_get_arrays(s);var n:int=ar[Mesh.ARRAY_VERTEX].size()
            point_count+=n;count+=ar[Mesh.ARRAY_INDEX].size()/3
            check(ar[Mesh.ARRAY_NORMAL].size()==n and ar[Mesh.ARRAY_TEX_UV].size()==n,label+":"+str(s)+" UV and normals")
            check(ar[Mesh.ARRAY_TANGENT].size()==n*4,label+":"+str(s)+" generated tangents")
            var mat:=m.surface_get_material(s) as StandardMaterial3D;check(mat!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,label+":"+str(s)+" four PBR handles")
            for prop:String in ["albedo_texture","normal_texture","roughness_texture","ao_texture"]:
                var tex:=mat.get(prop) as Texture2D
                check(tex!=null and tex.get_image()!=null and tex.get_width()>=1024,label+":"+str(s)+":"+prop+" decoded")
        out[label]={"vertices":point_count,"triangles":count}
        var actual:=snap(m);var flat:=snap((negative.get_node(label) as MeshInstance3D).mesh)
        write_json(target+"/curb004-"+label+"-native.json",actual);write_json(target+"/curb004-"+label+"-blind-flat-control.json",flat)
    check(out.Far.triangles<out.Near.triangles*.65,"far geometry reduction not just material swap")
    check(candidate.get_node("Near").visibility_range_end==candidate.get_node("Far").visibility_range_begin,"LOD boundary 16m")
    check(candidate.find_children("*","CollisionObject3D",true,false).is_empty(),"decorative trim owns no phantom collision span")
    var threshold:=load("res://witness/D-SIDEWALK-003.tscn") as PackedScene
    if threshold:
        var th:=threshold.instantiate();host.add_child(th)
        check(th.has_node("WalkGrade"),"original sidewalk receiver instantiates with its own grade")
        write_json(target+"/original-threshold-near.json",snap((th.get_node("Near") as MeshInstance3D).mesh))
    out["checks"]=checks;out["failures"]=failures;out["godot"]=Engine.get_version_info().string
    write_json(target+"/native.json",out);print("WORLD_RESULT ",checks.size()," tests ",failures.size()," failures ",out.Near," ",out.Far)
    host.free();quit(0 if failures.is_empty() else 1)
