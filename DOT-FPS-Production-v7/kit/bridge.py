"""Bind the pilot kit to DOT. Numeric checks supplement independent review."""
from pathlib import Path
from itertools import product
import numpy as np
from quality import digest,num
from .layout import P,check,read,key,recipe,validate as validate_run,transfer
from .audit import stress,stock,verify,clearance
questions=['KIT.'+n for n in 'RHYTHM MODULE TURN GLAZE STACK STOP WEAR MARK'.split()]
def hierarchy():
    stages={};cards={}
    for line in (P/'steps.txt').read_text('utf8').splitlines():
        if line.startswith('@'):
            k,l,t,d,f,h,r=line[1:].split('|');check(k not in stages,'Duplicate kit stage')
            stages[k]=dict(lane=l,name=t,deps=d.split(),files=f,human=h=='H',reject=r,cards=[])
        elif line:
            title,procedure,evidence=line.split('|')
            seq=stages[k]['cards'];cid=f'03.5/{k}/{len(seq)+1:02d}'
            seq.append(cid);cards[cid]=dict(id=cid,title=title,procedure=procedure,evidence=evidence)
    return stages,cards
def extend(rows,project,add):
    stages,_=hierarchy()
    check('glass' in project['site_families'],'Glazing must join site evidence')
    for k,t in stages.items():
        name='yard.k_'+k
        add(name,'03.5 • '+t['name'],t['lane'],['yard.k_'+v if v in stages else v for v in t['deps']],
            t['name']+'. Issue only one card. Keep first-site edits isolated. Return measured evidence and a separate reject.',
            t['files'],t['reject'],questions=questions if k=='brief' else [],human=t['human'],cards=t['cards'])
        rows[name].update(discipline='Assembly',kit=dict(revision=key(recipe()),units='mm',source='kit/library.json',scope='Freight yard A and B'))
    rows['yard.k_survey']['acquire_for']={'yard.k_brief':questions}
    for dest,k in [('K05','review'),('site.h_play','runtime'),('S06','release')]:rows[dest]['requires'].append('yard.k_'+k)
def contract(d):
    check(d['revision']==key(recipe()) and d['origin']==digest(P.parent/'junction/lab/data/model.json'),'Stale grid or gate')
    check(d['units']=='mm' and d['platform'].strip() and d['grid']==[200,100] and d['players']==20,'Incomplete contract')
    check(all(num(d[n]) and d[n]>0 for n in ['seam_mm','gpu_ms','resident_mib','trace_mm']),'Missing signed budgets')
    return d
def runtime(v,c,source,previous=None):
    check(v['scene_sha256']==digest(source) and v['platform']==c['platform'] and v['build'].strip() and v['players']==c['players'],'Build or load mismatch')
    if previous is not None:check(previous['build']!=v['build'] and previous['scene_sha256']!=v['scene_sha256'],'First build reused')
    for n in ('gpu_ms','resident_mib','trace_mm'):check(num(v[n]) and 0<=v[n]<=c[n],'Cost or trace exceeds contract')
    expected=set(product(('service','freight'),('enter','exit'),('walk','sprint','crouch','camera','shot')))
    for trial in v['trials']:
        q=trial['gate'],trial['direction'],trial['mode']
        check(q in expected and trial['agrees'] is True and trial['capture'].strip(),'Missing or repeated trial');expected.remove(q)
    check(not expected,'Incomplete traversal')
def motif(a,b):
    a,b=(np.asarray(x,'d') for x in (a,b))
    check(a.ndim==2 and a.shape==b.shape and min(a.shape)>=16 and np.isfinite(a).all() and np.isfinite(b).all(),'Invalid crops')
    a=a-a.mean();b=b-b.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    check(den>1e-8,'Flat crop')
    return float((a*b).sum()/den)
def blind(p):
    with np.load(p,allow_pickle=False) as q:
        check(set(q.files)=={'reference','planted','different'},'Missing challenge')
        a,b,c=(q[k] for k in ['reference','planted','different'])
        x,y=motif(a,b),motif(a,c)
        check(x>.98 and y<.8 and not np.array_equal(a,b),'Motif challenge failed')
        return dict(planted=x,other=y)
def validate(row,files,paths):
    k=row['id'].split('yard.k_')[-1]
    def prior(st,name):return paths['yard.k_'+st][name]
    if k in ('survey','brief'):return
    if k=='metrics':contract(read(files['contract']));return
    c=contract(read(prior('metrics','contract')))
    if k=='solve':
        a=read(files['layout']);check(a['layout']=='A','Expected first layout');validate_run(a)
        check(read(files['trials'])==stress(),'Layout sweep incomplete')
    if k=='service':
        v=read(files['sockets']);a=read(prior('solve','layout'))
        check(v=={p['id']:p['outlet'] for p in a['rows']},'Missing or changed attachment')
        for p in a['rows']:clearance(p,v[p['id']])
    if k=='variation':stock(read(prior('solve','layout')),read(files['bank']))
    if k=='repeat':blind(files['crops'])
    if k in ('fit','transfer'):
        second=k=='transfer';a=read(prior('reorder' if second else 'solve','layout'))
        src=files['scene'] if second else prior('merge','scene')
        v=read(files['readback']);check(v['source']==digest(src),'Readback belongs to a different file')
        expected=33
        if not second:
            pilot=read(P.parent/'remediation/records/report.json')
            if v['source']==pilot['scene']:
                check(pilot['packed']==56,'Missing A pack')
                expected=56
        verify(a,v,c['seam_mm'],expected)
        if second:
            check(v['source']!=digest(prior('merge','scene')),'Duplicate scene')
            stock(a,read(prior('variation','bank')))
    if k=='reorder':
        a=read(prior('solve','layout'));b=read(files['layout']);delta=transfer(a,b)
        check(read(files['isolation'])==dict(delta,first_sha256=digest(prior('merge','scene'))),'First site changed')
    if k in ('runtime','second'):
        runtime(read(files['runtime']),c,prior('merge' if k=='runtime' else 'transfer','scene'),None if k=='runtime' else read(prior('runtime','runtime')))
