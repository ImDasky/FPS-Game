import tempfile,shutil,subprocess,pathlib,json,hashlib,sys,os
P=pathlib.Path(__file__).resolve().parents[1]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
sour=(P/'production'); reference={p.relative_to(sour).as_posix():sha(p) for p in sour.rglob('*') if p.is_file() and p.suffix in ('.tscn','.obj','.tres','.png')}
with tempfile.TemporaryDirectory(prefix='harrow_authored_rebuild_') as td:
 td=pathlib.Path(td);(td/'author').mkdir();(td/'production/materials').mkdir(parents=True);(td/'proof').mkdir()
 files=['form.py','finish.py']+(['pressed_stock.py'] if (P/'author/pressed_stock.py').exists() else [])+['native.py']
 shutil.copytree(P/'author'/'captured',td/'author'/'captured');shutil.copy(P/'author'/'original_print.py',td/'author'/'original_print.py')
 for n in files:shutil.copy(P/'author'/n,td/'author'/n)
 for n in files:subprocess.run([sys.executable,'-B',str(td/'author'/n)],cwd=td,check=True,capture_output=True)
 actual={p.relative_to(td/'production').as_posix():sha(p) for p in (td/'production').rglob('*') if p.is_file() and p.suffix in ('.tscn','.obj','.tres','.png')}
 same={p:(h==actual.get(p)) for p,h in reference.items()}
 result={'scope':'One fresh isolated deterministic regeneration from original editable form/finish/native source. Compares all delivered OBJ, PNG, TRES, TSCN. Does not claim exact native importer cache binary; controlled actual native import checks separate.','count':len(same),'match':sum(same.values()),'extra':sorted(set(actual)-set(reference)),'files':{p:{'sha256':reference[p],'match':ok} for p,ok in same.items()}}
 print(result['count'],result['match'],result['extra']);(P/'proof/actual-cold-byte-rebuild.json').write_text(json.dumps(result,indent=2)+'\n')
 if result['match']!=result['count'] or result['extra']:raise SystemExit(2)
