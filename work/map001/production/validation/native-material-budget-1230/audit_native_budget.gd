extends SceneTree
var report={}
var all_textures={}
var all_meshes={}
var names=["position","normal","tangent","color","uv","uv2","custom0","custom1","custom2","custom3","bones","weights","index"]
func _initialize():
	call_deferred("run")
func mesh_data(mesh: ArrayMesh):
	if all_meshes.has(mesh.resource_path):return all_meshes[mesh.resource_path]
	var result={"surfaces":[],"triangles":0,"vertices":0,"decoded_array_bytes":0}
	for surf in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(surf)
		var counts={}
		var bytes=0
		for i in a.size():
			if a[i]==null or a[i].size()==0:continue
			var b=a[i].to_byte_array() if not a[i] is PackedByteArray else a[i]
			counts[names[i]]={"elements":a[i].size(),"bytes":b.size()}
			bytes+=b.size()
		assert(mesh.surface_get_primitive_type(surf)==Mesh.PRIMITIVE_TRIANGLES)
		var triangles=int((a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX]!=null and a[Mesh.ARRAY_INDEX].size()>0 else a[Mesh.ARRAY_VERTEX].size())/3)
		result.triangles+=triangles
		result.vertices+=a[Mesh.ARRAY_VERTEX].size()
		result.decoded_array_bytes+=bytes
		result.surfaces.append({"attrs":counts,"format_flags":mesh.surface_get_format(surf),"triangles":triangles,"decoded_array_bytes":bytes})
	all_meshes[mesh.resource_path]=result
	return result
func texture_data(t:Texture2D):
	var path=t.resource_path
	if all_textures.has(path):return path
	var im=t.get_image()
	assert(im!=null)
	all_textures[path]={"dimensions":[im.get_width(),im.get_height()],"format_enum":int(im.get_format()),"mipmaps_beyond_base":im.get_mipmap_count(),"compressed_image":im.is_compressed(),"imported_image_data_bytes":im.get_data().size(),"image_resource_class":t.get_class()}
	return path
func material_data(m:StandardMaterial3D):
	assert(m!=null and m.albedo_texture!=null and m.normal_texture!=null and m.roughness_texture!=null and m.ao_texture!=null)
	var list={}
	for prop in ["albedo_texture","normal_texture","roughness_texture","ao_texture"]:
		var t=m.get(prop)
		list[prop]=texture_data(t)
	return {"path":m.resource_path,"textures":list}
func inspect_scene(path):
	var s=load(path) as PackedScene
	assert(s!=null)
	var scene=s.instantiate()
	var out={"Near":{"nodes":0,"triangles":0,"decoded_array_bytes":0,"vertices":0,"surface_submissions_proxy":0,"textures":{},"materials":{},"sections":[]},"Far":{"nodes":0,"triangles":0,"decoded_array_bytes":0,"vertices":0,"surface_submissions_proxy":0,"textures":{},"materials":{},"sections":[]}}
	for n in scene.find_children("*","MeshInstance3D",true,false):
		var tier="Near" if str(n.name).ends_with("Near") else "Far"
		assert(str(n.name).ends_with(tier))
		var row=out[tier]
		var v=mesh_data(n.mesh)
		var m=material_data(n.material_override)
		row.nodes+=1
		for k in ["triangles","decoded_array_bytes","vertices"]:row[k]+=v[k]
		row.surface_submissions_proxy+=n.mesh.get_surface_count()
		row.materials[m.path]=m.textures
		for t in m.textures.values():row.textures[t]=all_textures[t].imported_image_data_bytes
		row.sections.append({"node":str(n.name),"mesh":n.mesh.resource_path,"material":m.path,"range_begin":n.visibility_range_begin,"range_end":n.visibility_range_end,"fade_mode":int(n.visibility_range_fade_mode),"triangles":v.triangles})
	for tier in out:
		var row=out[tier];row["unique_texture_image_data_bytes"]=0
		for b in row.textures.values():row.unique_texture_image_data_bytes+=b
	scene.free()
	return out
func run():
	var scenes={"Tavernell":{"physical":"PF_Tavernell_PhysicalSurfacePeriod.tscn"},"Bramridge":{"physical":"PF_Bramridge_PhysicalQuarryFloorPeriod.tscn","alternate":"PF_Bramridge_OpticalTierFloorPeriod.tscn"},"Greystone":{"physical":"PF_Greystone_PhysicalSurface2m.tscn"}}
	var out={}
	for asset in scenes:
		var dir="res://"+asset+"/"
		var r={"scenes":{},"materials":{}}
		for type in scenes[asset]:
			r.scenes[type]=inspect_scene(dir+scenes[asset][type])
		# These are available authored StandardMaterial3D resources, not new scene edits.
		for k in ["Physical","FlatFallback"]:
			r.materials[k]=material_data(load(dir+"MAT_"+asset+"_"+k+".tres"))
		out[asset]=r
	report={"engine":Engine.get_version_info().string,"scope":"headless native ArrayMesh decoded CPU array bytes and imported image data bytes, no target GPU allocations/frame costs/render claims","assets":out,"textures":all_textures,"meshes":all_meshes}
	FileAccess.open("res://native-budget.json",FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("Actual native material budget scenes: ",out.size()," assets, ",all_meshes.size()," unique meshes, ",all_textures.size()," imported texture resources")
	quit()
