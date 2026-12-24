"""Use an independent fresh project containing only the single production .tres at
a different nested path. Actual native property readback; no caches/texture dependencies."""
import pathlib,tempfile,shutil,os,subprocess,json
r=pathlib.Path(__file__).resolve().parents[1];src=r/'production/MAT_URB_InteriorSoftPanel_001.tres'
with tempfile.TemporaryDirectory(dir=r/'fixture',prefix='relocate_') as temp:
    root=pathlib.Path(temp);new=root/'library/lighting/material_presets';new.mkdir(parents=True);shutil.copyfile(src,new/src.name)
    (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Relocate original low emissive material"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    (root/'verify_material.gd').write_text('''extends SceneTree
func _initialize()->void:
	var a:StandardMaterial3D=load("res://library/lighting/material_presets/MAT_URB_InteriorSoftPanel_001.tres")
	var valid=a!=null and a.emission_enabled and abs(a.emission_energy_multiplier-.22)<.0001 and a.emission.is_equal_approx(Color(.81,.79,.74,1)) and a.albedo_texture==null and a.emission_texture==null
	print("RELOCATED_STANDALONE_NATIVE_PRESET:",valid)
	quit(0 if valid else 1)
''')
    env=os.environ|{'GODOT_SILENCE_ROOT_WARNING':'1','XDG_CACHE_HOME':str(r/'xdg/cache'),'XDG_CONFIG_HOME':str(r/'xdg/config'),'XDG_DATA_HOME':str(r/'xdg/data'),'XDG_RUNTIME_DIR':str(r/'xdg/runtime')}
    a=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(root),'--script','res://verify_material.gd'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env,timeout=30);(r/'evidence/relocation.log').write_text(a.stdout);assert a.returncode==0 and 'RELOCATED_STANDALONE_NATIVE_PRESET:true' in a.stdout and 'ERROR' not in a.stdout,a.stdout
    data={'asset_id':'O-EMISSIVE_PRESET-001','result':'PASS_ACTUAL_NATIVE_STANDALONE_PRESET_RELOCATION','test_path':'res://library/lighting/material_presets/MAT_URB_InteriorSoftPanel_001.tres','scope':'Single unchanged .tres loaded in new Godot 4.8 host with no textures, prior cache or embedded runtime script. Property readback, not pixels/GI.'}
    (r/'evidence/relocation.json').write_text(json.dumps(data,indent=2)+'\n');print(data)
