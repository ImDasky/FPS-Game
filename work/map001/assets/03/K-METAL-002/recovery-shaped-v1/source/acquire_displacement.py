from pathlib import Path
import urllib.request,json,hashlib,sys
p=Path(__file__).resolve().parents[1];record=json.loads((p/'source/reference/donor-intake.json').read_text());s=next(v for v in record['roles'] if v['role']=='Displacement');d=p/'provider'/s['file'];d.parent.mkdir(exist_ok=True)
if not d.is_file():
 with urllib.request.urlopen(s['url'],timeout=35) as req: body=req.read(s['bytes']+1)
else:body=d.read_bytes()
assert len(body)==s['bytes'] and hashlib.md5(body).hexdigest()==s['provider_md5'] and hashlib.sha256(body).hexdigest()==s['sha256'];d.write_bytes(body) if not d.is_file() else None
print(len(body),s['sha256'],flush=True)
