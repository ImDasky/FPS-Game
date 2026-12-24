from pathlib import Path
import tempfile,shutil,json,subprocess,sys,hashlib
D=Path(__file__).resolve().parents[1];h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='fresh-jute-weave-') as temp:
 t=Path(temp)/'new';[(t/s).mkdir(parents=True,exist_ok=True) for s in ['author','production/meshes','production/textures','proof']];[shutil.copy(D/'author'/n,t/'author'/n) for n in ['weave.py','author_mesh.py','author_surface.py']]
 for f in ['author_mesh.py','author_surface.py']:subprocess.run([sys.executable,str(t/'author'/f)],check=True,capture_output=True,text=True)
 rows=[{'path':str(p.relative_to(t)), 'expected':h(D/p.relative_to(t)),'new':h(p),'same':h(p)==h(D/p.relative_to(t))} for p in sorted(t.rglob('*')) if p.is_file() and p.suffix in ('.obj','.png')];r={'scope':'new path, original three supplied authors only; actual files rebuilt and compared bytewise','pass':all(a['same'] for a in rows),'count':len(rows),'outputs':rows};(D/'proof/rebuild.json').write_text(json.dumps(r,indent=2)+'\n');print(r['pass'],len(rows));assert r['pass']
