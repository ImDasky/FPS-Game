"""Integrated local production planner. Python 3.11+. Does not start workers, authenticate or publish."""
from pathlib import Path
from graphlib import TopologicalSorter
import argparse,json,hashlib,zipfile
from quality import require,inspect,comparison,policy,digest,sweep,repetition,capture_files
from response import bridge
from history import bridge as spatial
from junction import bridge as joinery
from kit import bridge as modular
from remediation import bridge as remedy
from ref01.check import audit,workflow
HOME=Path(__file__).resolve().parent
def read(f):return json.loads(Path(f).read_text('utf8'))
def pin(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def order(rows):
    graph={k:r['requires'] for k,r in rows.items()}
    require(all(set(parents)<=rows.keys() for parents in graph.values()),'Unknown dependency')
    return list(TopologicalSorter(graph).static_order())
def closure(ids,table):
    wanted=set(ids)
    while True:
        prev=len(wanted);wanted.update([p for k in sorted(wanted) for p in table[k]['parents']])
        if prev==len(wanted):return list(TopologicalSorter({k:table[k]['parents'] for k in sorted(wanted)}).static_order())
def make_graph(target,project=None):
    materials=read(HOME/'materials.json')
    project=project if project is not None else read(HOME/'pilot.json')
    pil=target in ('pilot','all')
    selected=list(materials) if target=='all' else list(project['bindings']) if pil else target.split(',')
    require(len(selected)==len(set(selected)) and set(selected)<=materials.keys() and selected,'Unregistered family in request')
    if pil:require('brick' in project['bindings'],'The depot pilot uses the brick branch. Use a material target for independent work.')
    rows={}
    def add(k,name,who,deps,job,proof,challenge,*,family=None,questions=(),human=False,cards=None):
        require(k not in rows,'Duplicate task')
        rows[k]=dict(id=k,title=name,actor=who,requires=list(dict.fromkeys(deps)),procedure=job,files=proof.split(),challenge=challenge,
                     family=family,questions=list(questions),human=human,cards=cards or [],scope='evidence/'+k+'/')
    if pil:
        who={'Lead':'DOT','Review':'F','Net':'B','Play':'A','QA':'F','World':'C','Art':'D','Sound':'D','Tools':'E'}
        for t in project['tasks']:
            add(t['id'],t['title'],who[t['specialty']],t['requires'],t['acceptance']+' Return '+t['evidence']+'.','baseline candidate counterexample receiving_test',t['challenge'],human=t['review']=='human')
            rows[t['id']]['discipline']=t['specialty']
        for k,deps in {'F08':['F06'],'B03':['F08'],'B04':['brick.form'],'B06':['brick.form'],'B07':['brick.form'],'B08':['brick.finish'],'B09':['brick.transfer'],'B10':['brick.cook'],'B11':['brick.repeat'],'S06':['S03','S04']}.items():
            rows[k]['requires']+=deps
    prim=read(HOME/'primitives/hierarchy.json')['phases']
    tools=read(HOME/'tools/hierarchy.json')['families']
    ref=read(HOME/'ref01/hierarchy.json')
    for f in selected:
        routes=project.get('reference_routes',{}).get(f,['reuse','desk'])
        intake,edges=workflow(ref,routes)
        frontier=[i for i in TopologicalSorter({k:sorted(v) for k,v in edges.items()}).static_order() if intake[i]['phase']!='10']
        mat=materials[f];a=mat['operations'];bp=pil and f=='brick'
        pr=closure(mat['primitives'],prim)
        tc=closure(mat['tools'],tools)
        def node(k,n,w,deps,op,proof,fail,**kw):
            add(f+'.'+k,n,w,[f+'.'+p if p.islower() else p for p in deps],op,proof,fail,family=f,**kw)
        asks=[f+'.FORM',f+'.CONTEXT',f+'.RESPONSE']
        if f=='brick':asks+=['Q04','Q06','R01','R02','R03','R04','R05','R07','R10']
        node('intake','01 • Collect reference and control','E',['F05','F06'] if pil else [],a[0],'inventory control target','Missing units, view, permissions or held-out example.',cards=['01/'+i for i in frontier])
        rows[f+'.intake']['routes']=routes
        node('basis','01 • Approve the measurable brief','F',['intake']+(['B01'] if bp else []),'Record world axes, units, witness zones, error limits, scope, platform and measurement method before authoring. '+a[10],'limits release reference_review','An attractive oblique photograph cannot supply a cross-section.',questions=asks,human=True,cards=['01/P0'+str(i) for i in range(1,6)])
        rows[f+'.intake']['reading']=[mat['source'],mat['url']]
        rows[f+'.basis']['intent']=mat['intent']
        rows[f+'.basis']['material']=mat['name']
        if bp:
            rows['B02']['requires'].append('brick.basis')
            rows['B04']['questions'].append('R06')
            rows['B06']['questions'].append('Q07')
        node('parts','02 • Retrieve or manufacture primitives','B',['basis'],a[1],'source neutral_control section','A preview without reusable dimensions or a flat surrogate for a physical feature.',
             cards=['02/'+k+'/'+t['id'] for k in pr for phase in ['00',k,'12'] for t in prim[phase]['tasks']]+['03/'+t['id'] for k in ['00']+tc if k in ('00','01') for t in tools[k]['steps']])
        node('profile','03 • Build one physical profile','C',['parts']+(['B02'] if bp else []),a[2],'curves profile scale','A plane tilted to fake variation or displaced precision lands.',cards=['03/'+t['id'] for k in tc for t in tools[k]['steps'] if k in ['03','04']])
        node('placement','03 • Place features and freeze axes','A',['parts'],a[3],'axes hosts edits','A seed change moves a pinned feature or one edit changes unrelated IDs.',cards=['03/'+t['id'] for k in tc if k in ['02','05'] for t in tools[k]['steps']])
        node('joint','03.1 • Construct boundaries','C',['profile','placement'],a[4],'section return_view fit','Check a cross-section and its return. Reject contact painted in color.',cards=['03/'+t['id'] for k in tc if k in ['10','11'] for t in tools[k]['steps']])
        node('history','03.1 • Apply use and damage history','D',['joint'],a[5],'intact changed event_table','An effect is applied to every edge or crosses an exclusion.',cards=['03/'+t['id'] for k in tc if k in ['07','08'] for t in tools[k]['steps']])
        if bp:rows['B03']['requires'].append('brick.history')
        special={'optical':' grid transmission','deforming':' rest_pose extreme_pose motion','selective':' reflection','directional':' axis_witness'}.get(mat['intent'],'')
        node('form','03.1 • Independent form review','F',['history']+(['B03'] if bp else [])+(['F09'] if pil else []),a[7],'depth left right grazing manifest reject'+special,a[10],human=True)
        node('finish','03.1 • Finish material response','D',['form']+(['B04','B05','B06','B07'] if bp else []),a[6],'maps illumination_off reflected_light','An albedo-only shadow, lost height sign or density change after mips.',cards=['03/'+t['id'] for k in tc if k in ['06','09'] for t in tools[k]['steps']])
        if f=='brick':rows[f+'.finish']['questions'].extend(['R06','Q07'])
        node('transfer','03.1 • Reduce and transfer','E',['finish']+(['B08'] if bp else []),a[8],'reduced_depth exchange sample_sweep corner','Compare aligned points, peak errors, mips and shifted samples independently.',cards=['03/'+t['id'] for t in tools['12']['steps']])
        node('cook','03.1 • Reopen the cooked consumer','E',['transfer']+(['B09'] if bp else []),'Return decoded scale, mips, cooked geometry, collision, budget and a timecoded route. '+a[7],'import_depth engine_manifest motion performance proxy','Missing map, inverted slope, stale asset or a changed silhouette.')
        node('repeat','03.1 • Challenge reuse and repetition','F',['cook']+(['B10'] if bp else []),a[9],'repeat_control new_context comparison','Plant an exact duplicate, hide the labels, then report whether the same visual landmark recurs.',cards=['03/'+t['id'] for t in tools['13']['steps']])
        node('decision','03.1 • Review scoped use','F',['repeat']+(['B11'] if bp else []),'Require independent visual review, comparison against the reject, platform limits, rollback and the receiving context. '+a[9],'review route rollback',a[10],human=True,questions=['Q10'] if bp else [])
        bridge.extend(rows,f,bp,add)
    if pil:
        for f,targets in project['bindings'].items():
            require(targets,'No consumer for '+f)
            for k in targets:
                if k=='B09' and f=='brick':continue
                rows[k]['requires'].append(f+'.decision')
        if target=='all':
            for f in selected:
                if f not in project['bindings']:rows['S06']['requires'].append(f+'.decision')
        spatial.extend(rows,project,add)
        joinery.extend(rows,project,add)
        modular.extend(rows,project,add)
        remedy.extend(rows,add)
        # Every task must lead to the release decision. This also detects disconnected additions.
        path={'S06'}
        for k in reversed(order(rows)):
            if k in path:path.update(rows[k]['requires'])
        require(path==set(rows),'Disconnected pilot tasks')
    for key,questions in project.get('extra_questions',{}).items():
        if key in rows:rows[key]['questions']=list(dict.fromkeys(rows[key]['questions']+questions))
    for f in selected:
        rows[f+'.intake']['acquire_for']={k:t['questions'] for k,t in rows.items() if t['family']==f and t['questions'] and k!=f+'.decision'}
    rules=read(HOME/'regressions.json')
    require(len({v['id'] for v in rules})==len(rules),'Duplicate regression')
    for rule in rules:
        require(rule.get('stages') or rule.get('tasks'),'Unrouted regression')
        if pil:require(set(rule.get('tasks',[]))<=rows.keys(),'Regression targets a missing pilot task')
        for st in rule.get('stages',[]):
            require(any(k.endswith('.'+st) for k in rows),'Unknown regression stage')
    for k,t in rows.items():
        t['regressions']=[r for r in rules if k in r.get('tasks',[]) or k.split('.')[-1] in r.get('stages',[])]
    order(rows)
    return rows
def card_index():
    out={}
    for x in read(HOME/'ref01/hierarchy.json')['nodes']:out['01/'+x['id']]=x
    p=read(HOME/'primitives/hierarchy.json')['phases']
    for k in sorted(set(p)-{'00','12'}):
        for phase in ['00',k,'12']:
            for x in p[phase]['tasks']:out['02/'+k+'/'+x['id']]=x
    for f in read(HOME/'tools/hierarchy.json')['families'].values():
        for x in f['steps']:out['03/'+x['id']]=x
    out.update(bridge.hierarchy()[1])
    out.update(spatial.hierarchy()[1])
    out.update(joinery.hierarchy()[1])
    out.update(modular.hierarchy()[1])
    out.update(remedy.cards())
    return out
def reference(data,questions,review):
    questions=sorted(set(questions));sources={s['id']:s for s in data['sources']};needed=set()
    def add(i):
        if i not in needed:
            needed.add(i)
            for p in sources[i]['parents']:add(p)
    obs=[o for o in data['observations'] if o['question'] in questions]
    for o in obs:add(o['source'])
    return pin([data['brief'],data['revision'],[q for q in data['questions'] if q['id'] in questions],obs,[sources[k] for k in sorted(needed)],{k:review[k] for k in questions}])
def verify_file(record,folder):
    p=(folder/record['path']).resolve()
    require(p.is_relative_to(folder.resolve()) and p.is_file() and p.stat().st_size>0,'Missing or outside evidence root')
    require(digest(p)==record['sha256'],'Changed evidence '+str(record['path']))
    return p
def validate_card(q):
    require(q['result'] in ('pass','not_applicable') and q['record'].strip(),'Unresolved checkpoint')
    require(q['result']=='pass' or q.get('reason','').strip(),'No exception rationale')
def validate(row,r,key,folder,paths):
    require(all(isinstance(r.get(k),str) and r[k].strip() for k in ('author','reviewer','revision','decision','scope')),'Incomplete receipt')
    require(r['author'].strip().casefold()!=r['reviewer'].strip().casefold(),'Self review')
    require(r.get('accepted') is True and r.get('input_pin')==key,'Rejected or stale input')
    require(not row['human'] or r.get('human') is True,'Human review required')
    require(set(r['files'])==set(row['files']),'Wrong evidence set')
    files={k:verify_file(v,folder) for k,v in r['files'].items()}
    require(len({v['sha256'] for v in r['files'].values()})==len(files),'Duplicate evidence inside a receipt')
    require(set(r['trials'])=={'local',*[v['id'] for v in row['regressions']]},'Missing regression trial')
    for trial in r['trials'].values():
        require(trial['reject_detected'] is True and trial['candidate_passed'] is True and trial['receiver_checked'] is True,'Controls failed')
        require(all(isinstance(trial.get(k),str) and trial[k].strip() for k in ('observations','environment','rollback')),'Trial record incomplete')
    if row['cards']:
        require(set(r['checks'])==set(row['cards']),'Missing inherited checkpoint')
        for cid,q in r['checks'].items():
            validate_card(q)
            if cid.startswith(('03.2/','03.3/','03.4/','03.5/')):require(q['result']=='pass','Run the explicit absence control instead of skipping this step')
        require(any(q['result']=='pass' for q in r['checks'].values()),'All inherited work waived')
    f=row['family'];stage=row['id'].split('.')[-1]
    if stage.startswith('qa_'):remedy.validate(row,r,files,paths,folder)
    if stage.startswith('k_'):modular.validate(row,files,paths)
    if stage.startswith('j_'):joinery.validate(row,files,paths)
    if stage.startswith('h_'):spatial.validate(row,files,paths)
    if stage.startswith('r_'):bridge.validate(stage,f,files,paths)
    if stage=='basis':
        c=policy(read(files['limits']))
        require(c['family']==f and c['intent']==row['intent'],'Wrong material intent')
        roles={z['role'] for z in c['zones'].values()}
        if c['intent'] in ('selective','optical'):require('quiet' in roles,'Smooth land missing')
        if c['intent']!='optical':require('feature' in roles,'Physical feature missing')
    if stage in ('form','transfer','cook'):
        c=read(paths[f+'.basis']['limits'])
        if stage=='form':
            meta=read(files['manifest']);comparison(meta)
            require(meta['depth_sha256']==r['files']['depth']['sha256'],'Wrong depth binding')
            for v in meta['passes']:require(v['sha256']==r['files'][v['view']]['sha256'],'Wrong view binding')
            capture_files(files)
            result=inspect(c,files['depth'])
        else:
            record=read(files['sample_sweep'] if stage=='transfer' else files['engine_manifest'])
            if stage=='transfer':
                require(record['exchange_sha256']==r['files']['exchange']['sha256'],'Wrong mesh')
                sweep(record,c)
            else:
                require(record['build'] and record['platform'] and record['accepted'] is True and record['imported_exchange_sha256']==digest(paths[f+'.transfer']['exchange']),'Wrong cooked consumer')
            slot='reduced_depth' if stage=='transfer' else 'import_depth'
            require(record['depth_sha256']==r['files'][slot]['sha256'],'Wrong surface data')
            result=inspect(c,paths[f+'.form']['depth'],files[slot])
        require(not result['failures'],'Out of range '+str(result['failures']))
    if stage=='repeat':repetition(read(files['comparison']))
    return files
def used_sources(task):
    general={'parts':['primitives/make.py','primitives/recipe.json'],
             'placement':['tools/forge.py'],'transfer':['tools/area_sampling.py']}
    local={'profile':['brick/preset.json','brick/skin.py'],
           'placement':['tools/example/geometry.json','tools/example/recipe.json'],
           'form':['brick/diagnose.py','brick/mesh.py','brick/views.py'],
           'transfer':['brick/transfer.py']}
    st=task['id'].split('.')[-1]
    files=general.get(st,[])+(local.get(st,[]) if task['family']=='brick' else [])
    if st=='k_fit':files+=['remediation/records/report.json']
    if st.startswith('qa_'):
        files+=[str(p.relative_to(HOME)) for p in sorted((HOME/'remediation').rglob('*')) if p.suffix in ('.json','.py','.sh')]
    if st.startswith('r_'):files+=['response/bridge.py','response/signals.py']
    if st.startswith("k_"):files+=["kit/"+x for x in ("bridge.py","layout.py","library.json","audit.py","lab/stock.py","lab/panels.py","lab/scene.py","lab/reopen.py")]+["junction/lab/data/model.json","junction/model.py"]
    if st.startswith("j_"):files+=["junction/bridge.py","junction/model.py","junction/audit.py","junction/recipe.json","tools/example/geometry.json"]
    if st.startswith("h_"):files+=["history/bridge.py","history/transport.py","history/replay.py"]
    return {name:digest(HOME/name) for name in files}
def plan(target='pilot',data=None,state=None,folder=HOME,hold=(),project=None):
    data=data if data is not None else read(HOME/'reference/catalog.json')
    review,_=audit(data,hold)
    requests={q['id']:q for q in data['questions']}
    rows=make_graph(target,project);cards=card_index()
    engine=pin([digest(HOME/name) for name in ('dot.py','quality.py','ref01/check.py')])
    tasks=order(rows);state={} if state is None else state
    done=state.get('receipts',{});require(set(done)<=set(tasks),'Foreign receipts for selected scope')
    accepted={};files={};busy=set();ready=[];held={};pending={};gaps={};pins={}
    for k in tasks:
        t=rows[k];missing=[p for p in t['requires'] if p not in accepted]
        blocked=[q for q in t['questions'] if review[q]['status']!='SUPPORTED']
        for q in blocked:gaps[q]={'status':review[q]['status'],'next':review[q]['next']}
        if blocked or missing:
            pending[k]=dict(prerequisites=missing,questions=blocked)
            if k in done:held[k]='Invalidated by missing predecessor or reference'
            continue
        rev=reference(data,t['questions'],review) if t['questions'] else None
        if 'acquire_for' in t:t['capture_requests']={q:requests[q] for queries in t['acquire_for'].values() for q in queries}
        version=state.get('versions',{}).get(k,'unversioned')
        value=pin([engine,t,used_sources(t),rev,[cards[c] for c in t['cards']],version,[accepted[p] for p in t['requires']]])
        pins[k]=value
        if k in done:
            try:
                require(version!='unversioned' and isinstance(version,str) and version.strip(),'Pin the input and tool versions before approval')
                files[k]=validate(t,done[k],value,Path(folder),files)
                accepted[k]=pin([value,done[k]])
                continue
            except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError,EOFError,zipfile.BadZipFile) as err:held[k]=str(err)
        if t['actor'] not in busy:
            ready.append(dict(**t,input_pin=value,input_version=version));busy.add(t['actor'])
    return dict(target=target,planned=len(rows),accepted=len(accepted),ready=ready,reference_gaps=gaps,held=held,waiting=pending,eligible_pins=pins,review_complete=len(accepted)==len(rows),published=False,scope='Offline planner. Revisions, reviews and observations need trusted owners. No external execution or release.')
