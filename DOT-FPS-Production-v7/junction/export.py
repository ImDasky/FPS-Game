"""Write the scope guide, the resolved assembly rows and the unapproved evidence forms."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
R=P.parent
sys.path.insert(0,str(R))
import dot
from junction.bridge import hierarchy,questions
from junction.model import base,dump
def export():
    stages,cards=hierarchy()
    g=dot.make_graph('pilot')
    rows={k:v for k,v in g.items() if k.startswith('gate.j_')}
    assert len(rows)==len(stages)==22 and len(cards)==132
    dump(R/'plans/Junction-Integrated.json',rows)
    dump(P/'hierarchy.json',dict(branch='03.4',stages=stages,cards=cards))
    q={v['id']:v for v in dot.read(R/'reference/catalog.json')['questions']}
    with (R/'Physical-Assembly-034.md').open('w',encoding='utf8') as out:
        def line(s=''): print(s,file=out)
        line((P/'handbook.md').read_text('utf8').rstrip())
        line('\n## 08 · What stage 01 must supply\n')
        line('| Catalog ID | Decision | Minimum origins | Evidence to collect |\n|---|---|---|---|')
        for k in questions:
            t=q[k];line(f"| {k} | {t['decision']} | {t['min_origins']} | {t['follow_up']} |")
        line('\n## 09 · The 132 work cards\n')
        line('Use the ID of the prerequisite row to locate its files. Each line in the table is one dispatch. Work left to right within the row and top to bottom within the table. Advance only after the evidence is returned. The stage list is a directory. Only the resolved dependency list determines when a stage may start.')
        for i,(k,t) in enumerate(stages.items(),1):
            r=rows['gate.j_'+k]
            line(f"\n### {i:02} · {t['name']}\n")
            line(f"**{r['id']}** · Lane {t['lane']} · "+('Human approval and independent review' if t['human'] else 'Independent review')+'\n')
            line('Requires '+', '.join(r['requires'])+'.\n')
            line('**Files**  '+ ' · '.join(r['files'])+'\n')
            line('**Challenge**  '+t['reject']+'\n')
            line('| Card | Operation | Instruction | Evidence |\n|---|---|---|---|')
            for cid in t['cards']:
                c=cards[cid];line(f"| `{cid}` | {c['title']} | {c['procedure']} | {c['evidence']} |")
        line('\n## 10 · Evidence contracts and reproducibility\n')
        line((P/'CONTRACT.md').read_text('utf8').rstrip())
    forms=P/'forms';forms.mkdir(exist_ok=True)
    def form(k,v): dump(forms/(k+'.json'),v)
    form('observation-extra',dict.fromkeys('assembly_id host guest section_id orientation control_id state_id attribution'.split(),''))
    b=base()
    form('datum',dict(bay=b['bay'],clear=b['clear_mm'],depth=b['proxy_y_mm'],units='mm',up='+Z',out='-Y',baseline_sha256='',contact_mm=None,seam_mm=None,trace_mm=None,gpu_ms=None,resident_mib=None))
    form('cut',dict(L=[None]*2,R=[None]*2,H=[None]*2,rough=[None]*3))
    form('fixings',[dict(id='',host='',seat_mm=None,back_mm=None,margin_mm=None,radius_mm=None) for _ in range(2)])
    form('envelope',{k:dict(cut=None,liner=None,gap=None,offset=0,minimum=None,maximum=None,allowance=dict(cut=None,liner=None,offset=None)) for k in 'LRH'})
    form('sweep',{k:dict(trials=None,min=None,max=None) for k in 'LRH'})
    form('paths',{k:[] if k=='sealed' else [dict(source='',receiver='',drop=None,hit=[None]*3,foot=[None]*3)] for k in ['normal','short','long','swap','sealed']})
    form('readback',dict(source='',construction='',probes=[],edge_errors_mm=[None]*3))
    form('runtime',dict(build='',platform='',artifact_sha256='',gpu_ms=None,resident_mib=None,trace_mm=None,trials=[dict(direction=d,mode=m,matches=False,client_parity=False,capture_id='') for d in ['entry','exit'] for m in ['walk','crouch','sprint','camera','shot']]))
if __name__=='__main__':export()
