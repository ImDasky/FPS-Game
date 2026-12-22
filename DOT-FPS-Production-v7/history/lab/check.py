"""Recompute the registered test controls. No approvals are emitted."""
import numpy as np,json,sys
from pathlib import Path
from scipy.ndimage import gaussian_filter as blur
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
from quality import digest,require
from history.transport import route,pages,stitch
from history.replay import run,matches
from history.lab.stock import layout
from response.bridge import load
def read(p):return json.loads(p.read_text())
def check(folder=P/'inputs'):
    report=read(folder/'report.json');site=read(P/'site.json')
    for name,q in report['digests'].items():require(digest(folder/name)==q,'Drift in '+name)
    a=load(folder/'proof.npz')
    form=a['form'];require(form.shape==(701,1501) and np.isfinite(form).all(),'Wrong domain')
    parts=[np.load(folder/f'part{i}.npy') for i in range(4)]
    stitch(parts,form)
    x,z=site['cut_x']//2,site['cut_z']//2
    q=site['events'][6]
    def solve(dx=0,dose=q['dose']):return route(form,.97-.32*a['clay'],q['x']+dx,q['wind'],dose)
    after,_,out,bal=solve()
    require(np.allclose(after,a['after'],atol=2e-6) and np.allclose(out,a['outlet']) and out.sum()>0,'Changed route')
    require(not solve(dose=0)[0].any() and not a['off'].any(),'Ghost water')
    moved=solve(470)[0]
    require(np.allclose(moved,a['shift'],atol=2e-6) and not moved[:,x].any(),'Old source remains')
    for v in [form,after,a['active'],a['memory'],a['film']]:
        for i,j in [(x,z),(641,434)]:stitch(pages(v,i,j),v)
    parts[0][-1,-1]+=2
    try:stitch(parts,form)
    except ValueError:pass
    else:raise ValueError('Poisoned edge escaped')
    r=a['interior'];edit=(a['repair']>0)|(a['cut']>0)
    require(a['before'][r].max()>0 and a['active'][r].max()>0 and a['memory'][r].max()==0,'Repair reset failed')
    require(np.array_equal(form[~edit],a['initial'][~edit]),'Nonlocal geometry edit')
    require((after[:,x]>.01).sum()>0 and (after[z]>.01).sum()>0,'Quiet seam test')
    require(len(set(v['id'] for v in report['fragments']))==24 and all(v['owner']==site['events'][5]['id'] for v in report['fragments']),'Orphan fragment')
    # Order and source-deletion challenge on normalized versions of the actual numerical fields.
    protected=np.zeros_like(r);protected[:,:100]=True
    fields=dict(old=np.clip(a['before'],0,1),repair=a['repair'],active=a['active'],dry=a['off'])
    events=[dict(tick=t,id=k,op=op,layer=layer,parents=parents,field=k) for t,k,op,layer,parents in [
        (2,'old','add','deposit',[]),(4,'repair','remove','deposit',[]),(6,'active','set','water',[]),(7,'dry','set','water',['active'])]]
    wet=run(events[:-1],fields,protected);dry=run(events,fields,protected)
    rev=run([dict(events[1],tick=1),events[0],*events[2:]],fields,protected)
    require(not dry['water'].any() and wet['water'].any() and np.array_equal(wet['deposit'],dry['deposit']),'Drying erased memory')
    delta=dry['deposit']!=rev['deposit'];require(delta.any() and not delta[a['repair']==0].any(),'Order effect misplaced')
    no=run(events,fields,protected,['old','active'])
    require(not any(v.any() for v in no.values()),'Residual deleted event')
    # Repeated landmarks. Crop inside each full brick so ordinary bond geometry cannot win.
    crops={};residual=form-blur(form,3)
    for row in layout(site)['brick_faces']:
        l,b,u,t=row['rect_mm']
        if l>0 and u<site['width']:
            i,j=(l+u)//4,(b+t)//4;crops[row['id']]=residual[j-17:j+17,i-39:i+39]
    natural=matches(crops)
    orig='08.04';dest='11.11'
    crops[dest]=crops[orig]*.71+.18
    planted=matches(crops)
    require(set(planted['pair'])=={orig,dest} and planted['score']>.999,'Failed planted repeat')
    center=lambda v:float((v.sum(axis=0,dtype='d')@(np.arange(v.shape[1])*2))/v.sum(dtype='d'))
    return dict(scope='Synthetic numerical controls only',positions=report['positions'],pieces=len(parts),repair_count=len(report['renewed']),
        active_x=int((after[:,x]>.01).sum()),active_z=int((after[z]>.01).sum()),relocation_centroid_mm=round(center(moved)-center(after),2),
        grid_points=int(form.size),unrelated_depth_changes=int(np.count_nonzero(form[~edit]!=a['initial'][~edit])),
        old_on_reset=float(a['memory'][r].max()),fresh_on_reset=float(a['active'][r].max()),
        order_changed=int(delta.sum()),order_changed_outside=int(delta[a['repair']==0].sum()),
        mass=bal,poison_detected=True,original=natural,planted=planted)
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1]) if len(sys.argv)>1 else P/'inputs'),indent=2))
