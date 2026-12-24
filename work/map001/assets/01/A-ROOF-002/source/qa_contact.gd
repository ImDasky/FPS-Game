extends SceneTree
func _initialize()->void:call_deferred('run')
func run()->void:
 var path='res://assets/map001/architecture/A-ROOF-002/'
 var result={};var ok=true
 for tag in ['Straight','Corner','Joint']:
  var raw:PrimitiveMesh=load(path+'SM_URB_Coping_'+tag+'_002.tres')
  var undamaged:PrimitiveMesh=raw.duplicate(true);undamaged.set('handling_loss',0.0)
  # Compare corresponding triangle-corner stream by legitimate topology order, not unique vertex index dedup.
  var a:PackedVector3Array=raw.get_faces();var b:PackedVector3Array=undamaged.get_faces();if a.size()!=b.size():quit(2);return
  var m:float=0.;var changed=0;var bounds=AABB();var first=true;var diffs=[]
  for i in a.size():
   var diff:float=a[i].distance_to(b[i]);if diff<=.000002:continue
   changed+=1;m=maxf(m,diff);diffs.append(diff*1000.)
   if first:bounds=AABB(b[i],Vector3.ZERO);first=false
   else:bounds=bounds.expand(b[i])
  if tag=='Joint':ok=ok and changed==0
  else:ok=ok and changed>10 and m>.002 and m<.005 and bounds.size.x<.060 and bounds.size.y<.060 and bounds.size.z<.016
  result[tag]={'raw_tri_corners':a.size(),'changed_tri_corners':changed,'max_true_geometric_motion_mm':m*1000.,'localized_box_min':[bounds.position.x,bounds.position.y,bounds.position.z],'localized_box_size_m':[bounds.size.x,bounds.size.y,bounds.size.z]}
  if tag=='Straight':
   var ar=undamaged.surface_get_arrays(0);var vv=[];var nn=[];var tx=[]
   for v in ar[Mesh.ARRAY_VERTEX]:vv.append([v.x,v.y,v.z])
   for v in ar[Mesh.ARRAY_NORMAL]:nn.append([v.x,v.y,v.z])
   for v in ar[Mesh.ARRAY_TEX_UV]:tx.append([v.x,v.y])
   var ff=FileAccess.open(OS.get_environment('ROOF_OUT')+'/WestRun-undamaged.readback.json',FileAccess.WRITE);ff.store_string(JSON.stringify({'p':vv,'n':nn,'uv':tx,'idx':Array(ar[Mesh.ARRAY_INDEX])}))
 var f=FileAccess.open(OS.get_environment('ROOF_OUT')+'/localized-loss.json',FileAccess.WRITE);f.store_string(JSON.stringify({'per_role':result,'purpose':'Editable original local handling bruise; opt out on intact casts without changing finish, contact or sockets. No claim of displaced coating over the whole cap.','pass':ok},'  ')+'\n');print('ACTUAL_LOCALIZED_LOSS ',ok,' ',result);quit(0 if ok else 3)
