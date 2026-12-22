from handoff import *
from copy import deepcopy
def reject(fn,why):
    try:fn()
    except ValueError as e:check(why in str(e),str(e));return
    raise AssertionError('Missed injected error '+why)
args=[read(n) for n in ('base','detail','current','detail-geometry','current-geometry','probes')]
validate(*args,args[2]['scene'])
for case,why in enumerate(['Control changed','Missing linked','Sampling coverage','Front surface','Readback mismatch','Profile missing','Brick or proxy','Unassigned']):
    t=deepcopy(args)
    if case==0:t[2]['records']['freight.skin.0']['finish']='bad'
    if case==1:t[2]['images']['finish.png']=None
    if case==2:t[5]['tests'].pop()
    if case==3:
        v=next(i for i in t[5]['tests'] if i['group']=='upright')
        v['hit']='Jamb reveal'
    if case==4:t[4]['portals']['freight']['rays'].pop()
    if case==5:t[2]['records']['Profile / jamb0']['uv']=0
    if case==6:t[2]['controls'][1]='moved'
    if case==7:t[2]['records']['Slab']['family']='unrouted'
    reject(lambda:validate(*t,t[2]['scene']),why)
e=template('window');a=deepcopy(e);a.update(author='fixture',reviewer='observer',decision='READY_FOR_ART_REVIEW')
del a['current']['Profile / jamb0']
reject(lambda:check_bundle(a,e,P),'Incomplete current')
a=deepcopy(e);a.update(author='fixture',reviewer='Fixture',decision='READY_FOR_ART_REVIEW')
reject(lambda:check_bundle(a,e,P),'Independent reviewer')
e=template('ground');a=deepcopy(e);a.update(author='fixture',reviewer='observer',decision='READY_FOR_ART_REVIEW')
for part in a['current'].values():part.update(action='inspect revision',basis='looks good',evidence_group='all')
reject(lambda:check_bundle(a,e,P),'Unexplained current')
print('11 injected failures caught. No release generated.')
