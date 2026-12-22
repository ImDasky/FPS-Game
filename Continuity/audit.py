"""Verify archived deliverables without altering the distribution."""
from pathlib import Path
import hashlib, json, zipfile
C=Path(__file__).resolve().parent
root=C.parent
history=root/'History'
v7=root/'DOT-FPS-Production-v7'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def check(p,key):
    if sha(p)!=key:raise ValueError(p)
expected=read(C/'expected.json')
for name,entry in read(history/'Early/History/Originals.json').items():
    expected[name]={k:entry[k] for k in ('bytes','sha256')}
origins=[root,history/'Originals',history/'Archives',history/'Layouts',history/'DOT-Window-Workshop',history/'Depot-Detail-Workshop',v7,v7/'remediation']
catalog={}
for name,spec in expected.items():
    p=next((d/name for d in origins if (d/name).is_file()),None)
    if p is None:print('MISSING',name);continue
    size=p.stat().st_size
    if spec.get('bytes') and spec['bytes']!=size:print('Size differs',name,size,spec['bytes'])
    digest=sha(p)
    if spec.get('sha256') and spec['sha256']!=digest:raise ValueError(name)
    catalog[name]=dict(path=p.relative_to(root).as_posix(),bytes=size,sha256=digest)
    if name.endswith('.zip'):
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None,name
            if name.startswith('DOT-FPS-Production-v'):
                for f in z.namelist():
                    if f.endswith('/SHA256SUMS') and f.count('/')==1:
                        for line in z.read(f).decode().splitlines():
                            sig,path=line.split('  ',1)
                            assert hashlib.sha256(z.read(f.split('/')[0]+'/'+path)).hexdigest()==sig,path
for d in [history/'DOT-Window-Workshop',history/'Depot-Detail-Workshop',history/'Early',v7]:
    for line in (d/'SHA256SUMS').read_text().splitlines():
        sig,path=line.split('  ',1)
        check(d/path,sig)
for k in ['A','B']:
    check(history/'Layouts'/f'Freight-{k}.blend',read(v7/'kit/lab/results.json')[k]['sha256'])
check(history/'DOT-Window-Workshop/Freight-Window-A.blend',read(v7/'remediation/records/report.json')['baseline'])
if set(catalog)!=set(expected):raise ValueError('Recovery incomplete')
if (C/'catalog.json').exists() and read(C/'catalog.json')!=catalog:raise ValueError('Catalog differs from restored files')
print(f'{len(catalog)} of {len(expected)} deliverables located')
(C/'catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')
lines=['# Original project files','',f'Located {len(catalog)} of {len(expected)} named files. Each link opens the local copy. The inventory includes the parent backup and the separate depot overview.','', '| File | Bytes |','|---|---:|']
for n in expected:
    o=catalog.get(n)
    lines.append(f"| [{n}](../{o['path']}) | {o['bytes']:,} |" if o else f'| {n} | Missing |')
(C/'Files.md').write_text('\n'.join(lines)+'\n')
