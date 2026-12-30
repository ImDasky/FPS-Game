extends SceneTree
func _initialize():go.call_deferred()
func go():
 var records={}
 for rev in ["KestrelfordOpenFlangeSpan","KestrelfordOpenFlangeSpanR11"]:
  var rootpath="res://assets/map001/architecture/A-COLUMN_BEAM-006/"+rev+"/"
  var d=load(rootpath+"PF_URB_KestrelfordOpenFlangeSpan_006.tscn").instantiate();root.add_child(d);var a={}
  for t in ["Near","Far","Plates"]:
   var m=d.get_node(t).mesh;var arr=m.surface_get_arrays(0);var vv=arr[Mesh.ARRAY_VERTEX];var ix=arr[Mesh.ARRAY_INDEX];var box=m.get_aabb();var rows={}
   for z in [0.,.018,3.982,4.]:
    var cnt=0;var area=0.
    for j in range(0,ix.size(),3):
     var p=vv[ix[j]];var q=vv[ix[j+1]];var r=vv[ix[j+2]]
     if maxf(absf(p.z-z),maxf(absf(q.z-z),absf(r.z-z)))<.00001:
      cnt+=1;area+=(q-p).cross(r-p).length()*.5
    rows[str(z)]={"triangle_count":cnt,"area_m2":area}
   a[t]={"native_indexed_bounds_z":[box.position.z,box.end.z],"native_indexed_plane_triangles":rows}
  records[rev]=a
 var old=records["KestrelfordOpenFlangeSpan"];var new=records["KestrelfordOpenFlangeSpanR11"];var failures=[]
 for t in ["Near","Far"]:
  if old[t].native_indexed_plane_triangles["0.0"].triangle_count<=0:failures.append(t+" old cap expected")
  if old[t].native_indexed_plane_triangles["4.0"].triangle_count<=0:failures.append(t+" old cap expected")
  if new[t].native_indexed_plane_triangles["0.0"].triangle_count!=0 or new[t].native_indexed_plane_triangles["4.0"].triangle_count!=0:failures.append(t+" active external overlap")
  if new[t].native_indexed_plane_triangles["0.018"].triangle_count<=0 or new[t].native_indexed_plane_triangles["3.982"].triangle_count<=0:failures.append(t+" active internal seat")
  if absf(new[t].native_indexed_bounds_z[0]-.018)>.00002 or absf(new[t].native_indexed_bounds_z[1]-3.982)>.00002:failures.append(t+" active span seat")
 if old.Plates!=new.Plates:failures.append("plate source changed")
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual decoded indexed native exterior cap surfaces before/after removal of overlapping core/plate end volumes; no shading inference.","actual":records,"failed":failures},"  ")+"\n");f.close();print("ACTUAL END OVERLAP ",failures);quit(0 if failures.is_empty()else 6)
