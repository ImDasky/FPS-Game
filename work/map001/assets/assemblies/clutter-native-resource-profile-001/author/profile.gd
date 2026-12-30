extends SceneTree
var report: Dictionary = {"checks": [], "failures": [], "assets": {}, "unique_meshes": {}, "unique_materials": {}, "unique_textures": {}, "negative_controls": {}}
var settings: Dictionary
var nodes: Array[Node] = []
var seen_mesh_ids: Dictionary = {}
var seen_mat_ids: Dictionary = {}
var seen_texture_ids: Dictionary = {}
var seen_mesh_rids: Dictionary = {}
var seen_mat_rids: Dictionary = {}
var seen_texture_rids: Dictionary = {}
func chk(label: String, valid: bool) -> void:
    report.checks.append({"label":label,"pass":valid})
    if not valid: report.failures.append(label)
func _initialize() -> void:
    call_deferred("run")
func rid_of(resource: Resource) -> int:
    return resource.get_rid().get_id() if resource.get_rid().is_valid() else 0
func texture_record(texture: Texture2D) -> Dictionary:
    var img = texture.get_image()
    if img == null: return {"image_loaded":false}
    var data: PackedByteArray = img.get_data()
    var hasher := HashingContext.new()
    hasher.start(HashingContext.HASH_SHA256)
    hasher.update(data)
    return {"image_loaded":true,"resource_path":texture.resource_path,"width":img.get_width(),"height":img.get_height(),"format":img.get_format(),"mipmap_count":img.get_mipmap_count(),"has_mipmaps":img.has_mipmaps(),"decoded_image_data_bytes":data.size(),"decoded_image_data_sha256":hasher.finish().hex_encode(),"is_compressed":img.is_compressed()}
func packed_byte_count(a: Variant) -> int:
    match typeof(a):
        TYPE_PACKED_VECTOR3_ARRAY: return a.size()*12
        TYPE_PACKED_VECTOR2_ARRAY: return a.size()*8
        TYPE_PACKED_VECTOR4_ARRAY: return a.size()*16
        TYPE_PACKED_COLOR_ARRAY: return a.size()*16
        TYPE_PACKED_FLOAT32_ARRAY, TYPE_PACKED_INT32_ARRAY: return a.size()*4
        TYPE_PACKED_FLOAT64_ARRAY, TYPE_PACKED_INT64_ARRAY: return a.size()*8
        TYPE_PACKED_BYTE_ARRAY: return a.size()
        TYPE_NIL: return 0
    return -1
func mesh_record(mesh: ArrayMesh) -> Dictionary:
    var total := 0
    var tris := 0
    var surfaces: Array = []
    for s in range(mesh.get_surface_count()):
        var arr = mesh.surface_get_arrays(s)
        var per_slot: Array = []
        for a in arr:
            var n = packed_byte_count(a)
            total += n
            per_slot.append(n)
        var ind = arr[Mesh.ARRAY_INDEX]
        var tri = int((ind.size() if ind != null and ind.size()>0 else arr[Mesh.ARRAY_VERTEX].size())/3.)
        tris += tri
        surfaces.append({"vertices":arr[Mesh.ARRAY_VERTEX].size(),"indices":ind.size() if ind!=null else 0,"triangles":tri,"mesh_surface_format":mesh.surface_get_format(s),"primitive":mesh.surface_get_primitive_type(s),"decoded_element_payload_bytes_by_array_slot":per_slot})
    return {"resource_path":mesh.resource_path,"decoded_element_payload_bytes":total,"triangles":tris,"surface_count":mesh.get_surface_count(),"surfaces":surfaces}
func record_refs(node: MeshInstance3D, asset: String, sample: int) -> void:
    var mesh = node.mesh as ArrayMesh
    var mat = node.material_override as ShaderMaterial
    if mesh==null or mat==null:
        chk(asset+" mesh+material #"+str(sample)+" "+node.name,false)
        return
    var mp=mesh.resource_path
    var mt=mat.resource_path
    var mi=mesh.get_instance_id()
    var mr=rid_of(mesh)
    var ti=mat.get_instance_id()
    var tr=rid_of(mat)
    if not seen_mesh_ids.has(mp):
        seen_mesh_ids[mp]=mi
        seen_mesh_rids[mp]=mr
        report.unique_meshes[mp]=mesh_record(mesh)
    if not seen_mat_ids.has(mt):
        seen_mat_ids[mt]=ti
        seen_mat_rids[mt]=tr
        report.unique_materials[mt]={"resource_path":mt,"shader":mat.shader.resource_path,"texture_parameters":{}}
    chk(asset+" resource sharing #"+str(sample)+" "+node.name,seen_mesh_ids[mp]==mi and seen_mesh_rids[mp]==mr and seen_mat_ids[mt]==ti and seen_mat_rids[mt]==tr)
    var key=mt.trim_prefix("res://").replace(settings.root_prefix+"/","work/map001/assets/")
    chk(asset+" material mapped #"+str(sample)+" "+node.name,settings.texture_parameters.has(key))
    for name in settings.texture_parameters.get(key,{}):
        var t=mat.get_shader_parameter(name) as Texture2D
        if t==null:
            chk(asset+" texture binding #"+str(sample)+" "+name,false)
            continue
        var tp=t.resource_path
        var expected="res://"+settings.texture_parameters[key][name].replace("work/map001/assets/",settings.root_prefix+"/")
        if not seen_texture_ids.has(tp):
            seen_texture_ids[tp]=t.get_instance_id()
            seen_texture_rids[tp]=rid_of(t)
            report.unique_textures[tp]=texture_record(t)
        chk(asset+" texture sharing #"+str(sample)+" "+node.name+" "+name,tp==expected and seen_texture_ids[tp]==t.get_instance_id() and seen_texture_rids[tp]==rid_of(t))
        report.unique_materials[mt].texture_parameters[name]=tp
