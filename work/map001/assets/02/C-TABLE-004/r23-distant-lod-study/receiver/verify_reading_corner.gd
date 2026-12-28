extends SceneTree
var checks:Array[String]=[]
var fails:Array[String]=[]
func req(ok:bool,n:String):checks.append(n);if not ok:fails.append(n)
func soup(m:MeshInstance3D)->TriangleMesh:
 var src=m.mesh.get_faces();var pts=PackedVector3Array();pts.resize(src.size())
 for i in range(src.size()):pts[i]=(m.global_transform*src[i])*1000.
 var t=TriangleMesh.new();t.create_from_faces(pts);return t
func scope_bounds(m:MeshInstance3D)->AABB:return m.global_transform*m.mesh.get_aabb()
func _initialize():call_deferred("run")
func run():
 var ob=load("res://PF_Idra_Tressa_Rook_ReadingCorner.tscn").instantiate();get_root().add_child(ob)
 for i in range(4):await physics_frame
 var table=ob.get_node('Tressa');var mug=ob.get_node('Rook');var chair=ob.get_node('Idra')
 req(table.get_meta('asset_id')=='C-TABLE-004' and mug.get_meta('asset_id')=='C-PLATE_CUP_BOTTLE-001' and chair.get_meta('asset_id')=='C-CHAIR-003',"actual three existing canonical asset IDs")
 var stat={};var minsep=INF
 for t in ['Near','Far','Distant']:
  var tab=table.get_node(t+'_tray') as MeshInstance3D;var btab=soup(tab);var ct='Far' if t=='Distant' else t;var cb=scope_bounds(chair.get_node(ct+'wood')).merge(scope_bounds(chair.get_node(ct+'cloth')));var acc=scope_bounds(tab)
  for role in (['frame','rubber'] if t=='Distant' else ['frame','zinc','rubber']):acc=acc.merge(scope_bounds(table.get_node(t+'_'+role)))
  var sep=(acc.position.x-cb.end.x)*1000;req(sep>100 and sep<120,'positive asymmetric side furnishing separation '+t);minsep=minf(minsep,sep)
  for mt in ['Near','Far']:
   var mu=mug.get_node(mt) as MeshInstance3D;var bmu=soup(mu);var lo=INF;var hi=-INF;var n=0;var countertop=0
   for i in range(29):
    var a=(i+.493)*TAU/29;var p=mu.global_transform*Vector3(.02725*cos(a),0.,.02725*sin(a));var xz=Vector3(p.x*1000.,0,p.z*1000.)
    var qt=btab.intersect_segment(xz+Vector3.UP*850.,xz+Vector3.UP*420.);var qm=bmu.intersect_segment(xz+Vector3.UP*420.,xz+Vector3.UP*630.)
    if qt.is_empty() or qm.is_empty():continue
    var g=qm.position.y-qt.position.y;lo=minf(lo,g);hi=maxf(hi,g);n+=1
    if absf(qt.position.y-505.2)<.10:countertop+=1
   req(n==29 and countertop==29,"true mug foot ring + tray face every angle "+t+'/'+mt)
   req(maxf(absf(lo),absf(hi))<.14,"near zero contact "+t+'/'+mt)
   req(lo+6>5.7 and hi+6>5.7,"6mm floating mug rejected "+t+'/'+mt)
   stat[t+'/'+mt]={'real_ring_witnesses':n,'minmax_mm':[lo,hi]}
 var capsule=CapsuleShape3D.new();capsule.radius=.30;capsule.height=1.70;var pp=PhysicsShapeQueryParameters3D.new();pp.shape=capsule;pp.collision_mask=1
 var w=ob.get_world_3d().direct_space_state;var free=0
 for i in range(41):
  pp.transform=Transform3D(Basis.IDENTITY,Vector3(-.68+i*.047,.852,.82))
  if w.intersect_shape(pp,1).is_empty():free+=1
 req(free==41,'front-of-furniture standing capsule remains clear in 41 positions')
 pp.transform=Transform3D(Basis.IDENTITY,Vector3(0,.852,0));req(not w.intersect_shape(pp,1).is_empty(),'known overlapping chair capsule rejected')
 pp.transform=Transform3D(Basis.IDENTITY,Vector3(.66,.852,.04));req(not w.intersect_shape(pp,1).is_empty(),'known overlapping table capsule rejected')
 var output={'pass':fails.is_empty(),'checks':checks,'failures':fails,'mug_support':stat,'min_horizontal_furniture_separation_mm':minsep,'front_furniture_capsule_samples':free,'scope':'Engine-native detached real asset arrangement on a shared y=0 staging datum, not routefinding or official map installation, the narrow gap between furnishings is not declared traversable.'}
 var args=OS.get_cmdline_user_args();if args.size()>0:
  var p=FileAccess.open(args[0],FileAccess.WRITE);p.store_string(JSON.stringify(output,"  ")+"\n");p.close()
 print("TRESSA_READING_CORNER ",JSON.stringify(output));ob.free();quit(0 if fails.is_empty() else 4)
