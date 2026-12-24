#!/usr/bin/env python3
"""Stage exact independent light source bundles into one fresh/quarantined Godot host.
No content rewrites, hidden archive or asset count credit. All runtime paths relative."""
import argparse,hashlib,json,pathlib,shutil
root=pathlib.Path(__file__).resolve().parents[1];ap=argparse.ArgumentParser();ap.add_argument('--inputs-root',type=pathlib.Path,default=root.parent);ap.add_argument('--host',type=pathlib.Path,default=root/'host');ap.add_argument('--receipt',type=pathlib.Path,default=root/'evidence/staging.json');args=ap.parse_args()
pins={
'O-ILIGHT-001':'60f4e40ad93875b81ff95fe62264ec0ea6544b77fdde60acd168c0c2e8f2aa8b',
'O-ILIGHT-002':'fd374083142a82c7e7538f6d2e91fbaeda082fbb1ad6c13d4fa5beda789264bd',
'O-ILIGHT-003':'d333e3b7382048ded14ad01dc6dbc90a7d1d4bd378e14ee3ff477b21872f8a6e',
'O-ELIGHT-003':'accbd3df630057fd7dba152efbd43a0d2312bc4e810bd72cc8e4863f7d77678f'
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
todo=[];seen=set();host=args.host.resolve()
for aid,expected in pins.items():
    src=args.inputs_root/aid;manifest=src/'evidence/handoff-source.json'
    assert sha(manifest)==expected,(aid,sha(manifest),expected)
    m=json.loads(manifest.read_text());assert m['asset_id']==aid
    for row in m['runtime']:
        rel=pathlib.PurePosixPath(row['path'])
        assert rel.parts[0]=='production' and '..' not in rel.parts and not rel.is_absolute()
        p=src/pathlib.Path(*rel.parts)
        assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
        dest=host/'library'/aid/pathlib.Path(*rel.parts[1:])
        assert dest not in seen;seen.add(dest);todo.append((aid,p,dest,row))
        if dest.exists():assert dest.is_file() and sha(dest)==row['sha256'],('refusing differing prior runtime file',dest)
# Preflight all inputs and destinations before any staged write. Existing equal
# copies are reused; no existing mismatched file is overwritten.
rows=[]
for aid,p,dest,row in todo:
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(p,dest)
    assert sha(dest)==row['sha256']
    rows.append({'asset_id':aid,'runtime_path':dest.relative_to(host).as_posix(),'sha256':row['sha256'],'bytes':row['bytes']})
receipt={'scope':'Detached multi-fixture gallery; exact runtime bytes, no production rewrite, no main or remote writes','manifest_pins':pins,'runtime_inputs':len(rows),'runtime_bytes':sum(x['bytes'] for x in rows),'files':rows,'outcome':'PASS'}
args.receipt.parent.mkdir(parents=True,exist_ok=True);args.receipt.write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS',len(rows),'exact source files from',len(pins),'asset bundles')
