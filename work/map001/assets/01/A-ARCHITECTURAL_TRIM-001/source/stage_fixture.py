"""Clean, disjoint fixture from EDITABLE native source and exact authorised archives, never an uploader.
python stage_fixture.py NEW_HOST K_CONCRETE_REVIEW_ZIP [A_WALL002_V7_REVIEW_ZIP]
Never pass your existing project as NEW_HOST. No network or permanent asset copies on Git.
"""
import sys, pathlib, hashlib, json, shutil, zipfile
P=pathlib.Path(__file__).resolve().parent;root=pathlib.Path(sys.argv[1]).resolve()
if root.exists():raise SystemExit("Refusing to overwrite an existing host")
root.mkdir(parents=True)
def hashfile(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for c in iter(lambda:src.read(1024*1024),b''):h.update(c)
    return h.hexdigest()
lock=json.loads((P/'shared-material.lock.json').read_text())
a=pathlib.Path(sys.argv[2])
assert hashfile(a)==lock['sha256'],'wrong material archive'
with zipfile.ZipFile(a) as z:
    for name,digest in lock['files'].items():
        out=root/name.removeprefix('production/')
        out.parent.mkdir(exist_ok=True,parents=True)
        with z.open(name) as src,out.open('xb') as dst:shutil.copyfileobj(src,dst)
        assert hashfile(out)==digest,name
dest=root/'map001/architecture/A-ARCHITECTURAL_TRIM-001'
shutil.copytree(P/'native',dest)
shutil.copyfile(P/'project.fixture',root/'project.godot')
shutil.copyfile(P/'qa.gd',root/'qa.gd')
if len(sys.argv)>3:
    a=pathlib.Path(sys.argv[3])
    assert hashfile(a)=='5f7395fd7ec3b6370b2bed40b378ab7c48ade35e3d18a9316502a97b7b5b6d06','wrong wall archive'
    prefix='Game/map001/architecture/A-WALL-002/'
    with zipfile.ZipFile(a) as z:
        for tail in ['A-WALL-002.tscn','A-WALL-002-Far.glb','A-WALL-002-Near.glb','A-WALL-002-Far.glb.import','A-WALL-002-Near.glb.import']:
            p=root/prefix.removeprefix('Game/')/tail;p.parent.mkdir(exist_ok=True,parents=True)
            with z.open(prefix+tail) as src,p.open('xb') as dst:shutil.copyfileobj(src,dst)
    shutil.copyfile(P/'wall_fit.gd',root/'wall_fit.gd')
print('Staged a new isolated Godot fixture. No map saved or changed.')
