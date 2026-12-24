extends SceneTree
const KIT=preload("res://assets/map001/architecture/A-ROOF-002/PF_URB_Coping_Joined_Roof_Art_002.tscn")
var out:=OS.get_environment("ROOF_OUT")
var bad:=PackedStringArray()
func _initialize()->void:call_deferred("run")
func ck(v:bool,n:String)->void:if !v:bad.append(n)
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
func mesh_y(m:Mesh,xf:Transform3D,probe:Vector2)->PackedFloat32Array:
 var ar:=m.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var ys:=PackedFloat32Array()
 for j in range(0,ids.size(),3):
  var a:Vector3=xf*v[ids[j]];var b:Vector3=xf*v[ids[j+1]];var c:Vector3=xf*v[ids[j+2]];var av:=Vector2(a.x,a.z);var e:=Vector2(b.x,b.z)-av;var f:=Vector2(c.x,c.z)-av;var h:=probe-av;var d:=e.cross(f)
  if absf(d)<1.e-14:continue
  var s:=h.cross(f)/d;var t:=e.cross(h)/d
  if minf(s,t)>=-.000004 and s+t<=1.000004:ys.append(a.y+s*(b.y-a.y)+t*(c.y-a.y))
 ys.sort();return ys
func layers(objects:Array,pos:Vector2,omitted:String="")->PackedFloat32Array:
 var yy:=PackedFloat32Array()
 for obj in objects:
  if obj.name==omitted:continue
  var mi:MeshInstance3D=obj.get_node("Near")
  yy.append_array(mesh_y(mi.mesh,mi.global_transform,pos))
 yy.sort();return yy
func run()->void:
 var kit:Node3D=KIT.instantiate();root.add_child(kit);await process_frame;await physics_frame;await physics_frame
 var r={};var objects:Array=kit.get_children()
 for pk in ['WestRun','ReturnedCasting','JointA']:
  var ob:Node3D=kit.get_node(pk)
  for level in ['Near','Far']:
   var mi:MeshInstance3D=ob.get_node(level);var s=graph(mi.mesh,pk+'-'+level)
   ck(s.triangles>0 and s.surfaces==1 and s.normals_wrong==0 and s.unpaired==0 and s.nonmanifold==0 and s.degenerate==0 and s.uv_collapsed==0,pk+' '+level+' closed finite topology')
   ck(mi.material_override!=null and (pk!='JointA' or mi.material_override.roughness>.75),pk+' '+level+' material')
   ck((level=='Near' and absf(mi.visibility_range_end-10)<.001) or (level=='Far' and absf(mi.visibility_range_begin-10)<.001),pk+' '+level+' LOD')
   r[pk+'-'+level]=s
  ck(r[pk+'-Far'].triangles<r[pk+'-Near'].triangles,pk+' reduced LOD')
 var x:=.396;var test_heights=[]
 var m:Mesh=kit.get_node('WestRun/Near').mesh
 for z in [0.,.10,.14,.149,.165]:test_heights.append(Array(mesh_y(m,Transform3D.IDENTITY,Vector2(x,z))))
 ck(test_heights[0][-1]-test_heights[4][-1]>.012 and test_heights[0][0]<.000001,'actual crown and flat sole')
 ck(test_heights[3][0]>.0085 and test_heights[4][0]<.0005,'actual 9mm undercut with returning sole')
 var seam=[]
 for key in ['JointA','JointB']:
  var welded:=0;var without:=0;var falsefill:=0;var side:=0;var heights=[]
  for n in range(13):
   var d:float=-.156+.026*float(n)
   for u0 in [-.002,0.,.002]:
    var u:float=u0;var pos:=Vector2(2.+u,d) if key=='JointA' else Vector2(3.+d,-1.-u)
    var yy:=layers(objects,pos);var wo:=layers(objects,pos,key)
    if !yy.is_empty():welded+=1;heights.append(yy[-1])
    if !wo.is_empty():without+=1
   for u0 in [-.009,.009]:
    var u:float=u0;var pos:=Vector2(2.+u,d) if key=='JointA' else Vector2(3.+d,-1.-u)
    if !layers(objects,pos,key).is_empty():side+=1
   var joint:Node3D=kit.get_node(key)
   joint.position.y-=.020
   var pp:=Vector2(2.,d) if key=='JointA' else Vector2(3.+d,-1.)
   var wrong:=layers(objects,pp)
   joint.position.y+=.020
   var right:=layers(objects,pp)
   if !wrong.is_empty() and !right.is_empty() and right[-1]-wrong[-1]>.019: falsefill+=1
  ck(welded==39 and without==0 and side==26 and falsefill==13,'occupied join/omitted/low negative: '+key)
  seam.append({'socket':key,'closure_rays':welded,'gaps_with_seal_removed':39-without,'nearby_stone_rays':side,'20mm_low_rejected':falsefill,'true_crown_y_range':[heights.min(),heights.max()]})
 var space=kit.get_world_3d().direct_space_state
 var ptest=[]
 for pp in [Vector2(.50,.02),Vector2(2.5,.02),Vector2(3.,-.40),Vector2(3.,-2.0),Vector2(.5,.19),Vector2(2.5,.19),Vector2(3.19,-.5)]:
  var q:=PhysicsRayQueryParameters3D.create(Vector3(pp.x,.3,pp.y),Vector3(pp.x,-.2,pp.y),1)
  var d:Dictionary=space.intersect_ray(q);ptest.append({'pt':[pp.x,pp.y],'physics_hit':!d.is_empty(),'top_y':d.position.y if !d.is_empty() else null})
 for n in range(7):ck(bool(ptest[n].physics_hit)==(n<4),'physical cast prism '+str(n))
 var rec={'asset':'A-ROOF-002','engine':Engine.get_version_info().string,'source':'actual native PrimitiveMesh, two clips, two complete physically filled joins, one return with two separate sloped collision prisms','meshes':r,'profile_y_intersections':test_heights,'assembled_seam':seam,'collision':ptest,'errors':Array(bad),'pass':bad.is_empty()}
 var f=FileAccess.open(out+'/native-roof.json',FileAccess.WRITE);f.store_string(JSON.stringify(rec,'  ')+'\n');print('ROOF_QA ',rec.pass,' errors=',Array(bad),' seam=',seam);quit(0 if bad.is_empty() else 1)
