extends SceneTree
const Path_="res://work/map001/assets/05/D-CURB-003/source/D-CURB-003.tscn"
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc=load(Path_);var fails=[];var p=sc.instantiate();root.add_child(p);var other=sc.instantiate();root.add_child(other)
    var cost=[];var tex=[]
    for lod in ["Near","Far"]:
        var m=p.get_node(lod).mesh
        if m!=other.get_node(lod).mesh:fails.append("lost shared mesh")
        var tris=0
        for j in m.get_surface_count():
            var a=m.surface_get_arrays(j);tris+=a[Mesh.ARRAY_INDEX].size()/3
            if lod=="Near":
                var mat:StandardMaterial3D=m.surface_get_material(j)
                for v:Texture2D in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.ao_texture]:
                    if v==null or v.get_image()==null or v.get_image().is_empty():fails.append("mandatory material input not decoded")
                    else:tex.append([v.resource_path,v.get_width(),v.get_height()])
        cost.append(tris)
    if cost!=[3288,936]:fails.append("native mesh fingerprint changed")
    var known_glbs=[]
    for name in ["D-CURB-001-Near.glb","D-ROAD-001-Near.glb","D-SIDEWALK-001-Near.glb"]:
        if FileAccess.file_exists("res://"+name):known_glbs.append(name)
    if not known_glbs.is_empty():fails.append("asset-only receiver contains donor GLBs")
    var ps=PackedScene.new();ps.pack(p);ResourceSaver.save(ps,"res://runtime/reopened.tscn")
    var code=FileAccess.get_file_as_string("res://runtime/reopened.tscn");var again=load("res://runtime/reopened.tscn").instantiate();root.add_child(again)
    var reusable=again.get_node("Near").mesh==p.get_node("Near").mesh and not code.contains("ArrayMesh") and code.length()<1500
    if not reusable:fails.append("reopened source bloats or changes mesh")
    var res={"asset":"D-CURB-003 R3","native_root":Path_,"godot":Engine.get_version_info().string,"src_glbs_present":known_glbs,"injected_texture_inputs":tex,"triangle_cost":cost,"repacked_bytes":code.length(),"same_mesh_after_reopen":reusable,"source_only_native_receiver":true,"fails":fails};var out=FileAccess.open("res://evidence/native-only.json",FileAccess.WRITE);out.store_string(JSON.stringify(res,"  ")+"\n");out.close();print(JSON.stringify(res));quit(0 if fails.is_empty() else 1)
