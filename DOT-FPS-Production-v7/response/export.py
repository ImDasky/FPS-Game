"""Refresh human and machine-readable 03.2 reference material. No receipts are written."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent;ROOT=P.parent
sys.path.insert(0,str(ROOT))
from response import bridge
import dot
stages,cards,stocks=bridge.hierarchy()
def dump(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def export():
    plan=ROOT/'plans'
    dump(P/'hierarchy.json',dict(branch='03.2',stages=stages,cards=cards,stock=stocks))
    dump(plan/'Pilot-Integrated.json',dot.make_graph('pilot'))
    dump(plan/'All-Workflows.json',dot.make_graph('all'))
    dump(plan/'Inherited-Cards.json',dot.card_index())
    dump(plan/'Initial-Queue.json',dot.plan())
    dump(plan/'Blank-Intake.json',dot.draft(dot.plan('brick'),{},'brick.intake'))
    C=P/'forms';C.mkdir(exist_ok=True)
    cl=dict(family='brick',form_sha256='',basis='',profile='',tier='',platform='',renderer='',rig='',receiver='',uv='',exposure_id='',normal_convention='+Y',color='sRGB',packing='film-r-m',owners={'clay':0,'lime':0,'deposit':0},fit=['view01','view02'],held_out=['view03'])
    cl.update(dict.fromkeys(['rgb_max','data_max','normal_deg','angular_abs','mip_abs','gpu_ms','resident_mib','shimmer_max']))
    dump(C/'contract.json',cl)
    series=dict(rig='',exposure_id='',space='scene_linear',samples=[dict(id=k,angle_deg=None,reference=[None]*3) for k in ['view01','view02','view03']])
    dump(C/'series.json',series)
    for x in series['samples']:x['observed']=[None]*3
    series.update(signal_sha256='')
    dump(C/'angular.json',series)
    mips=dict(space='scene_linear',levels=[1,3],phases=[0,.5],runs=[dict(level=a,phase=b,peak_error=None,shimmer=None,leaks=None) for a in (1,3) for b in (0,.5)])
    dump(C/'pyramid.json',mips)
    dump(C/'bundle.json',dict(signal_sha256='',base_png=dict(sha256='',encoding='sRGB'),normal_png=dict(sha256='',encoding='linear +Y'),pack_png=dict(sha256='',encoding='linear film-r-m')))
    dump(C/'runtime.json',dict(series,platform='',renderer='',tier='',build='',bundle_sha256='',readback_sha256='',mips=mips,gpu_ms=None,resident_mib=None))
    dump(C/'observation-extra.json',{'LOBE':dict(angles_deg=[],radiometric_scale='',light_size='',chart='',illumination='',profile='',process=''),'STACK':dict(section_id=''),'CHANGE':dict(control_id='',state_id='',source_or_exclusion='')})
    g=dot.make_graph('brick')
    with (ROOT/'Material-Response-032.md').open('w',encoding='utf8') as a:
        a.write((P/'handbook.md').read_text('utf8'))
        for num,(k,v) in enumerate(stages.items(),1):
            print(f"\n### {num:02} · {v['title']}\n",file=a)
            print(f"**{k}** · Lane {v['lane']} · Needs "+', '.join(v['deps'])+(' · Human review' if v['human'] else ' · Independent review')+'\n',file=a)
            print('**Test to defeat** — '+v['reject']+'\n',file=a)
            print('**Files** — '+' · '.join(v['files'].split())+'\n',file=a)
            print('| Step | One operation | Return |\n|---|---|---|',file=a)
            for i,cid in enumerate(v['cards'],1):
                d=cards[cid];print(f"| {i:02} · {d['title']} | {d['procedure']} | {d['evidence']} |",file=a)
        print('\n## Family-specific work orders\n\nApply the common tests above with the following stock-specific controls. The two demonstrated families have original synthetic studies. The other ten are specifications. A technical reading from 03.1 can guide observation. Submit actual evidence for every material used.\n',file=a)
        for f,m in stocks.items():
            print('### '+m['name']+'\n\nRun `python dot.py '+f+' --inspect '+f+'.r_ids` for a read-only view.\n',file=a)
            print('| Stage | Family instruction |\n|---|---|',file=a)
            for k,v in stages.items():
                if v['topic'] in m:print('| '+k+' | '+m[v['topic']]+' |',file=a)
            print('',file=a)
if __name__=='__main__':export()
