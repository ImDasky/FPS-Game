from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parents[1];P=D/'proof';h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pin(f):return {'path':f.relative_to(D).as_posix(),'bytes':f.stat().st_size,'sha256':h(f)}
names=('beauty','neck_and_rim_close','strip_r2','strip_geometry_only','strip_r3','heel_and_label_close','clay_heel')
cam=json.loads((P/'camera-ledger.json').read_text());selected={n:cam[n] for n in names};a=P/'art-gate-camera-ledger.json';a.write_text(json.dumps(selected,indent=2)+'\n')
core=json.loads((P/'source-core-manifest.json').read_text())['files'];assert all(h(D/r['path'])==r['sha256'] for r in core)
proof=[P/'source-core-manifest.json',P/'component-receipt.json',P/'check_component_shapes.py',P/'revision-locality.json',P/'compare_scope.py',P/'glancing-witness.json',P/'independent-agent03-R3-review.json',P/'native-graphics-attempt.log',P/'make_reviewsheet.py',P/'artgate_manifest.py',a]
pics=[D/'previews'/selected[n]['file'] for n in names]+[D/'previews/washhouse_R3_strip_review.jpg',D/'previews/washhouse_R3_review.jpg']
for n in names:assert h(D/'previews'/selected[n]['file'])==selected[n]['sha256']
review=json.loads((P/'independent-agent03-R3-review.json').read_text());assert review['total']==90
r={'asset_id':'F-CAN_BOTTLE-002','revision':'R3','scope':'Independent 90/100 for 195mm inert opaque ground litter; not hero, no Godot graphical receiver or target hardware.','claim_state':'REVIEW_PENDING (not INTEGRATED)','art_score_axes':review.get('scores',next(v for v in review.values() if isinstance(v,dict) and 'geometry_silhouette' in v)),'primary_preview':'previews/washhouse_R3_review.jpg','runtime_relative_root':'production (exclude project.godot)','source_core_sha256':h(P/'source-core-manifest.json'),'source_asset_file_pins':core,'visual_acceptance_and_supporting_proof':[pin(f) for f in proof+pics],'remaining_demonstrations':'Separate equivalent negative/alternate/neutral/topology/eye-scale supplement renders in progress at this exact checkpoint. They are not substituted by R2.'}
out=P/'art-gate-evidence-manifest.json';out.write_text(json.dumps(r,indent=2)+'\n');print('primary',h(D/r['primary_preview']),(D/r['primary_preview']).stat().st_size,'receipt',h(P/'independent-agent03-R3-review.json'),'manifest',h(out))
