"""Actual unchanged fog preset and opt-in copy helper in fresh independent host."""
from pathlib import Path
import shutil,tempfile,subprocess,os,json
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(dir=r/'fixture',prefix='fog_') as d:
 root=Path(d);lib=root/'lib/environment';lib.mkdir(parents=True)
 for n in ['ENV_URB_HazeExterior_001.tres','ApplyFogToCopy.gd']:shutil.copyfile(r/'production'/n,lib/n)
 (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Detached native fog copy cold path"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 (root/'read.gd').write_text('''extends SceneTree
const H=preload("res://lib/environment/ApplyFogToCopy.gd")
func _initialize()->void:
	var base=Environment.new()
	base.ambient_light_energy=.38
	base.tonemap_exposure=.91
	var preset:Environment=load("res://lib/environment/ENV_URB_HazeExterior_001.tres")
	var variant=H.variant_of(base,preset,true)
	var pass_ok=variant!=base and variant.fog_enabled and not base.fog_enabled and abs(variant.fog_density-.24)<.001 and abs(variant.ambient_light_energy-.38)<.001 and abs(variant.tonemap_exposure-.91)<.001
	print("NATIVE_FOG_RELATIVE_MOVE_PASS:",pass_ok)
	quit(0 if pass_ok else 1)
''')
 env=os.environ|{'GODOT_SILENCE_ROOT_WARNING':'1','XDG_CACHE_HOME':str(r/'xdg/cache'),'XDG_CONFIG_HOME':str(r/'xdg/config'),'XDG_DATA_HOME':str(r/'xdg/data'),'XDG_RUNTIME_DIR':str(r/'xdg/runtime')}
 a=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(root),'--script','res://read.gd'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env,timeout=30);(r/'evidence/relocation.log').write_text(a.stdout);assert a.returncode==0 and 'NATIVE_FOG_RELATIVE_MOVE_PASS:true' in a.stdout,a.stdout
 data={'asset_id':'O-FOG-001','result':'PASS_NATIVE_FOG_RELOCATION_COPY_WHITELIST','path':'res://lib/environment/','scope':'Unchanged preset plus opt-in helper in independent fresh path preserve deliberate ambient0.38 and tonemap_exposure0.91 while applying fog to copy only. No rendering claim.'}
 (r/'evidence/relocation.json').write_text(json.dumps(data,indent=2)+'\n');print(data)
