"""Create exact source separate passive game art seating candidate, reuse existing exact utility."""
from pathlib import Path
import sys,re,json,hashlib,os,shutil
D=Path(sys.argv[1]);H=Path(sys.argv[2]);B=Path(sys.argv[3]);U=Path(sys.argv[4]);C=D/'candidate';stage=D/'staged'
L=json.loads((B/'source/exact-source-stock-role-lock.json').read_text());I=json.loads((B/'production/native-install-map.json').read_text());R=json.loads((D/'actual-original-outdoor-declared-source-closure.json').read_text())
rr={r['runtime']:r for r in R['records']}
def identity(b):return {'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'bytes':len(b)}
def read(k):
 b=(H/k).read_bytes();assert all(identity(b)[m]==rr[k][m]for m in ('sha256','git_blob','bytes'));return b.decode()
original='civic-outdoor-seating-drafts/outdoor_seating_family.gd'
sky='civic-skyline-landmark-drafts/skyline_landmark_family.gd'
h,s=map(read,(original,sky))
def func(body,name):
 m=re.search(r'^func '+name+r'\(',body,re.M);assert m,name
 n=re.search(r'^(?:func |enum |@export|const |var )',body[m.end():],re.M)
 return body[m.start():m.end()+n.start()]if n else body[m.start():]
names=('_uv','_face','_reg','_rect','_profile','_box','_place','_base')
fields=s[s.index('var actual_records:'):s.index('func _uv(')]
helpers=''.join(func(s,n)for n in names)
utility=U.read_bytes();assert identity(utility)['git_blob']=='0e6728f9b12c9700d89508aeb8e924138f7600e5'
u_runtime='civic-head-transition-isolated-candidate/exact_native_compact_utility.gd'
new='civic-outdoor-seating-isolated-candidate'
prefix='extends Node3D\n## Isolated non-live original decorative seating exact mesh utility candidate.\n'+re.search(r'^enum Landmark .*\n@export var landmark:.*\n',s,re.M).group(0)
prefix+='\n# Keep original role order and zero-role records, independent from eager material resources.\nconst MATS={"Stone":null,"Cast":null,"Zinc":null,"Plaster":null}\nconst MATERIAL_PATHS={"Stone":"res://MAT_URB_Stone_Plinth_001.tres","Zinc":"res://MAT_URB_Zinc_Weathered_001.tres"}\n'+fields+helpers
body=h[h.index('enum Furnishing'):]
body=body.replace('const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")','const OPT=preload("res://'+u_runtime+'")')
body=body.replace('m.mesh.surface_set_material(0,MATS[role]);','m.mesh.surface_set_material(0,load(MATERIAL_PATHS[role]));')
assert 'load(MATERIAL_PATHS[role])'in body
candidate=prefix+body
for n in names:assert func(s,n)==func(candidate,n)
# Original family geometric methods and native setup except one exact material source assignment preserved.
for n in ('_beam','_round','_table','_stool','_ready'):assert func(h,n)==func(candidate,n)
(C/'outdoor_seating_family.gd').write_text(candidate)
for r in R['roots']:(C/Path(r).name).write_text(read(r).replace('res://'+original,'res://'+new+'/outdoor_seating_family.gd'))
# Explicit declared dependency preflight, original source stock hardlinks only.
pins=dict(L['prior_stock']);pins.update({r['runtime']:r for r in L['actual_canonical_helper_pins']});pins.update(rr)
raw_records=[]
for k,pin in sorted(pins.items()):
 b=(H/k).read_bytes();assert len(b)==pin['bytes']and identity(b)['sha256']==pin['sha256'],k
 dest=stage/k;dest.parent.mkdir(parents=True,exist_ok=True);os.link(H/k,dest)
 for ext in ('.import','.uid'):
  p=Path(str(H/k)+ext)
  if p.is_file():shutil.copyfile(p,Path(str(dest)+ext))
 raw_records.append({'runtime':k,**identity(b)})
for src in (H/'.godot'/'imported').iterdir():
 if src.is_file():
  q=stage/'.godot'/'imported'/src.name;q.parent.mkdir(parents=True,exist_ok=True);os.link(src,q)
for k in ('uid_cache.bin','global_script_class_cache.cfg'):
 z=H/'.godot'/k
 if z.is_file():shutil.copyfile(z,stage/'.godot'/k)
shutil.copyfile(H/'project.godot',stage/'project.godot')
dest=stage/u_runtime;dest.parent.mkdir(parents=True);os.link(U,dest)
(st:=stage/new).mkdir()
for p in C.iterdir():shutil.copyfile(p,st/p.name)
test=(B/'tests/verify_native_outdoor_seating.gd');raw=test.read_bytes();(stage/'verify_original_outdoor_seating.gd').write_bytes(raw)
ct=raw.decode().replace('const HOST="res://civic-outdoor-seating-drafts/"','const HOST="res://'+new+'/"')
assert ct.replace('const HOST="res://'+new+'/"','const HOST="res://civic-outdoor-seating-drafts/"')==raw.decode()
(stage/'verify_candidate_outdoor_seating.gd').write_text(ct)
p={'scope':__doc__,'original_geometry_method_text_hashes':{n:hashlib.sha256(func(s,n).encode()).hexdigest()for n in names},'actual_original_family_script':rr[original],'actual_shared_existing_compaction_utility':{'runtime':u_runtime,'canonical':'work/map001/production/validation/head-transition-dependency-closure-1230/candidate/exact_native_compact_utility.gd','actual_current_source_evidence_commit':'7e31cc5ba0b645e28e144b8539ee87314848c950',**identity(utility)},'actual_original_source_stage_records':raw_records,'actual_original_native_gate_test_sha256':identity(raw)['sha256'],'candidate_gate_only_declared_scene_path_retarget':True,'actual_explicit_deferred_material_path_roles':{'Stone':'MAT_URB_Stone_Plinth_001.tres','Zinc':'MAT_URB_Zinc_Weathered_001.tres'},'old_empty_roles_preserved_order':True,'no_source_stock_duplication':True,'candidate_does_not_modify_original_stock':True}
(D/'actual-outdoor-candidate-source-stage.json').write_text(json.dumps(p,indent=2)+'\n')
print('stage',len(raw_records),'body pins, existing utility',identity(utility)['git_blob'])
