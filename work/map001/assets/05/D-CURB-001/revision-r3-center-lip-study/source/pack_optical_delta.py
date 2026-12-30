from pathlib import Path
import sys,json,hashlib,zipfile
r,p,w=map(lambda p:Path(p).resolve(),sys.argv[1:4]);sha=lambda b:hashlib.sha256(b).hexdigest();prior=json.loads((w/'source-first-custody.json').read_text());old=set()
with zipfile.ZipFile(p/prior['name'])as z:
 for n in z.namelist():
  q=r/n
  if q.exists()and q.read_bytes()==z.read(n):old.add(n)
files=[f for f in sorted(r.rglob('*'))if f.is_file()and not any(k in ['textures','__pycache__']for k in f.relative_to(r).parts)and f.suffix not in ['.glb','.pyc','.blend1','.tmp']and f.relative_to(r).as_posix()not in old and f.name!='optical-delta-members.json'];x=r/'evidence/optical-delta-members.json';x.write_text(json.dumps({'scope':'Only unique actual optical and complete source interoperability validation + fresh source recovery receipts. No full existing donor or corrected stock source bodies copied.','members':[{'path':f.relative_to(r).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in files]},indent=2)+'\n');files.append(x)
out=p/'Map001-D-CURB-001-R3-Actual-Unique-Optical-and-Assembly-Delta.zip';pic=p/'D-CURB-001-R3-Central-Mortar-Lip-Actual-Source-Review.jpg'
with zipfile.ZipFile(out,'w',zipfile.ZIP_LZMA)as z:
 for f in files:z.write(f,str(f.relative_to(r)))
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(str(f.relative_to(r)))==f.read_bytes()for f in files)
print('unique total',prior['bytes']+out.stat().st_size,'optical',out.stat().st_size,'primary',pic.stat().st_size,'members',len(files),sha(out.read_bytes()),sha(pic.read_bytes()));assert prior['bytes']+out.stat().st_size<=500000 and pic.stat().st_size<=350000
