extends SceneTree
# Read already-imported producer host's actual texture mip0, no duplicate import.
func _initialize():
	var args = OS.get_cmdline_user_args()
	var results = []
	for path in args:
		var entry = { "path": path, "exists": ResourceLoader.exists(path) }
		var r = load(path) if entry.exists else null
		if r is Texture2D:
			var image: Image = r.get_image()
			if image != null and not image.is_empty():
				var sidecar := ConfigFile.new()
				var sidecar_error := sidecar.load(path + ".import")
				var params := {}
				if sidecar_error == OK and sidecar.has_section("params"):
					for key in sidecar.get_section_keys("params"):
						params[key] = sidecar.get_value("params",key)
				var mip0 := image.get_data().slice(0, image.get_mipmap_offset(1)) if image.has_mipmaps() else image.get_data()
				var h := HashingContext.new()
				h.start(HashingContext.HASH_SHA256)
				h.update(mip0)
				entry.merge({"class": r.get_class(), "w": image.get_width(), "h": image.get_height(), "format": Image.get_format_name(image.get_format()), "mipmaps": image.get_mipmap_count(), "mip0_bytes": mip0.size(), "mip0_sha256": h.finish().hex_encode(), "full_decoded_bytes": image.get_data().size(), "sidecar_error": sidecar_error, "params": params})
		results.append(entry)
	print(JSON.stringify({"scope": "actual existing Godot imported image readback; no native GPU or physical art approval", "engine": Engine.get_version_info(), "roles": results}))
	quit()
