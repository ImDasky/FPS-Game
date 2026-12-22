"""Write the 03.3 operation register and draft forms. No approvals."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent
sys.path.insert(0,str(ROOT))
from history.bridge import hierarchy
import dot
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def export():
    stages,cards,fs=hierarchy();graph=dot.make_graph('pilot')
    dump(P/'hierarchy.json',dict(branch='03.3',stages=stages,cards=cards,families=fs))
    with (ROOT/'Environmental-History-033.md').open('w',encoding='utf8') as f:
        f.write((P/'handbook.md').read_text('utf8'))
        for i,(k,t) in enumerate(stages.items(),1):
            r=graph['site.h_'+k]
            print(f"\n### {i:02} · {t['name']}\n",file=f)
            print(f"**{r['id']}** · Lane {t['lane']} · "+('Human approval and independent review' if t['human'] else 'Independent review')+'\n',file=f)
            print('Requires '+', '.join(r['requires'])+'.\n',file=f)
            print('**Evidence**  '+ ' · '.join(r['files'])+'\n',file=f)
            print('**Reject**  '+t['reject']+'\n',file=f)
            print('| Card | One operation | Return |\n|---|---|---|',file=f)
            for num,cid in enumerate(t['cards'],1):
                c=cards[cid];print(f"| {num:02} · {c['title']} | {c['procedure']} | {c['evidence']} |",file=f)
        print('\n## 13 · Stock-specific instructions\n\nRun these checks for each receiving family in the signed scope. The first pilot joins masonry and coated steel.\n',file=f)
        for k,v in fs.items():
            name=dot.read(ROOT/'materials.json')[k]['name'];print(f'### {name}\n',file=f)
            for key,label in [('lot','Manufacture'),('flow','Reach'),('change','Intervention'),('reject','Challenge')]:
                print('- **'+label+'**  '+v[key],file=f)
            print('',file=f)
        print('\n## 14 · Rebuild and receipt formats\n',file=f)
        f.write((P/'CONTRACT.md').read_text('utf8'))
    forms=P/'forms'
    def form(k,v):dump(forms/(k+'.json'),v)
    form('observation-extra',dict.fromkeys(['site_id','anchor','control_id','state_id','axis','attribution','order_basis'],''))
    form('contract',dict(site='',tier='',platform='',renderer='',camera='',baseline='',units='mm',axes='',gpu_ms=None,resident_mib=None,shimmer=None,seam=None,readback_abs=None))
    form('hosts',[dict(id='',family=k,frame='',born=None,end=None,ports={}) for k in ['brick','metal']])
    form('ledger',[dict(id='',kind='',owner='',receiver='',tick=None,parents=[],persistence='')])
    form('balance',dict(input=None,retained=None,outlet=None,drained=None))
    form('trace',dict(event_ids=[],ledger_sha256='',controls_sha256=''))
    form('runtime',dict(site='',tier='',platform='',renderer='',build='',grids_sha256='',readback_sha256='',collision_equal=False,sightlines_equal=False,clients_match=False,gpu_ms=None,resident_mib=None,shimmer=None,seam=None))
    repeat=dot.read(ROOT/'plans/Reuse-Template.json')
    form('reuse',dict(repeat,first='',second='',unchanged=False))
    form('repeat',repeat)
    dump(ROOT/'plans'/'Site-Integrated.json',{k:v for k,v in graph.items() if k.startswith('site.h_')})
if __name__=='__main__':export()
