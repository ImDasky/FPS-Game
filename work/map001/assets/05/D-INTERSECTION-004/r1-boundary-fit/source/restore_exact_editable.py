"""Recover exact actual editable Blender source from retained verified prior source and this candidate's exact unique mesh bodies. No network or Git write."""
from pathlib import Path
import argparse,json,hashlib,subprocess,zipfile,tempfile
p=argparse.ArgumentParser();p.add_argument('--retained-fenbarrow-capsule',type=Path,required=True);p.add_argument('--out',type=Path,required=True);k=p.parse_args();here=Path(__file__).resolve().parent;root=here.parent;reg=json.loads((here/'Redmarsh-editable-exact-recovery-register.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
def check(b,pin):assert len(b)==pin['bytes'] and sha(b)==pin['sha256'];return b
base=reg['base_existing_retained_source'];check(k.retained_fenbarrow_capsule.read_bytes(),base)
with zipfile.ZipFile(k.retained_fenbarrow_capsule)as z:compressed=check(z.read(base['member']),base['compressed_member'])
raw=check(subprocess.check_output(['zstd','-q','-dc'],input=compressed),base['raw_member']);near=check((root/'production/RedmarshOblique-Near.glb').read_bytes(),reg['new_exact_native_near']);far=check((root/'production/RedmarshOblique-Far.glb').read_bytes(),reg['new_exact_native_far']);dictionary=check(raw+near+far,reg['dictionary']);patch=here/'Redmarsh-exact-editable-source.zstpatch';check(patch.read_bytes(),reg['new_lossless_patch'])
with tempfile.TemporaryDirectory()as tmp:
 d=Path(tmp)/'dict';d.write_bytes(dictionary);recovered=check(subprocess.check_output(['zstd','-q','-dc','--patch-from='+str(d),str(patch)]),reg['exact_actual_authored_raw_editable'])
if k.out.exists():check(k.out.read_bytes(),reg['exact_actual_authored_raw_editable'])
else:k.out.parent.mkdir(parents=True,exist_ok=True);k.out.write_bytes(recovered)
print('EXACT ACTUAL RAW EDITABLE RECOVERED:',len(recovered),sha(recovered))
