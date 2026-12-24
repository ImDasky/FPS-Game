"""Fresh native cold relocation of exactly the two original runtime files."""
from pathlib import Path
import os,tempfile,shutil,subprocess,json
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='map001-neutral-profile-') as d:
 p=Path(d);dst=p/'lib/atmosphere/exposure';dst.mkdir(parents=True)
 for name in ['ApplyExposureToCopy.gd','ENV_URB_InteriorExposure_001.tres']:shutil.copyfile(r/'production'/name,dst/name)
 (p/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 (p/'check.gd').write_text('''extends SceneTree
const H=preload("res://lib/atmosphere/exposure/ApplyExposureToCopy.gd")
const P=preload("res://lib/atmosphere/exposure/ENV_URB_InteriorExposure_001.tres")
func _initialize():
 var base=Environment.new()
 base.tonemap_mode=Environment.TONE_MAPPER_FILMIC
 base.tonemap_exposure=.8
 base.tonemap_white=3.4
 base.ambient_light_energy=.58
 base.fog_enabled=true
 base.fog_density=.22
 var candidate=H.variant_of(base,P)
 var check=candidate!=base and is_equal_approx(candidate.tonemap_exposure,1.25) and is_equal_approx(base.tonemap_exposure,.8) and is_equal_approx(candidate.ambient_light_energy,.58) and is_equal_approx(candidate.tonemap_white,3.4) and candidate.tonemap_mode==base.tonemap_mode and candidate.fog_enabled and is_equal_approx(candidate.fog_density,.22)
 print("PASS_RELOCATED_NATIVE_EXPOSURE_COPY" if check else "FAIL_RELOCATED_NATIVE_EXPOSURE_COPY")
 quit(0 if check else 1)
''')
 env=os.environ|{'XDG_DATA_HOME':str(p/'data'),'XDG_CONFIG_HOME':str(p/'config'),'XDG_CACHE_HOME':str(p/'cache')}
 cmd=['godot','--headless','--path',str(p),'--script','res://check.gd'];pr=subprocess.run(cmd,env=env,capture_output=True,text=True,check=True)
 assert 'PASS_RELOCATED_NATIVE_EXPOSURE_COPY' in pr.stdout and 'ERROR' not in pr.stderr
 (r/'evidence/relocation.log').write_text(pr.stdout+pr.stderr)
 (r/'evidence/relocation.json').write_text(json.dumps({'asset_id':'O-EXPOSURE-001','result':'PASS_RELOCATED_NATIVE_EXPOSURE_COPY','relative_location':'res://lib/atmosphere/exposure','actual_native_nondefault_host':{'exposure':.8,'filmic_white':3.4,'ambient':.58,'fog_enabled':True,'fog_density':.22},'candidate_exposure':1.25,'scope':'Detached Godot native data only. Absolute static exposure clone, base and non-exposure fields unchanged. No rendering/actual adaptation claim.'},indent=2)+'\n')
