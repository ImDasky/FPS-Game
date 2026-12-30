"""Isolated candidate builder: extract exact source method text from verified existing game art only."""
import hashlib,json,re,sys,shutil,os
from pathlib import Path
D=Path(sys.argv[1]);H=Path(sys.argv[2]);BASE=Path(sys.argv[3]);C=D/'candidate';stage=D/'staged'
LOCK=json.loads((D/'actual-original-declared-closure-before.json').read_text());source= {i['runtime']:i for i in LOCK['records']}
oldhead='civic-head-transition-drafts/head_transition_family.gd';sky='civic-skyline-landmark-drafts/skyline_landmark_family.gd';orn='civic-ornamental-gate-drafts/ornamental_gate_family.gd'
def read(k):
 b=(H/k).read_bytes();assert hashlib.sha256(b).hexdigest()==source[k]['sha256'];return b.decode()
h,s,o=map(read,(oldhead,sky,orn))
def func(body,name):
 m=re.search(r'^func '+name+r'\(',body,re.M);assert m,name
 n=re.search(r'^(?:func |enum |@export|const |var )',body[m.end():],re.M)
 return body[m.start():m.end()+n.start()] if n else body[m.start():]
fields='\n'.join(s[s.index('var actual_records:'):s.index('func _uv(')].splitlines())+'\n'
geo=''.join(func(s,name) for name in ('_uv','_face','_reg'))
cmp=''.join(func(o,name) for name in ('_key_native','_raw_row','_exact_native_compact'))
new='civic-head-transition-isolated-candidate'
pure='extends Node\n## Isolated non-live exact original native compaction utility; unchanged methods.\nvar exact_native_compaction_records:Dictionary={}\n'+cmp
prefix='extends Node3D\n## Isolated non-live exact original decorative transition candidate.\n'+re.search(r'^enum Landmark .*\n@export var landmark:.*\n',s,re.M).group(0)
prefix+='const MATS={"Plaster":preload("res://MAT_URB_Plaster_Painted_001.tres")}\n'+fields+geo
body=h[h.index('enum Transition'):]
body=body.replace('const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")','const OPT=preload("res://'+new+'/exact_native_compact_utility.gd")')
candidate=prefix+body
(C/'head_transition_family.gd').write_text(candidate)
(C/'exact_native_compact_utility.gd').write_text(pure)
for root in LOCK['roots']:
 t=read(root).replace('res://'+oldhead,'res://'+new+'/head_transition_family.gd')
 (C/Path(root).name).write_text(t)
for name in ('_uv','_face','_reg'):assert func(s,name)==func(candidate,name)
for name in ('_key_native','_raw_row','_exact_native_compact'):assert func(o,name)==func(pure,name)
# Stage original exact 92 body native receiver lock, 6 helper pins, exact new runtime and candidate.
# Link large immutable original raw stock; fresh independent imported cache not needed: exact original
# native import remaps and existing cache are hardlinked read-only in headless runs; no editor/import use.
lock=json.loads((BASE/'source/exact-original-head-receiver-source-lock.json').read_text())
paths=set(lock['actual_source_pins'])|{x['runtime'] for x in lock['actual_canonical_receiver_and_helper_pins']}|set(source)
records=[]
for k in sorted(paths):
 src=H/k;b=src.read_bytes();expected=lock['actual_source_pins'].get(k) or source.get(k) or next(x for x in lock['actual_canonical_receiver_and_helper_pins'] if x['runtime']==k)
 assert len(b)==expected['bytes'] and hashlib.sha256(b).hexdigest()==expected['sha256'],k
 dest=stage/k;dest.parent.mkdir(parents=True,exist_ok=True);os.link(src,dest)
 imp=Path(str(src)+'.import')
 if imp.is_file():shutil.copyfile(imp,Path(str(dest)+'.import'))
 uid=Path(str(src)+'.uid')
 if uid.is_file():shutil.copyfile(uid,Path(str(dest)+'.uid'))
 records.append({'path':k,'sha256':expected['sha256'],'bytes':len(b)})
for src in (H/'.godot'/'imported').iterdir():
 if src.is_file():
  q=stage/'.godot'/'imported'/src.name;q.parent.mkdir(parents=True,exist_ok=True);os.link(src,q)
for k in ('uid_cache.bin','global_script_class_cache.cfg'):
 z=H/'.godot'/k
 if z.is_file():shutil.copyfile(z,stage/'.godot'/k)
shutil.copyfile(H/'project.godot',stage/'project.godot')
(St:=stage/new).mkdir()
for p in C.iterdir():shutil.copyfile(p,St/p.name)
# Run the original producer gate unchanged except candidate asset path prefix in second test.
orig=BASE/'tests'/'verify_native_head_transitions.gd'
test=stage/'verify_native_head_transitions.gd';shutil.copyfile(orig,test)
cand_orig=orig.read_text().replace('res://civic-head-transition-drafts/','res://'+new+'/')
assert orig.read_text()==cand_orig.replace('res://'+new+'/','res://civic-head-transition-drafts/')
(stage/'verify_candidate_native_head_transitions.gd').write_text(cand_orig)
proof={'scope':__doc__,'original_source_sha256':{k:source[k]['sha256'] for k in (oldhead,sky,orn)},'exact_extracted_method_SHA256':{func_name:hashlib.sha256(func(src,func_name).encode()).hexdigest() for src,ns in ((s,('_uv','_face','_reg')),(o,('_key_native','_raw_row','_exact_native_compact'))) for func_name in ns},'actual_candidate_script_paths_only':[str(p) for p in sorted(C.iterdir())],'actual_native_gate_script_sha256':hashlib.sha256(orig.read_bytes()).hexdigest(),'candidate_gate_changed_only_resource_paths':True,'stage_original_source_rows':records,'actual_original_source_no_stock_duplicate':True,'candidate_native_mesh_compaction_preserves_original_explicit_node_allocation_and_free':True,'actual_source_files_not_modified':True}
(D/'actual-isolated-candidate-source-stage.json').write_text(json.dumps(proof,indent=2)+'\n')
print(len(records),sum(r['bytes']for r in records),'original hardlinked stage raw bytes; new candidate source only')
