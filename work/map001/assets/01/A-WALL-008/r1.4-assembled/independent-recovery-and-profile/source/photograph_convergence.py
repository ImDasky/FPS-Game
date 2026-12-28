"""Independent actual-path estimator for the same source geometry and the same fixed first-person image.
No filtering, generated pixel fill, sharpen, histogram change, altered aperture, new lighting, or material edits.
Arguments: ORIGINAL-SOURCE, OUTPUT-DIR, READBACK, NATIVE-PROJECT, CAMERA, SAMPLES, INDEPENDENT-SEED."""
from pathlib import Path
import sys,hashlib,json
p,q,read,host,name,samples,seed=sys.argv[sys.argv.index('--')+1:];p=Path(p);q=Path(q);s=p.read_text();assert hashlib.sha256(s.encode()).hexdigest()=='1e1dff5fef801525bb6399e7545f3ffd9e770902dfea56bf8a530be788458829'
settings={'scene.cycles.seed=20261228':f'scene.cycles.seed={int(seed)}','adaptive_threshold=.014':'adaptive_threshold=.009','adaptive_min_samples=12':'adaptive_min_samples=48'}
for a,b in settings.items():assert s.count(a)==1;s=s.replace(a,b)
sys.argv=['blender','--',read,host,str(q),name,samples,'beauty'];exec(compile(s,str(p),'exec'),{'__name__':'__main__'});receipt=q/(name+'-beauty.json')
j=json.loads(receipt.read_text());j['source_convergence_settings']={'original_seed':20261228,'same_geometry_camera_appearance':True,'changed_sampling_only':settings,'method':'Independent CPU raw path samples; no denoiser or smoothing. The full original frame is preserved separately.'};receipt.write_text(json.dumps(j,indent=2)+'\n')
