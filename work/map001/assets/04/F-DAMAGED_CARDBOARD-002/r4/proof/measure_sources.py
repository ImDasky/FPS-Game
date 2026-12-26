import tempfile,subprocess,shutil,os,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='harrow-native-footprint-') as t:
 t=Path(t);h=t/'home';h.mkdir();env=dict(os.environ,HOME=str(h),XDG_DATA_HOME=str(h/'data'),XDG_CONFIG_HOME=str(h/'config'),XDG_CACHE_HOME=str(h/'cache'))
 (t/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Harrow native footprint"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');dst=t/'work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production';shutil.copytree(P/'production',dst);shutil.copy(P/'proof/measure_sources.gd',t)
 for aa in [['--editor','--import','--quit'],['--script','res://measure_sources.gd']]:
  r=subprocess.run(['godot','--headless','--path',str(t)]+aa,env=env,capture_output=True,text=True,timeout=150)
  if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stderr[-1000:])
 z=json.loads(next(x.removeprefix('HARROW_BYTES ') for x in r.stdout.splitlines() if x.startswith('HARROW_BYTES ')));(P/'proof/actual-native-resource-bytes.json').write_text(json.dumps(z,indent=2)+'\n');print(z['bytes_per_tier'],len(z['textures']),z['all_unique_decoded_texture_bytes_with_mips'])
