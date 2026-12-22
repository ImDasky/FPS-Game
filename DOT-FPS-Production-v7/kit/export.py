"""Rebuild plan snapshots, draft receipt templates and the book from the same planner."""
from pathlib import Path
from itertools import product,permutations
import sys
P=Path(__file__).resolve().parent;R=P.parent
sys.path.insert(0,str(R))
import dot
from kit.bridge import hierarchy,questions
from kit.layout import compile_run,save,read,recipe,key
def export():
    st,c=hierarchy();g=dot.make_graph('pilot');qs={v['id']:v for v in read(R/'reference/catalog.json')['questions']}
    save(P/'hierarchy.json',dict(branch='03.5',stages=st,cards=c))
    save(R/'plans/Kit-Integrated.json',{k:v for k,v in g.items() if k.startswith('yard.k_')})
    save(R/'plans/Parts-Integrated.json',{k:v for k,v in g.items() if k.startswith('yard.qa_')})
    rows=[]
    for seq,w,d in product(permutations(['desk','freight','service']),[1000,1200,1400,1600],[220,260,320]):
        lib=recipe();lib['trial']=dict(run=['west',*seq,'east'],edit={'service':dict(depth=d,hole=[w,2200,0])})
        layout=compile_run('trial',lib);p=next(q for q in layout['rows'] if q['id']=='service')
        rows.append(dict(order=seq,width=w,depth=d,height=2200,clear_local=p['clear'],cut_local=p['cut'],station=p['start'],layout_key=key(layout)))
    save(P/'lab/trials.json',rows)
    with (R/'Modular-Architecture-035.md').open('w',encoding='utf8') as out:
        def line(s=''):print(s,file=out)
        line((P/'handbook.md').read_text('utf8').rstrip())
        line('\n## 08 · Acquire the missing evidence\n')
        line('| ID | Decision | Independent origins | Return |\n|---|---|---|---|')
        for k in questions:
            v=qs[k];line(f"| {k} | {v['decision']} | {v['min_origins']} | {v['follow_up']} |")
        line('\n## 09 · Dispatch register\n')
        line('The graph determines readiness. Table order within each stage determines the next card. Hand the worker its current card and the approved inputs it needs. A completed card does not authorize a dependent job. Use the named evidence slots when the stage is submitted.')
        for i,(k,t) in enumerate(st.items(),1):
            r=g['yard.k_'+k]
            line(f"\n### {i:02} · {t['name']}\n")
            line(f"**{r['id']}** · Lane {t['lane']} · "+('Human decision and independent review' if t['human'] else 'Independent review')+'\n')
            line('Requires '+', '.join(r['requires'])+'.\n')
            line('**Evidence files**  '+ ' · '.join(r['files'])+'\n')
            line('**Test to defeat**  '+t['reject']+'\n')
            line('| Card | Operation | Instruction | Return |\n|---|---|---|---|')
            for cid in t['cards']:
                d=c[cid];line(f"| `{cid}` | {d['title']} | {d['procedure']} | {d['evidence']} |")
        line('\n## 10 · Evidence and rebuild instructions\n')
        line((P/'CONTRACT.md').read_text('utf8').rstrip())
    def form(k,v):save(P/'forms'/(k+'.json'),v)
    form('contract',dict(revision=key(recipe()),origin='',units='mm',platform='',players=20,grid=[200,100],seam_mm=None,gpu_ms=None,resident_mib=None,trace_mm=None))
    form('observation-extra',dict.fromkeys('kit_id run_id module neighbour datum control_id state_id attribution'.split(),''))
    form('sockets',dict.fromkeys(recipe()['stock']))
    form('runtime',dict(build='',scene_sha256='',platform='',players=20,gpu_ms=None,resident_mib=None,trace_mm=None,trials=[dict(gate=k,direction=d,mode=m,agrees=False,capture='') for k,d,m in product(['freight','service'],['enter','exit'],['walk','crouch','sprint','camera','shot'])]))
    form('isolation',dict(changed=[],stable=[],moved=[],first_sha256=''))
if __name__=='__main__':export()
