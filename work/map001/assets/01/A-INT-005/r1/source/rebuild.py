"""Re-author every native resource and compare bytes without accessing a network or modifying existing source."""
from pathlib import Path
import sys,subprocess,hashlib,json
r=Path(__file__).resolve().parents[1];out=Path(sys.argv[1]);out.mkdir(exist_ok=False,parents=True)
for script in ['form_partition.py','form_leaf.py','build_prefab.py']:
 subprocess.run([sys.executable,'-B',str(r/'source'/script),str(out)],check=True,stdout=subprocess.DEVNULL)
exp=sorted(p.name for p in (r/'native').iterdir() if p.suffix in ('.obj','.tres','.tscn'));avail=sorted(p.name for p in out.iterdir());assert exp==avail,(exp,avail)
vals=[]
for n in exp:
 b=(out/n).read_bytes();vals.append({'file':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'exact':b==(r/'native'/n).read_bytes()})
j={'asset':'A-INT-005','pass':all(x['exact'] for x in vals),'files':vals,'total_runtime_bytes':sum(x['bytes'] for x in vals)}
(out/'rebuild_identity.json').write_text(json.dumps(j,indent=2)+'\n');print('IDENTICAL',sum(x['exact'] for x in vals),'/',len(vals),j['total_runtime_bytes']);sys.exit(0 if j['pass'] else 2)
