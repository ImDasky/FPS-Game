"""03.4 pilot dependencies and receipt checks. The numerical example remains outside the approvals."""
from pathlib import Path
import json,numpy as np
from quality import require,num,digest
from response.bridge import frame_change
from .audit import intervals,verify_probes
from .model import base,read
P=Path(__file__).resolve().parent
questions=['JOIN.'+n for n in ['SECTION','BOND','TURN','FOOT','SEAL','STUD','DRAIN','SERVICE']]
def hierarchy():
    stages={};cards={}
    for s in (P/'steps.txt').read_text('utf8').splitlines():
        if s.startswith('@'):
            k,l,n,d,f,h,bad=s[1:].split('|');require(k not in stages,'Duplicate junction stage')
            stages[k]=dict(lane=l,name=n,deps=d.split(),files=f,human=h=='H',reject=bad,cards=[])
        elif s:
            title,job,evidence=s.split('|');seq=stages[k]['cards']
            cid=f'03.4/{k}/{len(seq)+1:02d}'
            cards[cid]=dict(id=cid,title=title,procedure=job,evidence=evidence);seq.append(cid)
    return stages,cards
def extend(rows,project,add):
    stages,_=hierarchy()
    require({'brick','metal','concrete','rubber','polymer'}<=set(project['site_families']),'Gate-03 needs five receiving stocks')
    for k,t in stages.items():
        deps=['gate.j_'+s if s in stages else s for s in t['deps']]
        key='gate.j_'+k
        add(key,'03.4 • '+t['name'],t['lane'],deps,t['name']+'. Work only on the named interface. Retain the approved aperture. Record physical evidence and a deliberately failed control.',t['files'],t['reject'],cards=t['cards'],human=t['human'],questions=questions if k=='brief' else [])
        rows[key].update(discipline='Assembly',joint=dict(bay='GATE-03',units='mm',clear=base()['clear_mm'],parent='tools/example/geometry.json'))
    rows['gate.j_survey']['acquire_for']={'gate.j_brief':questions}
    for task,stage in [('K05','decision'),('site.h_hosts','decision'),('site.h_water','route'),('site.h_play','receiver'),('S06','reuse')]:
        rows[task]['requires'].append('gate.j_'+stage)
def datum(c):
    b=base()
    require(c['bay']==b['bay'] and c['clear']==b['clear_mm'] and c['depth']==b['proxy_y_mm'] and c['units']=='mm' and c['up']=='+Z' and c['out']=='-Y','Changed aperture or coordinate basis')
    require(c['baseline_sha256']==digest(P.parent/'tools/example/geometry.json'),'Changed bay source')
    for k in ['contact_mm','seam_mm','trace_mm','gpu_ms','resident_mib']:
        require(num(c[k]) and c[k]>=0,'Missing fit or cost limit')
    return c
def cuts(c,d):
    x,y,z=d['clear']
    require(set(c)=={'L','R','H','rough'},'Incomplete cut')
    sol=[]
    for k,v,sign in [('L',x,-1),('R',y,1),('H',z,1)]:
        w,g=c[k];require(num(w) and num(g) and w>0 and g>0,'Invalid reserve')
        sol.append(v+sign*(w+g))
    require(sol==c['rough'] and 0<sol[0]<x<y<sol[1]<4800 and z<sol[2]<3400,'Wrong rough opening')
def seam(p,limit):
    with np.load(p,allow_pickle=False) as load:
        require(set(load.files)=={'a','b','axis_a','axis_b','stations'},'Incomplete pairing')
        a,b,u,v,s=(load[k] for k in ['a','b','axis_a','axis_b','stations'])
    require(a.shape==b.shape and a.ndim==2 and a.shape[1]==3 and len(a)>=3 and s.shape==(len(a),),'Edge shape')
    require(all(t.dtype.kind=='f' and np.isfinite(t).all() for t in [a,b,u,v,s]),'Invalid samples')
    require((np.diff(s)>0).all() and (np.diff(a[:,2])>0).all() and (np.diff(b[:,2])>0).all(),'Unordered edge')
    require(np.linalg.norm(a-b,axis=1).max()<=limit,'Open seam')
    require(u.shape==v.shape==(3,) and abs(np.linalg.norm(u)-1)<1e-5 and abs(np.linalg.norm(v)-1)<1e-5 and np.cross(u,v)[2]>.99999,'Wrong turn hand')
