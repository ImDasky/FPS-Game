extends SceneTree
const A="res://Map001/Props/C-TABLE-004/"
const ROLES=["tray","frame","zinc","rubber"]
var checks:Array[String]=[]
var fail:Array[String]=[]
var details={}
func req(ok:bool,s:String):
 checks.append(s)
 if not ok:fail.append(s)
func shape(mesh:Mesh)->TriangleMesh:
 var q=TriangleMesh.new();q.create_from_faces(mesh.get_faces());return q
func radial_hits(faces:PackedVector3Array,ang:float,y:float)->Array[float]:
 var dir=Vector3(cos(ang),0,sin(ang))
 # Use millimetres on Godot's actual imported triangle arrays. Short-segment BVH queries at metre scale miss a 1mm sheet; the explicit positive control below validates this mesh without substituting guessed geometry.
 var origin=Vector3(0,y*1000.,0)+dir*230.
 var raw:Array[float]=[]
 for i in range(0,faces.size(),3):
  var p=Geometry3D.ray_intersects_triangle(origin,dir,faces[i]*1000.,faces[i+1]*1000.,faces[i+2]*1000.)
  if p is Vector3:
   var radial=Vector2(p.x,p.z).length()
   if radial>=230. and radial<=267.:raw.append(radial)
 raw.sort();var unique:Array[float]=[]
 for value in raw:
  if unique.is_empty() or absf(unique[-1]-value)>.002:unique.append(value)
 return unique
func section_heights(faces:PackedVector3Array,ang:float,radius:float)->Array[float]:
 var d=Vector3(0,-1,0);var a=Vector3(cos(ang)*radius,525.,sin(ang)*radius);var raw:Array[float]=[]
 for i in range(0,faces.size(),3):
  var p=Geometry3D.ray_intersects_triangle(a,d,faces[i]*1000.,faces[i+1]*1000.,faces[i+2]*1000.)
  if p is Vector3 and p.y>=503.:raw.append(p.y) # isolate formed upper sheet; do not count lower folded return at the far mesh's angular station
 raw.sort();var out:Array[float]=[]
 for y in raw:
  if out.is_empty() or absf(out[-1]-y)>.002:out.append(y)
 return out
