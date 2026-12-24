"""Ask Godot to create its ordinary native import receipts, enable mips/tangents; never ship hidden .godot cache."""
from pathlib import Path
import tempfile,shutil,os,subprocess,re
D=Path(__file__).resolve().parents[1];P=D/'production'
with tempfile.TemporaryDirectory(prefix='wren-sidecars-') as td:
 T=Path(td);H=T/'host';shutil.copytree(P,H);env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'),XDG_CONFIG_HOME=str(T/'cfg'))
 r=subprocess.run(['godot','--headless','--editor','--path',str(H),'--import'],env=env,capture_output=True,text=True,timeout=90);assert r.returncode==0 and 'ERROR:' not in r.stderr
 for p in H.rglob('*.import'):
  if not p.name.endswith(('.obj.import','.png.import')):continue
  s=p.read_text().replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
  if '_NormalGL' in p.name:s=re.sub(r'(?m)^compress/normal_map=\d+','compress/normal_map=1',s)
  if '_Roughness' in p.name:s=re.sub(r'(?m)^compress/channel_pack=\d+','compress/channel_pack=0',s)
  (P/p.relative_to(H)).write_text(s)
