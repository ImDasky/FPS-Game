import unittest,tempfile,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,PngImagePlugin
import dot,fixture32 as fixture, test_system
from response import bridge as b, signals as sig
from response.lab import probes
from response.lab import check as controls
class Response(unittest.TestCase):
    def test_stages(self):
        phases,cards,stock=b.hierarchy()
        self.assertEqual((len(phases),len(cards),len(stock)),(18,120,12))
        for f,v in stock.items():
            self.assertEqual(len(v),14)
            g=dot.make_graph(f)
            for k in phases:
                t=g[f+'.'+k];self.assertTrue(t['cards'] and t['procedure'] and t['files'])
                for cid in t['cards']:self.assertTrue(cards[cid]['evidence'] and cards[cid]['procedure'])
    def test_no_shortcut(self):
        g=dot.make_graph('pilot')
        for k,v in [('brick.finish','brick.r_pack'),('brick.r_pack','brick.r_filter'),('B07','brick.r_lobe'),('B06','brick.r_pigment'),('brick.repeat','brick.r_runtime'),('brick.decision','brick.r_encounter')]:
            self.assertIn(v,g[k]['requires'])
        self.assertIn('brick.RESPONSE',g['brick.r_capture']['questions'])
        self.assertNotIn('brick.RESPONSE',g['brick.basis']['questions'])
    def test_partial_capture(self):
        s=test_system.sample_catalog()
        s['observations'][-3]['angles_deg']=[10,15,10]
        self.assertIn('concrete.LOBE',dot.plan('concrete',s)['reference_gaps'])
    def test_generated_ancestry(self):
        s=test_system.sample_catalog()
        s['sources'][-1]['medium']='generated_study'
        self.assertIn('concrete.CHANGE',dot.plan('concrete',s)['reference_gaps'])
    def test_explicit_section(self):
        s=test_system.sample_catalog();del s['observations'][-2]['section_id']
        self.assertIn('concrete.STACK',dot.plan('concrete',s)['reference_gaps'])
    def test_no_training_on_holdout(self):
        c=fixture.contract();c['held_out']=['a']
        with self.assertRaises(ValueError):b.limits(c)
    def test_angles(self):
        for a in ['repeat','miss','negative','err']:
            d=fixture.angular()
            if a=='repeat':d['samples'][1]['angle_deg']=0
            if a=='miss':d['samples'].pop()
            if a=='negative':d['samples'][0]['observed'][0]=-.5
            if a=='err':d['samples'][2]['observed'][0]+=.09
            with self.assertRaises(ValueError):b.check_angles(fixture.contract(),d)
    def test_coverage(self):
        for k in ('weights','metallic','normal','roughness'):
            x=fixture.surface()
            if k=='weights':x[k][3,4,1]=.6
            if k=='metallic':x[k][3,4]=.5
            if k=='normal':x[k][1,1,2]=-1.
            if k=='roughness':x[k][1,1]=np.nan
            with self.assertRaises(ValueError):b.validate_signal(x,fixture.contract())
    def test_two_modes_of_water(self):
        for wet,key in [('absorbed','allowed'),('film','film_allowed')]:
            a=fixture.surface();a[wet][3,4]=1;a[key][3,4]=False
            with self.assertRaises(ValueError):b.validate_signal(a,fixture.contract())
    def test_midpoint(self):
        mid=sig.srgb(np.array(.5))
        self.assertAlmostEqual(float(mid),.735357,places=5)
        self.assertTrue(abs(float(sig.lin(.5))-.5)>.28)
    def test_normal_orientation(self):
        a=np.array([.6,0.,.8]);z=np.array([0.,0.,1.])
        np.testing.assert_allclose(sig.reorient(a,z),a)
        np.testing.assert_allclose(sig.reorient(z,a),a)
        n=sig.slope(np.indices((10,10))[1].astype('f'),1.)
        self.assertTrue((n[...,0]<0).all())
    def test_mip_variance(self):
        x=fixture.surface();x['normal'][...,2]=.8
        x['normal'][...,0]=.6;x['normal'][:,1::2,0]=-.6
        m=sig.mip(x);self.assertTrue(np.all(m['roughness']>x['roughness'][0,0]))
        self.assertAlmostEqual(m['moment'][0,0,2],.8,places=5)
    def test_mip_reject(self):
        for key,val in [('leaks',1),('phase',.5),('peak_error',.5),('shimmer',1.)]:
            m=fixture.mips();m['runs'][0][key]=val
            with self.assertRaises(ValueError):b.check_mips(fixture.contract(),m)
    def test_mips_incomplete(self):
        m=fixture.mips();m['runs'].pop()
        with self.assertRaises(ValueError):b.check_mips(fixture.contract(),m)
    def test_metadata_is_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            arr=np.arange(256,dtype='uint8').reshape(16,16)
            a,bp=Path(tmp)/'a.png',Path(tmp)/'b.png'
            t=PngImagePlugin.PngInfo();t.add_text('state','different label')
            Image.fromarray(arr).save(a);Image.fromarray(arr).save(bp,pnginfo=t)
            self.assertNotEqual(a.read_bytes(),bp.read_bytes())
            with self.assertRaises(ValueError):b.frame_change(a,bp)
    def test_rgb_data_normal_failures(self):
        for k,v in [('base',.03),('roughness',.4),('film',1),('metallic',.2)]:
            a=fixture.surface();a[k][0,0]=v
            with self.assertRaises(ValueError):b.compare(a,fixture.surface(),fixture.contract())
        a=fixture.surface();a['normal'][1,1]=[0.,.6,.8]
        with self.assertRaises(ValueError):b.compare(a,fixture.surface(),fixture.contract())
    def test_positive_and_counterfit(self):
        r=probes.fit();self.assertLess(r['held_out_max_relative_error'],.025)
        self.assertGreater(r['reject_held_out_max_relative_error'],.2)
    def test_sixteen_outputs(self):
        seen=set()
        for p in (dot.HOME/'response/lab/plates').glob('*.png'):
            with Image.open(p) as im:seen.add(hashlib.sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(seen),16)
    def test_real_fields(self):
        for f in ('metal','brick'):
            r=controls.sample(f)
            self.assertEqual(len(r['paired_plates']),10)
            self.assertEqual(len(r['levels']),4)
    def test_postcook_invalidates(self):
        case=test_system.Behavior('test_completed_simulation_never_publishes')
        case.setUp()
        try:
            case.to(31)
            self.assertTrue(case.check()['review_complete'])
            f=case.r['concrete.r_runtime']['files']['runtime']
            p=case.folder/f['path'];r=dot.read(p);r['gpu_ms']=2.1
            p.write_text(json.dumps(r));f['sha256']=b.digest(p)
            result=case.check()
            self.assertIn('Over runtime budget',result['held']['concrete.r_runtime'])
            self.assertIn('concrete.decision',result['held'])
            self.assertNotIn('concrete.r_mix',result['held'])
        finally:case.doCleanups()
    def test_reference_revision_scope(self):
        case=test_system.Behavior('test_completed_simulation_never_publishes')
        case.setUp()
        try:
            case.to(31);case.data['observations'][-3]['statement']='changed observation'
            r=case.check()
            self.assertIn('concrete.r_capture',r['held'])
            self.assertNotIn('concrete.form',r['held'])
            self.assertNotIn('concrete.r_ids',r['held'])
            self.assertIn('concrete.r_lobe',r['held'])
        finally:case.doCleanups()
