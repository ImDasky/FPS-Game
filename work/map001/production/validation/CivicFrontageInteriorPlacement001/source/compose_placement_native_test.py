from pathlib import Path
import sys,hashlib
q,old=map(Path,sys.argv[1:3]);p=old/'tests/read_actual_inner_context.gd';assert hashlib.sha256(p.read_bytes()).hexdigest()=='d2911a2f518d6971741daa97c5d88195470d49c1ba9aa8499dd6145153220fcb';s=p.read_text()
s=s.replace('res://PF_Map001_CivicFrontageInteriorBenchmark001.tscn','res://PF_Map001_CivicFrontageInteriorPlacementAlternative001.tscn',1)
s=s.replace('func ck(b:bool,s:String)->void:', '''func moved_expected(path:String,t:Transform3D)->Transform3D:
 var q=t
 if path.begins_with("Context/Bin/"):q.origin.z-=.36
 if path.begins_with("Street/Marshfold0/")or path.begins_with("Street/Marshfold1/"):q.origin.z+=2.
 return q
func ck(b:bool,s:String)->void:''',1)
s=s.replace('n.global_transform==m.global_transform','m.global_transform.is_equal_approx(moved_expected(str(p),n.global_transform))',1)
s=s.replace('b.global_transform==c.global_transform','c.global_transform.is_equal_approx(moved_expected(str(current.get_path_to(c)),b.global_transform))',1)
s=s.replace('original native street ancestry, transform and bounds','original native ancestry/bounds and only exact approved distinct detached art placement delta',1)
s=s.replace('original actual street collider shape and transform','original actual collider shape and only exact approved detached art placement delta',1)
# Real selected props/collider contacts before doorway and controller tests.
needle=' var ent=room.get_node("ExistingFrontage/Context/WicklowEntry")'
assert needle in s;s=s.replace(needle,(q/'tests/placement_native_seat_gates.txt').read_text()+needle,1)
s=s.replace('"actual_original_room_receiving_portal_and_enclosure_gates":room_report','"actual_original_room_receiving_portal_and_enclosure_gates":room_report,"actual_detached_placement_and_seat_gates":placement_report',1)
s=s.replace('FRONTAGE_INNER_ACTUAL','FRONTAGE_PLACEMENT_ALT_ACTUAL',1)
(q/'tests/read_actual_placement_alternative.gd').write_text(s)
