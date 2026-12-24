#!/usr/bin/env python3
"""Recover exact author-specified donor pins, regenerate original program into an empty scratch folder and audit this material's own zero-duplicate texture policy."""
from pathlib import Path
import argparse,json,hashlib,subprocess,sys
pa=argparse.ArgumentParser(description=__doc__);pa.add_argument('frame',type=Path);pa.add_argument('scratch',type=Path);pa.add_argument('receipt',type=Path);args=pa.parse_args()
base=Path(__file__).parent;raw=json.loads((base/'upstream-pins.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not args.scratch.exists() and not args.receipt.exists(),'choose fresh destinations'
for x in raw['files']:assert sha(args.frame/x['source'])==x['sha256'],x
args.scratch.mkdir(parents=True);output=args.scratch/'donor-regen';reg=args.scratch/'metrics.json'
subprocess.run([sys.executable,str(args.frame/'source/coating.py'),str(output),str(reg)],check=True,capture_output=True)
pngs={}
for p in sorted(output.glob('*.png')):
 expected=args.frame/'source/native/material'/p.name;pngs[p.name]={'sha256':sha(p),'bytes':p.stat().st_size,'equal_to_recorded':p.read_bytes()==expected.read_bytes()};assert pngs[p.name]['equal_to_recorded']
assert len(pngs)==3
runtime=base.parent/'production';no_binary=not list(runtime.rglob('*.png'));assert no_binary
for path in runtime.glob('*.tres'):
 tx=path.read_text();assert all(('../../../01/A-DOOR_FRAME-002/source/native/material/'+n) in tx for n in pngs);assert 'res://' not in tx
rep={'upstream_integration_commit':raw['upstream_commit'],'rebuild':'original reviewed NumPy fused-domain source rerun into new scratch folder; these are not new K asset files','engine_resolves_source_pngs_once':True,'all_three_exact':True,'original_png_reconstruction':pngs,'runtime_copies_here':0,'partial_runtime_set':'six native text files; the original source material must remain available','native_default_metric_texture_fetches_per_fragment_structural':9,'alternative_uv_texture_fetches_per_fragment_structural':3,'actual_performance_ns':None,'source_roughness_and_microgeometry':json.loads(reg.read_text())}
args.receipt.write_text(json.dumps(rep,indent=2)+'\n');print(rep['all_three_exact'],sum(v['bytes'] for v in pngs.values()))
