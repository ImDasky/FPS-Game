extends SceneTree
func _initialize()->void:call_deferred("run")
func collect(n:Node,a:Array)->void:
    if n is MeshInstance3D:
        var dif=[]
        for i in n.mesh.get_surface_count():
            var ar=n.mesh.surface_get_arrays(i);var uv2=ar[Mesh.ARRAY_TEX_UV2];dif.append({"triangles":ar[Mesh.ARRAY_INDEX].size()/3,"UV2":0 if uv2==null else uv2.size()})
        a.append({"role":n.name,"gi_mode":n.gi_mode,"static_constant":GeometryInstance3D.GI_MODE_STATIC,"baked_texture_size_hint":n.mesh.lightmap_size_hint,"surfaces":dif})
    for ch in n.get_children():collect(ch,a)
func run()->void:
    var rows={}
    for q in ["res://palmer/PalmerTurn-Near.glb","res://palmer/PalmerTurn-Far.glb","res://D-ROAD-001-Near.glb","res://D-CURB-001-Near.glb","res://D-SIDEWALK-001-Near.glb"]:
        var n=load(q).instantiate();var r=[];collect(n,r);rows[q]=r;n.free()
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close();quit()
