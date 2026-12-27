"""python cold_rain.py <exact K-ASPHALT-001 textures> <new disposable scratch>; does not modify the source donor."""
from pathlib import Path
import sys,os,subprocess,json,shutil
R=Path(__file__).resolve().parents[1];donor=Path(sys.argv[1]).resolve();host=Path(sys.argv[2]).resolve();host.mkdir(exist_ok=False,parents=True);D=host/'Map001/Materials/K-ASPHALT-002';shutil.copytree(R/'production',D);T=host/'textures';T.mkdir()
for k in ['BaseColor','NormalGL','Roughness','AO']:
 f=donor/('TEX_URB_Asphalt_Dry_001_'+k+'.png');shutil.copyfile(f,T/f.name)
(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="After-rain course inspection"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copy(R/'source/verify_rain.gd',host/'verify_rain.gd');shutil.copy(R/'evidence/known-native-stations.tsv',host/'known-native-stations.tsv')
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(host.parent/(host.name+'-state')/'config'),XDG_DATA_HOME=str(host.parent/(host.name+'-state')/'data'),XDG_CACHE_HOME=str(host.parent/(host.name+'-state')/'cache'))
def run(k,cmd):
 q=subprocess.run(['godot','--headless','--path',str(host),*cmd],capture_output=True,text=True,env=env,timeout=210);(host/(k+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and 'SCRIPT ERROR' not in q.stderr and 'SHADER ERROR' not in q.stderr and 'ERROR:' not in q.stderr,(k,(q.stdout+q.stderr)[-2200:])
run('initial',['--editor','--import'])
for f in list(T.glob('*.png.import'))+list(D.glob('*.png.import'))+list(D.glob('*.obj.import')):
 b=f.read_text();s=b
 if f.name.endswith('.png.import'):s=s.replace('mipmaps/generate=false','mipmaps/generate=true')
 else:s=s.replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true')
 if b!=s:f.write_text(s)
run('audited-import',['--editor','--import']);run('real-mesh-and-material',['--script','res://verify_rain.gd'])
z=json.loads((host/'native-retained-rain.json').read_text());assert not z['errors'];shutil.copy(host/'native-retained-rain.json',R/'evidence'/('native-'+host.name+'.json'))
for f in D.glob('*.import'):shutil.copy(f,R/'production'/f.name)
print(z['checks'],z['registered_source_stations'],z['native_water_rise_mm'],flush=True)
