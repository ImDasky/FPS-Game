extends SceneTree
var C=[]
var F=[]
func ck(n:String,ok:bool):
 C.append({"name":n,"pass":ok})
 if not ok:F.append(n)
func _initialize():call_deferred("run")
func run():
 var path=OS.get_environment("FALLOW_PATH");var root3=Node3D.new();root.add_child(root3);var p=load(path+"/F-CONCRETE-003.tscn") as PackedScene;var ob=p.instantiate();root3.add_child(ob)
 ck("native packed asset id",ob.get_meta("asset_id")=="F-CONCRETE-003" and ob.get_child_count()==2)
 ck("passive 126mm ground debris no gameplay collision",ob.find_children("*","CollisionObject3D").is_empty())
 var h=load("res://host/D-SIDEWALK-003.tscn").instantiate();root3.add_child(h);await physics_frame;await physics_frame
 var ds=root3.get_world_3d().direct_space_state;var rec={};var tex0:Material=null;var material=null
 for tier in ["Near","Far"]:
  var m=ob.get_node(tier)as MeshInstance3D;var a=m.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var t=a[Mesh.ARRAY_TANGENT];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var low=v[0];var valid=true
  for k in v.size():
   low=v[k]if v[k].y<low.y else low
   if not v[k].is_finite() or not n[k].is_finite() or abs(n[k].length()-1)>0.009 or not uv[k].is_finite():valid=false
  ck(tier+": actual finite imported mesh and native vertex channels",valid and v.size()==n.size() and uv.size()==v.size() and t.size()==4*v.size() and ix.size()/3==(21424 if tier=="Near" else 4416))
  ck(tier+": native mesh is metric proper width height",m.mesh.get_aabb().size.x>.124 and m.mesh.get_aabb().size.x<.130 and m.mesh.get_aabb().size.y>.053 and m.mesh.get_aabb().size.y<.057)
  ck(tier+": source bed anchor not a floating centroid",abs(low.y)<.0007)
  ck(tier+": correct ranges",is_equal_approx(m.visibility_range_begin,0. if tier=="Near"else 2.5)and is_equal_approx(m.visibility_range_end,2.5 if tier=="Near"else 15.))
  material=m.material_override
  if tex0==null:tex0=material
  ck(tier+": uses exact resource shared concrete material, no fake metal",material==tex0 and material is StandardMaterial3D and material.metallic==0.0 and material.normal_enabled and material.ao_enabled)
  for place in [Vector3(.73,.1,-1.48),Vector3(1.23,.1,-2.38),Vector3(.44,.1,-2.85)]:
   ob.position=place
   var contact=low+place
   var r=ds.intersect_ray(PhysicsRayQueryParameters3D.create(contact+Vector3(0,.2,0),contact-Vector3(0,.2,0),1))
   ck(tier+": authentic host bed ray "+str(place.x),r.has("position") and abs(r.position.y-contact.y)<.00075)
   ck(tier+": deliberately +4mm float does not pass same contact tolerance "+str(place.x),r.has("position") and abs(r.position.y-(contact.y+.004))>.0032)
  rec[tier]={"faces":ix.size()/3,"low_y_mm":low.y*1000,"geometry_bounds":str(m.mesh.get_aabb()),"unique_renderer_vertices":v.size()}
 var images={"BaseColor":material.albedo_texture,"NormalGL":material.normal_texture,"Roughness":material.roughness_texture,"AO":material.ao_texture}
 for q in images:
  var loaded=images[q].get_image();var raw=Image.new();var res=raw.load_png_from_buffer(FileAccess.get_file_as_bytes(path+"/maps/Fallow_"+q+".png"));var mip=loaded.has_mipmaps();loaded.clear_mipmaps();loaded.convert(Image.FORMAT_RGBA8);raw.convert(Image.FORMAT_RGBA8)
  ck(q+": exact actual imported mip0 and declared 1024 source",res==OK and raw.get_width()==1024 and raw.get_height()==1024 and raw.get_data()==loaded.get_data());ck(q+": engine mips available",mip)
 var r={"count":C.size(),"failed":F,"checks":C,"native":rec,"engine":Engine.get_version_info().string,"scope":"Actual cold Godot geometry/resource/pivot, original D-SIDEWALK-003 support and raised negative; no native GPU images, frame rate or real-world design."};print("FALLOW_RESULT ",JSON.stringify(r));quit(0 if F.is_empty() else 6)
