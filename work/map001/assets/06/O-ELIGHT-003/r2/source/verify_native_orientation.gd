extends SceneTree
# Real imported native winding/normal signed volumes; Godot's clockwise import
# convention is determined per source part from face-vs-supplied-normal agreement.
func _initialize()->void:
	call_deferred("_run")
func _run()->void:
	var scene:PackedScene=load("res://O-ELIGHT-003.tscn")
	if scene==null:
		quit(2);return
	var p=scene.instantiate()
	var rows={}
	var failures=[]
	for n in p.find_children("*","MeshInstance3D",true,false):
		var agree:int=0
		var oppose:int=0
		var flat:int=0
		var volume:float=0.
		for s in n.mesh.get_surface_count():
			var arr=n.mesh.surface_get_arrays(s)
			var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			var nor:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
			var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
			var size=ix.size() if ix.size()>0 else v.size()
			for i in range(0,size,3):
				var ia=ix[i] if ix.size()>0 else i
				var ib=ix[i+1] if ix.size()>0 else i+1
				var ic=ix[i+2] if ix.size()>0 else i+2
				var a=v[ia];var b=v[ib];var c=v[ic]
				var q=(b-a).cross(c-a).dot(nor[ia]+nor[ib]+nor[ic])
				if q>0.:agree+=1
				elif q<0.:oppose+=1
				else:flat+=1
				volume+=a.dot(b.cross(c))/6.
		var normalized=volume*(1. if agree>oppose else -1.)*1000000.
		var part_ok=(agree==0 or oppose==0) and flat==0 and normalized>0.
		rows[str(n.name)]={"index_raw_signed_volume_cm3":volume*1000000.,"faces_align_with_normals":agree,"faces_opposite_normal_convention":oppose,"normal_disagreement_or_zero":flat,"normal_convention_adjusted_signed_volume_cm3":normalized,"positive":part_ok}
		if not part_ok:failures.append(str(n.name))
	var result={"scope":"Actual Godot imported arrays: signed volume normalized for observed winding convention; no pixels or real volume measurement of physical manufactured equipment.","pass":failures.is_empty(),"failed":failures,"native_mesh_parts":rows}
	var f=OS.get_environment("NATIVE_ORIENTATION_RESULT")
	if f!="":
		var fh=FileAccess.open(f,FileAccess.WRITE)
		if fh:fh.store_string(JSON.stringify(result,"  ")+"\n");fh.close()
	print(JSON.stringify(result,"  "))
	p.free()
	quit(0 if failures.is_empty() else 1)
