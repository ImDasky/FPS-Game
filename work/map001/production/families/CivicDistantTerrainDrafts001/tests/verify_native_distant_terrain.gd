extends SceneTree
const HOST="res://civic-distant-terrain-drafts/"
const IDS=["J-DISTANT_TERRAIN-001","J-DISTANT_TERRAIN-002"]
const NAMES=["LongshoreEscarpment","CressbrookSaddle"]
const TIERS=["Near","Far","Distant"]
const CELLS=[64,32,16]
const RANGES=[[45.0,100.0],[100.0,180.0],[180.0,500.0]]
var scene:Node3D
var pass_count=0
var fails:Array=[]
func ck(ok:bool,l:String)->void:
 if ok:pass_count+=1
 else:fails.append(l)
func coord(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*100000.0),roundi(v.y*100000.0),roundi(v.z*100000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
 return x+"|"+y if x<y else y+"|"+x
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func grid_height(v:PackedVector3Array,n:int,u:float,w:float)->float:
 var i=mini(floori(u*n),n-1);var j=mini(floori(w*n),n-1)
 var sx=u*n-i;var sz=w*n-j
 var a=v[j*(n+1)+i].y;var b=v[j*(n+1)+i+1].y;var c=v[(j+1)*(n+1)+i+1].y;var d=v[(j+1)*(n+1)+i].y
 return a+(b-a)*sx+(c-b)*sz if sx>=sz else a+(c-d)*sx+(d-a)*sz
func audit(p:Node3D,ti:int,id:String)->Dictionary:
 var tier=TIERS[ti];var n=CELLS[ti];var m:MeshInstance3D=p.get_node(tier)
 var a=m.mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var orig=load("res://MAT_URB_Stone_Plinth_001.tres");var mat=m.mesh.surface_get_material(0)
 ck(mat.albedo_texture==orig.albedo_texture and mat.roughness_texture==orig.roughness_texture and mat.normal_texture==orig.normal_texture and mat.ao_texture==orig.ao_texture and mat.metallic==0.0 and mat.uv1_triplanar and mat.uv1_world_triplanar,id+tier+" exact prior natural photo source objects")
 ck(v.size()==norm.size() and v.size()==uv.size() and v.size()*4==tan.size(),id+tier+" actual UV0 normals tangents native buffers")
 ck(m.visibility_range_begin==RANGES[ti][0] and m.visibility_range_end==RANGES[ti][1],id+tier+" exact distant-only ranges")
 ck(v.size()==(n+1)*(n+1)+12*n+1 and idx.size()/3==2*n*n+12*n,id+tier+" actual closed native mesh triangular source density")
 var edges={};var valid=true;var vol=0.0
 for i in range(0,idx.size(),3):
  var ia=idx[i];var ib=idx[i+1];var ic=idx[i+2]
  var aa=v[ia];var bb=v[ib];var cc=v[ic];var face=(bb-aa).cross(cc-aa);vol-=aa.dot(bb.cross(cc))/6.0
  valid=valid and face.length_squared()>1e-12 and -(face.normalized()).dot((norm[ia]+norm[ib]+norm[ic]).normalized())>0.2
  for j in [ia,ib,ic]:
   valid=valid and v[j].is_finite() and norm[j].is_finite() and uv[j].is_finite()
   for k in range(4):valid=valid and is_finite(tan[j*4+k])
  for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
 ck(valid and edges.values().all(func(x):return x==2) and vol>1.0,id+tier+" actual closed oriented positive volume")
 var max_y=-INF
 var padded_zero=0
 for j in range(n+1):
  for i in range(n+1):
   var k=j*(n+1)+i;var pos=v[k]
   ck(absf(pos.x-float(i)/n*32.0)<0.00001 and absf(pos.z-float(j)/n*32.0)<0.00001,id+tier+" actual native exact metric grid")
   max_y=maxf(max_y,pos.y)
   if pos.x<=2.0 or pos.x>=30.0 or pos.z<=2.0 or pos.z>=30.0:
    ck(absf(pos.y)<0.000001,id+tier+" actual flat two metre apron geometry")
    padded_zero+=1
   if i==0 or j==0 or i==n or j==n:ck(norm[k].distance_to(Vector3.UP)<0.00001,id+tier+" actual boundary normal continuity")
 var shape={}
 if id==IDS[0]:
  var lo=grid_height(v,n,0.5,0.25);var hi=grid_height(v,n,0.5,0.375)
  ck(hi-lo>5.0 and max_y>6.4 and max_y<6.9,id+tier+" physical steep scarp and high plateau")
  ck(grid_height(v,n,0.5,0.875)<2.0,id+tier+" physical descending rear shoulder")
  shape={"source_actual_scarp_rise_m":hi-lo,"actual_upper_plateau_height_m":hi}
 else:
  var left=grid_height(v,n,0.25,0.5);var right=grid_height(v,n,0.75,0.625);var saddle=grid_height(v,n,0.5,0.5625)
  ck(left-saddle>2.1 and right-saddle>1.5 and max_y>5.6 and max_y<6.2,id+tier+" actual distinct twin ridge low saddle")
  shape={"actual_west_height_m":left,"actual_east_height_m":right,"actual_saddle_height_m":saddle}
 var box=m.mesh.get_aabb()
 ck(absf(box.position.x)<0.000001 and absf(box.end.x-32.0)<0.000001 and absf(box.position.z)<0.000001 and absf(box.end.z-32.0)<0.000001 and absf(box.position.y+0.75)<0.000001,id+tier+" actual 32m native bounds and underside")
 return {"points":v,"triangles":idx.size()/3,"vertices":v.size(),"top_grid_cells":n,"flat_apron_physical_vertices":padded_zero,"actual_closed_volume_m3":vol,"actual_max_height_m":max_y,"shape_metrics":shape,"raw_vertex_sha256":sha(v.to_byte_array()),"raw_index_sha256":sha(idx.to_byte_array()),"raw_native_normal_sha256":sha(norm.to_byte_array()),"actual_decoded_native_buffer_bytes":v.size()*12+norm.size()*12+uv.size()*8+tan.size()*4+idx.size()*4}
func seam_point(v:PackedVector3Array,n:int,parameter:float,axis:int,high:bool)->Vector3:
 var f=parameter/32.0*n;var i=mini(floori(f),n-1);var t=f-i
 var a=(i*(n+1)+(n if high else 0)) if axis==0 else ((n if high else 0)*(n+1)+i)
 var b=a+(n+1 if axis==0 else 1)
 return v[a].lerp(v[b],t)
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var original=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(original);original.position=Vector3(-8,0,-8)
 await physics_frame;await physics_frame
 var stock_width=[]
 for tier in ["Near","Far"]:
  var lo=INF;var hi=-INF
  for m:MeshInstance3D in original.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():
    var z=m.to_global(pt).z;lo=minf(lo,z);hi=maxf(hi,z)
  ck(absf(hi-lo-4.0)<0.00001,"actual exact original sidewalk 4m scale source "+tier)
  stock_width.append(hi-lo)
 var tiles=[];var records=[];var buffers=[]
 for i in range(2):
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate()
  scene.add_child(p);tiles.append(p)
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty(),IDS[i]+" truly non-playable native scenery, no gameplay collider")
  var rec={"asset_id":IDS[i],"tiers":{}};var data=[]
  for ti in range(3):
   var d=audit(p,ti,IDS[i]);data.append(d.points)
   d.erase("points");rec.tiers[TIERS[ti]]=d
  for ti in [1,2]:
   var n=CELLS[ti];var source:PackedVector3Array=data[0];var coarse:PackedVector3Array=data[ti]
   var err:Array[float]=[]
   for j in range(65):
    for k in range(65):err.append(absf(source[j*65+k].y-grid_height(coarse,n,float(k)/64.0,float(j)/64.0)))
   err.sort();var p95=err[floori(float(err.size()-1)*0.95)];var mx=err[-1]
   ck(mx<=(0.26 if ti==1 else 0.82) and p95<=(0.13 if ti==1 else 0.39),IDS[i]+TIERS[ti]+" actual native interpolated LOD height error budgets from near source")
   rec.tiers[TIERS[ti]]["actual_native_lod_error_m"]={"max":mx,"p95":p95,"near_vertex_comparisons":err.size()}
  ck(rec.tiers.Near.triangles>rec.tiers.Far.triangles and rec.tiers.Far.triangles>rec.tiers.Distant.triangles,IDS[i]+" genuine reduced LOD triangles")
  buffers.append(data);records.append(rec)
 var seam_ct=0;var seam_max=0.0
 for ax in [0,2]:
  tiles[1].position=Vector3(32,0,0) if ax==0 else Vector3(0,0,32)
  await physics_frame
  ck((tiles[0].get_node("NextTileX" if ax==0 else "NextTileZ").global_position-tiles[1].global_position).length()<0.000001,"actual shared native 32m station")
  for ta in range(3):
   for tb in range(3):
    for tick in range(129):
     var meter=float(tick)*0.25
     var pa=tiles[0].to_global(seam_point(buffers[0][ta],CELLS[ta],meter,ax,true))
     var pb=tiles[1].to_global(seam_point(buffers[1][tb],CELLS[tb],meter,ax,false))
     var gap=pa.distance_to(pb);seam_max=maxf(seam_max,gap)
     ck(gap<0.00001 and absf(pa.y)<0.000001 and absf(pb.y)<0.000001,"actual mixed native terrain top edge no gap")
     seam_ct+=1
  var initial=tiles[1].position
  tiles[1].position+=Vector3(0.125,0.025,0) if ax==0 else Vector3(0,0.025,0.125)
  await physics_frame
  var pa=tiles[0].to_global(seam_point(buffers[0][0],64,16,ax,true))
  var pb=tiles[1].to_global(seam_point(buffers[1][2],16,16,ax,false))
  ck(absf((pb-pa)[ax]-0.125)<0.00001 and absf((pb-pa).y-0.025)<0.000001,"actual wrong offset and lift seam negative")
  tiles[1].position=initial;await physics_frame
  var back=tiles[1].to_global(seam_point(buffers[1][2],16,16,ax,false))
  ck(back.distance_to(pa)<0.00001,"actual restored scenic terrain seam")
 var d={"engine":Engine.get_version_info().string,"actual_pass_count":pass_count,"failures":fails,"actual_native_drafts":records,"actual_mixed_tile_edges":seam_ct,"actual_max_world_edge_gap_m":seam_max,"actual_original_metric_scale_reference_near_far_m":stock_width,"scope":"Original distant-only source-native bare mineral terrain shapes, actual native 3 LOD density and terrain mesh closed volume, real 2m flat tile apron and mixed tier source geometry edge joins both horizontal axes. No live layout, actual map placement, collision, visual/GPU acceptance or measured runtime performance claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(d,"  "));f.close()
 print("DISTANT_TERRAIN_DRAFT_ACTUAL ",pass_count," failures ",fails.slice(0,12)," mixed source seams ",seam_ct)
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
