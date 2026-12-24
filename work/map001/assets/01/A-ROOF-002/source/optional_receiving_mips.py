"""Local explicitly selected RECEIVING HOST only. Validate every original byte before an opt-in mip policy, never change original shared input ZIP or source PNGs. No upload."""
from pathlib import Path
import sys,hashlib,json
src=Path(__file__).parent;root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);locked=json.loads((src/'shared-material.lock.json').read_text());cand={}
def sha(b):return hashlib.sha256(b).hexdigest()
assert (root/'project.godot').read_text()==(src/'project.fixture').read_text(),'not this standalone receiving fixture'
for p,h in locked['files'].items():
 f=root/p.removeprefix('production/');b=f.read_bytes();assert sha(b)==h,p
 if not p.endswith('.png.import'):continue
 assert b.count(b'mipmaps/generate=false')==1,p
 cand[f]=(b,b.replace(b'mipmaps/generate=false',b'mipmaps/generate=true'))
r={}
for f,(before,after) in cand.items():
 f.write_bytes(after);r[f.name]={'original_sha256':sha(before),'isolated_override_sha256':sha(after),'only_text_change':'mipmaps/generate false -> true'}
out.write_text(json.dumps({'source_zip_unchanged':locked['sha256'],'isolated_sidecars':r,'warning':'This is a conditional target-project import profile, not the archived setting and not a modified photographic source.'},indent=2)+'\n')
