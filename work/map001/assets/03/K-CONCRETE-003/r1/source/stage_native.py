"""Detached native QA host (not a second product/project). Copies ordinary source files only.
Use distinct host path each run. Native source exports stay in their isolated candidate directory."""
from pathlib import Path
import shutil,sys,subprocess,os,json
root=Path(sys.argv[1]).resolve();host=Path(sys.argv[2]).resolve();host.mkdir(exist_ok=True)
dst=host/'Map001/Materials/K-CONCRETE-003';dst.mkdir(exist_ok=True,parents=True)
for p in sorted((root/'production').iterdir()):
 if p.is_file() and p.suffix in ['.png','.tscn','.tres','.obj','.mtl','.import']:shutil.copyfile(p,dst/p.name)
shutil.copyfile(root/'source/verify_serrin.gd',host/'verify_serrin.gd');shutil.copyfile(root/'evidence/true-native-shape.json',host/'native_expected.json');shutil.copyfile(root/'evidence/residual-optical-registration.json',host/'native_optics.json')
(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Serrin separated native test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n[editor_plugins]\nenabled=PackedStringArray()\n')
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',HOME=str(host/'private-home'),XDG_CACHE_HOME=str(host/'private-cache'),XDG_DATA_HOME=str(host/'private-data'),XDG_CONFIG_HOME=str(host/'private-config'))
# Do not initialize or probe a graphical session. CPU import plus native arrays and material bindings only.
for label,args in [('import',['--headless','--editor','--path',str(host),'--import']),('native',['--headless','--path',str(host),'--script','res://verify_serrin.gd'])]:
 result=subprocess.run(['godot',*args],capture_output=True,text=True,env=env,timeout=150)
 (host/(label+'.log')).write_text(result.stdout+result.stderr)
 if result.returncode or 'SCRIPT ERROR' in result.stderr:print((result.stdout+result.stderr)[-4000:]);sys.exit(2)
report=json.loads((host/'native-observed.json').read_text());assert not report['errors'];print(report['engine'],len(report['checks']))

