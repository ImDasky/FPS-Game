#!/usr/bin/env python3
"""Run pristine Godot default main, then replay its unchanged scripts with synthetic physical-key events."""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def demand(value,why):
    if not value: raise AssertionError(why)

def run(a,t):
    project=t/'pilot'; project.mkdir()
    shutil.copy2(a.project/'project.godot',project/'project.godot')
    for n in ('pilot','player','scenes'):
        shutil.copytree(a.project/n,project/n,ignore=shutil.ignore_patterns('*.import','*.uid','.godot','__pycache__'))
    src={str(p.relative_to(project)):digest(p) for p in sorted(project.rglob('*')) if p.is_file()}
    env={**os.environ,**{key:str(t/key) for key in ['HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME']},'LC_ALL':'C'}
    for k in ('HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME'):Path(env[k]).mkdir()
    def native(arg,exit_code):
        out=subprocess.run([a.godot,'--headless','--fixed-fps','60','--path',str(project),'--',arg],env=env,capture_output=True,text=True,timeout=50)
        logs=out.stdout+'\n'+out.stderr
        demand(out.returncode==exit_code and 'SCRIPT ERROR' not in logs and 'ERROR:' not in logs,f'{out.returncode}: {logs}')
        return logs
    logs=native('--pilot-smoke',0); line=[x.removeprefix('RELAY_PILOT_SMOKE ') for x in logs.splitlines() if x.startswith('RELAY_PILOT_SMOKE ')]
    demand(len(line)==1 and json.loads(line[0])['grounded'] and json.loads(line[0])['valid_view'],'pristine default main did not put a live camera on a grounded body')
    native_smoke=json.loads(line[0])
    monitor=Path(__file__).with_name('input_monitor.gd'); (project/'qa_g15').mkdir(); shutil.copy2(monitor,project/'qa_g15'/monitor.name)
    base='[autoload]\nG15Monitor="*res://qa_g15/input_monitor.gd"\n'
    settings=project/'override.cfg'; settings.write_text(base)
    def observe(case,status):
        path=t/(case+'.json'); text=native('--qa-output='+str(path),status); demand(path.exists(),'no monitor output: '+text)
        return json.loads(path.read_text())
    clean=observe('normal',0); demand(len(clean['checks'])==9 and clean['result']=='PASS','positive matrix changed: '+str(clean))
    settings.write_text(base+'\n[input]\nrelay_move_forward={ "deadzone": 0.18, "events": [] }\n')
    broken=observe('missing_forward_binding',2)
    w=broken['checks']['W_through_three_checkpoints']['actual']
    demand(broken['failed']==['W_through_three_checkpoints'] and not w['observed_action'] and not w['reached'] and abs(w['start_z']-w['released_z'])<.001,'unbound W should do nothing')
    settings.write_text(base); restored=observe('restored',0); demand(clean==restored,'nondeterministic after repair')
    demand(all(digest(project/p)==h for p,h in src.items()),'changed game source')
    return {'schema':'g15-assembled-replay-v1','native_pristine_smoke':native_smoke,'source_hashes':src,'test_autoload_sha256':digest(monitor),'positive':clean,
            'negative_unbound_forward':broken['checks']['W_through_three_checkpoints'],'restored_matches_exactly':True,
            'scope':'Headless native source project, input queue synthetic key event; not human/device, binary export, objective completion or gameplay/network acceptance.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--godot',default='godot');a=p.parse_args()
    if a.report.exists():p.error('refusing to overwrite report')
    with tempfile.TemporaryDirectory(prefix='g15_input_') as s: result=run(a,Path(s))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
    print('G15 verified real main, synthetic W/S travel and restored controls.')
