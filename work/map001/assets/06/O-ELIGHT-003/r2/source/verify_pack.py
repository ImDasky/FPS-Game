"""Validate canonical source against repository's pinned Git policies. No network/push.
Use this entry point from inside the asset package; no real repository is created or touched.
"""
from pathlib import Path
import hashlib,json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
def key(p):return p.relative_to(root).as_posix()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
runtime=[root/'production'/'O-ELIGHT-003.tscn',root/'production'/'storefront_shield_shape.tscn',*sorted((root/'production'/'meshes').glob('*.obj'))]
source=sorted((root/'source').glob('*.py'))
qa=[root/'production'/'project.godot',root/'production'/'inspection'/'receiver.tscn',root/'production'/'inspection'/'verify.gd',root/'source'/'verify_native_orientation.gd',root/'README.md']
evidence=[root/'evidence'/x for x in ['native-result.json','relocation.json','topology.json','reflector-orientation-R2.json','native-orientation-R2.json','native-orientation-R1-negative.json','native-graphics-capabilities.json','attributes-policy-input.json']]
policy=json.loads((root/'evidence/attributes-policy-input.json').read_text())
def gitblob(s):
    raw=s.encode();return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
assert gitblob(policy['source_attributes'])==policy['source_attributes_sha']
assert gitblob(policy['source_ignore'])==policy['source_ignore_sha']
assert len(runtime)==10
for p in runtime:
    t=p.read_text('utf8');assert len(t) and '\0' not in t and 'base64,' not in t and 'PackedByteArray' not in t and '.glb' not in t and 'git-lfs.github.com/spec' not in t and 'data:application/octet-stream' not in t
    if p.suffix=='.obj':assert all(line.split(maxsplit=1)[0] in {'#','o','v','vt','vn','f'} for line in t.splitlines() if line)
before={key(p):digest(p) for p in runtime}
subprocess.run(['python3',str(root/'source/build_storefront_shield.py')],check=True)
after={key(p):digest(p) for p in runtime}
assert before==after
all_files=runtime+source+qa+evidence
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d);env=os.environ|{'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,'GIT_ATTR_NOSYSTEM':'1'}
    def git(*args,input=None,check=True):return subprocess.run(['git',*args],cwd=tmp,env=env,input=input,check=check,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    git('init','-q')
    (tmp/'.gitattributes').write_text(policy['source_attributes']); (tmp/'.gitignore').write_text(policy['source_ignore'])
    rel=[key(p) for p in all_files]
    # Browser/connector passes only native original editable source, not an encoded LFS object.
    prefix='work/map001/assets/06/O-ELIGHT-003/'; targets=[prefix+x for x in rel]
    receipt=git('check-attr','filter','--stdin',input='\n'.join([*targets,prefix+'negative_control.glb',prefix+'negative_control.bin'])+'\n').stdout.splitlines()
    assert all(x.endswith(': filter: unspecified') for x in receipt[:-2]); assert all(x.endswith(': filter: lfs') for x in receipt[-2:]); assert not git('check-ignore','--stdin',input='\n'.join(targets)+'\n',check=False).stdout.strip()
    def rec(p):return {'path':key(p),'bytes':p.stat().st_size,'sha256':digest(p)}
    pack={'asset_id':'O-ELIGHT-003','revision':'R2: exact one-piece inner reflector orientation correction; all other runtime geometry/light and seat verified','repository_policy_pin':policy['ref'],'status':'VALIDATING: native structural/placement and clean relocation PASS; native visual, target map, performance, and independent score HOLD','direct_source':'The OBJ topology was computed directly from original parametric profiles; no preexisting binary read, extracted or re-encoded. Deterministic byte regeneration PASS. Canonical outputs contain no binary or encoded buffer.','filter_result':'All listed files unspecified; .glb AND .bin negative controls return lfs. None ignored.','negative_controls':receipt[-2:],'suggested_repo_directory':'work/map001/assets/06/O-ELIGHT-003/','runtime':list(map(rec,runtime)),'source':list(map(rec,source)),'native_qa_and_docs':list(map(rec,qa)),'technical_evidence':list(map(rec,evidence)),'must_not_send':['fixture/**','xdg/**','production/.godot/**','production/**/*.import','production/**/*.uid','*.gltf','*.glb','*.bin','raw consoles/paths','unverified Godot visual or performance claim'],'visual_hold':'Companion Blender 112-sample CPU actual-mesh stages only. No native rendered pixels. Subject to independent review.'}
    (root/'evidence/handoff-source.json').write_text(json.dumps(pack,indent=2)+'\n')
    print(f"PASS {len(all_files)} original canonical UTF-8 files; {len(runtime)} fully portable runtime inputs; exact pass list at evidence/handoff-source.json")
