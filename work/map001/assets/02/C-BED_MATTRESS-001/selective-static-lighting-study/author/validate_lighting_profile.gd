extends SceneTree
func _initialize():call_deferred("run")
func run():
 var args=OS.get_cmdline_user_args();var f=[];var rows={};var checks=0;var result=true
 var scene=load("res://PF_Mere_Selective_Static_Lighting.tscn") as PackedScene
 if scene==null:quit(4);return
 var bed=scene.instantiate();get_root().add_child(bed)
 var bake=0;var dynamic=0;var hinted=0;var total=0
 for side in ["Near","Far"]:
  for role in ["wood","ticking","welt","linen","blanket","felt"]:
   var name=side+"_"+role;var p=bed.get_node_or_null(name) as MeshInstance3D
   if p==null:f.append(name+" native child missing");continue
   var m=p.mesh as ArrayMesh;var a=m.surface_get_arrays(0);var part=m.get_faces().size()/3;var l=m.get_lightmap_size_hint();var has2=a[Mesh.ARRAY_TEX_UV2]!=null and a[Mesh.ARRAY_TEX_UV2].size()==a[Mesh.ARRAY_VERTEX].size();var want=name in ["Near_wood","Near_ticking","Near_linen"]
   var t=m.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
   checks+=3
   if want!=has2:f.append(name+" native UV2 selection incorrect")
   if want!=(p.gi_mode==GeometryInstance3D.GI_MODE_STATIC):f.append(name+" bake classification is not static for the selected set only")
   if not want and p.gi_mode!=GeometryInstance3D.GI_MODE_DYNAMIC:f.append(name+" unexpected retained geometry mode")
   if want:bake+=1;hinted+=l.x*l.y
   else:dynamic+=1
   rows[name]={"GI_mode":p.gi_mode,"real_triangles":part,"native_lightmap_hint":[l.x,l.y],"secondary_UV":has2,"native_Primary_uv_vertices":t.size(),"material":p.material_override.resource_path}
   total+=part
 checks+=3
 if bake!=3 or dynamic!=9:f.append("profile is not three receivers and nine probe-class fine/far parts")
 if total!=54808:f.append("approved original R1.2 41604+13204 triangles not preserved")
 if hinted<22000 or hinted>40000:f.append("native three-surface atlas was missing or unexpected")
 var j={"scope":"Real Godot inherited-scene import settings/mesh/light eligibility. No LightmapGI bake, probe capture, target GPU, lighting output or live-game claim.","engine":Engine.get_version_info().string,"checks":checks,"passed":f.is_empty(),"failures":f,"static_near":bake,"other_probe_eligible_if_site_supports":dynamic,"sum_nominal_hinted_texels":hinted,"actual_original_triangle_total":total,"rows":rows}
 var file=FileAccess.open(args[0],FileAccess.WRITE);file.store_string(JSON.stringify(j,"  ")+"\n");file.close();print("NATIVE_MERE_LIGHT_ELIGIBILITY ",checks," ",f);bed.free();quit(0 if f.is_empty() else 3)
