from review import *
from copy import deepcopy
def reject(fn):
    try:fn()
    except ValueError:return
    raise RuntimeError('Fault passed')
b=load('baseline.json');c=load('coverage.json');r=load('readback.json');q=load('criteria.json')
validate(b,r,c,r['source'])
for case in range(6):
    a=deepcopy(r);v=deepcopy(c)
    if case==0:a['portals']['freight']['rays'].pop()
    if case==1:v['positions_match']=False
    if case==2:a['seams'][0]['peak_mm']=2
    if case==3:v['packed_images']=33
    if case==4:v['scene']='old'
    if case==5:v['cameras']['View / eye']['lining']+=1
    reject(lambda:validate(b,a,v,r['source']))
reject(lambda:map_name('unknown box'))
reject(lambda:plan(c,{k:t for k,t in q.items() if k!='window'}))
t=deepcopy(q);t['meter'][3]=''
reject(lambda:plan(c,t))
data=plan(c,q)
assert len(data['manual_routing'])==42
assert all(j['release']=='HOLD' and len(j['steps'])==6 for j in data['jobs'])
print('Nine injected faults rejected. No approvals issued.')
