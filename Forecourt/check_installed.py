"""Compare latest working evidence with the original v7, keeping records separate."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
v7=P.parent/'DOT-FPS-Production-v7/remediation/records'
work=P/'records/full'
def read(folder,key):
    return json.loads((folder/(key+'.json')).read_text())
import hashlib
with (P/'Freight-A-Contact.blend').open('rb') as source:
    expected=hashlib.file_digest(source,'sha256').hexdigest()
assert read(work,'candidate')['scene']==expected
for key in ['windows','reopen','candidate-paths']:
    a=read(v7,key);b=read(work,key)
    id_key='source' if key=='reopen' else 'scene'
    assert b.pop(id_key)==expected and a.pop(id_key)==read(v7,'candidate')['scene']
    if key=='reopen':
        delta=b.pop('faces')-a.pop('faces')
        assert delta==46900+643+10111*12+27
        print('Stored polygon increase',delta)
    assert a==b,(key,[k for k in a if a[k]!=b.get(k)])
    print(key,'unchanged except file identity')
a,b=read(v7,'candidate'),read(work,'candidate')
assert a['controls']==b['controls'] and a['images']==b['images']
assert all(b['materials'][k]==v for k,v in a['materials'].items() if k in b['materials'])
old,new=a['records'],b['records']
changed={k for k in old.keys()&new.keys() if old[k]!=new[k]}
missing=old.keys()-new.keys()
assert not changed, list(changed)[:10]
assert missing=={r['original'] for r in read(P/'records','installed')['surface']}
assert len(new.keys()-old.keys())==22
assert {new[k]['family'] for k in new.keys()-old.keys()}=={'ground'}
print(len(old)-len(missing),'matching parts,',len(missing),'hidden water meshes,',len(new.keys()-old.keys()),'new parts')
print('Status HOLD')
