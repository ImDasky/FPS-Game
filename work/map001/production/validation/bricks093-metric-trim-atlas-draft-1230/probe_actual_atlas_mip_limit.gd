extends SceneTree
func _initialize():
	var base="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-001/draft01/native/"
	for role in ["Color","RawNormalGL","ResidualNormalGL","ORM"]:
		var t=load(base+"TEX_URB_PaleMasonryTrimAtlas_"+role+"_001.png") as Texture2D
		var im=t.get_image()
		print(role," native size ",im.get_size()," mips ",im.get_mipmap_count())
	quit()
