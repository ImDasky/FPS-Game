"""Adversarial, local controls. No network, Blender or real approvals."""
import json,copy,tempfile,unittest
from pathlib import Path
import numpy as np
import dot,checkpoint,test_system
from junction import model as m,bridge as b,audit as a
from quality import digest
D=a.D
class Junction(unittest.TestCase):
    def test_graph(self):
        g=dot.make_graph('pilot');st,c=b.hierarchy()
        self.assertEqual((len(st),len(c)),(22,132))
        for k,v in st.items():
            row=g['gate.j_'+k];self.assertEqual(len(row['cards']),6)
            for name in row['cards']:self.assertTrue(c[name]['procedure'] and c[name]['evidence'])
        for k,p in [('K05','gate.j_decision'),('gate.j_receiver','site.h_cook'),('site.h_play','gate.j_receiver'),('S06','gate.j_reuse'),('gate.j_seat','concrete.decision'),('gate.j_seal','rubber.decision')]:self.assertIn(p,g[k]['requires'])
        self.assertEqual(len(dot.make_graph('metal')),31)
    def test_waiver(self):
        g=dot.make_graph('pilot');r=dict(g['gate.j_survey'],input_pin='p',input_version='v',capture_requests={'JOIN.BOND':{}})
        data=dict(ready=[r],held={});v=dot.packets(data,{})[0]
        self.assertIn('reference_worklist',v)
        self.assertEqual(v['joint']['clear'],[1400,3400,2400])
        with self.assertRaises(ValueError):checkpoint.advance(data,{},r['id'],v['checkpoint'],'p','x','skip')
    def test_source(self):
        c=test_system.sample_catalog();o=c['observations'][-1]
        o.update(assembly_id='B4',host='stone',guest='steel',section_id='A',orientation='north',attribution='observed',question='JOIN.TURN')
        self.assertNotIn('JOIN.TURN',dot.plan(data=c)['reference_gaps'])
        o['host']='steel';self.assertIn('JOIN.TURN',dot.plan(data=c)['reference_gaps'])
        o['host']='stone';c['sources'][-1]['medium']='generated_study'
        self.assertIn('JOIN.TURN',dot.plan(data=c)['reference_gaps'])
    def test_geometry_reopened(self):
        r=a.controls();self.assertEqual(r['rays'],dict(tested=528,clear=252,blocked=276))
        self.assertEqual(r['edge_pairs'],1303);self.assertEqual(r['peak_seam_mm'],0)
        self.assertEqual(r['washers'],8)
    def test_foot(self):
        g=m.build();g['parts']=[t for t in g['parts'] if t['id']!='base.R']
        with self.assertRaisesRegex(ValueError,'plinth'):a.extents(g)
    def test_visible_intrusion(self):
        g=m.build();next(p for p in g['parts'] if p['id']=='L.core')['hi'][0]+=1
        with self.assertRaisesRegex(ValueError,'intrusion'):a.extents(g)
    def test_floating(self):
        g=m.build();g['studs'][2]['xyz'][1]-=.7
        with self.assertRaisesRegex(ValueError,'Floating'):a.extents(g)
    def test_unseated(self):
        g=m.build();g['studs'][2]['xyz'][0]=1382
        with self.assertRaisesRegex(ValueError,'washer'):a.extents(g)
    def test_overlap(self):
        g=m.build();next(p for p in g['parts'] if p['id']=='L.joint')['hi'][0]+=1
        with self.assertRaisesRegex(ValueError,'interference'):a.extents(g)
    def test_local_proxy(self):
        g=m.build();r=m.read(D/'readback.json');r['bounds']['proxy.0']=[[-700,-110,-1700],[700,110,1700]]
        with self.assertRaisesRegex(ValueError,'Bounds'):a.actual(g,r)
    def test_unbored(self):
        g=m.build();r=m.read(D/'readback.json');r['screws'][4][1][2]=0.
        with self.assertRaisesRegex(ValueError,'screw'):a.actual(g,r)
    def test_bad_ray(self):
        r=m.read(D/'readback.json')['probes'];v=next(p for p in r if p['first']);v['first']=None
        with self.assertRaisesRegex(ValueError,'Silhouette'):a.verify_probes(r)
        with self.assertRaisesRegex(ValueError,'Skipped'):a.verify_probes(r[:-1])
    def test_counterfactuals(self):
        cases=m.read(D/'drain.json');b.drainage(cases)
        for k in ['sealed','short','swap','long']:
            with self.assertRaises(ValueError):b.drainage(dict(cases,**{k:cases['normal']}))
        q=m.build();q['ramp']['yz'][1][1]=2
        with self.assertRaises(ValueError):m.drain(q)
    def test_seal(self):
        e=m.read(D/'interval.json');v=a.intervals(e);self.assertEqual(v,{'min':6.25,'max':13.75,'trials':16})
        e['allowance']['cut']=2.1
        with self.assertRaisesRegex(ValueError,'gap'):a.intervals(e)
    def test_section(self):
        c=dict(clear=[1400,3400,2400]);cuts=dict(L=[90,10],R=[90,10],H=[90,10],rough=[1300,3500,2500])
        b.cuts(cuts,c)
        with self.assertRaises(ValueError):b.cuts(dict(cuts,L=[91,10]),c)
    def test_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'w.npz'
            stations=np.arange(5,dtype='f');x=np.zeros((5,3),dtype='f');x[:,2]=stations
            for mirror,delta in [(1,0),(1,.7),(-1,0)]:
                np.savez(p,a=x,b=x+[delta,0.,0.],stations=stations,axis_a=[1.,0.,0.],axis_b=[0.,float(mirror),0.])
                if mirror==1 and delta==0:b.seam(p,.01)
                else:
                    with self.assertRaises(ValueError):b.seam(p,.01)
    def test_receiver(self):
        p=D/'readback.json';d=dict(gpu_ms=.5,resident_mib=5,trace_mm=.5)
        trials=[dict(direction=k,mode=v,matches=True,client_parity=True,capture_id=k+v) for k in ('entry','exit') for v in ('walk','sprint','crouch','camera','shot')]
        v=dict(d,build='X',platform='PC',artifact_sha256=digest(p),trials=trials)
        b.cooked(v,d,p,v)
        for bad in [dict(gpu_ms=.51),dict(build='Y'),dict(artifact_sha256='stale'),dict(trials=trials[:-1]),dict(trials=trials+trials[0:1])]:
            with self.assertRaises(ValueError):b.cooked(dict(v,**bad),d,p,v)
