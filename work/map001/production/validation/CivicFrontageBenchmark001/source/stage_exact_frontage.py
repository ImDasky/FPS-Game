from pathlib import Path
import json,sys,hashlib,os,re,shutil,zipfile
W,Q,H=map(lambda p:Path(p).resolve(),sys.argv[1:4]);R=W/'world-recovery-3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
H.mkdir(parents=True,exist_ok=True)
assert not list(H.iterdir())
out={}
def stage(path,src,expected,origin,sidecar=False):
 assert src.is_file() and sha(src)==expected,(path,src,expected)
 if path in out:assert out[path]['sha256']==expected,(path,src,'conflicting source');return
 p=H/path;p.parent.mkdir(parents=True,exist_ok=True)
 # Import settings text is ephemeral mutable project metadata; preserve original
 # byte source and never let a cold import rewrite an existing donor sidecar.
 if sidecar:shutil.copyfile(src,p)
 else:os.link(src,p)
 out[path]={'source_path':str(src.relative_to(W)),'sha256':expected,'bytes':src.stat().st_size,'origin':origin,'ephemeral_import_sidecar':sidecar}
 assert sha(p)==expected
pins=R/'assemblies/civic-street-mixed-001/production/existing-source-pins.json'
for k,v in json.loads(pins.read_text())['existing_input_pins'].items():stage(k,R/v['relative_source'],v['sha256'],v['existing_custody_ref'])
r5=R/'source/street-foundation/D-CURB-001/r5-paired-port-study';reg=json.loads((r5/'production/R5-physical-register.json').read_text())
for tier in ['Near','Far']:
 n='D-CURB-001-R5PairedCandidate-'+tier+'.glb';stage('curb-lip-r5/'+n,r5/'production'/n,reg['actual_native'][tier]['R5_corrected_native_sha256'],'exact R5 verified source archive libfile_a2e7bfb1bcf081919b7d29d6005fd629')
for p in (r5/'production').glob('*'):
 if p.suffix in ['.gd','.tscn']:stage('curb-lip-r5/'+p.name,p,sha(p),'exact previously verified R5 retained source')
walk=R/'source/street-foundation/D-SIDEWALK-001/r2-weathered-panel-study'
for p in (walk/'production').glob('*'):
 if p.suffix in ['.gd','.tres','.tscn']:stage('walk-surface-study/'+p.name,p,sha(p),'exact previously verified material-only source libfile_ad5eab3a7a9081919506b01dcbcb040b')
