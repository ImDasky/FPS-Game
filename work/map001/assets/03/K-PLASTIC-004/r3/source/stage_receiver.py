"""Optional detached receiving proof using an exact recovered copy of D-SIDEWALK-003 R2, never alter donor. """
from pathlib import Path
import hashlib,sys,json,shutil,subprocess
src=Path(__file__).parent.resolve();dst=Path(sys.argv[1]).resolve();donor=Path(sys.argv[2]).resolve();alt='nested/reuse/graphite';ptr='res://'+alt+'/'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(donor/'source/D-SIDEWALK-003.tscn')=='d5d2cbf169673d6a273fa9d02fe5b6266654994fcab72d4e917ad69d397a3642'
assert H(donor/'source/shopfront_threshold.gd')=='11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8'
assert H(donor/'shared-dependencies.json')=='5c3ad2b2eaa8cc50bfe8cbd5b1cbc344b846c0aaa8fd0fdc920e5b1e8b96d23f'
subprocess.run([sys.executable,str(src/'stage.py'),str(dst),alt],check=True)
def copy(f,d,sha):
 assert H(f)==sha;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,d);assert H(d)==sha
rows=json.loads((donor/'shared-dependencies.json').read_text())['required_native_source_inputs'];native=json.loads((donor/'handoff-index.json').read_text())['native_files']
for r in rows:
 f=donor/'asset-only'/r['path'];d=dst/r['path'];copy(f,d,r['sha256'])
 if f.suffix=='.png':
  side=Path(str(f)+'.import');assert side.is_file();shutil.copyfile(side,str(d)+'.import')
for r in native:copy(donor/r['path'],dst/'receiver'/Path(r['path']).name,r['sha256'])
(dst/'receiver-test.gd').write_text((src/'receiver-test.gd').read_text().replace('%%P%%',ptr))
(dst/'source-pins.json').write_text(json.dumps({'donor':'D-SIDEWALK-003 R2', 'native_source_and_pbr':rows+native},indent=2)+'\n')
