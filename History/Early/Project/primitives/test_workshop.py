import json, tempfile, hashlib, unittest, zlib
import numpy as np
from make import load, block, arrays, field, layout, plateaus, validate_mesh, HOME, make
from plan import graph, evaluate, read
class Geometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=load();cls.d=arrays(cls.r)
    def test_numeric_range(self):
        self.assertEqual(14,len(self.d))
        for a,w,h,_,_ in self.d.values():
            self.assertTrue(np.isfinite(a).all() and np.min(a)>=0 and np.max(a)<=1 and np.ptp(a)>0)
    def test_png_roundtrip(self):
        for k,(a,*_) in self.d.items():
            b=(HOME/'bench'/(k+'.png')).read_bytes()
            self.assertEqual(b[24:26],bytes((16,0)))
            n=int.from_bytes(b[33:37],'big')
            self.assertEqual(b[37:41],b'IDAT')
            y=np.frombuffer(zlib.decompress(b[41:41+n]),'u1').reshape(len(a),-1)
            self.assertFalse(y[:,0].any())
            u=np.frombuffer(y[:,1:].copy().tobytes(),'>u2').reshape(a.shape)
            self.assertLess(float(abs(u/65535.-a).max()),.502/65535)
    def test_cell_period(self):
        u,v=np.meshgrid(np.arange(-321,320,7)/512,np.arange(-123,451,9)/512)
        for x,y in [(1,0),(-1,1),(0,-1)]:
            for a,b in zip(layout(u,v),layout(u+x,v+y)):np.testing.assert_array_equal(a,b)
        self.assertEqual(len(np.unique(self.d['01_cell_ids'][0])),128)
    def test_periodic_noise_and_grains(self):
        x,y=np.meshgrid(np.arange(16)/16,np.arange(15)/16)
        for fn in [lambda x,y:field(x,y,22),lambda x,y:plateaus(x,y,2,64,.012,.068)]:
            np.testing.assert_allclose(fn(x,y),fn(x-1,y+1),atol=1e-12)
    def test_filter_failure_is_detected(self):
        from sampling import screen_trial
        rows=screen_trial(HOME/'bench')['results']
        self.assertEqual([i['mask_anchors'] for i in rows[:3]],[20480,2048,0])
        self.assertTrue(all(i['reference_anchors']==20480 for i in rows))
    def test_anchor_ownership(self):
        from anchors import place,stamp
        pts=place(self.r)
        self.assertEqual(pts,place(dict(self.r,samples=512)))
        self.assertEqual(len(pts),24)
        for n in [512,2048]:
            a=stamp(self.r,pts,n)
            y,x=np.nonzero(a>0)
            cell,d=layout((x+.5)/n,(y+.5)/n)
            self.assertTrue(np.all(d>0))
            self.assertEqual(set(cell),{p['cell'] for p in pts})
    def test_overlap_policy(self):
        from anchors import place,stamp
        pts=place(self.r)
        np.testing.assert_array_equal(stamp(self.r,pts,512),stamp(self.r,pts+pts,512))
    def test_mask_containment(self):
        for a,b in [('05_edge','01_face'),('07_exposure','07_chip'),('11_veins','11_leaf')]:
            self.assertFalse(np.any((self.d[a][0]>0)&(self.d[b][0]<=0)))
    def test_seed_isolation(self):
        d=arrays(dict(self.r,seed=800))
        self.assertEqual({k for k in d if not np.array_equal(d[k][0],self.d[k][0])},{'02_variation','06_pores','08_runoff','09_inclusions'})
    def test_section_and_feed(self):
        v=self.d['10_feed'][0][:,0]
        self.assertEqual(np.sum((v>np.roll(v,1)) & (v>np.roll(v,-1))),24)
        a=self.d['04_joint'][0][0]
        np.testing.assert_allclose(a,a[::-1],atol=1e-7)
        self.assertEqual(a[0],0);self.assertEqual(a[len(a)//2],1)
    def test_cut_transfer(self):
        cs=[]
        for length in (120,180):
            v,f=block(self.r,length)
            cs.append(length*60*40-validate_mesh(v,f))
            self.assertTrue(500<cs[-1]<560)
            self.assertTrue(3.9<40-np.min(v[v[:,2]>0,2])<=4.001)
        self.assertAlmostEqual(*cs,places=6)
        v,f=block(self.r,120,0)
        self.assertAlmostEqual(validate_mesh(v,f),288000)
    def test_defects(self):
        v,f=block(self.r,120)
        with self.assertRaises(ValueError):validate_mesh(v,f[:-1])
        with self.assertRaises(ValueError):validate_mesh(v,f[:,::-1])
        with self.assertRaises(ValueError):block(self.r,120,20)
    def test_held_out_mesh(self):
        v,f=block(self.r,150)
        self.assertAlmostEqual(150*60*40-validate_mesh(v,f),530.3008015896,places=4)
    def test_clean_rebuild(self):
        with tempfile.TemporaryDirectory() as t:
            dest=HOME.__class__(t)/'new'
            make(dest,self.r)
            manifest=read(HOME/'bench/manifest.json')
            for fn,h in manifest['checksums'].items():
                self.assertEqual(hashlib.sha256((HOME/'bench'/fn).read_bytes()).hexdigest(),h)
                if fn.endswith('.npy'):
                    np.testing.assert_allclose(np.load(HOME/'bench'/fn),np.load(dest/fn),atol=1e-6)
                if fn.endswith('.obj'):
                    # Parse positions from both exports. Avoid exact string comparisons across platforms.
                    def xyz(p):
                        return np.array([line.split()[1:] for line in p.read_text().splitlines() if line.startswith('v ')],float)
                    np.testing.assert_allclose(xyz(HOME/'bench'/fn),xyz(dest/fn),rtol=0,atol=1e-6)
            with self.assertRaises(ValueError):make(dest,self.r)
class Planner(unittest.TestCase):
    def test_graph(self):
        for i in range(1,12):graph([str(i).zfill(2)])
        _,t,d,o=graph([str(i).zfill(2) for i in range(1,12)])
        self.assertEqual(len(t),343)
        self.assertIn('05/02.12.06',d['07/02.07.08'])
        self.assertIn('03/02.12.13',d['07/02.12.13'])
    def test_hold(self):
        r=evaluate(['07'])
        self.assertFalse(r['families']['07']['reference_release_current'])
        self.assertEqual(r['return_to_REF01']['Q04']['status'],'REVIEW')
        self.assertEqual(r['return_to_REF01']['Q06']['status'],'GAP')
        self.assertEqual(evaluate(['07'],hold=['S04'])['return_to_REF01']['Q04']['status'],'GAP')
    def test_no_self_approval(self):
        r=evaluate(['01']);n=r['eligible_batch'][0]
        s={'receipts':{n['instance']:dict(artifact='fixture',author='one',reviewer='one',revision=1,decision_record='mock',input_pin=n['input_pin'],accepted=True)}}
        self.assertEqual(evaluate(['01'],state=s)['accepted'],0)
    def test_mock_release_and_revocation(self):
        # Fabricated metadata for a unit test in memory only. Never written to the actual catalog.
        c=read(HOME.parent/'ref01/depot.json')
        c['questions'].append(dict(id='R03',decision='mock profile',action='cite_link',accepts=['specified'],min_origins=1,follow_up='mock'))
        c['observations'].append(dict(id='TEST',question='R03',source='S04',source_revision=1,kind='specified',review='accepted',author='a',reviewer='b',review_record='mock',reviewed_brief_revision=1,statement='test',region='test',limit='test'))
        r=evaluate(['03'],c)
        self.assertFalse(r['families']['03']['reference_release_current'])
        state={'receipts':{},'reference_releases':{'03':dict(reference_pin=r['families']['03']['reference_pin'],scope='mock',reviewer='test',record='mock',human=True)}}
        for _ in range(31):
            n=evaluate(['03'],c,state)['eligible_batch'][0]
            state['receipts'][n['instance']]=dict(artifact='mock',author='a',reviewer='b',decision_record='mock',revision='test',input_pin=n['input_pin'],accepted=True,human=True)
        self.assertEqual(evaluate(['03'],c,state)['accepted'],31)
        self.assertEqual(evaluate(['03'],c,state,['S04'])['accepted'],1)
        state['receipts']['03/02.03.01']['revision']='changed'
        self.assertEqual(evaluate(['03'],c,state)['accepted'],9)
if __name__=='__main__':unittest.main(verbosity=2)
