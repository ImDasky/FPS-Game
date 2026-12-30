extends SceneTree
const S="res://work/map001/assets/01/A-WINDOW_GLASS_SHUTTER-001/r3-registered-painted-timber/native/"
const E="res://work/map001/production/validation/aldwych-painted-timber-trim-atlas-draft-1230/"
const D="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-002/draft01/native/"
var checks:Array=[]
var rows:Array=[]
func gate(k:String,ok:bool,obs:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":obs})
func _initialize():call_deferred("run")
func run():
	var meta=JSON.parse_string(FileAccess.get_file_as_string(E+"actual-source-timber-atlas-pixel-band-receipt.json"))
	for lod in ["Near","Far"]:
		var mesh=load(S+"SM_URB_AldwychRegisteredPaintFilm"+lod+"_001.obj") as Mesh
		gate(lod+" actual original registered R3 coating single native source surface",mesh is Mesh and mesh.get_surface_count()==1)
		if mesh==null:continue
		var a=mesh.surface_get_arrays(0)
		var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var no:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
		var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
		var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		gate(lod+" actual original native geometry includes normal/tangent/uv indexed arrays",pos.size()==no.size() and pos.size()==uv.size() and tan.size()==pos.size()*4 and ix.size()>0)
		var v=PackedVector3Array();var n=PackedVector3Array();var t=PackedFloat32Array();var u=PackedVector2Array();var indices=PackedInt32Array()
		var mapping:Array=[];var face_mapping:Array=[];var counts:Array=[0,0,0,0];var per_region:Dictionary={}
		for k in range(0,ix.size(),3):
			var s0=ix[k];var s1=ix[k+1];var s2=ix[k+2]
			var selected=-1
			for j in range(meta["regions"].size()):
				var crop=meta["regions"][j]["source_registered_fractional_crop_xyxy"]
				var inside=true
				for vertex in [s0,s1,s2]:
					var px=uv[vertex]*2048.
					inside=inside and px.x>=float(crop[0])-.10 and px.x<=float(crop[2])+.10 and px.y>=float(crop[1])-.10 and px.y<=float(crop[3])+.10
				if inside:
					if selected!=-1:selected=-2;break
					selected=j
			if selected<0:continue
			var region=meta["regions"][selected];counts[selected]+=1
			var atlas=region["atlas_content_xyxy"];var source=region["source_integral_crop_xyxy"]
			var oldids=[];var newids=[]
			for vertex in [s0,s1,s2]:
				var key=Vector2i(vertex,selected)
				var nid=per_region.get(key,-1)
				if nid<0:
					nid=v.size();per_region[key]=nid
					v.append(pos[vertex]);n.append(no[vertex])
					for h in range(4):t.append(tan[vertex*4+h])
					var q=(uv[vertex]*2048.-Vector2(float(source[0]),float(source[1]))+Vector2(float(atlas[0]),float(atlas[1])))/512.
					u.append(q)
					mapping.append({"source_index":vertex,"new_index":nid,"source_region":selected})
				indices.append(nid);oldids.append(vertex);newids.append(nid)
			face_mapping.append({"source_triangle_index":k/3,"source_indices":oldids,"new_indices":newids,"region":selected})
		var expected=[64,36,64,36] if lod=="Near" else [12,12,24,24]
		gate(lod+" actual native exact source selected triangle counts match source OBJ independent registered regions",counts==expected,[counts,expected])
		var arr=[];arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX]=v;arr[Mesh.ARRAY_NORMAL]=n;arr[Mesh.ARRAY_TANGENT]=t;arr[Mesh.ARRAY_TEX_UV]=u;arr[Mesh.ARRAY_INDEX]=indices
		var result=ArrayMesh.new();result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
		var path=D+"SM_URB_AldwychSelectedOriginalCoating"+lod+"_002.tres"
		var err=ResourceSaver.save(result,path)
		gate(lod+" actual native authored one-surface subset resource saved",err==OK and result.get_surface_count()==1,[err,result.get_surface_count()])
		rows.append({"lod":lod,"source_native_vertices":pos.size(),"source_native_triangles":ix.size()/3,"subset_native_input_vertices":v.size(),"subset_triangles":indices.size()/3,"source_region_triangles":counts,"vertex_mapping":mapping,"triangle_mapping":face_mapping})
	var passed=0
	for x in checks:
		if x.pass:passed+=1
		else:print("FAIL ",x)
	var f=FileAccess.open(E+"actual-native-subset-build-source-selection.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"scope":"Actual extraction of four previous registered R3 original native source triangles, preserving positions/normals/tangents and remapping UV only. Actual authored native ArrayMesh subset resources. Not whole original geometry, no live or render claim.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"rows":rows},"  "))
	print("ACTUAL NATIVE COATING SUBSET BUILD ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
