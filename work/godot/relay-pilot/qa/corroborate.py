#!/usr/bin/env python3
"""Crosscheck independent G02 engine outputs against the source solids and G05 records across processes.
Call: python corroborate.py BENCH G02.json G05.json > QA-summary.json
"""
import hashlib, json, math, sys
from pathlib import Path

def read_geometry(path):
    xyz=[]; faces=[]; data=path.read_bytes()
    for line in data.splitlines():
        if line.startswith(b'v '): xyz.append(tuple(map(float,line[2:].split())))
        elif line.startswith(b'f '):
            ids=[int(i.split(b'/')[0])-1 for i in line[2:].split()]; assert len(ids)==3; faces.append(tuple(ids))
    # Analytic signed volume directly from the original mm OBJ; in this case all top faces
    # have positive projected area (XY) and all base faces have z=0. Side faces integrate to 0.
    terms=[]; edgeuse={}
    for ia,ib,ic in faces:
        a,b,c=(xyz[i] for i in (ia,ib,ic))
        signed_xy=.5*((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
        terms.append(signed_xy*(a[2]+b[2]+c[2])/3)
        for u,v in ((ia,ib),(ib,ic),(ic,ia)):
            e=tuple(sorted((u,v))); nf,sgn=edgeuse.get(e,(0,0)); edgeuse[e]=(nf+1,sgn+(1 if v>u else -1))
    assert all(pair==(2,0) for pair in edgeuse.values()),"source not consistently oriented/closed"
    assert len(faces)==59760
    return {'obj_sha256':hashlib.sha256(data).hexdigest(),'triangles':len(faces),'source_boundary_edge_count':len(edgeuse),
        'signed_column_integral_mm3':math.fsum(terms),'source_bounds_mm':[[min(v[d] for v in xyz) for d in range(3)],[max(v[d] for v in xyz) for d in range(3)]]}

def verify_roster(result):
    ev=result['events']; ps=result['processes']; assert len(ev)==len(ps)==3 and result['exit_codes']==[0,0,0]
    def select(e,k):return [row for row in e if row.get('event')==k]
    def only(e,k):
        matching=select(e,k); assert len(matching)==1, k; return matching[0]
    ids=sorted(only(e,'connected')['id'] for e in ev[1:])
    assert len(set(ids))==2 and ids[0]>1 and ids==result['observed_participants']
    bindings=[]
    for idx,(e,p) in enumerate(zip(ev,ps)):
        assert only(e,'roster')['ids']==ids and only(e,'exit')['code']==0
        b=only(e,'bound'); assert p['bound']==[['127.0.0.1',b['port']]] and 1024<=b['port']<=65535
        assert b['role']==('authority' if idx==0 else 'client') and b['map']=='relay-bootstrap-fixture'
        bindings.append(b['port'])
    assert len(set(bindings))==3 and len(set(p['pid'] for p in ps))==3
    for k in ('peer_ready','receipt','peer_left'): assert sorted(e['id'] for e in select(ev[0],k))==ids
    return {'distinct_loopback_udp_sockets':3,'independent_processes':3,'successful_client_receipts':2,'clean_exits':3,'offline_disagreeing_roster_rejected':False}

def main(args):
    bench,imp,net=map(Path,args)
    gr=json.loads(imp.read_text()); results=gr['records']; models={}
    assert gr['two_fresh_readbacks_identical'] and set(results)=={'jamb','control','wrong_units','backwards'}
    for nm in ('control','jamb'):
        source=read_geometry(bench/(nm+'.obj'))
        assert source['obj_sha256']==gr['source_obj_sha256'][nm]
        assert source['source_bounds_mm']==[[0,0,0],[120,60,40]]
        assert source['triangles']==results[nm]['triangles']
        diff=abs(abs(source['signed_column_integral_mm3'])-results[nm]['volume_mm3'])
        assert diff<.01 and results[nm]['verdict']=='accept'; source['native_volume_difference_mm3']=diff
        models[nm]=source
    assert results['wrong_units']['verdict']=='reject' and not results['wrong_units']['gates']['world_bounds']
    assert results['backwards']['verdict']=='reject' and results['backwards']['gates']['world_bounds'] and not results['backwards']['gates']['chip_on_correct_edge']
    receipt=json.loads(net.read_text()); peers=verify_roster(receipt)
    changed=next(e for e in receipt['events'][2] if e['event']=='roster'); changed['ids'][1]=changed['ids'][0]
    try:verify_roster(receipt)
    except AssertionError:peers['offline_disagreeing_roster_rejected']=True
    assert peers['offline_disagreeing_roster_rejected']
    return {'native_import_checked_against_source_solid':models,'native_connection_records':peers,
            'scope':'Transfer bench and two loopback clients only; not the live Relay scene, human play, export or 20-player tests.'}
if __name__=='__main__': print(json.dumps(main(sys.argv[1:]),sort_keys=True,indent=2))