def fittings(items,limit):
    require(len(items)>=2 and len(set(p['id'] for p in items))==len(items),'Missing or duplicate fixing')
    for p in items:
        require(p['id'] and p['host'] and all(num(p[k]) for k in ('seat_mm','back_mm','margin_mm','radius_mm')),'Invalid seat')
        require(abs(p['seat_mm']-p['back_mm'])<=limit and p['margin_mm']>=p['radius_mm']>0,'Unsupported washer')
def drainage(v):
    require(set(v)=={'normal','short','long','swap','sealed'} and v['sealed']==[],'Required source controls')
    a,b,c,d=[v[k] for k in ('normal','short','long','swap')]
    for control in (a,b,c,d):
        require(len(control)==1 and num(control[0]['drop']) and control[0]['drop']>0,'Invalid drop')
        require(all(len(control[0][k])==3 and all(num(x) for x in control[0][k]) for k in ['hit','foot']),'Invalid landing')
    require([y[0]['receiver'] for y in (a,b,c,d)]==['sill','apron','sill','sill'],'Wrong receiver')
    require(a[0]['source']==b[0]['source']==c[0]['source']!=d[0]['source'] and a[0]['hit'][0]!=d[0]['hit'][0] and c[0]['foot'][1]<a[0]['foot'][1],'Emitter did not move')
def cooked(v,c,manifest,build):
    require(v['build']==build['build'] and v['platform']==build['platform'] and v['artifact_sha256']==digest(manifest),'Wrong cooked build')
    for k in ('gpu_ms','resident_mib','trace_mm'):
        require(num(v[k]) and 0<=v[k]<=c[k],'Cooked budget exceeded')
    expected={(direction,mode) for direction in ('entry','exit') for mode in ('walk','crouch','sprint','camera','shot')}
    for row in v['trials']:
        key=row['direction'],row['mode']
        require(key in expected and row['matches'] is True and row['client_parity'] is True and row['capture_id'],'Missing parity')
        expected.remove(key)
    require(not expected,'Incomplete traversal')
def validate(row,files,paths):
    k=row['id'].split('gate.j_')[-1]
    def prior(stage,slot):return paths['gate.j_'+stage][slot]
    if k in ('survey','brief'):return
    if k=='datum':datum(read(files['datum']));return
    d=datum(read(prior('datum','datum')))
    if k=='cut':cuts(read(files['cut']),d)
    if k=='turn':seam(files['edge'],d['seam_mm'])
    if k=='fasten':fittings(read(files['fixings']),d['contact_mm'])
    if k=='route':drainage(read(files['paths']))
    if k=='tolerance':
        e=read(files['envelope']);cut=read(prior('cut','cut'))
        require(set(e)=={'L','R','H'} and all([e[i]['liner'],e[i]['gap']]==cut[i] for i in e),'Unbound tolerance')
        require(read(files['sweep'])=={i:intervals(v) for i,v in e.items()},'Wrong sweep')
    if k=='inspect':frame_change(files['clay'],files['finished'])
    if k=='query':verify_probes(read(files['rays']))
    if k=='reopen':
        t=read(files['readback'])
        require(t['source']==digest(files['source']) and t['construction']==digest(prior('assemble','model')),'Stale assembly')
        require(t['probes']==read(prior('query','rays')),'Readback differs')
        require(len(t['edge_errors_mm'])>=3 and all(num(v) and 0<=v<=d['seam_mm'] for v in t['edge_errors_mm']),'Reopened seam')
    if k=='receiver':cooked(read(files['runtime']),d,prior('reopen','source'),read(paths['site.h_cook']['runtime']))
