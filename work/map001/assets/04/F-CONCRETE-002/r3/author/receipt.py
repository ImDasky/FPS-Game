from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parents[1];h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
src=[D/'README.md',D/'BRIEF.md']+[p for s in ('author','production') for p in (D/s).rglob('*') if p.is_file() and not any(n in ('.godot','__pycache__') for n in p.parts)]
qa=[D/'proof'/n for n in ['source-meshes.json','NoCoarseRelief.obj','native-readback.json','native-run.json','independent-geometry.json','registered-texels.json','rebuild-parity.json','native-graphics-attempt.log']]
a=json.loads((D/'proof/rebuild-parity.json').read_text());assert a['passed']==a['total']==8 and all(h(D/r['path'])==r['sha256'] for r in a['files'])
def pin(p):return {'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':h(p)}
state={'asset_id':'F-CONCRETE-002','revision':'R3 broken-plane/partly exposed mineral revision','canonical_repository_destination':'work/map001/assets/04/F-CONCRETE-002','authorized_branch':'production/map001/integration','status':'VALIDATING','actual_runtime_root':'production','exclude_from_actual_game':['production/project.godot','author','proof','previews'],'engineering_note':'One native mesh surface per LOD; 31/31 clean relocated Godot ArrayMesh/shape checks, direct channel readback, separate actual render review. Not integrated; requires visual review and native graphical receiving proof.','files':[pin(p) for p in sorted(set(src+qa))]}
f=D/'proof/source-core-manifest.json';f.write_text(json.dumps(state,indent=2)+'\n');print(len(state['files']),sum(v['bytes'] for v in state['files']),h(f))
