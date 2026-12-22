"""Site-level checks shared across families. Human art and game approvals remain external."""
from pathlib import Path
import json,numpy as np
from quality import require,num,digest,repetition
from response.bridge import load,frame_change
from .transport import stitch
P=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text('utf8'))
def hierarchy():
    stages={};cards={};families={}
    for line in (P/'steps.txt').read_text('utf8').splitlines():
        if line.startswith('@'):
            k,lane,name,deps,proof,human,bad,questions=line[1:].split('|')
            stages[k]=dict(lane=lane,name=name,deps=deps.split(),files=proof,human=human=='H',reject=bad,questions=questions.split(),cards=[])
        elif line:
            title,procedure,evidence=line.split('|')
            seq=stages[k]['cards'];cid='03.3/'+k+'/'+str(len(seq)+1).zfill(2)
            cards[cid]=dict(id=cid,title=title,procedure=procedure,evidence=evidence);seq.append(cid)
    for line in (P/'families.txt').read_text('utf8').splitlines():
        f,lot,flow,change,reject=line.split('|')
        families[f]=dict(lot=lot,flow=flow,change=change,reject=reject)
    return stages,cards,families
def extend(rows,project,add):
    stages,cards,stocks=hierarchy()
    fs=project['site_families']
    require(fs and len(set(fs))==len(fs) and set(fs)<=project['bindings'].keys() and set(fs)<=stocks.keys(),'Missing site family binding')
    rules={f:stocks[f] for f in fs}
    for k,t in stages.items():
        key='site.h_'+k
        deps=['site.h_'+v if v in stages else v for v in t['deps']]
        if k=='hosts':deps.extend(f+'.decision' for f in fs)
        add(key,'03.3 • '+t['name'],t['lane'],deps,t['name']+'. Use the registered assembly, one named cause and a matched control. Record explicit absence when inapplicable.',
            t['files'],t['reject'],questions=t['questions'],cards=t['cards'].copy(),human=t['human'])
        rows[key].update(site_rules=rules,discipline='Assembly')
    rows['site.h_brief']['acquire_for']={'site.h_sources':stages['sources']['questions']}
    for k,dep in [('K06','review'),('S01','play'),('S06','reuse')]:rows[k]['requires'].append('site.h_'+dep)
def strings(d,keys):
    require(all(isinstance(d[k],str) and d[k].strip() for k in keys),'Absent identity')
def limits(c):
    strings(c,['site','tier','platform','renderer','camera','baseline','axes'])
    require(c['units']=='mm','Wrong basis')
    for k in ['gpu_ms','resident_mib','shimmer','seam','readback_abs']:
        require(num(c[k]) and c[k]>=0,'Invalid limit '+k)
    require(max(c[k] for k in ['seam','readback_abs'])<1,'Unbounded signal error')
    return c
def records(items):
    require(isinstance(items,list) and items,'Missing records')
    d={}
    for it in items:
        strings(it,['id']);require(it['id'] not in d,'Duplicate identity');d[it['id']]=it
    return d
def hosts(table,fs):
    h=records(table)
    require(set(fs)=={r['family'] for r in table},'Wrong stocks')
    for k,v in h.items():
        strings(v,['frame','family'])
        require(type(v['born']) is int and (v['end'] is None or type(v['end']) is int and v['end']>v['born']),'Invalid lifetime')
        require(isinstance(v['ports'],dict) and v['ports'].keys()<=h.keys() and k not in v['ports'],'Unknown port')
        require(set(v['ports'].values())<={'contact','fall','continuous','sealed'},'Unknown connection')
    return h
def ledger(events,h):
    rows=records(events);seen=set();prev=-1
    for k,e in rows.items():
        strings(e,['kind','owner','persistence'])
        t=e['tick'];require(type(t) is int and t>prev,'Ambiguous event order');prev=t
        require(e['persistence'] in ('active','persistent','reset','absence'),'Unknown history type')
        require(isinstance(e['parents'],list) and set(e['parents'])<=seen,'Missing or later cause')
        a=e['owner'];b=e['receiver']
        for f in (a,b):
            require(f in h and h[f]['born']<=t and (h[f]['end'] is None or t<h[f]['end']),'Host outside lifetime')
        if a!=b:require(h[a]['ports'].get(b) in ('continuous','fall','contact'),'Sealed or unregistered transfer')
        if e['kind'] in ('residue','fragment','transfer','reset'):require(e['parents'],'Orphan effect')
        seen.add(k)
    return rows

