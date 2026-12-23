extends SceneTree
## Isolated Map 001 component validation: loaded geometry, LOD definitions, join/collision/bad arm.
const D := "res://map001/architecture/A-WALL-001/"
const BOX := AABB(Vector3(0,0,-.25),Vector3(4,3,.25))
var failures:Array[String]=[]

func _initialize()->void:
	call_deferred("run")
func ck(p:bool,s:String)->void:
	if not p:
		failures.append(s)
func ary(v:Vector3)->Array:
	return [v.x,v.y,v.z]

func inventory(g:Node3D,idx:int,R:Dictionary)->Dictionary:
	var e:=g.get_node("Near" if idx==0 else "Far")
	var material:Dictionary={}
	var items:Array=[]
	var endings:=[{},{}]
	var nn:=0
	var all:Dictionary={}
	for m:Node in e.find_children("*","MeshInstance3D",true,false):
		var mesh:=m as MeshInstance3D
		ck(mesh.transform==Transform3D.IDENTITY and mesh.custom_aabb==BOX and
		  mesh.visibility_range_begin==(0.0 if idx==0 else 18.0) and mesh.visibility_range_end==(18.0 if idx==0 else 0.0) and
		  mesh.visibility_range_begin_margin==0. and mesh.visibility_range_end_margin==0. and
		  mesh.visibility_range_fade_mode==GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED,"serialized native visibility definitions")
		var b:=mesh.mesh
		ck(b.get_surface_count()==1,"one material surface per semantic source")
		var raw:Array=b.surface_get_arrays(0)
		var v:PackedVector3Array=raw[Mesh.ARRAY_VERTEX]
		var inds:PackedInt32Array=raw[Mesh.ARRAY_INDEX]
		var n:PackedVector3Array=raw[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=raw[Mesh.ARRAY_TEX_UV]
		var tan:PackedFloat32Array=raw[Mesh.ARRAY_TANGENT]
		ck(v.size()==n.size() and v.size()==uv.size() and v.size()*4==tan.size()
		  and (b.surface_get_format(0)&Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)==0,"retained true mesh channels")
		var a:=b.get_aabb()
		var t:Array=[]
		for k:int in range(0,inds.size(),3):
			t.append([v[inds[k]],v[inds[k+1]],v[inds[k+2]]])
		all[String(mesh.name)]=t
		nn+=inds.size()/3
		items.append([String(mesh.name),inds.size()/3,ary(a.position),ary(a.end),mesh.visibility_range_begin,mesh.visibility_range_end])
		var mat:=b.surface_get_material(0) as StandardMaterial3D
		ck(mat!=null and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and
		   mat.normal_enabled and mat.resource_name.begins_with("map001_arch_"),"opaque actual authored PBR")
		if mat:
			var T:Array=[]
			for d:Texture2D in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture]:
				var p:=d.get_image() if d else null
				ck(p!=null and p.get_width()==2048 and p.get_height()==2048,"three independent native 2K texture images")
				if p:
					var f:=HashingContext.new()
					f.start(HashingContext.HASH_SHA256)
					f.update(p.get_data())
					T.append([p.get_width(),p.get_height(),f.finish().hex_encode()])
			material[mat.resource_name]=T
		if "Fired running bond" in String(mesh.name):
			for j:int in range(v.size()):
				var p:=v[j]
				var k:=-1
				if absf(p.x)<0.000006:
					k=0
				if absf(p.x-4.)<0.000006:
					k=1
				if k>=0:
					# Vertices share UV and form at the odd split. Key is [local height,inset,uv].
					var key:=str(roundi(p.y*1000000.))+"|"+str(roundi(p.z*1000000.))+"|"+str(roundi(uv[j].x*1000000.))+"|"+str(roundi(uv[j].y*1000000.))
					endings[k][key]=true
	ck(items.size()==3 and nn==int(R.triangles[idx]),"native distinct indexed counts")
	var a0:Array=endings[0].keys()
	var b0:Array=endings[1].keys()
	a0.sort()
	b0.sort()
	ck(a0==b0 and a0.size()>=80,"bond ends do not have same actual positions/UV")
	return {"inventory":items,"triangle_count":nn,"material_maps":material,"exact_bond_unique_axis_position_uv_corners":a0.size(),"triangles_by_part_private":all}

func art_ray(tris:Dictionary,o:Vector3,d:Vector3)->Vector3:
	var f:=Vector3.INF
	var t0:=2.
	for T:Array in tris.values():
		for v:Array in T:
			var q:Variant=Geometry3D.ray_intersects_triangle(o,d,v[0],v[1],v[2])
			if q is Vector3:
				var dd:=((q as Vector3)-o).dot(d)
				if dd>=0.0 and dd<t0:
					f=q
					t0=dd
	return f

func physics_ray(space:PhysicsDirectSpaceState3D,x:float,y:float)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(Vector3(x,y,.68),Vector3(x,y,-.64),1)
	return space.intersect_ray(q)

