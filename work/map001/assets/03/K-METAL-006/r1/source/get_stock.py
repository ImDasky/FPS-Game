"""Read only published Poly Haven API-pinned CC0 source files; checked before use."""
import sys,json,urllib.request as u,hashlib,pathlib
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(__file__).resolve().parents[1]/'provider'; data=json.loads((D/'inventory.json').read_text())
def get(spec):
 k,res,ext=spec.split(':'); e=data[k][res][ext]; dest=D/pathlib.PurePosixPath(e['url']).name
 if dest.exists() and dest.stat().st_size==e['size'] and hashlib.md5(dest.read_bytes()).hexdigest()==e['md5']:return str(dest)
 with u.urlopen(u.Request(e['url'],headers={'User-Agent':'Map001 Original Environment Production'}),timeout=120) as r:b=r.read()
 assert len(b)==e['size'] and hashlib.md5(b).hexdigest()==e['md5']
 dest.write_bytes(b);return str(dest)
if __name__=='__main__':
 for dest in ThreadPoolExecutor(max_workers=4).map(get,sys.argv[1:]): print(dest,flush=True)
