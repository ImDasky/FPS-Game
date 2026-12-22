"""Read-only branch 02 planner. No dispatch, purchase, capture, content ingest or publication."""
import argparse, json, hashlib, sys
from pathlib import Path
from graphlib import TopologicalSorter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ref01.check import audit,read,must,index
HOME=Path(__file__).resolve().parent
def graph(selected):
    g=read(HOME/'hierarchy.json');phase=g['phases']
    allsets=set(phase)-{'00','12'}
    wanted=set(selected)
    must(wanted and wanted<=allsets,'Choose a family in 01 to 11')
    while True:
        new=wanted|{par for k in wanted for par in phase[k]['parents']}
        if new==wanted:break
        wanted=new
    tasks={};edges={}
    for fam in sorted(wanted):
        prev=None
        for route in ('00',fam,'12'):
            for pos,row in enumerate(phase[route]['tasks']):
                key=fam+'/'+row['id']
                tasks[key]={**row,'instance':key,'family':fam}
                deps=[prev] if prev else []
                if route==fam:
                    deps += [p+'/02.12.06' for p,number in phase[fam].get('joins_at_step',{}).items() if pos+1==number]
                if row['id']=='02.12.13':
                    deps += [p+'/02.12.13' for p in phase[fam]['parents']]
                edges[key]=deps
                prev=key
    order=list(TopologicalSorter(edges).static_order())
    must(set(order)==tasks.keys(),'Unresolved task reference')
    return g,tasks,edges,order
def fingerprint(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def evaluate(chosen,catalog=None,state=None,hold=()):
    g,tasks,edges,order=graph(chosen)
    core=read(HOME.parent/'ref01/depot.json') if catalog is None else catalog
    book=json.loads(json.dumps(core))
    extra=read(HOME/'reference_requests.json')
    existing=index(book['questions'])
    book['questions'] += [q for q in extra if q['id'] not in existing]
    questions=index(book['questions']);sources=index(book['sources'])
    report,_=audit(book,hold)
    state=state or {}
    done=state.get('receipts',{});releases=state.get('reference_releases',{})
    fams=sorted({r['family'] for r in tasks.values()})
    must(set(done)<=tasks.keys(),'Out-of-scope receipt, supply a matching family set')
    review={};requests={};accepted={};blocked={};ready=[];running=set()
    for fam in fams:
        policy=g['phases'][fam]
        req=list(policy['questions'])+list(state.get('extra_questions',{}).get(fam,[]))
        must(set(req)<=questions.keys(),'Missing question definitions')
        seen=set()
        def walk(i):
            if i in seen:return
            seen.add(i)
            for p in sources[i]['parents']:walk(p)
        obs=[e for e in book['observations'] if e['question'] in req]
        for e in obs:walk(e['source'])
        pin=fingerprint([book['brief'],book['revision'],fam,[(questions[k],report[k]) for k in req],obs,[sources[i] for i in sorted(seen)]])
        gaps=[k for k in req if report[k]['status']!='SUPPORTED']
        for k in gaps:
            requests.setdefault(k,dict(question=questions[k]['decision'],status=report[k]['status'],next=report[k]['next'],obtain=questions[k]['follow_up'],families=[]))['families'].append(fam)
        receipt=releases.get(fam,{})
        allowed=not gaps and receipt.get('reference_pin')==pin and all(receipt.get(k) for k in ('record','reviewer','scope')) and receipt.get('human') is True
        review[fam]={'reference_pin':pin,'needs':gaps,'reference_release_current':allowed,'parents':policy['parents']}
    for key in order:
        t=tasks[key];fam=t['family']
        needs=[x for x in edges[key] if x not in accepted]
        if needs:
            if key in done: blocked[key]='Prior checkpoint changed or missing'
            continue
        pin=fingerprint([g['revision'],t,review[fam] if t['id']!='02.00.01' else None,[accepted[k] for k in edges[key]],releases.get(fam) if '.00.' not in t['id'] else None])
        if '.00.' not in t['id'] and not review[fam]['reference_release_current']:
            blocked[key]='Unresolved evidence or missing current REF01 release'
            continue
        r=done.get(key)
        if r is not None:
            valid=all(r.get(x) for x in ('artifact','revision','author','reviewer','decision_record')) and r['author']!=r['reviewer'] and r.get('input_pin')==pin and r.get('accepted') is True
            if t['actor']=='H':valid=valid and r.get('human') is True
            if valid:
                accepted[key]=fingerprint(r)
                continue
            blocked[key]='Stale or incomplete receipt. Recheck affected work.'
        if t['actor'] not in running:
            ready.append({**t,'input_pin':pin})
            running.add(t['actor'])
    return dict(brief=book['brief'],families=review,workers='At most one suggested operation per role. DOT and humans are outside the six workers.',required_instances=len(tasks),eligible_batch=ready,held=blocked,accepted=len(accepted),return_to_REF01=requests,requires=edges,scope='Production planning only. Synthetic studies do not qualify as receipts.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--families',default='07',help='Comma-separated 01 to 11 or all')
    p.add_argument('--catalog',type=Path,default=HOME.parent/'ref01/depot.json')
    p.add_argument('--state',type=Path)
    p.add_argument('--hold',default='')
    p.add_argument('--json',action='store_true')
    p.add_argument('--intake',action='store_true',help='Print a merged working copy of the branch 01 register for follow-up capture')
    a=p.parse_args()
    try:
        c=read(a.catalog)
        if a.intake:
            ids=index(c['questions'])
            c['questions'] += [q for q in read(HOME/'reference_requests.json') if q['id'] not in ids]
            print(json.dumps(c,indent=2,ensure_ascii=False))
        else:
            selected=[f'{i:02d}' for i in range(1,12)] if a.families=='all' else a.families.split(',')
            r=evaluate(selected,c,read(a.state) if a.state else {},[x for x in a.hold.split(',') if x])
            if a.json:print(json.dumps(r,indent=2,ensure_ascii=False))
            else:
                print('Scope',r['brief'],'|',r['required_instances'],'checkpoint instances |',r['accepted'],'accepted')
                for k,v in r['families'].items():print(k,'current release:',v['reference_release_current'],'| pending',','.join(v['needs']) or 'none')
                for x in r['eligible_batch']:print('Next',x['instance'],x['actor'],x['name'])
                for i,q in r['return_to_REF01'].items():print(i,q['status'],q['next'])
                for i,b in r['held'].items():print(i,b)
    except (KeyError,ValueError,TypeError,OSError) as err:sys.exit('Invalid planning data: '+str(err))
