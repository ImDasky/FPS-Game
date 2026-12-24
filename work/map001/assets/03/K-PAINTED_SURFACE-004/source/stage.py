#!/usr/bin/env python3
"""Stage an empty native host, sharing the single original validated-frame material. Never overwrite or publish duplicate field maps."""
import argparse,json,hashlib
from pathlib import Path
aa=argparse.ArgumentParser(description=__doc__);aa.add_argument('--frame',type=Path,required=True);aa.add_argument('--new-host',type=Path,required=True);aa.add_argument('--receipt',type=Path,required=True);aa.add_argument('--prefix',default='work/map001/assets');args=aa.parse_args()
H=lambda b:hashlib.sha256(b).hexdigest();here=Path(__file__).resolve().parent;runtime=here.parent/'production';assert not args.new_host.exists() and not args.receipt.exists();parts=Path(args.prefix).parts;assert parts and not Path(args.prefix).is_absolute() and '..' not in parts
entries={};locked=[];prefix=args.prefix.rstrip('/');a=prefix+'/01/A-DOOR_FRAME-002/';k=prefix+'/03/K-PAINTED_SURFACE-004/production/'
for x in json.loads((here/'upstream-pins.json').read_text())['files']:
 key=x['source']
 if not key.startswith('source/native/material/'):continue
 raw=(args.frame/key).read_bytes();assert H(raw)==x['sha256'],key;entries[a+key]=raw;locked.append({'file':a+key,'sha256':H(raw),'bytes':len(raw)})
for p in sorted(runtime.iterdir()):
 if p.suffix in ('.gd','.gdshader','.gdshaderinc','.tres'):entries[k+p.name]=p.read_bytes()
for n in ('beam.gd','verify.gd'):
 raw=(here/n).read_text().replace('res://work/map001/assets', 'res://'+prefix);entries[n]=raw.encode()
entries['project.godot']=b'config_version=5\n[application]\nconfig/name="K004 projected powder finish verification"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n'
args.new_host.mkdir(parents=True,exist_ok=False)
for k,b in entries.items():
 p=args.new_host/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
r={'scope':'All three original texture maps and their original import settings exactly pinned, each stored once in this cold host, no field copies in shared K004 runtime directory. No published branch writes.','frame_dependencies':locked,'total_png_count_in_host':len(list(args.new_host.rglob('*.png'))),'prefix':prefix,'shared_runtime_files':len([x for x in entries if '/K-PAINTED_SURFACE-004/production/' in x])};assert r['total_png_count_in_host']==3;args.receipt.parent.mkdir(parents=True,exist_ok=True);args.receipt.write_text(json.dumps(r,indent=2)+'\n')
