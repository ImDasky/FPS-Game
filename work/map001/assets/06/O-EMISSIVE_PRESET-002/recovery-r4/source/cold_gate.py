"""Standalone new source replay. Canonical sidecar can be authored once on initial new resource, not every reopen.
Usage: python source/cold_gate.py --wall ACTUAL-OBJ [--study NEWDIR] [--author-new-import].
No historical sidecar or editable original is replaced."""
from pathlib import Path
import argparse,hashlib,json,shutil,tempfile,subprocess,os
p=argparse.ArgumentParser();p.add_argument('--wall',type=Path,required=True);p.add_argument('--study',type=Path);p.add_argument('--author-new-import',action='store_true');a=p.parse_args();r=Path(__file__).resolve().parents[1];prod=r/'production';name='TX_URB_VarrisStairIndex04_Control.png';pin=json.loads((r/'evidence/wall-pin.json').read_text());assert hashlib.sha256(a.wall.read_bytes()).hexdigest()==pin['sha256'];side=prod/(name+'.import')
if a.study:a.study.mkdir(parents=True,exist_ok=True)
def run(d,env,flags,allow_errors=False):
 z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*flags],env=env,text=True,capture_output=True,timeout=70);o=z.stdout+z.stderr
 if z.returncode or ('ERROR:'in o and not allow_errors):raise RuntimeError(o[-6500:])
 return o
def init(d,pref):
 h=d/pref;shutil.copytree(prod,h);(d/'verified').mkdir();shutil.copyfile(a.wall,d/'verified/wall.obj');shutil.copyfile(r/'inspection/native_gate.gd',d/'verify.gd');(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Varris, verified room wall"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n');env=os.environ.copy()
 for k in ('CACHE','CONFIG','DATA','RUNTIME'):
  pp=d/('private-'+k.lower());pp.mkdir();env['XDG_'+k+('_DIR' if k=='RUNTIME'else'_HOME')]=str(pp)
 return h,env
canon='work/map001/assets/06/O-EMISSIVE_PRESET-002/recovery-r4/production'
if a.author_new_import:
 assert not side.exists(),'already authored; refusing to overwrite a preserved import'
 with tempfile.TemporaryDirectory()as temp:
  d=Path(temp);h,env=init(d,canon);run(d,env,['--editor','--import'],True);t=(h/(name+'.import')).read_text();assert 'mipmaps/generate=false'in t or 'mipmaps/generate=true'in t;t=t.replace('mipmaps/generate=false','mipmaps/generate=true')
  # This .import belongs only to the new PNG. Uses lossless native storage; no old UID impersonation.
  assert 'compress/mode=0'in t and 'importer="texture"'in t;side.write_text(t)
assert side.is_file()
for lab,pref in [('primary',canon),('relocated','optional/receiving/urban/indices/04')]:
 with tempfile.TemporaryDirectory()as temp:
  d=Path(temp);h,env=init(d,pref);dest=r/'evidence'/(lab+'-native.json');env|={'VARRIS_HOME':'res://'+pref,'VARRIS_OUT':str(dest.resolve()),'VARRIS_STUDY':str(a.study.resolve())if a.study and lab=='primary'else''}
  run(d,env,['--editor','--import']);run(d,env,['--fixed-fps','60','--quit-after','450','--script','res://verify.gd']);j=json.loads(dest.read_text());assert not j['failures'];print(lab,j['checks'],j['native_mips'],j['91_original_receiving_max_gap_m'],flush=True)
assert (r/'evidence/primary-native.json').read_bytes()==(r/'evidence/relocated-native.json').read_bytes()
