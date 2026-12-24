"""Original native material and diagnostic scene only; pinned ordinary text policy."""
from pathlib import Path
import json,hashlib,os,subprocess,tempfile
r=Path(__file__).resolve().parents[1]
runtime=[r/'production/MAT_URB_InteriorSoftPanel_001.tres']
author=sorted((r/'source').glob('*.py'))
qa=[r/'production/project.godot',r/'production/inspection/receiver.tscn',r/'production/inspection/verify.gd',r/'production/inspection/panel_coupon.obj',r/'README.md']
evidence=[r/'evidence'/n for n in ('native-result.json','relocation.json','native-graphics-capabilities.json','attributes-policy-input.json')]
files=runtime+author+qa+evidence
rel=lambda p:p.relative_to(r).as_posix()
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
policy=json.loads((r/'evidence/attributes-policy-input.json').read_text())
def blob(s):
 raw=s.encode();return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
assert blob(policy['source_attributes'])==policy['source_attributes_sha']
assert blob(policy['source_ignore'])==policy['source_ignore_sha']
for p in files:
 t=p.read_text();assert t and '\x00' not in t
 if p.suffix in {'.tres','.obj','.tscn'}:assert 'base64' not in t and 'PackedByteArray' not in t and '.glb' not in t and 'data:application/' not in t
coupon=r/'production/inspection/panel_coupon.obj';before=h(coupon);subprocess.run(['python3',str(r/'source/build_coupon.py')],check=True);assert h(coupon)==before
with tempfile.TemporaryDirectory() as folder:
 tmp=Path(folder);env=os.environ|{'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,'GIT_ATTR_NOSYSTEM':'1'}
 def git(*a,input=None,check=True):return subprocess.run(['git',*a],cwd=tmp,input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=check,text=True,env=env)
 git('init','-q');(tmp/'.gitattributes').write_text(policy['source_attributes']);(tmp/'.gitignore').write_text(policy['source_ignore'])
 prefix='work/map001/assets/06/O-EMISSIVE_PRESET-001/'
 targets=[prefix+rel(p) for p in files]
 lines=git('check-attr','filter','--stdin',input='\n'.join([*targets,prefix+'negative.glb',prefix+'negative.bin'])+'\n').stdout.splitlines()
 assert all(line.endswith(': filter: unspecified') for line in lines[:-2]) and all(line.endswith(': filter: lfs') for line in lines[-2:])
 assert not git('check-ignore','--stdin',input='\n'.join(targets)+'\n',check=False).stdout.strip()
def row(p):return {'path':rel(p),'bytes':p.stat().st_size,'sha256':h(p)}
data={'asset_id':'O-EMISSIVE_PRESET-001','revision':'R1 original low-emission opaque decorative opal panel preset','status':'VALIDATING: actual Godot native material binding/property/relocation pass; real display/quality and deployment remain HOLD','runtime':list(map(row,runtime)),'source':list(map(row,author)),'native_qa_and_docs':list(map(row,qa)),'technical_evidence':list(map(row,evidence)),'repository_policy_pin':policy['ref'],'filter_result':'All enumerated exact source files Git filter unspecified; .glb and .bin negatives intentionally LFS; no ignored path. No existing binary, embedded blob or encoded LFS payload.','negative_controls':lines[-2:],'counting_scope':'One production emissive preset. Diagnostic coupon geometry not a separate baseline asset, no functional signage or authored game lighting scene.','exclude':'fixture/**, production/.godot/**, *.import, *.uid, previews separately indexed, xdg/**','suggested_repo_directory':prefix}
(r/'evidence/handoff-source.json').write_text(json.dumps(data,indent=2)+'\n')
print('PASS',len(files),'plain original text source+QA files, 1 production material input')
