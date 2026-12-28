from pathlib import Path
import hashlib,json,sys
r1,host,ws=[Path(s).resolve() for s in sys.argv[1:4]];f=r1/'source/prepare_optical_studio.py';assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads((r1/'evidence/native-and-first-six-frames.json').read_text())['files']['source/prepare_optical_studio.py']['sha256']
s=f.read_text().replace("h/'Map001/Materials/K-ASPHALT-002'","h/'Map001/Materials/K-ASPHALT-002-R2'");sys.argv=[str(f),str(host),str(ws)];exec(compile(s,str(f),'exec'),{'__name__':'__main__','__file__':str(f)})
