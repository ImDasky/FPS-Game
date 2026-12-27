"""Apply original Rowan's optional three verified import profiles to this isolated furnished host only. Source pixels and authored geometry must not change. Does not modify the floor-author's original or any runtime map."""
from pathlib import Path
import sys,json,hashlib,re
r=Path(__file__).resolve().parents[1];h=r/'host/assets/map001/shared/materials/RowanParquet';d=Path(sys.argv[1]);rows=[]
for p in sorted(d.glob('*.import')):
 q=h/p.name
 source=q.with_suffix('');orig_source=d/source.name
 assert source.read_bytes()==orig_source.read_bytes(),source
 s=p.read_text();old=q.read_text();a=re.search('uid="([^"]+)"',old).group(1);b=re.search('uid="([^"]+)"',s).group(1);assert a==b and 'mipmaps/generate=true' in s
 rows.append({'source':source.name,'unchanged_fullres_file_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'before_import_sha256':hashlib.sha256(old.encode()).hexdigest(),'after_import_sha256':hashlib.sha256(s.encode()).hexdigest()});q.write_text(s)
assert len(rows)==3;(r/'proof/shared-three-mip-adoption.json').write_text(json.dumps({'scope':'All original source files and authored geometry unchanged; three supplier-preserving mip configurations from the native floor producer adopted for the detached four-bay fixture.','donors':rows},indent=2)+'\n')
