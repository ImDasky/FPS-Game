"""Actual original receiver closure preflight: conservative literal declaration graph.
Run against original immutable source host + explicit selected runtime pin map.
A passing report is not a native load, visual or acceptance claim. Native validation must
also exit cleanly with no resource/parse errors, not just have a positive numeric report."""
from pathlib import Path,PurePosixPath
import re,posixpath,json,hashlib,sys
def normalized(p):
 n=posixpath.normpath(p)
 assert not n.startswith(('/', '../')) and n not in ('..','.'),p
 return n
def walk(host,roots):
 todo=list(roots);records={};unresolved=[]
 while todo:
  path=normalized(todo.pop())
  if path in records:continue
  f=host/path
  if not f.is_file():unresolved.append({'path':path,'reason':'source body missing'});continue
  raw=f.read_bytes();deps=set()
  if f.suffix in ('.gd','.tscn','.tres'):
   s=raw.decode()
   # All explicit res:// references in the known exact source, even conservative extra literal paths.
   deps.update(normalized(q)for q in re.findall(r'["\']res://([^"\']+)["\']',s))
   if f.suffix in ('.tscn','.tres'):
    for row in re.findall(r'^\[ext_resource[^\n]+\]',s,re.M):
     m=re.search(r'\bpath="([^"]+)"',row)
     if not m:unresolved.append({'path':path,'reason':'ext_resource has no explicit file path','declaration':row})
     elif not m.group(1).startswith('res://'):
      deps.add(normalized(posixpath.join(posixpath.dirname(path),m.group(1))))
   if f.suffix=='.gd':
    for m in re.finditer(r'\b(?:load|preload)\s*\(\s*([^\n\)]*)',s):
     arg=m.group(1).strip()
     if not re.match(r'^["\']res://[^"\']+["\'](?:\s*,.*)?$',arg):
      unresolved.append({'path':path,'reason':'dynamic or unsupported native resource reference requires explicit dependency contract','expression':arg})
  records[path]={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'dependencies':sorted(deps)}
  todo.extend(q for q in deps if q not in records)
 return records,unresolved
def verify(host,roots,pins):
 graph,unresolved=walk(host,roots);missing=[];mismatch=[]
 for path,r in graph.items():
  if path not in pins:missing.append(path)
  elif any(r[k]!=pins[path][k]for k in ('bytes','sha256')):mismatch.append(path)
 return {'declared_body_count':len(graph),'actual_graph':graph,'unresolved':unresolved,'missing_explicit_pins':sorted(missing),'wrong_pin_identity':sorted(mismatch),'passes_declared_source_preflight':not(missing or mismatch or unresolved)}
if __name__=='__main__':
 H=Path(sys.argv[1]);D=Path(sys.argv[2]);source=Path(sys.argv[3]);out=Path(sys.argv[4])
 lock=json.loads(source.read_text());pins=dict(lock['actual_source_pins']);pins.update({r['runtime']:r for r in lock['actual_canonical_receiver_and_helper_pins']})
 roots=[r['runtime']for r in lock['actual_canonical_receiver_and_helper_pins'] if r['runtime'].endswith('.tscn')]
 prior=verify(H,roots,pins);assert prior['declared_body_count']==71
 correction=json.loads((D/'actual-receiver-source-closure-correction.json').read_text());k=correction['runtime']
 assert not prior['passes_declared_source_preflight'] and prior['missing_explicit_pins']==[k] and not prior['wrong_pin_identity'] and not prior['unresolved']
 newpins={**pins,k:{'sha256':correction['sha256'],'bytes':correction['bytes']}}
 corrected=verify(H,roots,newpins);assert corrected['passes_declared_source_preflight']
 wrong={**newpins,k:{**newpins[k],'sha256':'0'*64}}
 bad=verify(H,roots,wrong);assert not bad['passes_declared_source_preflight'] and bad['wrong_pin_identity']==[k]
 actual_stage=verify(D/'staged',roots,newpins);assert actual_stage['passes_declared_source_preflight'] and actual_stage['actual_graph']==corrected['actual_graph']
 logs={}
 for state in ('original','candidate'):
  p=D/f'actual-isolated-{state}-native-head.log';q=D/f'actual-isolated-{state}-native-head-corrected.log'
  for stage,log in [('initial_rejected',p),('corrected',q)]:
   s=log.read_text();numeric='HEAD_TRANSITION_ACTUAL 899 fails 0 []' in s;err=bool(re.search(r'(?m)^(?:ERROR:|SCRIPT ERROR:|WARNING:)',s))
   logs[f'{state}_{stage}']={'numeric_899_pass':numeric,'actual_error_or_warning_detected':err,'passes_receiver_numeric_plus_clean_log_gate':numeric and not err,'source_log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()}
 assert not logs['original_initial_rejected']['passes_receiver_numeric_plus_clean_log_gate'] and not logs['candidate_initial_rejected']['passes_receiver_numeric_plus_clean_log_gate']
 assert logs['original_corrected']['passes_receiver_numeric_plus_clean_log_gate'] and logs['candidate_corrected']['passes_receiver_numeric_plus_clean_log_gate']
 summary={'scope':__doc__,'roots':roots,'actual_original_source_closure_selected_pin_state':{k:v for k,v in prior.items()if k!='actual_graph'},'actual_corrected_original_pin_state':{k:v for k,v in corrected.items()if k!='actual_graph'},'actual_wrong_identity_negative':{k:v for k,v in bad.items()if k!='actual_graph'},'actual_staged_body_state':{k:v for k,v in actual_stage.items()if k!='actual_graph'},'actual_declared_graph':corrected['actual_graph'],'actual_native_clean_log_controls':logs,'actual_single_exact_pinned_restoration':correction,'limitations':'Conservative known literal source declarations, not general reflection/runtime dynamic load/export closure. Unknown dynamic paths fail closed and need explicit actual source contract. This preflight does not replace engine load, imported cache settings validation, native gate or final quality review.'}
 out.write_text(json.dumps(summary,indent=2)+'\n')
 print('actual receiver graph',len(corrected['actual_graph']),'initial missing',prior['missing_explicit_pins'],'corrected exact',corrected['passes_declared_source_preflight'],'bad sha negative',bad['wrong_pin_identity'],'native reject despite positive score confirmed')
