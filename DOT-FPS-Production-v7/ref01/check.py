"""Offline planning aid. Python 3.9+. No network, downloads, file writes or external dispatch."""
import argparse, itertools, json, sys, math
from pathlib import Path
from graphlib import TopologicalSorter
ROOT=Path(__file__).resolve().parent
def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))
def must(ok,why):
    if not ok: raise ValueError(why)
def index(items):
    ids=[x['id'] for x in items]
    must(len(ids)==len(set(ids)) and all(ids),'Missing or duplicate ID')
    return {x['id']:x for x in items}
def checkdag(edges):
    for key,values in edges.items():
        must(set(values)<=edges.keys(),f'Unresolved edge at {key}')
    return tuple(TopologicalSorter(edges).static_order())
def workflow(graph,routes):
    must(routes and set(routes)<=graph['routes'].keys(),'Unknown route')
    enabled=set(graph['common_phases'])
    for r in routes: enabled.update(graph['routes'][r])
    tasks=index([n for n in graph['nodes'] if n['phase'] in enabled])
    edges={i:set(t['requires']) for i,t in tasks.items()}
    for r in routes: edges['N01'].update(graph['join_at_N01'][r])
    if 'survey' in routes:
        for t,req in graph['when_survey'].items(): edges[t].update(req)
    order=checkdag(edges)
    needed={'P08'}
    for i in reversed(order):
        if i in needed: needed.update(edges[i])
    must(needed==tasks.keys(),'Orphan tasks')
    return tasks,edges
def ready(graph,routes,state):
    tasks,edges=workflow(graph,routes)
    done=state.get('accepted',{})
    must(set(done)<=tasks.keys(),'Task outside selected routes')
    for i,receipt in done.items():
        must(edges[i]<=done.keys(),f'Missing prerequisite receipt for {i}')
        must(all(receipt.get(k) for k in ['reviewer','artifact','revision']),f'Incomplete receipt for {i}')
        if tasks[i]['actor']=='H': must(receipt.get('human') is True,'Missing human receipt at '+i)
    return [t for i,t in tasks.items() if i not in done and edges[i]<=done.keys()]
