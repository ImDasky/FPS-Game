"""Isolated author/texture rebuild and native Godot verification, no Git writes or network. Requires local validated C-TABLE-003 directory."""
from pathlib import Path
import json,hashlib,subprocess,sys,shutil,tempfile,os
R=Path(__file__).resolve().parents[1];donor=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
with tempfile.TemporaryDirectory(prefix='map001-marin-clean-')as tmp:
 t=Path(tmp);(t/'author').mkdir();(t/'proof').mkdir()
 for q in ['mesh','materials','native']:
  p=R/'author'/f'{q}.py';dst=t/'author'/p.name;shutil.copyfile(p,dst);subprocess.run([sys.executable,str(dst)],check=True)
 gen=[p for p in sorted((t/'production').rglob('*'))if p.is_file()];pins=[]
 for p in gen:
  src=R/p.relative_to(t);assert src.read_bytes()==p.read_bytes();pins.append({'file':p.relative_to(t).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 for f in (R/'production/Map001/Props/C-SHELVING-002').rglob('*.import'):
  dst=t/f.relative_to(R);shutil.copyfile(f,dst)
 shutil.copyfile(R/'production/verify_marin.gd',t/'production/verify_marin.gd')
 subprocess.run([sys.executable,str(R/'author/hydrate_exact_existing_wood.py'),str(donor),str(t/'production')],check=True)
 env=os.environ.copy();env.update({'XDG_DATA_HOME':str(t/'data'),'XDG_CACHE_HOME':str(t/'cache'),'XDG_CONFIG_HOME':str(t/'config'),'GODOT_SILENCE_ROOT_WARNING':'1'})
 for k in ['data','cache','config']:(t/k).mkdir()
 subprocess.run(['godot','--headless','--editor','--path',str(t/'production'),'--import'],env=env,check=True)
 subprocess.run(['godot','--headless','--path',str(t/'production'),'--script','res://verify_marin.gd','--',str(t/'native.json')],env=env,check=True)
 nat=json.loads((t/'native.json').read_text());assert nat['passed']and len(nat['tests'])==45
 out.write_text(json.dumps({'asset':'C-SHELVING-002 Marin independent empty-tree rebuild','source_and_native_files':pins,'regenerated_byte_identical_count':len(pins),'regenerated_byte_identical_total':sum(x['bytes']for x in pins),'dependency':'existing Sella Wood092 material group pinned by hydrate script','all_regenerated_bytes_match':True,'cold_native':nat,'target_game':False},indent=2)+'\n')
