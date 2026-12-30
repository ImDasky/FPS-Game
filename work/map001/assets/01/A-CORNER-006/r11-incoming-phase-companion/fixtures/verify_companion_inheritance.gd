extends SceneTree
var tests={}
var failed=[]
func ck(k:String,v:bool):
 tests[k]=v
 if not v:failed.append(k)
func _initialize():run.call_deferred()
func same_arrays(a:Mesh,b:Mesh):
 if a.get_surface_count()!=b.get_surface_count():return false
 for i in range(a.get_surface_count()):
  var x=a.surface_get_arrays(i);var y=b.surface_get_arrays(i)
  for bucket in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
   if x[bucket]!=y[bucket]:return false
 return true
func run():
 var old=load("res://PF_BriarwellShortWingFullPerimeterExactBasisCorrected001.tscn").instantiate();root.add_child(old);old.position.x=50.
 var new=load("res://PF_BriarwellShortWingPhaseCorrectedDiagnostic001.tscn").instantiate();root.add_child(new);await physics_frame;await physics_frame
 var changed=[]
 var shared=0
 for m in new.find_children("*","MeshInstance3D",true,false):
  var path=new.get_path_to(m);var prior=old.get_node(path)as MeshInstance3D;var name=str(path)
  ck("original same fixture instance local transform "+name,m.transform==prior.transform)
  ck("exact unchanged original material reference "+name,m.material_override==prior.material_override)
  var isphase=name.begins_with("Corner")and name.ends_with("/Plaster")
  if isphase:
   changed.append(name)
   var a=m.mesh.surface_get_arrays(0);var b=prior.mesh.surface_get_arrays(0)
   ck("only actual companion plaster mesh resource changed "+name,m.mesh.resource_path.contains("BrackenwellIncomingPhase")and prior.mesh.resource_path.contains("Brackenwell/")and a[Mesh.ARRAY_INDEX].size()==b[Mesh.ARRAY_INDEX].size())
  else:
   shared+=1
   ck("actual unchanged shared original mesh path and imported arrays "+name,m.mesh==prior.mesh and m.mesh.resource_path==prior.mesh.resource_path and same_arrays(m.mesh,prior.mesh))
 for c in new.find_children("*","CollisionShape3D",true,false):
  var path=new.get_path_to(c);var prior=old.get_node(path)as CollisionShape3D
  ck("actual native collider shape reference and local transform unchanged "+str(path),c.shape==prior.shape and c.transform==prior.transform)
 for n in new.get_children():
  if n is Node3D and old.has_node(str(n.name)):
   ck("all original exact-cardinal root placements unchanged "+str(n.name),n.transform==old.get_node(str(n.name)).transform)
 ck("two actual plaster roles in four corners only; no core/wood/collider replacement",changed.size()==8)
 var q={"scope":"Old exact corrected no-door fixture and separate companion fixture actual native scene resource/parity check. Original/non-plaster mesh indexed arrays, local material and collision resources unchanged. Only eight actual corner plaster mesh placements changed (two source roles reused across four corners). No GPU/gameplay or closed room artwork approval.","checks":tests,"failed":failed,"changed_mesh_paths":changed,"unchanged_actual_mesh_placements":shared}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(q,"  ")+"\n");f.close();print("COMPANION_INHERIT ",tests.size()-failed.size(),"/",tests.size()," ","changed plaster ",changed.size()," shared ",shared," ",failed);quit(0 if failed.is_empty()else 6)
