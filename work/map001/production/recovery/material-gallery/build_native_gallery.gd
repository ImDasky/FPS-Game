extends SceneTree
# An actual ten-material native diagnostic fixture. Not a played map.
const INFO={
 "K-CONCRETE-001":["Cast concrete",1.40,1.40,.56,.46,.44],
 "K-BRICK-001":["Aged brick",2.40,1.20,.79,.49,.60],
 "K-PLASTER-001":["Painted plaster",2.,2.,.52,.47,.53],
 "K-CERAMIC_TILE-001":["Glazed tile",1.50,1.50,.65,.50,.52],
 "K-METAL-001":["Weathered zinc",1.,1.,.52,.49,.56],
 "K-ASPHALT-001":["Dry asphalt",2.50,2.50,.57,.52,.52],
 "K-STONE-001":["Rock plinth",2.,2.,.52,.45,.51],
 "K-WOOD-001":["Utility timber",2.,2.,.64,.50,.44],
 "K-FABRIC-001":["Rough linen",.2707081392677,.2712999880314,.094,.47,.55],
 "K-METAL-002":["Corrugated iron / flat optics",1.12,1.12,.55,.48,.50]}
func _initialize():call_deferred("run")
func make(w:float,u:float,v:float,w0:float,h0:float)->ArrayMesh:
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ns=36;var hh=w*.62
	for i in ns+1:
		var s=w*float(i)/ns;var t=maxf(0.,s-.71*w);var radius=.28*w;var angle=t/radius
		var x=s-w*.5 if t==0 else .21*w+radius*sin(angle)
		var z=0. if t==0 else -radius*(1.-cos(angle))
		for j in 2:
			var y=(float(j)-.5)*hh
			st.set_normal(Vector3(sin(angle),0.,cos(angle)));st.set_uv(Vector2(u+(s-.5*w)/w0,v-y/h0));st.add_vertex(Vector3(x,y,z))
	for i in ns:
		var a=i*2
		for ix in [a,a+1,a+2,a+2,a+1,a+3]:st.add_index(ix)
	st.generate_tangents();return st.commit()
func run():
	var f=FileAccess.open("res://foundation_expected.json",FileAccess.READ);var mats=JSON.parse_string(f.get_as_text());f.close()
	var gallery=Node3D.new();gallery.name="RecoveredMaterialGallery";root.add_child(gallery)
	var env=WorldEnvironment.new();env.name="NeutralGallery";env.environment=Environment.new();env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color(.13,.14,.15);env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color(1,1,1);env.environment.ambient_light_energy=.45;gallery.add_child(env);env.owner=gallery
	var cam=Camera3D.new();cam.name="Inspection";cam.projection=Camera3D.PROJECTION_ORTHOGONAL;cam.size=2.21;cam.position=Vector3(0,.05,3.8);gallery.add_child(cam);cam.owner=gallery
	var sun=DirectionalLight3D.new();sun.name="SoftKey";sun.light_energy=2.05;sun.rotation_degrees=Vector3(-27,-28,0);sun.shadow_enabled=true;gallery.add_child(sun);sun.owner=gallery
	var dir="res://native-material-panels";DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir));var reports=[];var i=0
	for id in INFO:
		var w=INFO[id];var metric=float(w[3]);var mesh=make(metric,float(w[4]),float(w[5]),float(w[1]),float(w[2]))
		var mat=load("res://"+str(mats[id]["material"])) as StandardMaterial3D;assert(mat!=null);mesh.surface_set_material(0,mat)
		var ob=MeshInstance3D.new();ob.mesh=mesh;ob.name=id;gallery.add_child(ob);ob.owner=gallery;ob.position=Vector3((i%5-2)*1.06, (.40 if i<5 else -.43),0.);ob.scale=Vector3.ONE*.94/metric
		var label=Label3D.new();label.name="Name_"+str(i);label.text=str(w[0]);label.font_size=48;label.pixel_size=.00132;label.position=ob.position+Vector3(0,-.36,0);gallery.add_child(label);label.owner=gallery
		var a=mesh.surface_get_arrays(0);assert(a[Mesh.ARRAY_TANGENT].size()==a[Mesh.ARRAY_VERTEX].size()*4)
		var prefix=dir+"/"+id
		for prop in [["pos.f32",Mesh.ARRAY_VERTEX],["norm.f32",Mesh.ARRAY_NORMAL],["uv.f32",Mesh.ARRAY_TEX_UV],["tri.i32",Mesh.ARRAY_INDEX]]:
			var ff=FileAccess.open(prefix+"-"+prop[0],FileAccess.WRITE);ff.store_buffer(a[prop[1]].to_byte_array());ff.close()
		reports.append({"id":id,"name":w[0],"source_width_m":metric,"source_height_m":metric*.62,"physical_repeat_m":[w[1],w[2]],"crop_center_uv":[w[4],w[5]],"display_center":[ob.position.x,ob.position.y,ob.position.z],"display_scale":ob.scale.x,"native_triangles":a[Mesh.ARRAY_INDEX].size()/3,"native_vertices":a[Mesh.ARRAY_VERTEX].size(),"native_mat":ob.get_active_material(0).resource_path,"native_metallic":mat.metallic,"native_specular":mat.metallic_specular,"native_normal_scale":mat.normal_scale,"native_ao_light_affect":mat.ao_light_affect,"map":mats[id]["map"]});i+=1
	var packed=PackedScene.new();assert(packed.pack(gallery)==OK);assert(ResourceSaver.save(packed,"res://PF_RecoveredTenSurfaceGallery.tscn")==OK)
	var reloaded=ResourceLoader.load("res://PF_RecoveredTenSurfaceGallery.tscn","PackedScene",ResourceLoader.CACHE_MODE_REPLACE) as PackedScene;var inst=reloaded.instantiate();var count=0
	for ob in inst.get_children():
		if ob is MeshInstance3D:assert(ob.get_active_material(0)!=null);count+=1
	assert(count==10);inst.free()
	var dest=FileAccess.open(dir+"/panels.json",FileAccess.WRITE);dest.store_string(JSON.stringify({"source":"Godot native ArrayMesh + ten actual restored materials; labels and display scales are diagnostic only. Cubemap/target light not acquired. Passive static world-space gallery, not shipping map.","native_reopened_mesh_materials":count,"panels":reports},"\t")+"\n");dest.close();print("reopened ",count," native material panels");quit()