func run()->void:
	var R:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://A-WALL-001-authored-close.json"))
	var S:=load(D+"A-WALL-001.tscn") as PackedScene
	ck(S!=null and FileAccess.get_sha256(D+"A-WALL-001-Near.glb")==R.near_sha256 and
	  FileAccess.get_sha256(D+"A-WALL-001-Far.glb")==R.far_sha256,"wrong delivered native source pin")
	if not S:
		quit(2)
		return
	var A:=S.instantiate() as Node3D
	var B:=S.instantiate() as Node3D
	A.name="StaticFirstBrickBay"
	B.name="StaticSecondBrickBay"
	root.add_child(A)
	root.add_child(B)
	B.position=Vector3(4.,0.,0.)
	var near:=inventory(A,0,R)
	var far:=inventory(A,1,R)
	ck(near.material_maps==far.material_maps,"mipmap source/pigment changed at LOD switch")
	ck(near.triangle_count>=60000 and far.triangle_count<=8500,"unbounded budget or silent simplification")
	var s0:=A.get_node("StaticSolidWall/NominalMasonryEnvelope") as CollisionShape3D
	var solid:=s0.get_parent() as StaticBody3D
	ck(s0.shape is BoxShape3D and (s0.shape as BoxShape3D).size==BOX.size and s0.position==BOX.get_center()
	  and solid.collision_layer==1 and solid.collision_mask==0 and A.find_children("*","CollisionShape3D",true,false).size()==1,"exact one solid static bay proxy")
	var physics= A.get_world_3d().direct_space_state
	await physics_frame
	await physics_frame
	var floor_test:Array=[]
	for x:float in [0.007,1.,2.,3.992,3.999,4.001,4.008,5.,7.993]:
		for z:float in [.09,.75,1.54,2.88]:
			var r:=physics_ray(physics,x,z)
			ck(not r.is_empty() and absf((r.get("position",Vector3.INF)as Vector3).z)<.000015,"native static join looked solid but missed")
			floor_test.append([x,z,not r.is_empty()])
	var capsule:=CapsuleShape3D.new()
	capsule.radius=.30
	capsule.height=1.70
	var capsule_arms:Array=[]
	for x:float in [1.2,3.986,4.014,6.8]:
		var q:=PhysicsShapeQueryParameters3D.new()
		q.shape=capsule
		q.collision_mask=1
		q.transform=Transform3D(Basis.IDENTITY,Vector3(x,.865,.83))
		q.motion=Vector3(0,0,-1.33)
		var f:PackedFloat32Array=physics.cast_motion(q)
		ck(f.size()==2 and f[0]>.37 and f[1]<.45,"ordinary native capsule should stop at the solid face")
		capsule_arms.append([x,Array(f)])
	var hit:Array=[]
	var pins:Array=R.physical_proof.solid_masonry_true_vs_flat
	for j:int in range(0,pins.size(),8):
		var q:Array=pins[j]
		var n0:=art_ray(near.triangles_by_part_private,Vector3(q[0],q[2],.273),Vector3.FORWARD)
		var n1:=art_ray(near.triangles_by_part_private,Vector3(q[1],q[2],.273),Vector3.FORWARD)
		var f0:=art_ray(far.triangles_by_part_private,Vector3(q[0],q[2],.273),Vector3.FORWARD)
		var f1:=art_ray(far.triangles_by_part_private,Vector3(q[1],q[2],.273),Vector3.FORWARD)
		ck(n0.is_finite() and n1.is_finite() and f0.is_finite() and f1.is_finite() and
		  absf(-n0.z-q[3])<.000023 and absf(-n1.z-q[4])<.000023 and
		  absf(f0.z-f1.z-R.physical_proof.far_physical_relief_m[j])<.000023,
		  "near/far true physical depth through actual imported triangles")
		hit.append([q[0],q[2],n0.z-n1.z,f0.z-f1.z])
	near.erase("triangles_by_part_private")
	far.erase("triangles_by_part_private")
	var bad:Array=[]
	B.position=Vector3(4.020,.012,0.)
	await physics_frame
	await physics_frame
	for q:float in [.24,.76,1.54,2.41,2.86]:
		var p:=physics_ray(physics,4.010,q)
		ck(p.is_empty(),"purposefully bad seam did not reveal real gap")
		bad.append([4.010,q,p.is_empty()])
	var lod_plan:Array=[]
	for m:float in [2.8,14.0,17.9,18.1,21.5,27.]:
		var one:=A.get_node("Near").find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
		var two:=A.get_node("Far").find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
		var selected_near:=m<one.visibility_range_end
		var selected_far:=m>=two.visibility_range_begin
		ck(selected_near!=selected_far,"native LOD properties imply a gap or overlap")
		lod_plan.append([m,selected_near,selected_far])
	var out:=FileAccess.open("res://A-WALL-001-native-Prefab.json",FileAccess.WRITE)
	ck(out!=null,"native verification output unavailable")
	if out:
		out.store_string(JSON.stringify({"Godot_real_native_version":Engine.get_version_info().string,
		  "delivered_prefab_exact_sha256":FileAccess.get_sha256(D+"A-WALL-001.tscn"),"near_loaded":near,"far_loaded":far,
		  "verified_native_asset_paths": [D+"A-WALL-001.tscn",D+"A-WALL-001-Near.glb",D+"A-WALL-001-Far.glb"],
		  "native_ordinary_capsule_stop":capsule_arms,"native_discrete_solid_seam":floor_test,
		  "native_20mm_bad_seam_rays_clear":bad,"native_near_and_far_physical_mortar_relief_m":hit,
		  "visibility_threshold_inference_from_actual_properties_NOT_pixels":lod_plan,"static_only_no_game_or_Graphics":true,
		  "failures":failures},"",true,true)+"\n")
	print("A-WALL-001 native ",near.triangle_count," + ",far.triangle_count,
	  ", ",floor_test.size()," closed seam rays, ",capsule_arms.size()," capsule stops, ",bad.size()," wrong-gap rays; ",failures)
	quit(0 if failures.is_empty() else 1)
