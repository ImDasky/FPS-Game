#!/usr/bin/env python3
"""Stage exact original native runtime files into a new neutral host; never edit original finishes."""
from pathlib import Path
import argparse,hashlib,json
a=argparse.ArgumentParser(description=__doc__);a.add_argument('--enamel',type=Path,required=True);a.add_argument('--screen',type=Path,required=True);a.add_argument('--new-host',type=Path,required=True);a.add_argument('--receipt',type=Path,required=True);args=a.parse_args()
here=Path(__file__).resolve().parent
pins=json.loads((here/'dependency-pins.json').read_text())
if args.new_host.exists() or args.receipt.exists():raise SystemExit('will not overwrite host or proof')
entries={};hashes=[]
for name,root in [('K-PAINTED_SURFACE-003',args.enamel),('K-FABRIC-003',args.screen)]:
 for rel,expected in pins[name].items():
  b=(root/rel).read_bytes();actual=hashlib.sha256(b).hexdigest()
  if actual!=expected:raise ValueError(name+'/'+rel+': not the frozen source')
  key='work/map001/assets/03/'+name+'/production/'+rel
  if key in entries:raise ValueError('destination collision')
  entries[key]=b;hashes.append({'id':name,'file':key,'bytes':len(b),'sha256':actual})
base='work/map001/production/validation/FoldedScreenWitness/'
native_dir=here if (here/'Witness.gd').is_file() else here.parent
for n in ['Witness.gd','ReceivingWitness.tscn','verify.gd']: entries[base+n]=(native_dir/n).read_bytes()
entries['project.godot']=b'config_version=5\n\n[application]\nconfig/name="Map001 folded-screen detached receiving proof"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n\n[threading]\nworker_pool/max_threads=2\n'
args.new_host.mkdir(parents=True,exist_ok=False)
for q,bytes_ in entries.items():
 dst=args.new_host/q;dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open('xb') as f:f.write(bytes_)
args.receipt.parent.mkdir(parents=True,exist_ok=True)
with args.receipt.open('x') as f: json.dump({'scope':'all eight frozen files copied verbatim to fresh detached host; zero map writes or cloned baseline assets','inputs':hashes},f,indent=2);f.write('\n')