def audit(data,hold=()):
    ss=index(data['sources']);qs=index(data['questions']);index(data['consumers']);es=index(data['observations'])
    must(set(hold)<=ss.keys(),'Unknown hold ID')
    parents={i:s['parents'] for i,s in ss.items()}
    order=checkdag(parents)
    reasons={};roots={};actions={};synthetic={}
    for i in order:
        s=ss[i]; ps=parents[i]
        must(all(s.get(k) for k in ('origin_group','locator','url','terms','medium','credit','revision','boundary')),i+' missing source fields')
        must(s['status'] in ('active','held','superseded'),'Unknown status at '+i)
        roots[i]=set().union(*(roots[p] for p in ps)) if ps else {s['origin_group']}
        actions[i]=set(s['actions'])
        for p in ps: actions[i]&=actions[p]
        synthetic[i]=s['medium'] in ('render_preview','generated_study') or any(synthetic[p] for p in ps)
        reasons[i]=[]
        if i in hold or s['status']!='active': reasons[i].append('source on hold')
        if any(reasons[p] or s.get('parent_revisions',{}).get(p)!=ss[p]['revision'] for p in ps):
            reasons[i].append('parent held or changed')
    results={}
    for k,q in qs.items():
        must(isinstance(q['min_origins'],int) and q['min_origins']>=1 and q['accepts'] and q['action'],'Invalid threshold '+k)
        results[k]={'eligible':[],'reasons':{},'groups':set(),'approved':set()}
    for i,e in es.items():
        k=e['question'];q=qs[k];s=ss[e['source']];sid=s['id'];r=results[k];why=list(reasons[sid])
        must(e['review'] in ('pending','accepted','rejected','disputed'),'Bad review '+i)
        must(e['region'] and e['statement'] and e['limit'],'Incomplete observation '+i)
        if e['source_revision']!=s['revision']: why.append('revision changed')
        if e['kind'] not in q['accepts']: why.append('wrong evidence type')
        if q['action'] not in actions[sid]: why.append('action outside recorded scope')
        if e['review'] in ('disputed','rejected'): why.append(e['review'])
        physical=k.startswith(("SITE.","JOIN.","KIT.")) or k.endswith(('.FORM','.RESPONSE','.CONTEXT','.LOBE','.STACK','.CHANGE'))
        if physical and synthetic[sid]:why.append('physical evidence cannot descend from a generated study')
        if k.startswith("KIT."):
            if not all(isinstance(e.get(t),str) and e[t].strip() for t in ("kit_id","run_id","module","neighbour","datum","control_id","state_id","attribution")):why.append("missing module evidence")
            if e.get("module")==e.get("neighbour") or e.get("control_id")==e.get("state_id"):why.append("unresolved adjacency")
            if e.get("attribution") not in ("observed","specified","measured","documented_absence"):why.append("unresolved module attribution")
        if k.startswith("JOIN."):
            if not all(isinstance(e.get(t),str) and e[t].strip() for t in ("assembly_id","host","guest","section_id","orientation","control_id","state_id","attribution")):why.append("missing interface witness")
            if e.get("host")==e.get("guest") or e.get("control_id")==e.get("state_id"):why.append("ambiguous interface witness")
            if e.get("attribution") not in ("observed","specified","measured","documented_absence"):why.append("unresolved section attribution")
        if k.startswith("SITE."):
            if not all(isinstance(e.get(t),str) and e[t].strip() for t in ("site_id","anchor","control_id","state_id","attribution","axis","order_basis")):why.append("missing spatial or temporal witness")
            if e.get("control_id")==e.get("state_id"):why.append("identical site control and state")
            if e.get("attribution") not in ("observed","specified","measured","documented_absence"):why.append("unresolved site attribution")
        if k.endswith('.LOBE'):
            a=e.get('angles_deg',[])
            if not isinstance(a,list) or not all(type(t) in (int,float) and 0<=t<90 for t in a) or len(set(a))<3 or not e.get('radiometric_scale') or not e.get('light_size'):why.append('missing calibrated angular series')
        if k.endswith('.CHANGE') and not all(e.get(t) for t in ['control_id','state_id','source_or_exclusion']):why.append('missing matched event or explicit absence control')
        if k.endswith('.STACK') and not e.get('section_id'):why.append('missing section')
        if physical and e['kind']=='measured':
            value=e.get('quantity',{}).get('value')
            if type(value) not in (int,float) or not math.isfinite(value):why.append('physical measurement is not finite')
        if e['kind']=='measured':
            m=e.get('quantity',{})
            if not all(m.get(f)!=None and m.get(f)!='' for f in ('value','unit','uncertainty','method','check')) or m.get('uncertainty') in ('unknown','unstated'): why.append('measurement incomplete')
        if e['kind']=='calibrated' and not all(e.get(f) for f in ('chart','profile','illumination','process')): why.append('calibration incomplete')
        if e['kind']=='engine_test' and not all(e.get(f) for f in ('build','test_record','views','result')): why.append('missing test evidence')
        if e['kind']=='inspected_asset' or q['action']!='cite_link':
            if s['medium'] in ('render_preview','generated_study') or not all(s.get(f) for f in ('file_id','digest','rights_record')):why.append('asset file or clearance record missing')
        if s['medium'] in ('render_preview','generated_study') and e['kind'] in ('calibrated','measured','observed_on_site','engine_test'):why.append('invalid medium')
        if len(roots[sid])>1:why.append('split mixed evidence into primary observations')
        if why:r['reasons'][i]=why
        else:
            r['eligible'].append(i);r['groups'].update(roots[sid])
            if e['review']=='accepted' and e.get('reviewer') and e.get('review_record') and e.get('author') and e['reviewer'].strip() and e['author'].strip() and e['reviewer'].strip().casefold()!=e['author'].strip().casefold() and e.get('reviewed_brief_revision')==data['revision']:
                r['approved'].update(roots[sid])
    for k,r in results.items():
        q=qs[k];limit=q['min_origins']
        conflict=any(e['question']==k and e['review']=='disputed' for e in es.values())
        r['status']=('CONFLICT' if conflict else 'GAP' if len(r['groups'])<limit else 'REVIEW' if len(r['approved'])<limit else 'SUPPORTED')
        r['groups']=sorted(r['groups']);r['approved']=sorted(r['approved'])
        r['next']=q['follow_up'] if r['status']=='GAP' else {'REVIEW':'Independent review','CONFLICT':'Resolve conflict','SUPPORTED':'Submit to the release owner'}[r['status']]
    consumers={}
    for c in data['consumers']:
        must(c['requires'],'Empty requirements')
        consumers[c['id']]=[k for k in c['requires'] if results[k]['status']!='SUPPORTED']
    return results,consumers
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalog',default=ROOT/'depot.json')
    p.add_argument('--routes',default='desk',help='comma-separated subset of reuse,desk,field,survey,time')
    p.add_argument('--state',help='JSON file of accepted checkpoint receipts')
    p.add_argument('--hold',default='',help='comma-separated source IDs to withhold for this run')
    p.add_argument('--find',help='match a tag or substring in the source inventory')
    p.add_argument('--json',action='store_true')
    a=p.parse_args();g=read(ROOT/'hierarchy.json');data=read(a.catalog)
    routes=a.routes.split(',');state=read(a.state) if a.state else {}
    tasks,edges=workflow(g,routes);frontier=ready(g,routes,state)
    rows,consumers=audit(data,[i for i in a.hold.split(',') if i])
    matches=[s['id'] for s in data['sources'] if a.find and a.find.casefold() in json.dumps(s,ensure_ascii=False).casefold()]
    if a.json:
        print(json.dumps(dict(tasks=len(tasks),ready=frontier,questions=rows,blocked_by=consumers,matches=matches,requires={i:sorted(e) for i,e in edges.items()}),indent=2,ensure_ascii=False))
        return
    print('Planning checkpoints:',len(tasks),' | Eligible to schedule (before workspace reservations):')
    for t in frontier: print(t['id'],t['title'],'—',g['roles'][t['actor']])
    print('Separate evidence audit |',data['brief'],'| no publication performed')
    for i,r in rows.items():
        print(i,r['status'],','.join(r['eligible']) or '—','|',r['next'])
        for e,x in r['reasons'].items():print('   ',e,', '.join(x))
    for name,gaps in consumers.items(): print(name,'| waiting on',','.join(gaps) or 'release decision')
    if a.find:print('Matches (all source statuses):',', '.join(matches) or 'none')
if __name__=='__main__':
    try:main()
    except (KeyError, ValueError, TypeError, OSError) as err:
        sys.exit('Invalid planning data: '+str(err))