def packets(plan,state):
    """At most one bounded job per lane. In-progress records cannot release dependencies."""
    cards=card_index();result=[]
    for row in plan['ready']:
        k=row['id'];revision=row['input_pin']
        partial=state.get('work',{}).get(k,{})
        seen=partial.get('checks',{}) if partial.get('input_pin')==revision else {}
        seq=row['cards']
        require(set(seen)==set(seq[:len(seen)]),'Out-of-order checkpoint in '+k)
        for cid,q in seen.items():
            validate_card(q)
            if cid.startswith(('03.2/','03.3/','03.4/','03.5/')):require(q['result']=='pass','Explicit absence control required')
        packet={key:row[key] for key in ('actor','id','scope','input_pin','input_version','human','challenge','procedure','requires','family')}
        packet.update(completed=len(seen),total=len(seq),held=plan['held'].get(k))
        if 'part_review' in row:packet['part_review']=row['part_review']
        if 'kit' in row:
            packet['kit']=row['kit']
            if 'capture_requests' in row:packet['reference_worklist']=row['capture_requests']
        if 'joint' in row:
            packet['joint']=row['joint']
            if 'capture_requests' in row:packet['reference_worklist']=row['capture_requests']
        if 'site_rules' in row:
            packet['site_rules']=row['site_rules']
            if 'capture_requests' in row:packet['reference_worklist']=row['capture_requests']
        if len(seen)<len(seq):
            cid=seq[len(seen)]
            detail={name:v for name,v in cards[cid].items() if name not in ('actor','requires')}
            packet.update(action='one_checkpoint',checkpoint=cid,detail=detail)
            if 'actor' in cards[cid]:packet['original_role']=cards[cid]['actor']
            if 'reading' in row:
                packet.update(reading=row['reading'],routes=row['routes'])
                if cid in ('01/A01','01/A09','01/I06','01/F03','01/QA07'):
                    packet['reference_worklist']=row['capture_requests']
        else:
            packet.update(action='submit_evidence',files=row['files'],regressions=row['regressions'])
        result.append(packet)
    return result
