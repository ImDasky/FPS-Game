extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
    var out={}
    for role in ["Pickets","PiercedRails","IndependentPost","ShoePins"]:
        for tier in ["Near","Far"]:
            var id=role+"-"+tier
            var m=load("res://art/"+id+".obj") as Mesh
            if not m or m.get_surface_count()!=1:quit(1);return
            var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var rows=[]
            for i in v.size():rows.append([v[i].x,v[i].y,v[i].z,n[i].x,n[i].y,n[i].z,u[i].x,u[i].y])
            out[id]=rows
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out));f.close();print("Measured eight original native mesh UV arrays.");quit(0)
