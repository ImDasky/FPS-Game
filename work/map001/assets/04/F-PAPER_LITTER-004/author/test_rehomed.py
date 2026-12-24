"""Reproduce the Godot checks under a fresh arbitrary project prefix; skips no gate.
The subtree is relocated intact. Never runs or modifies the user's own game project.
"""
from pathlib import Path
import subprocess,tempfile,os,sys,json,shutil,hashlib
D=Path(__file__).resolve().parents[1]; P=D/'production'; out=D/'proof'; logs={}
with tempfile.TemporaryDirectory(prefix='map001-transfer-') as temp:
 T=Path(temp); proj=T/'host';dest=proj/'originalkit'/'litter';dest.mkdir(parents=True)
 for sub in ('materials','meshes','textures'):shutil.copytree(P/sub,dest/sub)
 for f in P.glob('*.tscn'): shutil.copy(f,dest/f.name)
 scene='F-PAPER_LITTER-004.tscn';(proj/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://originalkit/litter/'+scene))
 env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'config'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for tag,cmd in [
 ('cold-import',['godot','--headless','--editor','--path',str(proj),'--import']),
 ('game-start-smoke',['godot','--headless','--path',str(proj),'--quit-after','4']),
 ('native-readback',['godot','--headless','--path',str(proj),'--script',str(D/'author/verify_transfer.gd'),'--','res://originalkit/litter',str(out/'native-rehomed.json')])]:
  r=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=100)
  txt=r.stdout.replace(str(T),'$TEMP').replace(str(D),'$ASSET');(out/(tag+'.log')).write_text(txt)
  logs[tag]={'returncode':r.returncode,'error_lines':[line for line in txt.splitlines() if 'ERROR:' in line or 'SCRIPT ERROR:' in line]}
 checks=json.loads((out/'native-rehomed.json').read_text());logs['checks']={'passed':checks['passed'],'failed':checks['failed'],'total':checks['checked']}
(out/'native-cold-run.json').write_text(json.dumps(logs,indent=2)+'\n');print(logs)
sys.exit(0 if all(v.get('returncode',0)==0 and not v.get('error_lines',[]) for v in logs.values()) and checks['failed']==0 else 1)
