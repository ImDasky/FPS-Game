"""Companion to v6. Build review jobs and confirm stored measurements. Never issues art approvals."""
from pathlib import Path
import json,hashlib,sys,collections,re
P=Path(__file__).resolve().parent
def load(f):return json.loads((P/f).read_text(encoding="utf8"))
def sha(f):
    with Path(f).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def check(b,why):
    if not b:raise ValueError(why)
BASE='5ae07fcf3436e6aaef0196fa3d794ca9573e1f706417e18f0ad5d664c49d26d4'
ORDER='ground|interior|lining|barriers|services|vents|lights|upper glass|roof|signs|context|window|room|reflection|office trim|meter|switch|concrete|masonry'.split('|')
VIEWS=['View / '+v for v in ['eye','yard','other','turn']]
UNKNOWN='inspect individually'
def map_name(n):
    for exp,label in [(r'Pier(\.\d+)?','concrete'),(r'(east|west)\.(Louvre surround|Behind grille|Vent(\.\d+)?)','vents'),
        (r'(service|freight)\.(L\.arrise|R\.weld)|(desk|west)\.Footing','lining'),
        (r'service\.(Stanchion|Service rail)(\.\d+)?','services'),(r'Beam(\.\d+)?','context')]:
        if re.fullmatch(exp,n):return label
    raise ValueError('Classify unassigned object '+n)
def validate(b,r,c,scene):
    check(b['source']==BASE and c['scene']==r['source']==scene,'Scene identity changed. Remeasure this candidate.')
    for k in ('layout','layout_key','engine','panels','gates','portals','seams'):check(b[k]==r[k],'Reopen mismatch '+k)
    check(c['positions_match'] is True and c['brick_meshes']==12 and c['proxy_meshes']==34,'Control moved')
    check(c['packed_images']==r['packed']==49,'Packing')
    check(sum(s['pairs'] for s in r['seams'])==3404,'Seam sample count')
    check([len(r['portals'][i]['rays']) for i in ('service','freight')]==[528]*2,'Gate sample count')
    check(sum(len(i['screws']) for i in r['portals'].values())==15,'Screw count')
    check(set(c['cameras'])==set(VIEWS+['QC '+k for k in ['switch','grip','office','meter']]) and c['grid']==[144,90],'Incomplete cameras')
    acc=collections.Counter()
    for v,counts in c['cameras'].items():
        check(all(type(i)==int and i>0 for i in counts.values()) and sum(counts.values())==12960,v)
        acc.update(counts)
    acc.pop('background',None)
    check(dict(acc)=={k:sum(t.values()) for k,t in c['owners'].items()},'First hit totals')
    check(set(acc)<=set(ORDER+[UNKNOWN]),'Unknown camera family')
def plan(c,criteria):
    check(set(criteria)==set(ORDER+[UNKNOWN]),'Missing or extra family brief')
    assign={k:map_name(k) for k in c['owners'][UNKNOWN]}
    stages=['reference','shape','response','challenge']
    jobs=[]
    for i,label in enumerate(ORDER):
        group=criteria[label]
        check(len(group)==4 and all(isinstance(t,str) and t.strip() for t in group),label)
        touches={v:round(100*c['cameras'][v].get(label,0)/12960,3) for v in VIEWS}
        members=sorted(list(c['owners'].get(label,{}))+[n for n,l in assign.items() if l==label])
        check(members or label in ['room','reflection'],'Missing '+label)
        state='needs study' if i<11 else 'revised area, review open' if label!='masonry' else 'control, retain'
        code='FA.'+label.replace(' ','_')
        steps=[]
        for seq,(lane,op) in enumerate([('E','reference'),('A','route'),('B','primitives'),('C','shape'),('D','response'),('F','challenge')]):
            action=dict(zip(stages,group))
            action.update(route='Pin closest approach, route view, reachability, collision and readability for '+label+'.',
                primitives='Build the smallest reusable profile, field or joining element for '+label+'. Supply a clean control, dimensions and an intentionally wrong variant.')
            steps.append(dict(id=code+'.'+op,lane=lane,action=action[op],depends_on=[steps[-1]['id']] if steps else []))
        jobs.append(dict(family=label,priority=i+1,status=state,release='HOLD',first_hit_pct_raw=touches,objects=members,steps=steps))
    return dict(scope='Freight A review supplement only',scene=c['scene'],approvals=0,unclassified_rule=criteria[UNKNOWN],
        note='Priority is an art decision. Percentages use raw camera groups before per-object routing. Zero can mean hidden.',
        manual_routing=assign,jobs=jobs)
def run():
    r=load('readback.json');c=load('coverage.json')
    validate(load('baseline.json'),r,c,sha(P/'Freight-Detail-A.blend'))
    data=plan(c,load('criteria.json'))
    args=sys.argv[1:]
    if args==['--write']:
        (P/'worklist.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    else:
        check(data==load('worklist.json'),'Recomputed work differs from stored jobs')
        if args and args[0]=='--repeat' and len(args)==2:check(load(args[1])==r,'Repeated readback changed')
        elif args and args[0]=='--job' and len(args)==2:
            item=next(j for j in data['jobs'] if j['family']==args[1])
            print(json.dumps({k:v for k,v in item.items() if k!='objects'},indent=2))
        else:check(not args,'Use --write, --job FAMILY or --repeat PATH')
    print('Stored scene and comparisons consistent. 19 families, 114 ordered steps. Art release on HOLD.')
if __name__=='__main__':run()
