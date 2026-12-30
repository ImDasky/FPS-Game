"""Derive detached replay from exact original tests: only attach candidate wrapper and optionally prime cache.
No changes to any actual geometry, measurement, thresholds, original source, destination project or report scope.
"""
from pathlib import Path
import argparse,hashlib,json
p=argparse.ArgumentParser();p.add_argument("original",type=Path);p.add_argument("derived",type=Path);p.add_argument("field",choices=["landmark","building_form"]);x=p.parse_args()
s=x.original.read_text()
needle='  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate()'
assert s.count(needle)==1
# Normalize only original combined statement into identical sequential statements before injection.
s=s.replace(needle+';scene.add_child',needle+'\n  scene.add_child')
needle+='\n'
a='''  var wrapper=load(OS.get_cmdline_user_args()[1]) as Script
  var exact_form=p.get("FIELD")
  p.set_script(wrapper);p.set("FIELD",exact_form)
  var warm:Node3D=null
  if OS.get_cmdline_user_args()[2]=="warm":
   warm=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate()
   warm.set_script(wrapper);warm.set("FIELD",exact_form)
   scene.add_child(warm);warm.position=Vector3(120+30*i,0,-180)
'''.replace("FIELD",x.field)
s=s.replace(needle,needle+a)
# Assert cache proof outside the original pass count: all frozen original checks remain byte-identical code.
line=next(l for l in s.splitlines()if l.startswith('  scene.add_child(p);p.position='))
s=s.replace(line,line+'''
  if warm!=null:
   assert(p.get_node("Near").get_child(0).mesh==warm.get_node("Near").get_child(0).mesh)
''')
with x.derived.open("x") as f:f.write(s)
print(json.dumps({"exact_original_sha256":hashlib.sha256(x.original.read_bytes()).hexdigest(),"derived_replay_sha256":hashlib.sha256(x.derived.read_bytes()).hexdigest(),"only_variant_attachment_and_warm_control":True}))