ridge=W/'arch-recovery/mixed-assembly-1230/host';lock=W/'arch-recovery/mixed-assembly-1230/work/map001/assembly/architecture/ridgemere-mixed-trim-shutters-001/source/verified-host-lock.json'
assert sha(lock)=='0ac6e0751f55fd781cec1296a0fdeb07453c9f818a8437dd8725aab3f467f15f';rd=json.loads(lock.read_text())['existing_files']
wick=W/'arch-recovery/wicklow/Godot-project';archive=W/'arch-recovery/Map001-Wicklow-Court-A-WALL-008-Complete-Editable-and-Godot-Receiver.zip';assert sha(archive)=='d9f7737f96d960ece1b47d128daaa7af7eed543a25ba2dff90d83a45bdaded6b'
archz=zipfile.ZipFile(archive);wd=json.loads(archz.read('Archive-receipt.json'))['members']
arch_rules=[('ridgemere',ridge,rd,None,'assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn','79f627a8e41b12dceb4b69d91054773a4b31ce83e9a2bc6f9c56d5f7ae9fc623'),('wicklow',wick,wd,archz,'assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn','95d3a904544cf863c62127fb9e28e26b382a562db66ca162a706847b0d03f1a7')]
pat=re.compile(r'"res://([^"\n]+)"')
for name,host,reg,z,key,exact in arch_rules:
 stack=[key];seen=set();assert sha(host/key)==exact
 while stack:
  n=stack.pop()
  if n in seen:continue
  seen.add(n);p=host/n;assert p.is_file(),(name,n)
  member='Godot-project/'+n if z else n
  rec=reg.get(member)
  if rec is None:
   # Sidecars are import control metadata. Use only original existing settings
   # if the locked record exists, otherwise allow default import in this isolated host.
   assert p.suffix=='.import',(name,n,'missing retained source pin')
   continue
  expected=rec['sha256']
  if z:
   b=z.read(member);assert hashlib.sha256(b).hexdigest()==expected
   if p.suffix=='.import' and sha(p)!=expected:
    # Exact archived import settings, not a mutated cache. Tiny ephemeral local
    # text only, never a new retained body or duplicated production source.
    p=H.parent/(H.name+'-archived-import-settings')/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  assert sha(p)==expected,(name,n,'source differs from exact known archive/lock')
  stage(n,p,expected,'exact '+name+' prior archived member/verified source host lock',p.suffix=='.import')
  if p.suffix in ['.tscn','.tres','.gd','.gdshader']:
   text=p.read_text()
   stack.extend(x for x in pat.findall(text)if (host/x).is_file())
   if p.suffix in ['.tscn','.tres']:
    # Godot supports ext_resource paths relative to the resource directory.
    # This closure must fail if any declared actual path is missing.
    for k in re.findall(r'\[ext_resource[^\]]*path="([^"]+)"',text):
     np=k[6:] if k.startswith('res://')else os.path.normpath(str(Path(n).parent/k))
     assert (host/np).is_file(),(name,n,np,'missing declared original extResource')
     stack.append(np)
  if p.suffix=='.obj':
   for m in p.read_text(errors='strict').splitlines():
    if m.startswith('mtllib '):
     np=(Path(n).parent/m[7:].strip()).as_posix()
     if (host/np).exists():stack.append(np)
  if (host/(n+'.import')).is_file() and (('Godot-project/'+n+'.import')if z else n+'.import')in reg:stack.append(n+'.import')
 print(name,'exact',len(seen),'closure paths',flush=True)
archz.close()
pman=W/'integration-1229/work/map001/production/tools/cold_asset_closure/civic-nine-pilot-manifest.json';pj=json.loads(pman.read_text());mf={x['native_path']:x for x in pj['files']};ph=W/'integration-1229/civic-cold-batch-pilot-work/actual-benchmark-v1/batch'
ids={'B-STREET_SIGN-003','B-STREET_SIGN-002','B-TRASH_CAN_DUMPSTER-006','B-STREETLIGHT-003'}
for a in pj['assets']:
 if a['asset_id']not in ids:continue
 for n in a['required_source_files']:
  v=mf[n];p=ph/n
  if not p.is_file()or sha(p)!=v['sha256']:p=W/v['source_local_path']
  stage(n,p,v['sha256'],'exact prior native nine-slot props closure '+a['asset_id'],p.suffix=='.import')
 print(a['asset_id'],'exact',len(a['required_source_files']),'closure paths',flush=True)
for name in ['PF_Map001_CivicFrontageBenchmark001.tscn']:stage(name,Q/'production'/name,sha(Q/'production'/name),'new detached scene placement references only')
# Isolated locally generated test project; no donor config change.
(H/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Civic existing source frontage benchmark"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
rec={'scope':'Isolated native source closure; hardlinks to actual source bodies and copied tiny ephemeral import settings only. No stock source duplicate in deliverable. Exact current original stock, R5, held material study, Ridgemere, Wicklow archived source, and four previous original prop slots. Architecture remains detached/non-load-bearing; no foundation stock available.','source_count':len(out),'arch_verified_host_lock_sha256':sha(lock),'wicklow_exact_archive_sha256':sha(archive),'prior_props_exact_manifest_sha256':sha(pman),'street_original_pin_register_sha256':sha(pins),'entries':out}
(Q/'source/actual-frontage-source-lock.json').write_text(json.dumps(rec,indent=2)+'\n')
print('STAGED',len(out),'exact source files',sum(x['bytes']for x in out.values()),'logical existing bytes; no source duplicate archive',flush=True)
