"""Pin actual source and receipts for this asset. Never include cache, work host, or preview as the production game asset."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parents[1]
def paths_under(p):return [f for f in (D/p).rglob('*') if f.is_file() and not any(q in ('.godot','__pycache__') for q in f.parts)]
def pin(f):return {'path':f.relative_to(D).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
proof=['source-meshes.json','native-readback.json','native-run.json','independent-geometry.json','registered-texels.json','rebuild-parity.json','native-graphics-attempt.log','UndentedControl.obj']
files=[D/'README.md',D/'BRIEF.md']+paths_under('author')+paths_under('production')+[D/'proof'/f for f in proof]
parity=json.loads((D/'proof/rebuild-parity.json').read_text());assert parity['passed']==parity['total']==6
for d in parity['files']:
 assert d['sha256']==hashlib.sha256((D/d['path']).read_bytes()).hexdigest() and d['rebuild_matches'],d
state={'asset_id':'F-CAN_BOTTLE-002','revision':'R2','state':'VALIDATING','repo_destination':'work/map001/assets/04/F-CAN_BOTTLE-002','branch_requested_only':'production/map001/integration','runtime_source_root':'production','exclude_from_runtime':['production/project.godot','author','proof','previews'],'producer_model':'see scheduler for observed agent model, not certified by this receipt','placement':'inert urban floor dressing only','claims':{'fresh_Godot_4_8_3d_import_headless':'34/34 native structural and control checks, 20/20 native UV-registered texture probes; 17 incorrect UV-flip controls rejected.','ordinary_native_graphical_display':'X11 and Wayland unavailable; no in-game graphics or hardware performance result','visual_review':'submitted to independent agent; not counted or integrated'},'files':[pin(f) for f in sorted(set(files))]}
out=D/'proof/source-core-manifest.json';out.write_text(json.dumps(state,indent=2)+'\n')
print(str(out),len(state['files']),sum(x['bytes'] for x in state['files']),hashlib.sha256(out.read_bytes()).hexdigest())
