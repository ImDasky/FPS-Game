"""Read-only exact original fictional art transition declared runtime closure.
No visual, GPU, export, receiver fit reapproval, or live changes."""
from pathlib import Path
import re,json,hashlib,sys
BASE=Path(sys.argv[1]);HOST=Path(sys.argv[2]);out=Path(sys.argv[3])
lock=json.loads((BASE/'source/exact-original-head-receiver-source-lock.json').read_text());install=json.loads((BASE/'production/native-install-map.json').read_text())
new={x['runtime']:x for x in install['new_runtime_files']}
helpers={x['runtime']:x for x in lock['actual_canonical_receiver_and_helper_pins']}
old=lock['actual_source_pins']
roots=sorted(k for k in new if k.endswith('.tscn'))
def identity(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
stack=list(roots);records={}
while stack:
 k=stack.pop()
 if k in records:continue
 assert '..' not in Path(k).parts and not Path(k).is_absolute()
 f=HOST/k;assert f.is_file(),k
 b=f.read_bytes();w=identity(b)
 if k in new:
  pin=new[k];assert (BASE/pin['local_member']).read_bytes()==b
  provenance='Exact current candidate source/local canonical install member';canonical=pin['canonical']
 elif k in helpers:
  pin=helpers[k];assert w=={key:pin[key] for key in w};provenance='Prior actual canonical helper pin';canonical=pin['canonical']
 else:
  pin=old[k];assert (Path(pin['source_path'])).read_bytes()==b;assert w['bytes']==pin['bytes'] and w['sha256']==pin['sha256'];provenance='Exact prior original stock source lock';canonical=None
 refs=sorted(set(re.findall(r'["\']res://([^"\']+)["\']',b.decode()))) if f.suffix in ('.gd','.tscn','.tres') else []
 records[k]={**w,'runtime':k,'canonical_path_if_explicit_in_this_lock':canonical,'provenance':provenance,'literal_declared_runtime_references':refs}
 stack.extend(refs)
assert len(records)==27
materials={k:v for k,v in records.items() if k.endswith('.tres')}
unused_materials={k:v for k,v in materials.items() if 'Plaster_Painted' not in k}
unused_paths=set(unused_materials)
for v in unused_materials.values():unused_paths.update(v['literal_declared_runtime_references'])
assert len(unused_paths)==16
report={'scope':__doc__,'source_root':str(BASE),'existing_host':str(HOST),'roots':roots,'source_lock_sha256':identity((BASE/'source/exact-original-head-receiver-source-lock.json').read_bytes())['sha256'],'actual_new_install_map_sha256':identity((BASE/'production/native-install-map.json').read_bytes())['sha256'],'records':sorted(records.values(),key=lambda r:r['runtime']),'actual_runtime_declared_body_count':len(records),'actual_runtime_declared_body_bytes':sum(r['bytes'] for r in records.values()),'actual_inherited_non_plaster_material_and_texture_body_count':len(unused_paths),'actual_inherited_non_plaster_material_and_texture_source_bytes':sum(records[k]['bytes'] for k in unused_paths),'actual_inherited_non_plaster_paths':sorted(unused_paths),'actual_existing_original_receiver_source_is_separate':True,'actual_all_declared_body_locks_exact':True,'note':'Source texture file bytes, not native resource memory, VRAM, download savings, or measured load time. Canonical paths only where explicit. Prior archive exact verified source lock remains necessary; no newly duplicated stock.'}
out.write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ('records','actual_inherited_non_plaster_paths')})
