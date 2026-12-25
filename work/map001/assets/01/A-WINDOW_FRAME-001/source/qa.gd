extends SceneTree
const SC=preload("res://assets/map001/architecture/A-WINDOW_FRAME-001/PF_URB_Recessed_Four_Mitre_Window_001.tscn")
var out:=OS.get_environment("WINDOW_OUT");var errs:=PackedStringArray()
func ck(v:bool,n:String)->void:if not v:errs.append(n)
func _initialize()->void:call_deferred("run")
func graph(m:Mesh,name:String)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var ts=a[Mesh.ARRAY_TANGENT];var edges={}
 var deg:=0;var wrong:=0;var uvbad:=0;var nworst:=1.;var positions=[];var norms=[];var tx=[]
 for j in range(v.size()):
  var u:=v[j];var nn:=n[j];positions.append([u.x,u.y,u.z]);norms.append([nn.x,nn.y,nn.z]);tx.append([uv[j].x,uv[j].y])
 for j in range(0,ids.size(),3):
  var ia:=ids[j];var ib:=ids[j+1];var ic:=ids[j+2];var cr:Vector3=(v[ic]-v[ia]).cross(v[ib]-v[ia]);var metric:float=cr.normalized().dot((n[ia]+n[ib]+n[ic]).normalized())
  nworst=minf(nworst,metric)
  if cr.length()<1.e-10:deg+=1
  if metric<.55:wrong+=1
  if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<1.e-10:uvbad+=1
  for ee in [[ia,ib],[ib,ic],[ic,ia]]:
   var a0:=Vector3i((v[ee[0]]*1.e6).round());var b0:=Vector3i((v[ee[1]]*1.e6).round());var kk=str(a0)+'|'+str(b0) if a0<b0 else str(b0)+'|'+str(a0);edges[kk]=edges.get(kk,0)+1
 var inv:=0;var bound:=0
 for k in edges:
  if edges[k]==1:bound+=1
  elif edges[k]!=2:inv+=1
 var f=FileAccess.open(out+'/'+name+'.readback.json',FileAccess.WRITE);f.store_string(JSON.stringify({'p':positions,'n':norms,'uv':tx,'idx':Array(ids)}));f.close()
 var bb=m.get_aabb();return {'triangles':ids.size()/3,'vertices':v.size(),'surfaces':m.get_surface_count(),'bounds_min':[bb.position.x,bb.position.y,bb.position.z],'bounds_max':[bb.end.x,bb.end.y,bb.end.z],'degenerate':deg,'normals_wrong':wrong,'worst_normals_dot':nworst,'uv_collapsed':uvbad,'unpaired':bound,'nonmanifold':inv,'tangent_count':ts.size()/4}

func run()->void:
 var frame:Node3D=SC.instantiate();root.add_child(frame);await process_frame;await physics_frame
 var rr={};var totals={}
 for lv in ['Near','Far']:
  var ct=0
  for part in ['Bottom','Right','Top','Left','FaceAprons','Seal']:
   var ob:MeshInstance3D=frame.get_node(lv+'/'+part);var m=ob.mesh;var q=graph(m,lv+'-'+part);rr[lv+'-'+part]=q;ct+=q.triangles
   ck(q.triangles>0 and q.normals_wrong==0 and q.degenerate==0 and q.uv_collapsed==0 and q.unpaired==0 and q.nonmanifold==0,lv+'/'+part+' topology')
   ck(ob.material_override!=null and ob.material_override is StandardMaterial3D,lv+'/'+part+' material')
   ck((lv=='Near' and ob.visibility_range_end==10.) or (lv=='Far' and ob.visibility_range_begin==10.),lv+'/'+part+' range')
  totals[lv]=ct
 var d={'pass':errs.is_empty(),'errors':Array(errs),'actual_triangles':totals,'components':rr};var f=FileAccess.open(out+'/native-window.json',FileAccess.WRITE);f.store_string(JSON.stringify(d,'  ')+'\n');print('NATIVE_WINDOW ',d.pass,' ',totals,' ',errs);quit(0 if errs.is_empty() else 4)
