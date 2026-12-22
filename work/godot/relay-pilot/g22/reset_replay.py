"""Fresh local Godot authority-reset comparison for G22; no network/whole round reset is claimed."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,tempfile
def check(v,reason):
    if not v:raise ValueError(reason)
def sha(bs):return hashlib.sha256(bs).hexdigest()
def run(a,d):
    target=d/'project'; target.mkdir()
    for f in ('authority_prep','player','scenes','tests'):
        shutil.copytree(a.project/f,target/f,ignore=shutil.ignore_patterns('*.uid','*.import','__pycache__'))
    shutil.copyfile(a.project/'project.godot',target/'project.godot')
    hashes={str(f.relative_to(target)):sha(f.read_bytes()) for f in sorted(target.rglob('*')) if f.is_file()}
    env={**os.environ,'LC_ALL':'C'}
    for key in ('HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME'):
        p=d/key;p.mkdir();env[key]=str(p)
    raw={}; arms=('baseline','no-reset','retain-old-command','clear-all-commands')
    summary={}
    for arm in arms:
        args=[a.godot,'--headless','--path',str(target),'--fixed-fps','60','res://tests/g20_authority_reset_probe.tscn']
        if arm!='baseline':args+=['--','--arm='+arm]
        rr=subprocess.run(args,env=env,capture_output=True,text=True,timeout=30)
        check(rr.returncode==(0 if arm in arms[:2] else 1) and 'ERROR:' not in rr.stderr+rr.stdout,'wrong exit/error '+rr.stderr)
        records=[json.loads(l.partition(' ')[2]) for l in rr.stdout.splitlines() if l.startswith('G20_AUTHORITY_RESET ')]
        check(len(records)==1 and records[0]['arm']==arm,'record');v=raw[arm]=records[0]
        trace=v['second_trace']; check(len(trace)>80 and [r[0] for r in trace]==list(range(1,len(trace)+1)),'non-contiguous trace')
        check(v['counts']=={'11':0 if arm=='no-reset' else 1,'29':0},'reset count')
        check(v['checks']['actual_g08_departure_ends_and_clears_both_bodies'],'stale roster')
        if arm!='no-reset':check(v['applied_at']==v['queued_at']+1,'not next physics tick')
        summary[arm]={'exit':rr.returncode,'checks':len(v['checks']),'failed':[k for k,b in v['checks'].items() if not b],
                      'queued':v['queued_at'],'applied':v['applied_at'],'resets':v['counts'],'metrics':v['metrics'],'second_trace_count':len(trace),
                      'second_trace_sha':sha(json.dumps(trace,sort_keys=True,separators=(',',':')).encode())}
    base=raw['baseline']; alternate=raw['clear-all-commands'];q=base['queued_at']; ap=base['applied_at']
    check(raw['no-reset']['second_trace']==base['second_trace']==raw['retain-old-command']['second_trace'],'other player destabilized by valid or owner-only reset')
    differing=[l[0] for l,r in zip(base['second_trace'],alternate['second_trace'],strict=True) if l!=r]
    check(min(differing)==ap and len(differing)>12,'global clearing failed to distinguish untouched player at actual reset tick')
    check(not summary['baseline']['failed'] and not summary['no-reset']['failed'],'wrong positive')
    check('reset_actor_cached_intent_cleared' in summary['retain-old-command']['failed'] and 'unrelated_actor_intent_not_cleared' in summary['clear-all-commands']['failed'],'unrevealing controls')
    check(base['metrics']['owner_drift_before_fresh_command_m']<.0001 and raw['retain-old-command']['metrics']['owner_drift_before_fresh_command_m']>.2,'owner-stale-motion mismatch')
    check(base['metrics']['other_progress_during_owner_idle_m']>1 and base['metrics']['fresh_owner_displacement_m']>.55,'missing genuine motion')
    return {'scope':'Offline authority simulation with real Godot CharacterBody3Ds and local G08 lifecycle; not networked reset or full-match restart','inputs':hashes,'arms':summary,
            'other_trace_matches_positive_no_reset_and_bad_target_only':True, 'first_wrong_tick_on_global_clear':min(differing),'global_clear_mismatched_ticks':len(differing)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--godot',default='godot');a=p.parse_args()
    if a.report.exists():p.error('use fresh output path')
    with tempfile.TemporaryDirectory(prefix='relay_g22_reset_') as t:r=run(a,Path(t))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    print('G20 reset arms verified.')
