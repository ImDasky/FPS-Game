"""Stage a fresh, detached native test using already-present, authorized original game assets only."""
from pathlib import Path
import shutil, os, sys, json, hashlib
r=Path(__file__).resolve().parents[1];o=Path(sys.argv[1]).resolve();h=r/'receiver'
if (h/'project.godot').exists():raise SystemExit('Existing test receiver: choose a fresh detached staging directory. The source library is not changed.')
expected=json.loads((r/'shared-dependencies.json').read_text())
for item in expected['required_for_asset']:
    p=o/item['path']
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:raise SystemExit('Missing or mismatched source: '+item['path'])
for a in ['source','tests','textures','runtime','evidence']:(h/a).mkdir(parents=True,exist_ok=True)
(r/'evidence').mkdir(exist_ok=True)
for a in ['runtime','evidence']:(h/a/'.gdignore').write_text('')
# Hardlink immutable donor binaries only. Sidecars/cache files remain private to
# the detached receiver. No texture/GLB is committed into the new native asset.
for p in o.iterdir():
    if p.is_file() and (p.suffix in ['.gd','.tres','.uid','.tscn','.glb'] or p.name=='project.godot'):
        if p.suffix=='.glb':os.link(p,h/p.name)
        else:shutil.copyfile(p,h/p.name)
for p in (o/'textures').glob('*.png'):os.link(p,h/'textures'/p.name)
for p in (r/'source').iterdir():
    if p.is_file():shutil.copyfile(p,h/'source'/p.name)
shutil.copyfile(r/'tests/validate.gd',h/'tests/validate.gd')
print('Detached receiver staged. No network operations; original source unchanged.')