def draft(plan,state,k):
    row=next((v for v in plan['ready'] if v['id']==k),None)
    require(row is not None,'Select a ready task in an available lane')
    w=state.get('work',{}).get(k,{})
    checks=w.get('checks',{}) if w.get('input_pin')==row['input_pin'] else {}
    return dict(input_pin=row['input_pin'],author='',reviewer='',decision='',scope='',revision='',accepted=False,human=False,
                trials={i:dict(reject_detected=False,candidate_passed=False,receiver_checked=False,observations='',environment='',rollback='') for i in ['local']+[v['id'] for v in row['regressions']]},
                files={label:dict(path=row['scope']+label,sha256='') for label in row['files']},
                checks={cid:checks.get(cid,dict(result='pending',record='',reason='')) for cid in row['cards']})
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',nargs='?',default='pilot',help='pilot, all or a comma-separated material list')
    p.add_argument('--catalog',type=Path);p.add_argument('--state',type=Path);p.add_argument('--project',type=Path)
    p.add_argument('--hold',default='');p.add_argument('--json',action='store_true');p.add_argument('--graph',action='store_true')
    p.add_argument('--cards',action='store_true',help='Show indexed inherited checkpoints')
    p.add_argument('--next',action='store_true',help='One next checkpoint per lane')
    p.add_argument('--draft',help='Create an unaccepted receipt template for one ready task')
    p.add_argument('--inspect',metavar='ID',help='Show a stage, its single steps and downstream impact without dispatch')
    a=p.parse_args()
    state=read(a.state) if a.state else {}
    project=read(a.project) if a.project else None
    if a.cards:result=card_index()
    elif a.graph:result=make_graph(a.target,project)
    else:result=plan(a.target,read(a.catalog) if a.catalog else None,state,a.state.resolve().parent if a.state else HOME,[v for v in a.hold.split(',') if v],project)
    if a.inspect:
        g=make_graph(a.target,project);row=g[a.inspect];impacted={a.inspect};index=card_index()
        for k in order(g):
            if set(g[k]['requires'])&impacted:impacted.add(k)
        result=dict(stage=row,steps=[index[k] for k in row['cards']],affected=sorted(impacted-{a.inspect}),dispatch=False)
        a.json=True
    elif a.draft:result=draft(result,state,a.draft)
    elif a.next:result=packets(result,state)
    if a.json or a.graph or a.cards or a.next or a.draft:print(json.dumps(result,indent=2,ensure_ascii=False))
    else:
        print('Checks',result['planned'],'accepted',result['accepted'],'open reference questions',len(result['reference_gaps']))
        for t in result['ready']:print(t['actor'],t['id'],t['title'])
        for k,v in result['held'].items():print('Held',k,v)
        print(result['scope'])
