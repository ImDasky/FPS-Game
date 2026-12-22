"""Compare the original imported content to a fully hydrated checkout, or verify just Git's tree."""
from pathlib import Path
import argparse, subprocess, json, hashlib, sys
base='a566cfabdfd054efb36f08d22093dc8d53ef7043'
root=Path(__file__).resolve().parents[1]
manifest=root/'docs'/'baseline.jsonl'
def git(*args):
    return subprocess.check_output(['git',*args],cwd=root)
def tree(rev):
    rows={}
    for entry in git('ls-tree','-rzl',rev).split(b'\0'):
        if not entry:continue
        head,name=entry.split(b'\t',1)
        mode,typ,oid,size=head.split()
        rows[name.decode()]=(oid.decode(),int(size))
    return rows
def read(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inventory():
    for name,(oid,size) in tree(base).items():
        if size<1024:
            data=git('cat-file','blob',oid)
            if data.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
                _,sig,n=data.decode().splitlines()
                yield dict(path=name,git=oid,lfs=True,bytes=int(n.split()[1]),sha256=sig.split(':')[1])
                continue
        yield dict(path=name,git=oid,lfs=False,bytes=size,sha256=hashlib.sha256(git('cat-file','blob',oid)).hexdigest())
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--create',action='store_true',help='Create once from the import commit')
p.add_argument('--tree-only',action='store_true',help='Skip working file bytes, including LFS hydration')
args=p.parse_args()
if args.create:
    lines=[json.dumps(r,ensure_ascii=False)+'\n' for r in inventory()]
    with manifest.open('x',encoding='utf8') as f:f.writelines(lines)
expected=[json.loads(row) for row in manifest.read_text(encoding='utf8').splitlines()]
actual=tree('HEAD')
failed=[]
for item in expected:
    name=item['path'];file=root/name
    if actual.get(name,('',0))[0]!=item['git']:failed.append('Changed in Git: '+name)
    elif not args.tree_only and (not file.is_file() or file.stat().st_size!=item['bytes'] or read(file)!=item['sha256']):
        failed.append('Working file changed or missing LFS data: '+name)
print(len(expected),'original paths,',sum(e['bytes'] for e in expected),'bytes,',sum(e['lfs'] for e in expected),'LFS paths')
print('Git tree only' if args.tree_only else 'Git tree and working bytes',len(failed),'differences')
if failed:sys.exit('\n'.join(failed))
