"""Cold-test that the reusable fixture pack works at a different real Godot resource path.
Never writes to an installed game. Supply a writable scratch parent directory.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
here=pathlib.Path(__file__).resolve().parents[1]; source=here/'production'
evidence_dir=here/'evidence'
with tempfile.TemporaryDirectory(dir=here/'fixture',prefix='relocation_') as temp:
    root=pathlib.Path(temp); mount=root/'map001'/'shared'/'lighting'/'storefront_wall_light'
    (mount/'meshes').mkdir(parents=True)
    for s in [source/'O-ELIGHT-003.tscn',source/'storefront_shield_shape.tscn',*sorted((source/'meshes').glob('*.obj'))]:shutil.copyfile(s,mount/s.relative_to(source))
    (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="O-ELIGHT-003 nested throwaway host"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
    (root/'verify_mounted.gd').write_text('''extends SceneTree
func _initialize() -> void:
	var packed = load("res://map001/shared/lighting/storefront_wall_light/O-ELIGHT-003.tscn")
	if not packed:
		quit(1)
		return
	var obj = packed.instantiate()
	var num = obj.find_children("*","MeshInstance3D",true,false).size()
	var lamps = obj.find_children("*","SpotLight3D",true,false).size()
	print("RELOCATION_READBACK actual_meshes=%d actual_native_spots=%d" % [num,lamps])
	obj.free()
	quit(0 if num == 8 and lamps == 1 else 1)
''')
    env=os.environ|{'GODOT_SILENCE_ROOT_WARNING':'1','XDG_CACHE_HOME':str(here/'xdg'/'cache'), 'XDG_CONFIG_HOME':str(here/'xdg'/'config'),'XDG_DATA_HOME':str(here/'xdg'/'data'),'XDG_RUNTIME_DIR':str(here/'xdg'/'runtime')}
    logs=[]
    for tail in [['--editor','--import'],['--script','res://verify_mounted.gd']]:
        cmd=['godot','--headless','--audio-driver','Dummy','--path',str(root)]+tail
        s=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90)
        logs.append(s.stdout)
        if s.returncode or 'ERROR:' in s.stdout or 'SCRIPT ERROR:' in s.stdout:
            (evidence_dir/'relocation.log').write_text('\n'.join(logs));raise SystemExit('Relocation failed (see log)')
    if 'RELOCATION_READBACK actual_meshes=8 actual_native_spots=1' not in logs[-1]:raise SystemExit('Relocation readback missing')
    (evidence_dir/'relocation.log').write_text('\n'.join(logs))
    data={'asset_id':'O-ELIGHT-003','result':'PASS_NATIVE_COLD_RELOCATION','fresh_host':'res://map001/shared/lighting/storefront_wall_light/','inputs':['O-ELIGHT-003.tscn','storefront_shield_shape.tscn','meshes/*.obj (8 explicit editable Wavefront meshes)'],'scope':'No embedded or external binary, external import cache, runtime scripts, hardcoded root-level mesh mount, absolute paths or prior UIDs. Verified 8 actual mesh nodes plus 1 native light after fresh import. No pixels/game scene.'}
    (evidence_dir/'relocation.json').write_text(json.dumps(data,indent=2)+'\n');print(data)