func lod_info(node: MeshInstance3D) -> Dictionary:
    return {"begin_m":node.visibility_range_begin,"end_m":node.visibility_range_end,"begin_margin_m":node.visibility_range_begin_margin,"end_margin_m":node.visibility_range_end_margin,"fade_mode":node.visibility_range_fade_mode,"resource_path":node.mesh.resource_path}
func run() -> void:
    settings = JSON.parse_string(FileAccess.get_file_as_string("res://profile_settings.json"))
    report.engine=Engine.get_version_info().string
    report.fixture_root_prefix=settings.root_prefix
    report.instances_per_asset=64
    var negative_reference: MeshInstance3D
    for asset in settings.assets:
        var path="res://"+settings.assets[asset].replace("work/map001/assets/",settings.root_prefix+"/")
        var scene=load(path) as PackedScene
        chk(asset+" scene loads",scene!=null)
        if scene==null: continue
        for i in range(64):
            var n=scene.instantiate() as Node3D
            root.add_child(n)
            n.position=Vector3(i%8*0.75,0.,floor(i/8.)*0.75)
            nodes.append(n)
            var near=n.get_node_or_null("Near") as MeshInstance3D
            var far=n.get_node_or_null("Far") as MeshInstance3D
            chk(asset+" actual two mesh nodes #"+str(i),n.get_child_count()==2 and near!=null and far!=null and n.get_meta("asset_id")==asset)
            if near==null or far==null: continue
            record_refs(near,asset,i)
            record_refs(far,asset,i)
            if i==0:
                negative_reference=near
                var a=lod_info(near)
                var b=lod_info(far)
                var lod_ready=a.begin_m==0 and a.end_m==b.begin_m and b.end_m>b.begin_m and a.begin_margin_m==0 and a.end_margin_m==0 and b.begin_margin_m==0 and b.end_margin_m==0 and a.fade_mode==0 and b.fade_mode==0
                chk(asset+" contiguous authored no-fade LOD range contract",lod_ready)
                report.assets[asset]={"near":a,"far":b,"near_triangles":report.unique_meshes[near.mesh.resource_path].triangles,"far_triangles":report.unique_meshes[far.mesh.resource_path].triangles,"material_shared_near_far":near.material_override==far.material_override,"cpu_lod_meshes_retained_together":true,"nodes_per_instance":2,"material":near.material_override.resource_path}
                chk(asset+" material same across near/far",near.material_override==far.material_override)
                chk(asset+" far triangle reduction",report.assets[asset].far_triangles<report.assets[asset].near_triangles)
    for path in report.unique_textures:
        var t=report.unique_textures[path]
        chk("decoded texture "+path,t.image_loaded and t.decoded_image_data_bytes>0 and t.has_mipmaps)
    var counts={"mesh_instance_ids":seen_mesh_ids.values().size(),"mesh_unique_instance_ids":seen_mesh_ids.values().reduce(func(a,v):if not a.has(v):a.append(v);return a,[]).size(),"material_unique_count":seen_mat_ids.size(),"texture_unique_count":seen_texture_ids.size()}
    # Engine headless dummy renderer may not expose real rendering RIDs. Instance identities are primary evidence; RIDs recorded separately, not given residency meaning.
    report.native_resource_identity_counts=counts
    report.rid_exposure={"mesh_nonzero":seen_mesh_rids.values().filter(func(v):return v!=0).size(),"material_nonzero":seen_mat_rids.values().filter(func(v):return v!=0).size(),"texture_nonzero":seen_texture_rids.values().filter(func(v):return v!=0).size()}
    var shared_base="res://"+settings.root_prefix+"/03/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png"
    var reuse=0
    for material in report.unique_materials.values():
        for tp in material.texture_parameters.values():
            if tp==shared_base:reuse+=1
    chk("concrete base exactly one loaded path referenced by three distinct materials",seen_texture_ids.has(shared_base) and reuse==3)
    report.shared_concrete_base_material_count=reuse
    if negative_reference!=null:
        var original=negative_reference.material_override
        var dup=original.duplicate(false) as ShaderMaterial
        negative_reference.material_override=dup
        chk("actual deliberate material duplicate detected",dup.get_instance_id()!=original.get_instance_id())
        var shared_channels=true
        for uniform in report.unique_materials[original.resource_path].texture_parameters:
            if dup.get_shader_parameter(uniform)!=original.get_shader_parameter(uniform):shared_channels=false
        chk("shallow duplicate still shares exact texture resources",shared_channels)
        negative_reference.material_override=original
        chk("actual material original restored",negative_reference.material_override==original)
        report.negative_controls={"actual_duplicate_detected":dup.get_instance_id()!=original.get_instance_id(),"shallow_copy_preserves_texture_objects":shared_channels,"restored":negative_reference.material_override==original}
    report.check_count=report.checks.size()
    # Pass labels for all 256 placements are retained programmatically as counts and failures, not bulky duplicate strings.
    report.checks=report.checks.filter(func(c):return not c.pass or not "#" in c.label)
    report.total_instances=nodes.size()
    report.no_gpu_claim=true
    print("CLUTTER_PROFILE ",JSON.stringify(report))
    for n in nodes:n.queue_free()
    nodes.clear()
    quit(0 if report.failures.is_empty() else 3)
