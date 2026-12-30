from pathlib import Path
import json,hashlib,sys,zipfile
r,p=map(lambda q:Path(q).resolve(),sys.argv[1:3]);sha=lambda x:hashlib.sha256(x).hexdigest()
files=[f for f in sorted(r.rglob('*'))if f.is_file()and not any(k in ['textures','previews','__pycache__']for k in f.relative_to(r).parts)and f.suffix not in ['.blend1','.pyc']and f.name not in ['source-first-members.json','actual-optical-render.log']];m=r/'evidence/source-first-members.json';m.write_text(json.dumps({'scope':'Actual new editable and two native GLBs, native/source proofs, authored material source, exact original external references. Optical-only evidence deliberately later.','members':[{'path':f.relative_to(r).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in files]},indent=2)+'\n');files.append(m)
a=p/'Map001-Alderwick-D-GATE-002-Actual-Unique-Source-Native-First.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_LZMA)as z:
 for f in files:z.write(f,str(f.relative_to(r)))
with zipfile.ZipFile(a)as z:assert z.testzip()is None and all(z.read(str(f.relative_to(r)))==f.read_bytes()for f in files)
print(a.stat().st_size,len(files),sha(a.read_bytes()));assert a.stat().st_size<=1000000
