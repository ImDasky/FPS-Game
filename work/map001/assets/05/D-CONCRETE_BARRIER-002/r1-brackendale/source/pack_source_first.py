from pathlib import Path
import sys,json,zipfile,hashlib
r,p=map(lambda q:Path(q).resolve(),sys.argv[1:3]);sha=lambda b:hashlib.sha256(b).hexdigest()
files=[f for f in sorted(r.rglob('*'))if f.is_file()and not any(part in ['textures','previews','__pycache__']for part in f.relative_to(r).parts)and f.suffix not in ['.pyc','.blend1']and f.name!='source-first-members.json'];members=[{'path':f.relative_to(r).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in files];j=r/'evidence/source-first-members.json';j.write_text(json.dumps({'scope':'Exact new independent source and native proof only before visual work. Existing source textures/stock dependencies pinned and not repackaged. Later visual delta solely unique evidence.','members':members},indent=2)+'\n');files.append(j)
p=p/'Map001-Brackendale-D-CONCRETE_BARRIER-002-Actual-Source-Native-First.zip';withzip=zipfile.ZipFile(p,'w',zipfile.ZIP_LZMA)
with withzip as z:
 for f in files:z.write(f,str(f.relative_to(r)))
with zipfile.ZipFile(p)as z:assert z.testzip()is None and all(z.read(str(x.relative_to(r)))==x.read_bytes()for x in files)
print(p.stat().st_size,len(files),sha(p.read_bytes()),flush=True);assert p.stat().st_size<1200000