def replay(a):
    # Dedicated challenge patch with an active path, a replacement and an unaffected witness.
    masks=['reset','protected','eligible','edit']
    fields=['prior','memory','off','pulse','dry','rebuild','original','changed']
    require(set(a)==set(fields+masks),'Missing replay plane')
    shape=a['prior'].shape
    require(len(shape)==2 and min(shape)>1 and all(v.shape==shape for v in a.values()),'Misregistered history')
    for k in masks:require(a[k].dtype.kind=='b' and a[k].any() and (~a[k]).any(),'Missing control '+k)
    for k in fields:
        v=a[k];require(v.dtype.kind=='f' and np.isfinite(v).all() and v.min()>=0 and v.max()<=1,'Signal outside unit interval')
    r=a['reset'];p=a['protected'];w=a['pulse']
    require(a['prior'][r].any() and not a['memory'][r].any(),'Inherited residue on replacement')
    require(np.array_equal(a['memory'][~r],a['prior'][~r]) and a['memory'].any(),'Lost unrelated history')
    require(not a['off'].any() and not a['dry'].any() and w[r].any() and w[~r].any(),'Missing active or absent control')
    require(not w[p|~a['eligible']].any(),'Forbidden delivery')
    require(np.array_equal(w,a['rebuild']),'Replay drift')
    delta=a['original']!=a['changed']
    require(delta.any() and not delta[p|~a['edit']].any(),'Nonlocal or empty edit')

def borders(grids):
    require(set(grids)=={'truth','a','b','c','d'},'Missing page')
    for v in grids.values():require(v.ndim==2 and np.isfinite(v).all() and v.dtype.kind=='f' and min(v.shape)>=2,'Invalid scalar grid')
    a=grids['truth'];require(a.min()>=0 and a.max()<=1 and np.ptp(a)>0,'Empty or invalid witness')
    require(grids['a'][:,-1].any() and grids['a'][-1].any(),'Inactive cut')
    return stitch([grids[k] for k in 'abcd'],a)
def receiver(record,c,readback,grids):
    strings(record,['build'])
    for k in ['platform','renderer','tier','site']:require(record[k]==c[k],'Wrong consumer '+k)
    require(record['grids_sha256']==digest(grids) and record['readback_sha256']==digest(readback),'Wrong build evidence')
    master=borders(load(grids));r=load(readback)
    require(set(r)=={'decoded'} and r['decoded'].shape==master.shape and r['decoded'].dtype.kind=='f','Wrong readback')
    require(np.max(np.abs(r['decoded']-master))<=c['readback_abs'],'Stale or mismatched signal')
    for k in ['gpu_ms','resident_mib','shimmer','seam']:
        require(num(record[k]) and 0<=record[k]<=c[k],'Budget exceeded '+k)
    require(record['collision_equal'] is True and record['sightlines_equal'] is True and record['clients_match'] is True,'Gameplay mismatch')
def validate(row,files,paths):
    k=row['id'].split('h_')[-1]
    def prior(stage,slot):return paths['site.h_'+stage][slot]
    if k=='contract':limits(read(files['contract']))
    if k=='hosts':hosts(read(files['hosts']),row['site_rules'])
    if k=='ledger':ledger(read(files['ledger']),hosts(read(prior('hosts','hosts')),row['site_rules']))
    if k=='water':
        z=read(files['balance']);names=['input','retained','drained','outlet']
        require(all(num(z[n]) and z[n]>=0 for n in names) and z['input']>0 and abs(z['input']-sum(z[n] for n in names[1:]))<=1e-6*z['input'],'Unbalanced positive control')
    if k=='replay':
        tr=read(files['trace'])
        require(tr['event_ids']==[e['id'] for e in read(prior('ledger','ledger'))] and tr['ledger_sha256']==digest(prior('ledger','ledger')) and tr['controls_sha256']==digest(files['controls']),'Wrong chronology')
        replay(load(files['controls']))
    if k=='partition':borders(load(files['grids']))
    if k=='repeat':repetition(read(files['repeat']))
    if k=='cook':receiver(read(files['runtime']),read(prior('contract','contract')),files['readback'],prior('partition','grids'))
    if k=='reuse':
        d=read(files['reuse']);strings(d,['first','second'])
        require(d['first']==read(prior('contract','contract'))['site'] and d['first']!=d['second'] and d['unchanged'] is True,'Reuse not independent')
        repetition(d)
