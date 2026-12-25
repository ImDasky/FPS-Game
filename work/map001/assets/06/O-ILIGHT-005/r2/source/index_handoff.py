"""Pin source + actual cold native evidence separately from art captures; no repo edits."""
from pathlib import Path
import json,hashlib,tempfile,os,subprocess
r=Path(__file__).resolve().parents[1];ep=r/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
prod=[r/'production/O-ILIGHT-005.tscn',r/'production/ScopeShelfWash.gd',*sorted((r/'production/meshes').glob('*.obj'))];src=[r/'README.md',*sorted((r/'source').glob('*.py'))];qa=[r/'production/project.godot',*sorted((r/'production/inspection').glob('*'))];ev=[ep/s for s in ['authored-geometry.json','independent-geometric-readback.json','original-peer-dependencies.json','primary-native.json','relocated-native.json','linear-shape-review.json']]
for p in ev[3:5]:
 j=json.loads(p.read_text());assert j['checks']==57 and not j['failed'] and j['measurements']['actual_tris']=={'Near':1304,'Far':396}
assert ev[3].read_bytes()==ev[4].read_bytes()
ap=json.loads((r.parent/'O-FOG-002/evidence/attributes-policy-input.json').read_text());dst='work/map001/assets/06/O-ILIGHT-005/'
with tempfile.TemporaryDirectory()as t:
 d=Path(t);env=os.environ|{'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,'GIT_ATTR_NOSYSTEM':'1'};subprocess.run(['git','init','-q'],cwd=d,env=env,check=True);(d/'.gitattributes').write_text(ap['source_attributes']);paths=[dst+pin(p)['path']for p in prod+src+qa+ev]+[dst+'negative.glb'];checks=subprocess.run(['git','check-attr','filter','--stdin'],cwd=d,env=env,input='\n'.join(paths)+'\n',capture_output=True,text=True,check=True).stdout.splitlines();assert all(s.endswith('unspecified')for s in checks[:-1]) and checks[-1].endswith('lfs')
o={'asset_id':'O-ILIGHT-005','revision':'R2 original 565mm scoped linear emitter and actual A-INT-003 optional receiving scene','status':'VALIDATING native data and controls; real source-level images, no game pixel or overall score','target':dst,'actual_runtime':list(map(pin,prod)),'repro_and_documentation':list(map(pin,src)),'detached_interactive_native_host':list(map(pin,qa)),'technical_evidence':list(map(pin,ev)),'shared_dependencies':'Existing A-DOOR_FRAME-002, K-PAINTED_SURFACE-004, K-PLASTIC-003; actual original byte pins in original-peer-dependencies.json. Original A-INT-003 + its scan materials are required only for the detached demo. None duplicated.','actual_limit':'GL Compatibility area shadows unavailable; explicit eligible receiver class plus finite range is not physical occlusion. Target GPU, project placement, density, human review still open.','authorship':'Original project-authored mesh and native art setup; original project shared materials use their existing provenance. No commercial game extracts.','feature_budgets':'1304/396 triangles; five/four surface roles; one 565x14mm local source capped at .94m; no hardware timing/VRAM claim.'}
p=ep/'handoff-source.json';p.write_text(json.dumps(o,indent=2)+'\n');print(pin(p))
