extends SceneTree
var checks=[]
var failed=[]
var results={}
func test(label:String,ok:bool):
 checks.append({"name":label,"pass":ok})
 if not ok:failed.append(label)
func _initialize():call_deferred("run")
# Vertical ray on actual materialized ArrayMesh faces; 64-bit scalar barycentric algebra on native float32 vertices.
func hits(t:PackedVector3Array,x:float,z:float)->Array:
 var all=[]
 for j in range(0,t.size(),3):
  var a=t[j];var b=t[j+1];var c=t[j+2]
  var ex=float(b.x)-float(a.x);var ez=float(b.z)-float(a.z);var fx=float(c.x)-float(a.x);var fz=float(c.z)-float(a.z);var det=ex*fz-ez*fx
  if abs(det)<1e-14:continue
  var dx=x-float(a.x);var dz=z-float(a.z);var u=(dx*fz-dz*fx)/det;var v=(ex*dz-ez*dx)/det
  if u<-.000002 or v<-.000002 or u+v>1.000002:continue
  all.append(float(a.y)+(float(b.y)-float(a.y))*u+(float(c.y)-float(a.y))*v)
 all.sort();var distinct=[]
 for a in all:
  if distinct.is_empty() or a-float(distinct[-1])>.000018:distinct.append(a)
 return distinct
