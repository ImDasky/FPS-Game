#!/usr/bin/env python3
"""Independent tick-to-position oracle for G16's two legitimate axis holds. Offline evidence only."""
from pathlib import Path
import copy, hashlib, json, math, re,sys

def need(ok,reason):
    if not ok:raise ValueError(reason)
def only(log,ev):
    a=[x for x in log if x['event']==ev];need(len(a)==1,ev);return a[0]
def vector(rows):
    d={int(peer):[x,y,z] for peer,x,y,z in rows};need(len(d)==2==len(rows),'malformed transforms');return d
def near(a,b,tol=.0001):return len(a)==len(b)==3 and max(abs(x-y) for x,y in zip(a,b))<=tol
def one_scalar(n_on,n_brake,settings):
    # Sum of capped speeds at end of each native step in metres, from rest to rest.
    v,a,b,hz=settings
    n0=0.; total=0.
    for _ in range(n_on):
        n0=min(v,n0+a/hz);total+=n0/hz
    for _ in range(n_brake):
        n0=max(0.,n0-b/hz);total+=n0/hz
    need(n0<=1.e-6,'did not end at rest according to input timings')
    return total
def crosscheck(rec,pilot):
    roots=rec['source_sha256']; demand_files=('player/relay_player.gd','player/relay_player.tscn','scenes/relay_slice.tscn')
    for k in demand_files:need(hashlib.sha256((pilot/k).read_bytes()).hexdigest()==roots[k],'changed game sources')
    code=(pilot/demand_files[0]).read_text()
    values=[]
    for field in ['walk_speed','acceleration','braking']:
        v=re.findall(r'\bvar '+field+r'\s*:=\s*([0-9.]+)',code);need(len(v)==1,'cannot determine '+field);values.append(float(v[0]))
    cfg=(pilot/'project.godot').read_text()
    hz=re.findall(r'^common/physics_ticks_per_second=(\d+)$',cfg,re.M);need(hz==['60'],'pin physics Hz');values.append(float(hz[0]))
    au,*clients=rec['events'];need(rec['exit_codes']==[0,0,0] and len(clients)==2,'process count')
    ids=sorted(only(c,'connected')['id'] for c in clients);need(len(set(ids))==2 and ids[0]>1,'participant identities')
    before=sorted([r for r in au if r['event']=='phase_start'],key=lambda r:r['index'])
    after=sorted([r for r in au if r['event']=='phase_end'],key=lambda r:r['index'])
    need(len(before)==len(after)==2,'two distinct movements')
    info=[];prior=None
    for slot,(start,end) in enumerate(zip(before,after)):
        who=ids[slot];other=ids[1-slot];need(who==start['actor']==end['actor'] and end['both_grounded'],'slot mapping or ground')
        s=vector(start['start']);e=vector(end['end']);need(s==vector(end['start']) and (prior is None or prior==s),'untracked motion between phases')
        if not slot:
            need(near(s[who],[-.6,0,9]) and near(s[other],[.6,0,9]),'not both assigned starts')
        order=([0,1] if slot==0 else [1,0])
        inp=[r for r in au if r['event']=='input_applied' and r['id']==who]
        need(len(inp)==2 and [i['axes'] for i in inp]==[order,[0,0]],'server axes mismatched')
        req=[r for c in clients if only(c,'connected')['id']==who for r in c if r['event']=='local_axes']
        need(len(req)==2 and [i['axes'] for i in req]==[order,[0,0]] and all(i['id']==who for i in req),'local axes mismatched')
        t0,t1=(r['tick'] for r in inp);n_on=t1-t0;n_brake=end['at_tick']-t1
        need(start['at_tick']<=t0<t1<=end['at_tick'] and n_on>=16 and n_brake>0,'authority timing')
        travel=one_scalar(n_on,n_brake,values)
        predicted=[s[who][0]+travel*order[0],s[who][1],s[who][2]-travel*order[1]]
        need(near(e[who],predicted),'distance disagrees with physical input ticks')
        need(near(e[other],s[other]),'idle body moved')
        info.append({'slot':slot,'active_input_ticks':n_on,'braking_ticks':n_brake,'predicted_travel_m':travel,'observed_travel_m':math.dist(s[who],e[who]),'active_error_m':math.dist(predicted,e[who]),'idle_drift_m':math.dist(s[other],e[other])})
        prior=e
    settled=only(au,'movement_settled'); final={v['id']:v['feet'] for v in settled['bodies']}
    need(len(final)==2 and all(r['on_floor'] for r in settled['bodies']) and set(final)==set(prior) and all(near(final[k],prior[k]) for k in prior),'final server transforms')
    for c in clients:
        receipt=only(c,'view_final'); views=vector(receipt['poses'])
        need(receipt['local_id']==only(c,'connected')['id'] and receipt['frame']==settled['frame'] and receipt['count']>=2,'client frame receipt')
        need(set(views)==set(final) and all(near(views[k],final[k]) for k in final),'client final transform differs for a peer')
    ports=[]
    for log,p in zip(rec['events'],rec['binds'],strict=True):
        states=[i for i in log if i['event']=='state']; need([s['phase'] for s in states]==['WAITING','ACTIVE','ENDED'] and not states[-1]['ids'] and not states[-1]['positions'],'session not closed')
        b=only(log,'bound');need(p['bound']==[['127.0.0.1',b['port']]] and only(log,'exit')['code']==0,'wrong bind or exit');ports.append(b['port'])
    need(len(set(ports))==3,'distinct bindings');need(sorted(r['id'] for r in au if r['event']=='removed')==ids,'server retained bodies')
    return {'motion_law':dict(zip(['speed_m_s','accel_m_s2','brake_m_s2','physics_hz'],values)),'server_phases':info,'matched_final_frame':settled['frame'],'both_clients_match_both_server_bodies':True,'clean_loopback_sockets_and_exits':3}
if __name__=='__main__':
    orig=json.loads(Path(sys.argv[1]).read_text()); p=Path(sys.argv[2]); good=crosscheck(orig,p)
    bad={}
    for k,exp in [('wrong_input_duration','distance disagrees with physical input ticks'),('swapped_remote_poses','client final transform differs for a peer')]:
        changed=copy.deepcopy(orig)
        if k=='wrong_input_duration':
            # One fewer braking tick and one extra active tick; still plausible socket/peer records.
            commands=[a for a in changed['events'][0] if a['event']=='input_applied']; commands[1]['tick']+=1
        else:
            frame=only(changed['events'][1],'view_final')['poses'];frame[0][1:],frame[1][1:]=frame[1][1:],frame[0][1:]
        try:crosscheck(changed,p)
        except ValueError as err:
            # Braking may be exactly eight ticks; one fewer can fail the prior rest check first.
            need(str(err)==exp or (k=='wrong_input_duration' and str(err)=='did not end at rest according to input timings'),'unexpected negative failure: '+str(err));bad[k]=str(err)
        else:raise AssertionError('failed to reject '+k)
    print(json.dumps({'positive':good,'offline_negative_controls':bad,'scope':'Real Godot same-host network and physics, scripted normal axes, two actors only. No full round, prediction/reconciliation, performance or hardware-input claim.'},sort_keys=True,indent=2))
