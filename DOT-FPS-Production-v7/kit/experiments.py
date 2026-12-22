"""Compare aperture-relative probes, run a gain challenge, and plant known errors."""
from pathlib import Path
from copy import deepcopy
import sys,numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from kit.audit import *
from kit.bridge import blind
def comparison(d):
    return 46*60/(d+120)-7
def close_loop(widths):
    check(len(widths)==4 and all(x>0 and x%200==0 for x in widths),'Off grid')
    end=[widths[0]-widths[2],widths[1]-widths[3]];check(end==[0,0],'Outline does not close');return end
def patches(src):
    a,b=[np.load(src/(k+'.npy'))[300:428,62:190] for k in ('west','east')]
    np.savez_compressed(D/'patches.npz',reference=a,planted=.73*a+1.41,different=b)
def isolate():
    """Index relative to the front portal, compare masks, and preserve the probe IDs."""
    cases={'original':(1200,2200,260,False),'width_only':(1400,2200,260,False),'height_only':(1200,2300,260,False),'depth_only':(1200,2200,320,False),'combined':(1400,2300,320,False),'lock_angle':(1400,2300,320,True)}
    masks={}
    for name,(w,h,d,fixed) in cases.items():
        step=380 if fixed else d+120
        masks[name]=[z<h and all(0<x+dx*(y+60)/step<w for y in (0,d)) for x,z,dx,reverse in product(
            [-7,-1,1,7,45,w/2,w-45,w-7,w-1,w+1,w+7],[9,179,787,1490,2090,h-2,h+2,h+50],[-46,0,46],[False,True])]
    for letter,name in [('A','original'),('B','combined')]:
        check(masks[name]==[v[2] is None for v in read(D/(letter+'-check.json'))['portals']['service']['rays']],'Ablation basis')
    return {k:dict(clear=sum(v),different=[i for i,(a,b) in enumerate(zip(masks['original'],v)) if a!=b]) for k,v in masks.items()}
def diagnose():
    a,b=[read(D/(k+'-check.json')) for k in 'AB']
    A,B=compile_run('A'),compile_run('B')
    chord={}
    for k in ['service','freight']:
        va,vb=[v['portals'][k]['rays'] for v in [a,b]]
        changed=[i for i,(q,r) in enumerate(zip(va,vb)) if bool(q[2])!=bool(r[2])]
        chord[k]=dict(count=len(changed),indices=changed)
    check(chord['service']['count']==24 and chord['freight']['count']==0,'Unexpected classification change')
    tests={}
    def reject(name,fn):
        try:fn()
        except ValueError as e:tests[name]=str(e)
        else:raise AssertionError('Failed to detect '+name)
    reject('old_pipe',lambda:clearance(panel_map(A)['service'],620))
    reject('wrong_source',lambda:verify(B,a))
    reject('drift',lambda:close_loop([12000,3000,11800,3000]))
    reject('invalid_module',lambda:part(dict(recipe()['stock']['service'],span=3610)))
    v=deepcopy(a);v['seams'][2]['peak_mm']=.2;reject('seam',lambda:verify(A,v))
    v=deepcopy(a);v['panels']['west']['root'][0][1]*=-1;reject('hand',lambda:verify(A,v))
    v=deepcopy(a);v['gates']['freight']['L.core'][1][0]+=4;reject('intrusion',lambda:verify(A,v))
    v=deepcopy(a);v['portals']['service']['rays'][0][2]=None;reject('missing_blocker',lambda:verify(A,v))
    v=deepcopy(a);v['portals']['freight']['screws'][3][1][2]=0;reject('proud_screw',lambda:verify(A,v))
    lib=recipe();lib['B']['edit']['freight']={'depth':260};reject('first_gate_edit',lambda:compile_run('B',lib))
    bank={k:read(D/(k+'.json')) for k in panel_map(A)}
    bank['desk']['packed_height_hash']=bank['west']['packed_height_hash'];reject('duplicate',lambda:stock(A,bank))
    return dict(isolated=isolate(),scope='Scripted fixture and record mutations. No engine execution.',change=chord,depth_mm={str(d):comparison(d) for d in (220,260,320)},
                critical_depth_mm=46*60/7-120,loop=close_loop([12000,3000,12000,3000]),failures_caught=tests,aligned_control=blind(D/'patches.npz'))
if __name__=='__main__':
    if len(sys.argv)>1:patches(Path(sys.argv[1]))
    print(json.dumps(diagnose(),indent=2))
