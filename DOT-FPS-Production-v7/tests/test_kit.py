import unittest,tempfile,sys,json
from pathlib import Path
from itertools import product
from copy import deepcopy
import dot,checkpoint,test_system
from kit import layout as l,bridge as b,audit as a,experiments as e
class Kit(unittest.TestCase):
    def test_index(self):
        st,c=b.hierarchy();self.assertEqual((len(st),len(c)),(24,144));g=dot.make_graph('pilot')
        self.assertTrue(all(len(t['cards'])==6 and g['yard.k_'+k]['cards']==t['cards'] for k,t in st.items()))
        for k,p in [('K05','yard.k_review'),('yard.k_window','glass.decision'),('site.h_play','yard.k_runtime'),('S06','yard.k_release')]:
            self.assertIn(p,g[k]['requires'])
    def test_packet(self):
        r=dict(dot.make_graph('pilot')['yard.k_survey'],input_pin='p',input_version='v',capture_requests={'KIT.MARK':{}})
        plan=dict(ready=[r],held={});u=dot.packets(plan,{})[0];self.assertEqual(u['checkpoint'],'03.5/survey/01')
        self.assertIn('reference_worklist',u)
        with self.assertRaises(ValueError):checkpoint.advance(plan,{},u['id'],u['checkpoint'],'p','note','skip')
    def test_catalog(self):
        c=test_system.sample_catalog();o=c['observations'][-1]
        o.update(question='KIT.MARK',kit_id='a',run_id='b',module='lamp',neighbour='gate',datum='floor',attribution='observed')
        self.assertNotIn('KIT.MARK',dot.plan(data=c)['reference_gaps'])
        o['neighbour']='lamp';self.assertIn('KIT.MARK',dot.plan(data=c)['reference_gaps'])
        o['neighbour']='gate';c['sources'][-1]['medium']='generated_study'
        self.assertIn('KIT.MARK',dot.plan(data=c)['reference_gaps'])
    def test_reorder(self):
        x,y=map(l.compile_run,'AB');self.assertEqual(l.transfer(x,y)['changed'],['service'])
        self.assertEqual(l.panel_map(y)['freight']['clear'],[1400,0,3400,2400])
    def test_slots(self):
        r=l.recipe();r['A']['run'][0],r['A']['run'][1]='desk','west'
        with self.assertRaises(ValueError):l.compile_run('A',r)
    def test_spans(self):
        self.assertEqual(a.stress()['layouts'],72);self.assertEqual(e.close_loop([3600,4800,3600,4800]),[0,0])
        with self.assertRaises(ValueError):e.close_loop([3600,4800,3600,4600])
    def test_oversize(self):
        with self.assertRaises(ValueError):l.part(dict(l.recipe()['stock']['desk'],hole=[3200,1400,1100]))
    def test_invalid_height(self):
        with self.assertRaises(ValueError):l.part(dict(l.recipe()['stock']['service'],hole=[1200,2300,100]))
    def test_wet_binding(self):
        r=l.compile_run('B');bank={k:l.read(a.D/(k+'.json')) for k in l.panel_map(r)}
        self.assertEqual(a.stock(r,bank)['wrapped'],34)
        bank['west']['wet']='wrong'
        with self.assertRaises(ValueError):a.stock(r,bank)
    def test_recolor(self):
        m=b.blind(a.D/'patches.npz')
        self.assertGreater(m['planted'],.999);self.assertLess(m['other'],.45)
        with self.assertRaises(ValueError):b.motif([[0]*50]*50,[[0]*50]*50)
    def test_source(self):
        x=l.read(a.D/'A-check.json')
        with self.assertRaises(ValueError):a.verify(l.compile_run('B'),x)
    def test_results(self):
        data=a.run();self.assertEqual(data,l.read(a.D.parent/'results.json'))
        self.assertEqual(data['B']['gates']['service']['clear'],228)
        self.assertEqual(sum(data[i]['pairs'] for i in 'AB'),6808)
    def test_placements(self):
        for n in 'AB':
            f=l.panel_map(l.compile_run(n))['service'];a.clearance(f,f['outlet'])
            with self.assertRaises(ValueError):a.clearance(f,620)
    def test_faults(self):
        res=e.diagnose();self.assertEqual(len(res['failures_caught']),11)
        self.assertEqual(res['change']['service']['count'],24)
    def test_grazing(self):
        self.assertGreater(e.comparison(260),0);self.assertLess(e.comparison(320),0)
        self.assertAlmostEqual(e.comparison(46*60/7-120),0)
    def test_cost(self):
        f=a.D/'A.json';c=dict(platform='test',gpu_ms=10,resident_mib=12,players=20,trace_mm=.2)
        v=dict(c,scene_sha256=b.digest(f),build='sim',trials=[dict(gate=k,direction=d,mode=m,agrees=True,capture='sim') for k,d,m in product(('service','freight'),('enter','exit'),('walk','crouch','sprint','camera','shot'))])
        b.runtime(v,c,f)
        for changed in [dict(gpu_ms=10.1),dict(trials=v['trials'][:-1]),dict(players=19),dict(scene_sha256='x')]:
            with self.assertRaises(ValueError):b.runtime(dict(v,**changed),c,f)
        with self.assertRaises(ValueError):b.runtime(v,c,f,v)

    def test_separate_controls(self):
        m=e.isolate()
        for k in ['height_only','width_only']:self.assertEqual(m[k]['different'],[])
        self.assertEqual(m['depth_only']['different'],m['combined']['different'])
        self.assertEqual(m['combined']['clear'],m['lock_angle']['clear'])
        self.assertEqual(len(set(m['combined']['different'])^set(m['lock_angle']['different'])),48)
