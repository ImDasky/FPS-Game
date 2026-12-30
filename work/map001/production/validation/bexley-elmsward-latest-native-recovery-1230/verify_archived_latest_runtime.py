"""Cold-load ONLY minimal exact retained source ZIP runtime closure and original native verifier/expected receipt. No project source edits, no donor stock copies, no render/production archive."""
from pathlib import Path
import os,subprocess,tempfile,zipfile,json,hashlib
r=Path(__file__).resolve().parent;a=r.parent;receipt=json.loads((r/'exact-minimal-archive-closure.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()
results={}
for asset,ref in receipt['assets'].items():
 archive=a/ref['archive_local_prior_materialized_relative'];assert sha(archive.read_bytes())==ref['source_archive']['archive_sha256']and archive.stat().st_size==ref['source_archive']['archive_bytes']
 assert os.getxattr(archive,'user.library-file-id').decode()==ref['source_archive']['library_file_id']
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  expected=z.read(ref['expected_file']);verify=z.read(ref['verify_file'])
  rec={'source_archive_sha256':ref['source_archive']['archive_sha256'],'expected_archive_member_sha256':sha(expected),'original_verifier_archive_member_sha256':sha(verify),'closure_count':len(ref['members']),'closure_bytes':sum(q['bytes']for q in ref['members']),'independent_hosts':[]}
  for kind in ['exact-canonical-path','independent-relocated-path']:
   with tempfile.TemporaryDirectory(prefix='map001-actual-archived-runtime-recovery-')as td:
    root=Path(td);relative=ref['prior_canonical_prefix']+'production'if kind=='exact-canonical-path'else'isolated/independent/reopened/exact-native/material'
    dest=root/relative;dest.mkdir(parents=True)
    for q in ref['members']:
     b=z.read(q['member']);assert len(b)==q['bytes']and sha(b)==q['sha256']
     (dest/Path(q['member']).name).write_bytes(b)
    (root/'expected.json').write_bytes(expected);(root/'verify.gd').write_bytes(verify)
    (root/'project.godot').write_text('[application]\nconfig/name="Map001 exact archive native runtime closure"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
    def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=140)
    imp=[]
    for _ in range(2):
     x=go(['--editor','--import','--quit']);log=x.stdout+x.stderr;imp.append({'exit_code':x.returncode,'stdout_stderr_sha256':sha(log.encode()),'error_count':log.count('ERROR:')});assert x.returncode==0 and 'ERROR:'not in log,log[-4000:]
    # Importer regenerates location-dependent .import references in disposable host. Check actual canonical authored relevant policies remained in temporary output, not rewriting flags or original production.
    import_flags=[];nonderived=[]
    for q in ref['members']:
     f=dest/Path(q['member']).name;b=f.read_bytes()
     if f.suffix!='.import':
      assert sha(b)==q['sha256'];nonderived.append({'name':f.name,'sha256':sha(b),'git_blob':gitsha(b)})
     else:
      original=z.read(q['member']).decode();actual=b.decode()
      keys=['compress/mode','mipmaps/generate','generate_lods','force_disable_mesh_compression','detect_3d/compress_to']
      o={x.split('=',1)[0]:x.split('=',1)[1]for x in original.splitlines()if '='in x and x.split('=',1)[0]in keys}
      n={x.split('=',1)[0]:x.split('=',1)[1]for x in actual.splitlines()if '='in x and x.split('=',1)[0]in keys}
      same={k:n.get(k)==v for k,v in o.items()};assert all(same.values()),(f.name,o,n)
      import_flags.append({'name':f.name,'authored_flags':o,'actual_relocated_flags':n,'all_authored_quality_flags_preserved':True})
    x=go(['-s','res://verify.gd','--','res://'+relative]);log=x.stdout+x.stderr;print(asset,kind,log[-2500:],flush=True)
    (r/(asset+'-'+kind+'.log')).write_text(log)
    assert x.returncode==0 and 'ERROR:'not in log and (root/'checked.json').exists(),log[-3000:]
    out=json.loads((root/'checked.json').read_text());assert out['passed']==out['total']and out['total']>0
    rec['independent_hosts'].append({'host':kind,'original_runtime_verifier_result':out,'import_flags':import_flags,'ordinary_asset_bytes_unchanged':nonderived,'cold_imports':imp})
  results[asset]=rec
  (r/'actual-latest-cold-native-proof.json').write_text(json.dumps({'scope':'actual minimal archive-derived latest R1.1 native runtime closure, original archived verifier untouched; no graphical GPU, full map, production policy change, rendering, asset promotion or current Git post-publication closure claim','source_audit_snapshot':receipt['audit_pinned_main_and_staging'],'assets':results},separators=(',',':'))+'\n')
print('Actual native latest runtime proof',[(k,[x['original_runtime_verifier_result']['passed']for x in v['independent_hosts']])for k,v in results.items()],flush=True)
