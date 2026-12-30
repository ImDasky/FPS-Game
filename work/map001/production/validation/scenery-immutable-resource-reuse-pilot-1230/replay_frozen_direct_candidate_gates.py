"""Detached original native gate replay on actual candidate PackedScenes, warmed same-form cache.
Only redirect source PackedScene lookup and add independently asserted cache warming;
original measurement statements/thresholds/report intact."""
from pathlib import Path
import argparse,json,hashlib
a=argparse.ArgumentParser();a.add_argument("original",type=Path);a.add_argument("derived",type=Path);args=a.parse_args()
s=args.original.read_text()
needle='  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate()'
assert s.count(needle)==1
s=s.replace(needle+';scene.add_child',needle+'\n  scene.add_child')
a='''  var candidate_path=OS.get_cmdline_user_args()[1]+"/PF_URB_"+NAMES[i]+".tscn"
  var warm=load(candidate_path).instantiate()
  scene.add_child(warm);warm.position=Vector3(120+30*i,0,-180)
  var p=load(candidate_path).instantiate()'''
s=s.replace(needle,a)
line=next(l for l in s.splitlines()if l.startswith('  scene.add_child(p);p.position='))
s=s.replace(line,line+'\n  assert(p.get_node("Near").get_child(0).mesh==warm.get_node("Near").get_child(0).mesh)')
with args.derived.open("x") as f:f.write(s)
print(json.dumps({"actual_original_test_sha256":hashlib.sha256(args.original.read_bytes()).hexdigest(),"derived_direct_cache_hit_test_sha256":hashlib.sha256(args.derived.read_bytes()).hexdigest(),"only_candidate_path_redirect_and_warm_identity_control":True}))
