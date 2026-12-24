from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parents[1]
def row(p):return {'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
files=[D/'BRIEF.md',D/'README.md']+[p for p in (D/'author').glob('*') if p.is_file()]+[p for p in (D/'production').rglob('*') if p.is_file() and '.godot' not in p.parts]+[D/'proof'/x for x in ['UnturnedWeaveControl.obj','source-meshes.json','actual-separate-yarn-audit.json','native-run.json','native-readback.json','registered-texels.json','rebuild.json']]
r={'asset_id':'F-FABRIC_SCRAP-003','revision':'R1','canonical_repository_destination':'work/map001/assets/04/F-FABRIC_SCRAP-003','authorized_branch':'production/map001/integration','status':'VALIDATING','runtime_subtree':'production/ except project.godot (isolated fixture) and no proof or author or previews','source_licensing':'Original authored webbing, geometry and directional texture set','closed_native_resource_checks':'85/85; 31/31 registered texels; exact cold rebuild and genuine 31-shell weave; no Godot graphical evidence, hardware performance or independent visual approval from this summary.','files':[row(p) for p in sorted(files)]}
dest=D/'proof/source-core-manifest.json';dest.write_text(json.dumps(r,indent=2)+'\n');print(row(dest),len(r['files']))
