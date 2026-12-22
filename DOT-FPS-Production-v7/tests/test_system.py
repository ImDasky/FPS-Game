"""Only simulated records in temporary directories. No visual or engine approvals."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest, json, copy
import numpy as np
import quality as q, dot, fixture32
root=dot.HOME
def sample_catalog():
    data=dot.read(root/'reference/catalog.json')
    for n,case in enumerate(('FORM','CONTEXT','CONTEXT','RESPONSE','LOBE','STACK','CHANGE')):
        k='test-only-'+str(n)
        data['sources'].append(dict(id=k,revision=1,origin_group=k,url='https://example.invalid/',locator='test',terms='test',medium='field_photo',credit='test',boundary='simulated only',parents=[],actions=['cite_link'],status='active'))
        data['observations'].append(dict(id='O'+k,region='test area',source=k,source_revision=1,question='concrete.'+case,kind=dict(FORM='measured',CONTEXT='observed',RESPONSE='calibrated',LOBE='calibrated',STACK='specified',CHANGE='observed')[case],statement='placeholder',limit='test only',quantity=dict(value=2,unit='mm',uncertainty=.1,method='test scale',check='test reading'),chart='test',profile='test',illumination='test',angles_deg=[0,42,70],radiometric_scale='mock',light_size='mock',control_id='A',state_id='B',source_or_exclusion='mock',section_id='mock',process='mock',review='accepted',reviewed_brief_revision=data['revision'],author='A',reviewer='B',review_record='test only'))
    return data
def limits():
    return dict(family='concrete',intent='relief',basis='Synthetic regression fixture only',units='mm',pitch=1,filter_mm=4,sample_error_limit_pct=.5,zones=dict(face=dict(role='feature',relief=[.45,4],broad=[.15,3],fine=[0,2],p95_error=.25,peak_error=.5,tilt_limit_deg=12)))
def manifest():
    c=dict(camera='rig',units='mm',exposure=0,receiver='test',specimen='test-1')
    return dict(**c,passes=[dict(**c,view=name,textures=False,bump=False,override='neutral',key_x=side,angle_from_normal=angle) for name,side,angle in [('left',-1,0),('right',1,0),('grazing',-1,75)]])
def sweep():
    return dict(accepted=True,resolutions=[160,320],phases=[0,.5],runs=[dict(resolution=a,phase=b,error_pct=.15,unstable_ids=0,mask_leaks=0) for a in [160,320] for b in [0,.5]])
def repeat():
    return dict(windows=3,seed_override_stable=True,planted_repeat_found=True,independent_context=True,unexplained_repeats=0)
def depth():
    a=np.sin(np.indices((48,48))[1]/4)
    return dict(depth=a,pitch=1.,face=np.ones(a.shape,dtype=bool))
class Behavior(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name);self.data=sample_catalog()
        self.state={'receipts':{},'versions':dict.fromkeys(dot.make_graph('concrete'),'test-version-1')}
        self.r=self.state['receipts']
    def check(self,hold=()):
        return dot.plan('concrete',self.data,self.state,self.folder,hold=hold)
    def approve_simulated_job(self):
        plan=self.check();self.assertFalse(plan['held'])
        row=plan['ready'][0];k=row['id'];step=k.split('.')[-1]
        r=dot.draft(plan,self.state,k)
        r.update(author='maker',reviewer='reviewer',scope='TEMP ONLY',decision='simulated',revision='test-1',accepted=True,human=True)
        for v in r['trials'].values():v.update(reject_detected=True,candidate_passed=True,receiver_checked=True,observations='sim',environment='sim',rollback='sim')
        for i in r['checks']:r['checks'][i]=dict(result='pass',record='synthetic fixture '+i)
        fs=r['files']
        for label in row['files']:
            p=self.folder/fs[label]['path'];p.parent.mkdir(parents=True,exist_ok=True)
            if fixture32.write_test(self,label,p,fs):pass
            elif label in ('depth','reduced_depth','import_depth'):
                with p.open('wb') as f:np.savez(f,**depth())
            elif label in ('left','right','grazing'):
                from PIL import Image
                a=np.arange(64,dtype='uint8').reshape(8,8)*dict(left=1,right=2,grazing=3)[label]
                Image.fromarray(a).save(p,format='PNG')
            elif label=='limits':p.write_text(json.dumps(limits()))
            elif label=='manifest':
                m=manifest();m['depth_sha256']=fs['depth']['sha256']
                for v in m['passes']:v['sha256']=fs[v['view']]['sha256']
                p.write_text(json.dumps(m))
            elif label=='sample_sweep':p.write_text(json.dumps(dict(**sweep(),exchange_sha256=fs['exchange']['sha256'],depth_sha256=fs['reduced_depth']['sha256'])))
            elif label=='engine_manifest':
                p.write_text(json.dumps(dict(accepted=True,platform='test',build='sim',depth_sha256=fs['import_depth']['sha256'],imported_exchange_sha256=self.r['concrete.transfer']['files']['exchange']['sha256'])))
            elif label=='comparison':p.write_text(json.dumps(repeat()))
            else:p.write_text('TEST PLACEHOLDER '+k+' '+label)
            fs[label]['sha256']=q.digest(p)
        self.r[k]=r
    def to(self,n):
        for _ in range(n):self.approve_simulated_job()
    def test_completed_simulation_never_publishes(self):
        self.to(31);p=self.check()
        self.assertTrue(p['review_complete'],p['held']);self.assertFalse(p['published'])
    def test_self_review(self):
        self.to(1);self.r['concrete.intake']['reviewer']=' Maker '
        self.assertIn('Self review',self.check()['held']['concrete.intake'])
    def test_change_evidence_and_propagate(self):
        self.to(8);(self.folder/'evidence/concrete.profile/scale').write_text('changed')
        p=self.check();self.assertIn('concrete.form',p['held']);self.assertNotIn('concrete.placement',p['held'])
    def test_hold_and_restore_origin(self):
        self.to(4);p=self.check(['test-only-2'])
        self.assertEqual(p['accepted'],1);self.assertEqual(self.check()['accepted'],4)
    def test_reference_revision(self):
        self.to(4);self.data['sources'][-4]['revision']=2
        self.assertIn('concrete.RESPONSE',self.check()['reference_gaps'])
    def test_repeated_origins(self):
        self.data['sources'][-5]['origin_group']='test-only-1'
        self.assertIn('concrete.CONTEXT',self.check()['reference_gaps'])
    def test_generated_preview_not_a_source(self):
        self.data['sources'][-5]['medium']='generated_study'
        self.assertIn('concrete.CONTEXT',self.check()['reference_gaps'])
    def test_unusable_quantity(self):
        self.data['observations'][-7]['quantity']['value']='rough'
        self.assertIn('concrete.FORM',self.check()['reference_gaps'])
    def test_changed_tool_input(self):
        self.to(8);self.state['versions']['concrete.profile']='test-version-2';p=self.check()
        self.assertIn('concrete.profile',p['held']);self.assertIn('concrete.form',p['held'])
        self.assertNotIn('concrete.placement',p['held'])
    def test_corrupt_cook_binding(self):
        self.to(31);f=self.r['concrete.cook']['files']['engine_manifest'];p=self.folder/f['path']
        p.write_text(json.dumps(dict(dot.read(p),imported_exchange_sha256='stale')));f['sha256']=q.digest(p)
        r=self.check();self.assertIn('Wrong cooked consumer',r['held']['concrete.cook']);self.assertIn('concrete.decision',r['held'])
    def test_future_template_not_an_approval(self):
        d=dot.draft(self.check(),self.state,'concrete.intake');self.assertFalse(d['accepted'])
        self.r['concrete.intake']=d;self.assertEqual(self.check()['accepted'],0)
    def test_checklist_progress_and_reset(self):
        p=self.check();r=dot.packets(p,self.state)[0];k=r['id']
        self.state['work']={k:dict(input_pin=r['input_pin'],checks={r['checkpoint']:dict(result='pass',record='test')})}
        self.assertEqual(dot.packets(p,self.state)[0]['completed'],1)
        self.state['versions'][k]='other';self.assertEqual(dot.packets(self.check(),self.state)[0]['completed'],0)
    def test_inherited_gaps_and_waivers(self):
        self.to(1);checks=self.r['concrete.intake']['checks']
        for v in checks.values():v.update(result='not_applicable',reason='test')
        self.assertEqual(self.check()['accepted'],0)
        checks.pop(next(iter(checks)));self.assertIn('Missing inherited',self.check()['held']['concrete.intake'])
    def test_no_missing_human(self):
        self.to(2);self.r['concrete.basis']['human']=False
        self.assertIn('Human',self.check()['held']['concrete.basis'])
    def test_containment(self):
        self.to(1);self.r['concrete.intake']['files']['control']['path']='../outside'
        self.assertIn('outside',self.check()['held']['concrete.intake'])
    def test_zone_drift_and_peak(self):
        a=self.folder/'a.npz';b=self.folder/'b.npz'
        d=depth();np.savez(a,**d);d['depth'][5,7]+=1.5;np.savez(b,**d)
        self.assertIn('face.peak_error',q.inspect(limits(),a,b)['failures'])
        d['face'][5,7]=False;np.savez(b,**d)
        with self.assertRaises(ValueError):q.inspect(limits(),a,b)
    def test_light_capture(self):
        for key,value in [('key_x',1),('exposure',-1),('textures',True),('bump',True),('override','finish')]:
            m=manifest();m['passes'][0][key]=value
            with self.assertRaises(ValueError):q.comparison(m)
    def test_sampling_and_phase(self):
        for patch in [dict(error_pct=.7),dict(mask_leaks=1),dict(unstable_ids=2),dict(phase=.5)]:
            s=sweep();s['runs'][0].update(patch)
            with self.assertRaises(ValueError):q.sweep(s,limits())
        s=sweep();s['runs'].pop()
        with self.assertRaises(ValueError):q.sweep(s,limits())
    def test_repeat_control(self):
        for key in repeat():
            r=repeat();r[key]=1 if key in ('windows','unexplained_repeats') else False
            with self.assertRaises(ValueError):q.repetition(r)
    def test_flat_noise_and_quiet_controls(self):
        r=q.run_examples(root);self.assertEqual(len(r['controls']),6);self.assertEqual(len(r['whole_panels']),8)
    def test_scopes_and_topology(self):
        for mode,n in [('pilot',385),('all',540),('timber,glass',62)]:
            g=dot.make_graph(mode);self.assertEqual(len(dot.order(g)),n)
            c=dot.card_index()
            for k,t in g.items():
                self.assertTrue(t['challenge'])
                self.assertTrue(set(t['cards'])<=c.keys())
                self.assertEqual(len(t['cards']),len(set(t['cards'])))
        g=dot.make_graph('pilot')
        for k,p in [('B06','brick.form'),('B04','brick.form'),('K05','brick.decision'),('K04','metal.decision'),('V12','fabric.decision'),('V11','polymer.decision')]:
            self.assertIn(p,g[k]['requires'])
        self.assertEqual(len([k for k,t in g.items() if not t['family'] and t.get('discipline')!='Assembly']),82)
    def test_real_neutral_captures(self):
        paths={k:root/'examples'/('relief-'+f+'.png') for k,f in [('left','clay'),('right','clay-right'),('grazing','clay-raking')]}
        q.capture_files(paths)
        paths['right']=paths['left']
        with self.assertRaises(ValueError):q.capture_files(paths)
    def test_reject_not_detected(self):
        self.to(8)
        self.r['concrete.form']['trials']['FORM-01']['reject_detected']=False
        self.assertIn('Controls failed',self.check()['held']['concrete.form'])
    def test_block_missing_regression(self):
        self.to(8)
        self.r['concrete.form']['trials'].pop('LIGHT-01')
        self.assertIn('Missing regression',self.check()['held']['concrete.form'])
    def test_reimport_actual_triangles(self):
        import recheck
        measured=recheck.report()
        self.assertEqual(measured['samples'],1082101)
        self.assertEqual(measured['peak_local_xz_mm'],[3,429])
        self.assertAlmostEqual(measured['p95_mm'],.95069,places=4)
    def test_area_export_provenance(self):
        record=dot.read(root/'tools/example/manifest.json')
        self.assertEqual(record['quadrature'],[10,10])
        for k,v in record['checksums'].items():self.assertEqual(q.digest(root/'tools/example'/k),v)
        for k,v in record['dependencies'].items():self.assertEqual(q.digest(root/'tools'/k),v)
    def test_new_reference_wiring(self):
        p=dot.read(root/'pilot.json');p['extra_questions']={'B08':['Q09','Q11']}
        g=dot.make_graph('pilot',p)
        self.assertIn('Q09',g['B08']['questions'])
        self.assertIn('Q07',g['brick.finish']['questions'])
        self.assertIn('R10',g['brick.basis']['questions'])
    def test_one_checkpoint_at_a_time(self):
        import checkpoint
        p=self.check();job=dot.packets(p,self.state)[0]
        args=(p,self.state,job['id'],job['checkpoint'],job['input_pin'],'unit-test')
        w=checkpoint.advance(*args)
        self.assertNotIn('work',self.state)
        self.assertEqual(dot.packets(p,w)[0]['completed'],1)
        self.assertEqual(w['receipts'],{})
        with self.assertRaises(ValueError):checkpoint.advance(p,w,*args[2:])
    def test_no_work_on_unversioned_input(self):
        import checkpoint
        self.state['versions']={};p=self.check();j=dot.packets(p,self.state)[0]
        with self.assertRaises(ValueError):checkpoint.advance(p,self.state,j['id'],j['checkpoint'],j['input_pin'],'no version')
    def test_capacity(self):
        p=dot.plan('all');slots=[t['actor'] for t in p['ready']]
        self.assertEqual(len(slots),len(set(slots)));self.assertLessEqual(len(set(slots)-{'DOT'}),6)
        self.assertEqual(len(dot.plan()['reference_gaps']),78);self.assertFalse(p['published'])
    def test_disconnected_addition(self):
        project=dot.read(root/'pilot.json')
        project['tasks'].append(dict(project['tasks'][0],id='loose'))
        with self.assertRaises(ValueError):dot.make_graph('pilot',project)
    def test_selective_both_land_and_feature(self):
        self.assertIn('reflection',dot.make_graph('metal')['metal.form']['files'])
        self.assertIn('motion',dot.make_graph('fabric')['fabric.form']['files'])
        self.assertIn('transmission',dot.make_graph('glass')['glass.form']['files'])
if __name__=='__main__':unittest.main()