func shot(a:Vector3,b:Vector3,d:PhysicsDirectSpaceState3D)->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(a,b,1);ray.hit_back_faces=true;return d.intersect_ray(ray)
func _initialize():call_deferred("test")
func test():
 var pk=load(A+"PF_TressaCompactTable_R2.tscn");if not pk:quit(8);return
 var ob=pk.instantiate();get_root().add_child(ob)
 for f in range(3):await physics_frame
 var base_shader:Shader=load(A+"MAT_Tressa_R2_Finishes.gdshader")
 req(base_shader!=null,"actual shared shader resource")
 var rows={}
 for j in range(ROLES.size()):
  var role:String=ROLES[j];var nm=A+"MAT_Tressa_R2_"+role+".tres";var mat=load(nm) as ShaderMaterial
  req(mat!=null and mat.shader==base_shader and int(mat.get_shader_parameter('role_row'))==j,"original correct physical role: "+role)
  req(abs(float(mat.get_shader_parameter("metal_fraction"))-(.83 if role=="zinc" else 0.))<.001,"coating/civilian metal material: "+role)
  for pp in ['base','rgh','nrm']:
   var tex:Texture2D=mat.get_shader_parameter(pp)
   req(tex!=null and tex.get_width()==512 and tex.get_height()==2048 and tex.resource_path.begins_with(A+"textures/Tressa_FinishRoles_"),"actual local image "+role+"/"+pp)
  var l0=ob.get_node("Near_"+role) as MeshInstance3D;var l1=ob.get_node("Far_"+role) as MeshInstance3D
  req(l0.material_override==mat and l1.material_override==mat,"two same role native bindings "+role)
  req(l0.visibility_range_end==l1.visibility_range_begin and l1.visibility_range_end==13.,"matched distance tiers "+role)
 for pp in ['base','rgh','nrm']:
  var mat=load(A+'MAT_Tressa_R2_tray.tres') as ShaderMaterial;var im:Image=mat.get_shader_parameter(pp).get_image();var raw=Image.new();raw.load_png_from_buffer(FileAccess.get_file_as_bytes(mat.get_shader_parameter(pp).resource_path))
  var levels=im.get_mipmap_count();var before=raw.get_format();if im.is_compressed():im.decompress()
  var cut=im.duplicate();cut.clear_mipmaps();cut.convert(before)
  rows[pp]={'width':im.get_width(),'height':im.get_height(),'mip_levels':levels,'raw_format':before,'level0_identical':cut.get_data()==raw.get_data()}
  req(levels>=6 and rows[pp]['level0_identical'],"actual lower-resolution mips + level0 bytes intact "+pp)
 details['original_texture_rows']=rows
 for level in ['Near','Far']:
  var tri=0;var role_counts={}
  for role in ROLES:
   var m=(ob.get_node(level+"_"+role) as MeshInstance3D).mesh as ArrayMesh
   req(m!=null and m.get_surface_count()==1 and m.resource_path.ends_with(".obj"),"native role mesh "+level+"/"+role)
   var aa=m.surface_get_arrays(0);var vv:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var tt:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV]
   req(vv.size()>20 and vv.size()==nn.size() and tt.size()==vv.size(),"native UVs and normals "+level+"/"+role)
   var count=m.get_faces().size()/3;tri+=count;role_counts[role]=count
  req(tri==(34344 if level=="Near" else 9404),"full native triangle total "+level)
  var tray:PackedVector3Array=ob.get_node(level+"_tray").mesh.get_faces();var lo=10.;var hi=0.;var n=0;var no_return=0
  for i in range(37):
   var a=(i+.443)*TAU/37.
   var full=radial_hits(tray,a,.49622);var stem=radial_hits(tray,a,.50065)
   if full.size()==4:
    var void_width=full[2]-full[1];lo=minf(lo,void_width);hi=maxf(hi,void_width);n+=1
   if stem.size()==2:no_return+=1
  req(n==37 and lo>2.55 and hi<2.85,"true four physical hem crossings "+level)
  req(no_return==37,"cut return ends below upper skirt "+level)
  details[level]={'triangles':tri,'role_counts':role_counts,'actual_hem_sites':n,'other_height_two_crossings':no_return,'hem_void_mm':[lo,hi]}
  var peak=[];var sheet=[];var flat=[];var negative=0;var level_witnesses=0
  for i in range(31):
   var ang=(i+.314159)*TAU/31.;var crest=section_heights(tray,ang,248.);var inside=section_heights(tray,ang,198.);var beyond=section_heights(tray,ang,255.5)
   if crest.size()==2 and inside.size()==2 and beyond.size()==2:
    level_witnesses+=1;peak.append(crest[-1]-inside[-1]);sheet.append(crest[-1]-crest[0]);flat.append(absf(inside[-1]-beyond[-1]))
    if absf(beyond[-1]-inside[-1])<.15:negative+=1
  if not peak.is_empty():peak.sort();sheet.sort();flat.sort()
  req(level_witnesses==31,"actual two-sided pressing, 31 distinct ray stations "+level)
  req(not peak.is_empty() and peak[0]>.98 and peak[-1]<1.2,"genuine one-millimetre raised pressed shoulder "+level)
  req(not sheet.is_empty() and sheet[0]>.96 and sheet[-1]<1.04,"constant physical steel skin through pressed crown "+level)
  req(negative==31 and not flat.is_empty() and flat[-1]<.15,"working plane and reverted outer shoulder remain flat (negative controls) "+level)
  details[level]['pressing']={'stations':level_witnesses,'crested_height_relative_mm':[peak[0],peak[-1]] if peak else [],'skin_at_crown_mm':[sheet[0],sheet[-1]] if sheet else [],'outer_vs_interior_max_mm':flat[-1] if flat else -1,'negative_flat_controls':negative}
 var dist_tris=0;var third_roles={}
 for role in ['tray','frame','rubber']:
  var lod=ob.get_node_or_null("Distant_"+role) as MeshInstance3D
  req(lod!=null and lod.mesh.resource_path.ends_with("_Distant.obj"),"actual third-level role "+role)
  var mid=ob.get_node("Far_"+role) as MeshInstance3D
  req(lod!=null and mid.visibility_range_end==lod.visibility_range_begin and lod.visibility_range_end==35. and mid.visibility_range_end_margin==lod.visibility_range_begin_margin and lod.material_override==mid.material_override,"matched original finish role + distance interface "+role)
  if lod!=null:
   var vv=lod.mesh.surface_get_arrays(0);req(vv[Mesh.ARRAY_VERTEX].size()==vv[Mesh.ARRAY_TEX_UV].size() and vv[Mesh.ARRAY_VERTEX].size()==vv[Mesh.ARRAY_NORMAL].size(),"actual third-level UVs/normals "+role)
   var tri=lod.mesh.get_faces().size()/3;dist_tris+=tri;third_roles[role]=tri
 req(dist_tris==1776 and ob.get_node_or_null("Distant_zinc")==null,"third tier removes hidden underside zinc subpixel fasteners, true analytic mesh budget")
 var ds=ob.get_node("Distant_tray").mesh.get_aabb()
 req(abs(ds.size.x-.5207)<.001 and abs(ds.end.y-.50632)<.0002,"distant tier retains pressed crown height and full width")
 details['Distant']={'triangles':dist_tris,'role_counts':third_roles,'range_m':[13,35],'pass_geometry_only':true}
 var d=ob.get_world_3d().direct_space_state
 var seat=shot(Vector3(0,.77,0),Vector3(0,.30,0),d);req(not seat.is_empty() and abs(seat.position.y-.5052)<.001,"actual top cylinder hit")
 req(shot(Vector3(.225,.62,.225),Vector3(.225,.44,.225),d).is_empty(),"outside round top does not become solid box corner")
 req(shot(Vector3(-.075,.24,0),Vector3(.075,.24,0),d).is_empty(),"open space between tripod legs remains open")
 req(shot(Vector3(0,.24,-.075),Vector3(0,.24,.075),d).is_empty(),"orthogonal clear under-table test")
 var ys=[]
 for i in range(3):
  var ang=.18+i*TAU/3.;var x=.217*cos(ang)-.013*sin(ang);var z=.217*sin(ang)+.013*cos(ang);var q=shot(Vector3(x,-.025,z),Vector3(x,.040,z),d)
  req(not q.is_empty() and abs(q.position.y)<.0007,"actual physics sole reaches supporting grade "+str(i+1));ys.append(q.position.y if not q.is_empty() else 99)
 details['actual_foot_y_m']=ys;details['actual_top_y_m']=seat.get('position',Vector3.ZERO).y
 var output={'asset':'C-TABLE-004 Tressa R2.3 new-source recovery, same inventory ID','passed':fail.is_empty(),'checks':checks,'failures':fail,'details':details,'engine':Engine.get_version_info().string,'target_gpu':false,'native_graphics':false,'scope':'Actual Godot 4.8 resource import, UVs/normals/LOD, original image data, triangle rays and native physics. No game/GPU/benchmarked FPS or whole-asset approval.'}
 var args=OS.get_cmdline_user_args();if args.size()>0:
  var fi=FileAccess.open(args[0],FileAccess.WRITE);fi.store_string(JSON.stringify(output,"  ")+"\n");fi.close()
 print('TRESSA_RECOVERY ',JSON.stringify({'pass':output.passed,'checks':checks.size(),'fail':fail,'tiers':details}));ob.free();quit(0 if fail.is_empty() else 4)
