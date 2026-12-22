"""Read-only DOT work order planner. No dispatch, approval or publication."""
from pathlib import Path
from graphlib import TopologicalSorter
import sys,json,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'primitives'))
from plan import evaluate,read,fingerprint,must
from ref01.check import audit
def resolve(targets):
    graph=read(HERE/'hierarchy.json')
    table=graph['families']
    scope=set(table)-{'00','12','13'}
    wants={'depot':['07','08','09','10'],'all':sorted(scope)}.get(targets,targets.split(','))
    must(wants and set(wants)<=scope,'choose depot, all or comma-separated two-digit producers from 01 through 11')
    selected=set(wants)
    while True:
        larger=selected|{q for k in selected for q in table[k]['parents']}
        if larger==selected:break
        selected=larger
    parents={k:table[k]['parents'] or ['00'] for k in sorted(selected)}
    if '09' in selected:
        parents['09']=parents['09']+sorted(selected&{'06','07','08'})
    ends=selected-{q for v in parents.values() for q in v}
    parents.update({'00':[],'12':sorted(ends),'13':['12']})
    byid={};links={}
    for fam in sorted(parents):
        f=table[fam];previous=[table[k]['steps'][-1]['id'] for k in parents[fam]]
        for row in f['steps']:
            actor=f['owner']
            if fam=='00':actor={'03':'E','04':'E','08':'F'}.get(row['id'][-2:],actor)
            byid[row['id']]=dict(**row,family=fam,actor=actor)
            links[row['id']]=previous
            previous=[row['id']]
    order=list(TopologicalSorter(links).static_order())
    must(set(order)==byid.keys(),'dangling edges')
    families=sorted({p for k in selected for p in table[k]['primitives']})
    return graph,parents,byid,links,order,families
def plan(targets='depot',catalog=None,state02=None,state03=None,hold=(),recipe=None):
    graph,parents,rows,links,order,families=resolve(targets)
    if catalog is None:catalog=read(HERE.parent/'ref01/depot.json')
    state02=state02 or {};state03=state03 or {}
    book=evaluate(families,catalog,state02,hold)
    upstream=book['families'];whole=book['accepted']==book['required_instances']
    # These extra checks are specific to the depot's presentation and in-engine comparison.
    extra={}
    if targets=='depot':
        report,_=audit(catalog,hold)
        extra={k:dict(status=report[k]['status'],next=report[k]['next']) for k in ('Q01','Q02','Q07','Q10')}
    blockers={k:v for k,v in extra.items() if v['status']!='SUPPORTED'}
    # Conservative bundle pin. Production needs a trusted store for receipts and file hashes.
    bundle=fingerprint([graph['revision'],parents,book['brief'],recipe if recipe is not None else read(HERE/'presets/depot.json')])
    upstream_pin=fingerprint([upstream,state02])
    context_pin=fingerprint([catalog,extra]) if extra else None
    done=state03.get('receipts',{})
    must(set(done)<=rows.keys(),'receipt outside current graph')
    complete={};waiting={};ready=[];busy=set()
    for k in order:
        r=rows[k]
        if any(p not in complete for p in links[k]):
            if k in done:waiting[k]='prior receipt changed or missing'
            continue
        if r['family']!='00' and not whole:
            waiting[k]='branch 02 incomplete for selected bundle'
            continue
        if k=='03.13.10' and blockers:
            waiting[k]='open context or in-engine questions'
            continue
        pin=fingerprint([bundle,r,[complete[p] for p in links[k]],upstream_pin if k>='03.00.03' else None,context_pin if k=='03.13.10' else None])
        x=done.get(k)
        if x is not None:
            valid=all(x.get(a) for a in ('author','reviewer','artifact','revision','decision_record')) and x['author']!=x['reviewer'] and x.get('input_pin')==pin and x.get('accepted') is True
            if k=='03.13.10':valid=valid and x.get('human') is True
            if valid:
                complete[k]=fingerprint(x)
                continue
            waiting[k]='incomplete, stale or self-reviewed receipt'
        if r['actor'] not in busy:
            ready.append(dict(**r,input_pin=pin))
            busy.add(r['actor'])
    return dict(targets=targets,brief=book['brief'],bundle_pin=bundle,primitive_families=sorted(upstream),reference_gaps=book['return_to_REF01'],
                context_checks=extra,upstream_required=book['required_instances'],upstream_accepted=book['accepted'],upstream_complete=whole,
                prerequisites=parents,requires=links,work_orders=rows,steps=len(rows),accepted=len(complete),eligible_batch=ready,held=waiting,
                review_complete=len(complete)==len(rows),scope_only=True,can_publish=False,scope='Read-only planning. Reviews and files require external verification. Studies do not satisfy production gates.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--targets',default='depot',help='depot, all, or two-digit producers such as 07,08')
    for q in ['catalog','state02','state03','recipe']:p.add_argument('--'+q,type=Path)
    p.add_argument('--hold',default='')
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:
        result=plan(a.targets,hold=[k for k in a.hold.split(',') if k],**{k:read(getattr(a,k)) for k in ('catalog','state02','state03','recipe') if getattr(a,k)})
        if a.json:print(json.dumps(result,indent=2,ensure_ascii=False))
        else:
            print('03',result['steps'],'checks in',','.join(sorted(result['prerequisites'])))
            print('02',result['upstream_accepted'],'of',result['upstream_required'],'accepted across',','.join(result['primitive_families']))
            for k,v in {**result['reference_gaps'],**result['context_checks']}.items():print(k,v['status'],v['next'])
            for x in result['eligible_batch']:print('Next',x['id'],x['actor'],x['name'])
            for k,v in result['held'].items():print('Held',k,v)
            print(result['scope'])
    except (ValueError,TypeError,KeyError,OSError) as e:sys.exit('Planning failure '+str(e))
