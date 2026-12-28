extends SceneTree
## R1.2: in Godot 4.8, transfer all original triangles and the exact stored shading basis; fix only the
## secondary UV islands. Each actual profiled casting has a developed wrap and two physical sawn ends.
const P="res://assets/map001/architecture/A-WALL-007/"
func _initialize():go.call_deferred()
func go():
 var mesh=load(P+"SM_URB_RidgemereTwinWeatherSills_007.obj") as ArrayMesh;var a=mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var primary:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=11856:push_error("Unchanged complete optimized 3952 ruled-shell geometry unavailable");quit(5);return
 var bounds=[[.955,1.853],[2.059,2.957]]
 var minuv={};var maxuv={};var chart=PackedInt32Array();chart.resize(v.size());chart.fill(-1);var count=[0,0,0,0,0,0];var density=220.
 for i in range(0,ix.size(),3):
  var p=v[ix[i]];var q=v[ix[i+1]];var r=v[ix[i+2]];var comp=0 if (p.x+q.x+r.x)/3.0<2.0 else 1;var shape=bounds[comp];var n=comp*3
  if maxf(p.x,maxf(q.x,r.x))-minf(p.x,minf(q.x,r.x))<.0000003:n+=1 if absf(p.x-float(shape[0]))<.000001 else 2
  count[n]+=1
  for j in [ix[i],ix[i+1],ix[i+2]]:
   if chart[j]!=-1 and chart[j]!=n:push_error("Unanticipated primary-shared cap vertex; need explicit split");quit(6);return
   chart[j]=n
   # The primary curve chart stores TRUE developed length / 1.6 metres, not the raw elapsed profile axis.
   var xy=Vector2(v[j].x,primary[j].y*1.6) if n%3==0 else Vector2(v[j].z,v[j].y)
   minuv[n]=minuv.get(n,xy).min(xy);maxuv[n]=maxuv.get(n,xy).max(xy)
 var mins=[Vector2(4,4),Vector2(4,200),Vector2(78,200),Vector2(260,4),Vector2(260,200),Vector2(334,200)];var hw=Vector2i(512,256)
 var sec=PackedVector2Array();sec.resize(v.size());var rect={}
 for j in range(v.size()):
  var n=chart[j];if n<0:push_error("unreferenced source");quit(7);return
  var xy=Vector2(v[j].x,primary[j].y*1.6) if n%3==0 else Vector2(v[j].z,v[j].y)
  sec[j]=(mins[n]+(xy-minuv[n])*density)/Vector2(hw)
 for n in range(6):
  var lo=mins[n];var hi=mins[n]+(maxuv[n]-minuv[n])*density
  if hi.x>hw.x-3 or hi.y>hw.y-3:push_error("packing overflow");quit(8);return
  rect[str(n)]={"min":[lo.x,lo.y],"max":[hi.x,hi.y],"original_faces":count[n]}
 var b=a.duplicate();b[Mesh.ARRAY_TEX_UV2]=sec;var tmp=ArrayMesh.new();tmp.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,b)
 var ss=tmp.get("_surfaces");var old=mesh.get("_surfaces")
 if (int(ss[0].format)^int(old[0].format))!=(1<<Mesh.ARRAY_TEX_UV2) or ss[0].index_data!=old[0].index_data:push_error("Unexpected native 4.8 resource layout");quit(9);return
 ss[0].vertex_data=old[0].vertex_data;ss[0].name="Paired weathered sills | original profile"
 var out=ArrayMesh.new();out.set("_surfaces",ss);out.resource_name="Ridgemere weather sills | closed capillary throats";out.lightmap_size_hint=hw
 if mesh.shadow_mesh:
  var sh=ArrayMesh.new();sh.set("_surfaces",mesh.shadow_mesh.get("_surfaces"));out.shadow_mesh=sh
 var path=OS.get_environment("RIDGE_BAKED");var rc=ResourceSaver.save(out,path,ResourceSaver.FLAG_COMPRESS)
 var data={"baked_bytes":FileAccess.get_file_as_bytes(path).size(),"native_vertices":v.size(),"face_count":ix.size()/3,"individual_castings":2,"islands_from_actual_source":6,"atlas":[512,256],"density_px_per_metre":density,"physical_rects":rect,"error":rc}
 var f=FileAccess.open(OS.get_environment("RIDGE_BAKED_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();print("RIDGEMERE retained compact sill ",data);quit(0 if rc==OK else 11)