func run():
 var origin=Node3D.new();root.add_child(origin)
 var base="res://work/map001/assets/04/F-DAMAGED_CARDBOARD-003/r1/production/"
 var prefab=load(base+"F-DAMAGED_CARDBOARD-003.tscn");test("native prefab",prefab is PackedScene)
 if prefab==null:quit(2);return
 var item=prefab.instantiate();origin.add_child(item);test("registered original ID",item.get_meta("asset_id")=="F-DAMAGED_CARDBOARD-003");test("passive paper prop",item.find_children("*","CollisionObject3D").is_empty())
 var qa=JSON.parse_string(FileAccess.get_file_as_string("res://sections.json"));var qs=qa.stations;var used={};var totals={}
 for tier in ["Near","Far"]:
  var fs={};var mem=0;var count=0
  for kind in ["Face","Reverse","Core","Adhesive"]:
   var mi=item.get_node(tier+"_"+kind);var me=mi.mesh;var mat=mi.material_override;var a=me.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var nor=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var tan=a[Mesh.ARRAY_TANGENT]
   var fine=(me.get_surface_count()==1 and v.size()==nor.size() and uv.size()==v.size() and tan.size()==v.size()*4)
   for k in v.size():
    if not v[k].is_finite() or not nor[k].is_finite() or not uv[k].is_finite() or nor[k].length_squared()<.94:fine=false;break
   test(tier+" "+kind+" native triangles/normal/UV/tangent",fine)
   test(tier+" "+kind+" three actual independent maps",mat is ORMMaterial3D and mat.albedo_texture!=null and mat.normal_texture!=null and mat.orm_texture!=null and mat.normal_enabled)
   fs[kind]=me.get_faces();count+=int(fs[kind].size()/3);mem+=v.to_byte_array().size()+nor.to_byte_array().size()+uv.to_byte_array().size()+ix.to_byte_array().size()+tan.to_byte_array().size()
   test(tier+" "+kind+" visibility tier",is_equal_approx(mi.visibility_range_begin,0. if tier=="Near"else 3.4) and is_equal_approx(mi.visibility_range_end,3.4 if tier=="Near"else 18.))
   if tier=="Near":used[kind]=mat.get_instance_id()
   else:test(kind+" reused original native material instance",used[kind]==mat.get_instance_id())
  totals[tier]=count;var flat=load("res://controls/"+tier+"_Face.obj").get_faces();var healed=load("res://healed/"+tier+"_Face.obj").get_faces();var readings={}
  for cat in ["hem","flat_face","handle_void","handle_healthy_border","adhesive","dry_glue_gaps","ground","exposed_torn"]:
   var ok=true;var rows=[]
   for site in qs[cat]:
    var x=site[0];var z=site[1];var a=hits(fs.Face,x,z);var b=hits(fs.Reverse,x,z);var c=hits(fs.Core,x,z);var h=hits(fs.Adhesive,x,z);var prior=hits(flat,x,z) if cat=="hem"else[];var filled=hits(healed,x,z)if cat=="exposed_torn"else[]
    var row={"actual_intersection_counts":[a.size(),b.size(),c.size(),h.size()]}
    match cat:
     "hem":ok=ok and a.size()==4 and b.size()==4 and prior.size()==2;row["unfolded_face"]=prior.size()
     "flat_face":ok=ok and a.size()==2 and b.size()==2
     "handle_void":ok=ok and a.is_empty() and b.is_empty() and c.is_empty() and h.is_empty()
     "handle_healthy_border":ok=ok and a.size()==2 and b.size()==2
     "adhesive":
      var good=a.size()==4 and h.size()==2
      if good:
       var g1=(h[0]-a[1])*1000.;var g2=(a[2]-h[1])*1000.;row["lower_upper_glue_to_liner_mm"]=[g1,g2];good=g1>-.09 and g1<.011 and g2>-.09 and g2<.011
      ok=ok and good
     "dry_glue_gaps":ok=ok and h.is_empty() and a.size()==4 and a[2]-a[1]>.00024
     "ground":ok=ok and b.size()==2 and abs(b[0])<.000055
     "exposed_torn":ok=ok and a.is_empty() and b.size()==2 and c.size()==2 and filled.size()==2;row["deliberately_unpeeled_facings"]=filled
    rows.append(row)
   test(tier+" actual "+cat+" and relevant real negative",ok);readings[cat]=rows
  var bx=item.get_node(tier+"_Face").mesh.get_aabb();test(tier+" physical origin/size; not standing Harrow box",bx.size.x>.37 and bx.size.x<.42 and bx.size.y<.035 and bx.size.z>.18 and bx.size.z<.25)
  results[tier]={"rays":readings,"mesh_stored_cpu_array_bytes":mem,"triangles":count,"visible_outer_AABB":[bx.position,bx.end]}
 test("distance geometry actually reduced",totals.Far<totals.Near*.35)
 var tex={}
 for k in ["Face_Color","Face_Normal","Face_ORM","Reverse_Color","Reverse_Normal","Reverse_ORM"]:
  var p=base+"maps/"+k+".png";var tx=load(p) as Texture2D;var a=tx.get_image();var source=Image.new();var er=source.load_png_from_buffer(FileAccess.get_file_as_bytes(p));var b=a.get_data().size();var nm=a.get_mipmap_count();a.clear_mipmaps();a.convert(Image.FORMAT_RGBA8);source.convert(Image.FORMAT_RGBA8);var eq=er==OK and a.get_data()==source.get_data()
  test(k+" actual native pixels/mip chain",eq and nm>=(10 if k.ends_with("_Color") else 9));tex[k]={"decoded_chain_bytes":b,"mip_levels":nm,"width":tx.get_width(),"height":tx.get_height(),"base_byte_exact":eq}
 results["textures"]=tex
 var host=load("res://host/D-SIDEWALK-003.tscn").instantiate();origin.add_child(host);await physics_frame;await physics_frame;item.position=Vector3(.73,.1,-1.52)
 var surf=host.get_node("Near").mesh.get_faces();var ds=origin.get_world_3d().direct_space_state;var land=[];var loc=[]
 for q in qs.ground:
  var a=item.position+Vector3(q[0],.23,q[1]);var b=a-Vector3.UP*.34;var rr=hits(surf,a.x,a.z);var hh=ds.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1));if not rr.is_empty():land.append(rr.max())
  if not hh.is_empty():loc.append(hh.position.y)
 test("visible original sidewalk actual seating at eight feet",land.size()==8 and land.min()>.09988 and land.max()<.10012)
 test("original sidewalk independent physical surface under all eight",loc.size()==8 and loc.min()>.09988 and loc.max()<.10012)
 test("+3mm raised rejected",land.size()==8 and .103-land.max()>.0028)
 results["original_paving"]={"actual_render_mesh_top":land,"physics_top":loc}
 var report={"engine":Engine.get_version_info().string,"scope":"Separate native import/input-data/geometry/receiver checks, no Godot pixels or GPU/collision for the passive object itself","checks":checks,"count":checks.size(),"failed":failed,"data":results};print("MALLOW_RECEIPT ",JSON.stringify(report));quit(0 if failed.is_empty()else 2)
