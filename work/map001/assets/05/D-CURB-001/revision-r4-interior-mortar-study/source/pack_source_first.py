from pathlib import Path
import json,sys,zipfile,hashlib
r,p=map(lambda q:Path(q).resolve(),sys.argv[1:3]);sha=lambda b:hashlib.sha256(b).hexdigest()
files=[f for f in sorted(r.rglob('*'))if f.is_file()and not any(x in ['textures','previews','__pycache__']for x in f.relative_to(r).parts)and f.suffix not in ['.glb','.pyc','.blend1']and f.name!='source-first-members.json'];j=r/'evidence/source-first-members.json';j.write_text(json.dumps({'scope':'Only new R4 interior incremental source deltas, isolated editable and actual source/native validation. Original stock and R3 donor not repeated.','members':[{'path':f.relative_to(r).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in files]},indent=2)+'\n');files.append(j)
q=p/'Map001-D-CURB-001-R4-Interior-Mortar-Unique-Source-First.zip'
with zipfile.ZipFile(q,'w',zipfile.ZIP_LZMA)as z:
 for f in files:z.write(f,str(f.relative_to(r)))
with zipfile.ZipFile(q)as z:assert z.testzip()is None and all(z.read(str(x.relative_to(r)))==x.read_bytes()for x in files)
print(q.stat().st_size,len(files),sha(q.read_bytes()));assert q.stat().st_size<280000
