extends "res://inspect_native.gd"
func run()->void:
    var target:=OS.get_cmdline_user_args()[0]
    var witness:=load("res://D-CURB-001.tscn") as PackedScene
    if witness==null:quit(1);return
    var actual:=witness.instantiate();root.add_child(actual)
    for label:String in ["Near","Far"]:
        var nodes:=actual.get_node(label).find_children("*","MeshInstance3D",true,false)
        if actual.get_node(label) is MeshInstance3D:nodes.append(actual.get_node(label))
        check(nodes.size()==1,label+" single original batched curb");var m:=nodes[0] as MeshInstance3D
        check(m.global_transform.is_equal_approx(Transform3D.IDENTITY),label+" actual reference transform")
        var data:=snap(m.mesh)
        for s in data.size():data[s].material=m.get_active_material(s).resource_path
        write_json(target+"/straight-"+label+".json",data)
    print("STRAIGHT ",checks,failures);actual.free();quit(0 if failures.is_empty() else 1)
