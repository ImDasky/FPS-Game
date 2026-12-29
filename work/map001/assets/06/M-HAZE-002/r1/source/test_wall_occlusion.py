"""Targeted physical failure case: a real opaque original Ashcombe wall must occlude the placed pool."""
import tempfile,subprocess,json,hashlib,os,shutil,sys
from pathlib import Path
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[1]).resolve();wall=inp/'wall/SM_URB_ThroughRibbonWall_006.obj';assert hashlib.sha256(wall.read_bytes()).hexdigest()=='c3441da61ac7da2bab4d4cee08eb4737ffa904d11309e70651cb57945bda881e'
with tempfile.TemporaryDirectory() as td:
 t=Path(td);(t/'original').mkdir();shutil.copy(wall,t/'original'/wall.name);shutil.copytree(r/'production',t/'package/production');shutil.copy(r/'source/MarshOptics.gd',t/'package');shutil.copy(r/'inspection/opaque_wall.gd',t/'verify.gd');shutil.copy(inp/'overcourt/r1/source/courtyard-assembly.json',t/'registry.json');(t/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Marshbank physical occluder"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');e=os.environ.copy();e['OPAQUE_OUT']=str(r/'evidence/real-opaque-wall-control.json')
 for k in ['CACHE','DATA','CONFIG','RUNTIME']:
  p=t/k;p.mkdir(0o700);e['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(p)
 for opts in [['--editor','--import'],['--script','res://verify.gd','--quit-after','80']]:
  z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',td,*opts],env=e,capture_output=True,text=True,timeout=100);out=z.stdout+z.stderr
  if z.returncode or 'ERROR:' in out:raise ValueError(out[-6500:])
 print((r/'evidence/real-opaque-wall-control.json').read_text())
