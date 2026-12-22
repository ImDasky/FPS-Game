import unittest, tempfile, copy,struct,zlib
from unittest.mock import patch
from forge import *
from probe import keymap
from area_sampling import area_bake
import workflow
class TestStudy(unittest.TestCase):
    def setUp(self):
        self.c=read()
        self.s=solve(self.c)
        self.base=keymap(self.s)
    def variant(self,**values):return solve(dict(self.c,**values))
    def test_dimensions(self):
        check_structure(self.s)
        self.assertEqual(len(self.s['brick_faces']),605)
        self.assertEqual(len(self.base),102)
        self.assertEqual(self.s['slabs_xz'],[[0,0,1400,3400],[3400,0,4800,3400],[1400,2400,3400,3400]])
    def test_height_variation(self):
        for h in [2900,3400,4400]:
            for w in [3200,4800,7200]:
                s=self.variant(clear_mm=[1000,w-1000,2100],size_mm=[w,h],drains_mm=[],keep_clear_mm=[],pin_mm={},suppress=[])
                check_structure(s)
                self.assertEqual(sum((r[2]-r[0]+10)*(r[3]-r[1]+10) for r in (a['rect_mm'] for a in s['brick_faces'])),w*h-(w-2000)*2100)
    def test_fail_closed(self):
        for d in [dict(wear=float('nan')),dict(cut_depth_mm=-1),dict(seed=True),dict(pixels_per_m=333),dict(unknown=0),dict(clear_mm=[1400,3500,2400]),dict(size_mm=[3900,3300]),dict(keep_clear_mm=[[30,10,10,10]]),dict(drains_mm=[-1])]:
            with self.subTest(edit=d),self.assertRaises(ValueError):self.variant(**d)
    def test_orphan(self):
        with self.assertRaisesRegex(ValueError,'orphan'):self.variant(suppress=['r001c010'])
    def test_protected_pin(self):
        with self.assertRaisesRegex(ValueError,'protected'):self.variant(keep_clear_mm=[[1041,1580,1100,1620]])
    def test_conflict(self):
        with self.assertRaisesRegex(ValueError,'conflicting'):self.variant(suppress=['r015c004'])
    def test_pin_survives_seed(self):
        for seed in [0,11,732,10001]:
            key='r015c004'
            self.assertEqual(self.base[key],keymap(self.variant(seed=seed))[key])
    def test_single_suppression(self):
        k=next(k for k,v in self.base.items() if not v['pinned'])
        alt=self.variant(suppress=self.c['suppress']+[k])
        self.assertEqual(keymap(alt),{i:v for i,v in self.base.items() if i!=k})
    def test_monotonic(self):
        new=keymap(self.variant(wear=.65))
        self.assertEqual(len(new),336)
        self.assertTrue(all(v==new[k] for k,v in self.base.items()))
    def test_extension(self):
        new=keymap(self.variant(size_mm=[5400,3400]))
        self.assertEqual({k for k,v in self.base.items() if new[k]!=v},{'r013c023','r025c023'})
    def test_order(self):
        a=field_data(self.c,self.s)
        reverse=dict(self.s,anchors=self.s['anchors'][::-1],brick_faces=self.s['brick_faces'][::-1])
        b=field_data(self.c,reverse)
        for k in a:self.assertTrue(np.array_equal(a[k],b[k]))
    def test_isolation(self):
        base=field_data(self.c,self.s)
        check(self.s,base)
        for edit,want in [(dict(cut_depth_mm=1),{'cut','exposure'}),(dict(runoff=0),{'stain'})]:
            c=dict(self.c,**edit)
            s=solve(c);m=field_data(c,s);check(s,m)
            self.assertEqual({k for k in base if not np.array_equal(base[k],m[k])},want)
    def test_bad_maps(self):
        m=field_data(self.c,self.s);m['stain'][m['quiet']]=.3
        with self.assertRaisesRegex(ValueError,'quiet zone'):check(self.s,m)
        m['stain']*=0;m['exposure'][~m['solid']]=.01
        with self.assertRaisesRegex(ValueError,'opening leak'):check(self.s,m)
    def test_fresh_build(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/'test'
            result=build(self.c,dest)
            self.assertEqual(result['quadrature'],[10,10])
            self.assertEqual(result,read(HOME/'example/manifest.json'))
            self.assertEqual((dest/'cut.png').read_bytes(),(HOME/'coverage-candidate/cut-area-320.png').read_bytes())
            for k,h in result['checksums'].items():self.assertEqual(digest(HOME/'example'/k),h)
            with self.assertRaisesRegex(ValueError,'exists'):build(self.c,dest)
    def test_area_files(self):
        # Independently read the branch 02 encoder's filter-zero 16-bit PNG data.
        data=read(HOME/'sampling-report.json')
        for row in data['rows']:
            p=row['ppm'];c=dict(self.c,pixels_per_m=p)
            for k,a in zip(['cut','exposure'],area_bake(c,self.s)):
                f=HOME/'coverage-candidate'/f'{k}-area-{p}.png'
                self.assertEqual(primitive.encode(a),f.read_bytes())
                if k=='cut':
                    buf=f.read_bytes();i=buf.index(b'IDAT');n=struct.unpack('>I',buf[i-4:i])[0]
                    raw=np.frombuffer(zlib.decompress(buf[i+4:i+4+n]),dtype=np.uint8).reshape(len(a),-1)
                    self.assertTrue(np.all(raw[:,0]==0))
                    arr=raw[:,1:].copy().view('>u2')
                    value=arr.sum(dtype=np.float64)/65535*6*(1000/p)**2
                    self.assertLess(abs(value/data['reference_mm3']-1),.0002)
                    self.assertLess(abs(row['area_u16_error_pct']),abs(row['raw_error_pct']))
class TestPlan(unittest.TestCase):
    def test_graph(self):
        self.assertEqual(workflow.plan('all')['steps'],117)
        self.assertEqual(workflow.plan()['steps'],101)
        self.assertEqual(workflow.plan('07')['steps'],69)
        self.assertEqual(workflow.plan()['prerequisites']['12'],['09','10'])
        self.assertEqual(workflow.plan()['prerequisites']['09'],['04','05','07','08'])
        with self.assertRaises(ValueError):workflow.plan('13')
    def test_source_hold(self):
        self.assertEqual(workflow.plan()['reference_gaps']['Q04']['status'],'REVIEW')
        self.assertEqual(workflow.plan(hold=['S04'])['reference_gaps']['Q04']['status'],'GAP')
    def test_receipt(self):
        x=workflow.plan()['eligible_batch'][0]
        r=dict(accepted=True,author='X',reviewer='X',artifact='fixture',revision='test',decision_record='mock',input_pin=x['input_pin'])
        state={'receipts':{x['id']:r}}
        self.assertEqual(workflow.plan(state03=state)['accepted'],0)
        r['reviewer']='Y'
        self.assertEqual(workflow.plan(state03=state)['accepted'],1)
        self.assertEqual(workflow.plan(state03=state,recipe=dict(read(),seed=3))['accepted'],0)
    def test_prereq(self):
        state={'receipts':{}}
        for _ in range(9):
            x=workflow.plan(state03=state)['eligible_batch'][0]
            state['receipts'][x['id']]=dict(accepted=True,author='X',reviewer='Y',artifact='fixture',revision='test',decision_record='mock',input_pin=x['input_pin'])
        a=workflow.plan(state03=state)
        self.assertFalse(a['eligible_batch']);self.assertIn('03.01.01',a['held']);self.assertFalse(a['review_complete'])
    def test_mock_schedule(self):
        mock=dict(families={},accepted=1,required_instances=1,brief='test',return_to_REF01={})
        with patch.object(workflow,'evaluate',return_value=mock):
            state={'receipts':{}}
            for _ in range(118):
                a=workflow.plan('all',state03=state);batch=a['eligible_batch']
                if not batch:break
                self.assertEqual(len(batch),len(set(x['actor'] for x in batch)))
                if a['held']:break
                for x in batch:state['receipts'][x['id']]=dict(accepted=True,author='X',reviewer='Y',artifact='fixture',revision='test',decision_record='mock',input_pin=x['input_pin'])
            self.assertEqual(a['accepted'],116);self.assertFalse(a['review_complete'])
            state['receipts']['03.13.10']['human']=True
            self.assertTrue(workflow.plan('all',state03=state)['review_complete'])
if __name__=='__main__':unittest.main()
