"""History tests use disposable numerical fixtures. Never submit as production evidence."""
import unittest,copy,tempfile,json
from pathlib import Path
import numpy as np
import dot,checkpoint,test_system
from history import bridge as b
from history.transport import route,stitch,pages
from history.replay import run,matches
from history.lab.check import check
from quality import digest

def replay_fields():
    a=np.zeros((9,14),dtype='f');a[2:8,3:10]=.7
    p=np.zeros_like(a,dtype=bool);p[:,0]=True
    r=np.zeros_like(p);r[4:6,4:7]=True
    return dict(reset=r,protected=p,eligible=~p,edit=r,prior=a,memory=a*(~r),off=a*0,pulse=a,dry=a*0,rebuild=a.copy(),original=a,changed=a*(~r))

class History(unittest.TestCase):
    def test_graph(self):
        stages,cards,f=b.hierarchy()
        self.assertEqual((len(stages),len(cards),len(f)),(20,120,12))
        g=dot.make_graph('pilot')
        for k,t in stages.items():
            row=g['site.h_'+k];self.assertEqual(len(row['cards']),6)
            self.assertEqual(set(row['site_rules']),{'brick','metal','concrete','rubber','polymer','glass'})
            self.assertTrue(all(cards[c]['evidence'] for c in row['cards']))
        for k,p in [('site.h_hosts','K05'),('site.h_hosts','metal.decision'),('K06','site.h_review'),('S01','site.h_play'),('S06','site.h_reuse')]:
            self.assertIn(p,g[k]['requires'])
        self.assertEqual(len(dot.make_graph('brick')),31)
    def test_rebind(self):
        p=dot.read(dot.HOME/'pilot.json');p['site_families'].append('timber')
        with self.assertRaises(ValueError):dot.make_graph('pilot',p)
        p['bindings']['timber']=['K03']
        self.assertIn('timber.decision',dot.make_graph('pilot',p)['site.h_hosts']['requires'])
    def test_joint_packets(self):
        g=dot.make_graph('pilot');t=dict(g['site.h_brief'],input_pin='p',input_version='v',capture_requests={'a':{}})
        one=dict(ready=[t],held={});u=dot.packets(one,{})[0]
        self.assertEqual(u['checkpoint'],'03.3/brief/01');self.assertIn('reference_worklist',u)
        with self.assertRaises(ValueError):checkpoint.advance(one,{},u['id'],u['checkpoint'],'p','note','skip')
    def test_catalog(self):
        c=test_system.sample_catalog();o=c['observations'][-1]
        o.update(question='SITE.FLOW',site_id='west',anchor='sill',axis='up',order_basis='timestamp',attribution='observed')
        self.assertNotIn('SITE.FLOW',dot.plan(data=c)['reference_gaps'])
        o['control_id']=o['state_id'];self.assertIn('SITE.FLOW',dot.plan(data=c)['reference_gaps'])
        o['control_id']='C';c['sources'][-1]['medium']='generated_study'
        self.assertIn('SITE.FLOW',dot.plan(data=c)['reference_gaps'])
    def test_all_controls(self):
        d=check()
        self.assertEqual(d['unrelated_depth_changes'],0);self.assertEqual(d['order_changed_outside'],0)
        self.assertGreater(d['relocation_centroid_mm'],350)
    def test_barrier(self):
        a=np.zeros((64,280),dtype='f');mask=a>2;mask[20,:]=True
        f,h,w,q=route(a,a+.5,184,0,1,mask)
        self.assertFalse(f[:21].any());self.assertGreater(q['drained'],0);self.assertAlmostEqual(q['error'],0)
    def test_partition(self):
        a=np.arange(100,dtype='f').reshape(10,10)/100
        p=pages(a,6,3);v=dict(truth=a,**dict(zip('abcd',p)));b.borders(v)
        p[0][-1,3]=1
        with self.assertRaises(ValueError):b.borders(v)
    def test_interior(self):
        a=np.ones((11,10),dtype='f');p=pages(a,4,5);p[-1][2,2]=0
        with self.assertRaises(ValueError):stitch(p,a)
    def test_input_ranges(self):
        a=np.ones((10,12))
        for porosity in [a*1.1,a*np.nan,a*-.1]:
            with self.assertRaises(ValueError):route(a,porosity,6,0,1)
    def test_replay_controls(self):
        b.replay(replay_fields())
        for k,i,j in [('memory',4,5),('pulse',3,0),('rebuild',7,7),('dry',1,3),('off',0,0),('changed',0,1)]:
            a=replay_fields();a[k][i,j]=.31
            with self.assertRaises(ValueError):b.replay(a)
    def test_lineage(self):
        h=[dict(id='A',family='metal',born=0,end=3,frame='f',ports={'B':'fall'}),dict(id='B',family='brick',born=0,end=None,frame='s',ports={})]
        ev=[dict(id='leak',tick=1,owner='A',receiver='A',parents=[],kind='source',persistence='active'),dict(id='wash',tick=2,owner='A',receiver='B',parents=['leak'],kind='transfer',persistence='persistent')]
        t=b.hosts(h,['metal','brick']);b.ledger(ev,t)
        for m in [dict(tick=3),dict(tick=1),dict(parents=[]),dict(parents=['missing']),dict(id='leak')]:
            with self.assertRaises(ValueError):b.ledger([ev[0],dict(ev[1],**m)],t)
        t['A']['ports']['B']='sealed'
        with self.assertRaises(ValueError):b.ledger(ev,t)
    def test_orphan_removal(self):
        a=np.ones((4,4),dtype='f')
        es=[dict(id=k,field='on',op='add',layer=k,tick=i,parents=[] if i==0 else [str(i-1)]) for i,k in enumerate('0123')]
        self.assertEqual(set(run(es,{'on':a},a<0,['1'])),{'0'})
        with self.assertRaises(ValueError):run(es,{'on':a},a>0)
    def test_cook(self):
        x=np.arange(64,dtype='f').reshape(8,8)/64
        with tempfile.TemporaryDirectory() as d:
            g=Path(d)/'grids.npz';r=Path(d)/'runtime.npz'
            np.savez(g,truth=x,**dict(zip('abcd',pages(x,4,4))));np.savez(r,decoded=x)
            c=dict(site='a',renderer='b',tier='c',platform='d',camera='e',axes='xz',baseline='ref',units='mm',gpu_ms=.2,resident_mib=3,shimmer=.1,seam=.02,readback_abs=.003)
            v=dict(c,build='1',grids_sha256=digest(g),readback_sha256=digest(r),clients_match=True,collision_equal=True,sightlines_equal=True)
            b.receiver(v,b.limits(c),r,g)
            for bad in [dict(build=''),dict(clients_match=False),dict(gpu_ms=3),dict(seam=.1),dict(readback_sha256='bad')]:
                with self.assertRaises(ValueError):b.receiver(dict(v,**bad),c,r,g)
            np.savez(r,decoded=x+.01)
            with self.assertRaises(ValueError):b.receiver(dict(v,readback_sha256=digest(r)),c,r,g)
    def test_constant_crop(self):
        with self.assertRaises(ValueError):matches(dict(a=np.ones((8,8)),b=np.ones((8,8))))
