extends SceneTree
func _initialize():
	var root="res://work/map001/assets/03/K-BRICK-003/draft01/native/"
	for k in ["Light","Warm","Mortar"]:
		for role in ["SourceNear","RawFlatControl"]:
			var m=load(root+"SM_URB_LongPaleMasonry_"+k+"_"+role+".obj")
			var a=m.surface_get_arrays(0)
			var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var t=a[Mesh.ARRAY_TANGENT]
			print(k," ",role," vertex ",v[0]," normal ",n[0]," uv ",uv[0]," t ",Vector4(t[0],t[1],t[2],t[3]))
	quit()
