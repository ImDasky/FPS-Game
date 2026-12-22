"""Independent G08 three-process crosscheck. Reads evidence only; mutates two copies in memory."""
from pathlib import Path
import hashlib, json, copy, sys
def demand(v, reason):
    if not v:raise ValueError(reason)
def audit(r,p):
    rows=r['events']; ps=r['process_binds']; demand(len(rows)==len(ps)==3 and r['process_exit_codes']==[0,0,0],'processes')
    proof=r['source_sha256']; demand(set(proof)=={'player/relay_player.gd','player/relay_player.tscn','scenes/relay_slice.tscn'} and all(hashlib.sha256((p/n).read_bytes()).hexdigest()==h for n,h in proof.items()),'unmatched composition')
    def only(rr,e):
        v=[a for a in rr if a['event']==e]; demand(len(v)==1,e);return v[0]
    authorities=sum(1 for s in ps if s['role']=='authority');ports=[]
    for ev,sock in zip(rows,ps):
        b=only(ev,'bound');demand(b['address']=='127.0.0.1' and sock['bound']==[[b['address'],b['port']]],'unexpected bind');ports.append(b['port'])
        demand(only(ev,'exit')['code']==0,'exit')
    demand(authorities==1 and len(set(ports))==3 and len(set(s['pid'] for s in ps))==3,'identity')
    authority,*client=rows
    ids=sorted(only(rr,'connected')['id'] for rr in client);demand(len(set(ids))==2 and ids[0]>1 and ids==r['participant_ids'],'ID assignment')
    spawns=[e for e in authority if e['event']=='spawn']
    demand(len(spawns)==2 and [e['id'] for e in spawns]==ids and [e['slot'] for e in spawns]==[0,1],'spawn slots')
    demand(all(e['class']=='CharacterBody3D' for e in spawns) and not any(e['event']=='spawn' for c in client for e in c),'body ownership')
    ref=[e['at'] for e in spawns]
    demand(all(sum(abs(a-b) for a,b in zip(x,y))<.0001 for x,y in zip(ref,([-.6,0,9],[.6,0,9]))),'spawn/markers')
    for ev in rows:
        phases=[e for e in ev if e['event']=='state']
        demand([e['phase'] for e in phases]==['WAITING','ACTIVE','ENDED'],'phase order')
        wait,active,end=phases
        demand(not wait['ids'] and not wait['positions'] and not end['ids'] and not end['positions'],'dirty nonactive state')
        demand(active['ids']==ids and active['positions']==ref,'peer IDs and transforms do not match allocation')
    settled=only(authority,'settled'); demand(settled['same_floor_ticks']>=10 and settled['elapsed_ticks']>=settled['same_floor_ticks'],'floor ticks')
    demand(sorted(b['id'] for b in settled['bodies'])==ids and all(b['on_floor'] for b in settled['bodies']),'floor set')
    for b in settled['bodies']:demand(max(abs(a-c) for a,c in zip(b['feet'],ref[ids.index(b['id'])]))<.002,'floor transform mismatch')
    for e in ('removed','left'):demand(sorted(a['id'] for a in authority if a['event']==e)==ids,'incomplete shutdown')
    return {'authority_bodies':2,'passive_clients':2,'shared_phase_order':['WAITING','ACTIVE','ENDED'],'grounded_consecutive_ticks':settled['same_floor_ticks'],'verified_exit_codes':[0,0,0],'verified_loopback_udp_sockets':3}
if __name__=='__main__':
    raw=json.loads(Path(sys.argv[1]).read_text());pilot=Path(sys.argv[2]);report=audit(raw,pilot);negative={}
    for variant,phase,expected in [('swapped_active_poses','ACTIVE','peer IDs and transforms do not match allocation'),('stale_ended_member','ENDED','dirty nonactive state')]:
        fake=copy.deepcopy(raw); row=next(e for e in fake['events'][1] if e['event']=='state' and e['phase']==phase)
        if phase=='ACTIVE':row['positions'].reverse()
        else:row['ids']=[raw['participant_ids'][0]]
        try:audit(fake,pilot)
        except ValueError as e: demand(str(e)==expected,'wrong error '+str(e));negative[variant]=str(e)
        else:raise AssertionError('failed to reject '+variant)
    print(json.dumps({'positive':report,'expected_rejections':negative,'scope':'Only server-owned spawn and lifecycle on real loopback; no remote input, motion replication, export, match or throughput claims.'},indent=2,sort_keys=True))
