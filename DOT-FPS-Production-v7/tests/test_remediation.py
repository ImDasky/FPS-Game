import json,unittest,tempfile
from pathlib import Path
from copy import deepcopy
import dot
from remediation import bridge as b,groundcheck,paths
from PIL import Image
from kit import audit,layout

class Review(unittest.TestCase):
    def test_scope(self):
        g=dot.make_graph('pilot');q={k:r for k,r in g.items() if k.startswith('yard.qa_')}
        self.assertEqual(len(q),20);self.assertTrue(q.keys()<=set(g['yard.k_review']['requires']))
        for k,r in q.items():
            self.assertTrue(r['human'])
            self.assertEqual(len(r['cards']),6)
            self.assertEqual([b.cards()[cid]['actor'] for cid in r['cards']],list('EABCDF'))
            self.assertEqual(set(r['requires']),{'yard.k_fit','yard.k_view'})
        p=dot.packets(dict(ready=[dict(q['yard.qa_lining'],input_pin='i',input_version='v')],held={}),{})[0]
        self.assertEqual(p['part_review']['group'],'lining')
        self.assertIn('remediation/records/candidate.json',dot.used_sources(q['yard.qa_ground']))
    def test_verified_pack(self):
        self.assertEqual(b.report(),b.snapshot('report'))
        r=layout.read(b.P/'kit/lab/data/A.json');s=b.snapshot('reopen')
        audit.verify(r,s,expected_packed=56)
        with self.assertRaises(ValueError):audit.verify(r,s)
        s['packed']-=1
        with self.assertRaises(ValueError):audit.verify(r,s,expected_packed=56)
    def test_saved_pavement(self):
        self.assertEqual(json.loads(json.dumps(groundcheck.run())),b.snapshot('ground'))
    def test_bad_readbacks(self):
        x=[b.snapshot(n) for n in ['window','candidate','reference','reopen','windows','ground']]
        for idx,path,val in [(1,'controls',[]),(1,'images',{}),(3,'portals',{}),(4,'tests',[]),(5,'flat_control_faces',9),(5,'scene','wrong')]:
            saved=x[idx][path];x[idx][path]=val
            with self.assertRaises(ValueError):b.audit(*x)
            x[idx][path]=saved
        for name in b.peers:
            r=x[1]['records'][name];saved=r['sheet'];r['sheet']=''
            with self.assertRaisesRegex(ValueError,'receiver'):b.audit(*x)
            r['sheet']=saved
        x[1]['records']['desk.Footing']['family']='unassigned'
        with self.assertRaises(ValueError):b.audit(*x)
    def test_ledger(self):
        # Synthetic, disposable receipts. No production decisions are generated.
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);files={}
            for i,v in enumerate(sorted(b.views)):
                path=folder/(v+'.png')
                Image.new('RGB',(12,9),(i*25,2,5)).save(path)
                files[v]=dict(path=path.name,sha256=b.sha(path))
            who=dict(author='fixture A',reviewer='fixture F')
            for f in ['barriers','lining','window']:
                t=b.template(f);x=deepcopy(t);x.update(**who,decision='ACCEPT')
                x['groups']['g']=dict(family=f,review_note='fixture',files=files)
                for n,tgt in x['parts'].items():tgt.update(action={'revised':'revise','same':'retain','added':'add'}[tgt['delta']],basis='fixture',evidence_group='g')
                for tgt in x['removed'].values():tgt.update(replacement=['retired'],reason='fixture')
                for n in x['peers']:x['peers'][n]=n.replace('service.','freight.')+' control preserved'
                b.review(x,t,folder,who)
                for k in ['parts','removed','peers']:
                    if x[k]:
                        bad=deepcopy(x);bad[k].popitem()
                        with self.assertRaises(ValueError):b.review(bad,t,folder,who)
                for field,val in [('action','skip'),('basis',' '),('evidence_group',''),('fingerprint',[])]:
                    bad=deepcopy(x);next(iter(bad['parts'].values()))[field]=val
                    with self.assertRaises(ValueError):b.review(bad,t,folder,who)
                for field,val in [('reviewer','fixture A'),('decision','HOLD'),('scene','stale')]:
                    with self.assertRaises(ValueError):b.review(dict(x,**{field:val}),t,folder,who)
                bad=deepcopy(x);bad['groups']['g']['files'].pop('neutral')
                with self.assertRaises(ValueError):b.review(bad,t,folder,who)
                bad=deepcopy(x);bad['groups']['g']['files']['raking']=files['before']
                with self.assertRaises(ValueError):b.review(bad,t,folder,who)
            (folder/'installed.png').write_text('changed')
            with self.assertRaises(ValueError):b.review(x,t,folder,who)
    def test_route_scans(self):
        data=paths.compare()
        self.assertEqual(data,b.snapshot('routes'))
        for k,first,second in [('service',285.999,722.5),('freight',758,1083.5)]:
            for v,width in [('window',first),('candidate',second)]:
                bay=data[v]['bays'][k]
                self.assertEqual(bay['lanes'][0]['width'],width)
                self.assertLess(bay['bisected_width'],width)
                self.assertEqual(data[v]['scene'],b.snapshot(v)['scene'])
        self.assertEqual(data['candidate']['bays']['service']['lanes'][0]['edges'],['Base fold.008','End board.036'])
    def test_invalid_scans(self):
        doc=b.snapshot('candidate-paths')
        inv=b.snapshot('candidate')
        layout_a=layout.read(b.P/'kit/lab/data/A.json')
        for bad in [dict(doc,scene='wrong'),dict(doc,bays={}),dict(doc,z=[300,1200])]:
            with self.assertRaises(ValueError):paths.analyze(bad,inv,layout_a)
        doc['bays']['service']['boxes'].append(doc['bays']['service']['boxes'][0])
        with self.assertRaises(ValueError):paths.analyze(doc,inv,layout_a)
    def test_projection(self):
        x=(5000,7000)
        boxes=[['cargo',6020,6690],['pipe',5500,5570],['angle',6070,6800],['post',4930,5030]]
        expected=[470,450,200]
        for order in [boxes,list(reversed(boxes))]:
            self.assertEqual([i['width'] for i in paths.free_strips(x,order)],expected)
        self.assertEqual(paths.free_strips(x,boxes+[['block',4900,7300]]),[])
    def test_contradictory_hit(self):
        seq=[b.snapshot(n) for n in ['window','candidate','reference','reopen','windows','ground']]
        sample=seq[4]['tests'][0]
        sample['y_mm']=sample['limits_mm'][1]+1
        with self.assertRaisesRegex(ValueError,'Contradictory'):b.audit(*seq)
    def test_export_consistency(self):
        g=dot.make_graph('pilot')
        self.assertEqual({k:v for k,v in g.items() if k.startswith('yard.qa_')},dot.read(dot.HOME/'plans/Parts-Integrated.json'))
        self.assertEqual(g,dot.read(dot.HOME/'plans/Pilot-Integrated.json'))
        self.assertEqual(dot.card_index(),dot.read(dot.HOME/'plans/Inherited-Cards.json'))
        for k,v in g.items():
            if k.startswith('yard.qa_'):self.assertIn('PART-SCOPE',[r['id'] for r in v['regressions']])
    def test_disguised_duplicate_capture(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            f='lights';t=b.template(f);x=deepcopy(t)
            who=dict(author='maker',reviewer='reviewer')
            x.update(**who,decision='ACCEPT')
            for n,part in x['parts'].items():
                part.update(action={'revised':'revise','added':'add','same':'retain'}[part['delta']],basis='test',evidence_group='set')
            files={}
            for i,view in enumerate(sorted(b.views)):
                name=root/(view+'.png')
                Image.new('RGB',(20,12),(8,21,43)).save(name,compress_level=i)
                files[view]=dict(path=name.name,sha256=b.sha(name))
            x['groups']['set']=dict(family=f,files=files,review_note='test')
            with self.assertRaisesRegex(ValueError,'Repeated capture'):b.review(x,t,root,who)
            path=root/files[sorted(b.views)[0]]['path']
            path.write_text('placeholder')
            files[sorted(b.views)[0]]['sha256']=b.sha(path)
            with self.assertRaisesRegex(ValueError,'Unreadable evidence'):b.review(x,t,root,who)
