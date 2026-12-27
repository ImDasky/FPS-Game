"""Capture native Godot project-local import settings once; keep lossless fine masks with actual mip chains. Does not modify any other content."""
from pathlib import Path
import shutil,tempfile,subprocess,os,re,json
P=Path(__file__).resolve().parents[1];where='work/map001/assets/04/F-GLASS_PILE-002/r3/production'
with tempfile.TemporaryDirectory(prefix='comber-native-source-settings-')as td:
 d=Path(td);home=d/'home';home.mkdir();maps=d/where/'maps';maps.mkdir(parents=True);env=dict(os.environ,HOME=str(home),XDG_CACHE_HOME=str(home/'cache'),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'));[p.mkdir()for p in [home/'cache',home/'config',home/'data']];(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Comber native imports"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for src in (P/'production/maps').glob('*.png'):shutil.copyfile(src,maps/src.name)
 o=subprocess.run(['godot','--headless','--path',td,'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=100);assert o.returncode==0 and 'ERROR:'not in o.stderr,o.stderr
 for side in sorted(maps.glob('*.png.import')):
  text=side.read_text();text=text.replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0');text=re.sub(r'(?m)^compress/mode=[0-9]+','compress/mode=0',text);text=re.sub(r'(?m)^compress/normal_map=[0-9]+','compress/normal_map=2',text);assert 'mipmaps/generate=true'in text;(P/'production/maps'/side.name).write_text(text)
