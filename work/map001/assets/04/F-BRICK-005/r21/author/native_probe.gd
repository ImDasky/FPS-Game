extends SceneTree
var checks=[]
var failed=[]
func ck(s:String,b:bool):
    checks.append({"name":s,"pass":b})
    if not b: failed.append(s)
func v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func v2(v:Vector2)->Array:return [v.x,v.y]
func _initialize():call_deferred("run")
func arrays(node:MeshInstance3D,tier:String,count:int)->Dictionary:
    var mesh=node.mesh as ArrayMesh
    var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var ns=a[Mesh.ARRAY_NORMAL];var ids=a[Mesh.ARRAY_INDEX];var tangent=a[Mesh.ARRAY_TANGENT]
    ck(tier+" actual source triangles",mesh.get_surface_count()==1 and ids.size()==count*3)
    ck(tier+" actual imported complete arrays",v.size()==uv.size() and v.size()==ns.size() and tangent.size()==v.size()*4)
    var ok=true;var ymin=INF;var pp=[];var tt=[];var nn=[];var ii=[]
    for i in range(v.size()):
        var p=node.transform*v[i];var n=(node.transform.basis*ns[i]).normalized();ymin=min(ymin,p.y);pp.append(v3(p));tt.append(v2(uv[i]));nn.append(v3(n))
        if not p.is_finite() or not uv[i].is_finite() or not ns[i].is_finite() or abs(ns[i].length()-1)>.005 or uv[i].x<0 or uv[i].x>1 or uv[i].y<0 or uv[i].y>1:ok=false
    for i in ids:ii.append(i)
    ck(tier+" finite unit native normals and grade seat",ok and abs(ymin)<.000001)
    ck(tier+" retained source transform",node.transform==Transform3D.IDENTITY)
    return {"source_mesh":mesh.resource_path,"positions":pp,"normals":nn,"uv":tt,"indices":ii,"native_triangles":count,"range_begin_m":node.visibility_range_begin,"range_end_m":node.visibility_range_end,"bounds_position":v3(mesh.get_aabb().position),"bounds_size":v3(mesh.get_aabb().size),"min_actual_y_m":ymin}
func run():
    var s=JSON.parse_string(FileAccess.get_file_as_string("res://config.json"));var orig=load("res://"+s.original)as PackedScene;var cand=load("res://"+s.candidate)as PackedScene
    ck("actual original and candidate scenes load",orig!=null and cand!=null)
    if orig==null or cand==null:quit(3);return
    var old=orig.instantiate()as Node3D;var n=cand.instantiate()as Node3D;root.add_child(old);root.add_child(n)
    ck("both source art-only inert scenes",n.get_meta("asset_id")=="F-BRICK-005" and old.get_meta("asset_id")=="F-BRICK-005" and n.get_child_count()==2 and old.get_child_count()==2 and n.find_children("*","CollisionObject3D").is_empty() and old.find_children("*","CollisionObject3D").is_empty())
    var near=old.get_node("Near")as MeshInstance3D;var far=old.get_node("Far")as MeshInstance3D;var cn=n.get_node("Near")as MeshInstance3D;var cf=n.get_node("Far")as MeshInstance3D;var material=near.material_override as StandardMaterial3D
    ck("actual Near exactly same original native mesh object",near.mesh==cn.mesh and near.mesh.resource_path.ends_with("r2/production/meshes/SM_URB_Kilnmere_Near.obj"))
    ck("actual original material object shared by all four tiers",material==near.material_override and material==far.material_override and material==cn.material_override and material==cf.material_override and material.resource_path.ends_with("r2/production/materials/MAT_URB_Kilnmere_Clay.tres"))
    ck("same original actual PBR settings",material.metallic==0. and material.normal_enabled and material.ao_enabled and material.albedo_texture!=null and material.roughness_texture!=null and material.normal_texture!=null and material.ao_texture!=null)
    ck("actual candidate Far differs original mesh resource",cf.mesh!=far.mesh and cf.mesh.resource_path.ends_with("SM_URB_Kilnmere_Far_BackFacetR21.obj"))
    ck("exact unmodified native LOD endpoints",near.visibility_range_begin==cn.visibility_range_begin and near.visibility_range_end==cn.visibility_range_end and far.visibility_range_begin==cf.visibility_range_begin and far.visibility_range_end==cf.visibility_range_end and near.visibility_range_end==far.visibility_range_begin and is_equal_approx(far.visibility_range_end,13.))
    var arr={"Near":arrays(near,"Near",12384),"OldFar":arrays(far,"OldFar",3856),"CandidateFar":arrays(cf,"CandidateFar",int(s.cand_count))}
    var ref={"engine":Engine.get_version_info().string,"checks":checks,"failed":failed,"arrays":arr};var file=FileAccess.open(OS.get_environment("KILNMERE_R21_NATIVE_ARRAYS"),FileAccess.WRITE);file.store_string(JSON.stringify(ref));file.close();print("KILNMERE_R21_NATIVE ",checks.size()," failed ",failed);old.queue_free();n.queue_free();quit(0 if failed.is_empty()else 3)
