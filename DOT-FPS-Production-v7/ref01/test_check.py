import itertools,unittest
from check import audit, workflow, ready, read,ROOT
class Test(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/'depot.json');self.g=read(ROOT/'hierarchy.json')
    def one(self,k):return audit(self.d)[0][k]['status']
    def test_routes(self):
        count=0
        for n in range(1,6):
            for r in itertools.combinations(self.g['routes'],n):
                tasks,edges=workflow(self.g,r);self.assertTrue('N01' in edges)
                done={}
                while len(done)<len(tasks):
                    batch=ready(self.g,r,{'accepted':done})
                    self.assertTrue(batch)
                    for t in batch:
                        done[t['id']]={'reviewer':'mock','artifact':'fixture','revision':1,'human':True}
                self.assertEqual([],ready(self.g,r,{'accepted':done}));count+=1
        self.assertEqual(count,31)
    def test_no_jump(self):
        with self.assertRaises(ValueError):ready(self.g,['desk'],{'accepted':{'P06':{'reviewer':'x','revision':1,'artifact':'x'}}})
    def test_expected(self):
        rows,c=audit(self.d)
        self.assertEqual([k for k,r in rows.items() if r['status']=='GAP'],['Q06','Q07','Q08','Q09','Q10'])
        self.assertTrue(all(c.values()));self.assertEqual(sum(x['status']=='REVIEW' for x in rows.values()),6)
    def test_mirrors(self):
        for s in self.d['sources'][4:7]:s['origin_group']='one'
        self.assertEqual('GAP',self.one('Q05'))
    def test_withdraw(self):
        self.assertEqual('GAP',audit(self.d,['S01'])[0]['Q01']['status'])
        self.assertEqual('REVIEW',audit(self.d,['S01'])[0]['Q02']['status'])
    def test_revisions(self):
        self.d['sources'][0]['revision']=2
        self.assertEqual('GAP',self.one('Q01'))
    def test_parent(self):
        self.d['sources'][0].update(parents=['S02'],parent_revisions={'S02':1})
        self.assertEqual('REVIEW',self.one('Q01'))
        self.assertEqual('GAP',audit(self.d,['S02'])[0]['Q01']['status'])
        self.d['sources'][1]['revision']=2
        self.assertEqual('GAP',self.one('Q01'))
    def test_preview(self):
        self.d['observations'][10]['kind']='inspected_asset'
        self.assertEqual('GAP',self.one('Q09'))
    def test_dispute(self):
        self.d['observations'][4]['review']='disputed'
        self.assertEqual('CONFLICT',self.one('Q05'))
    def test_independent(self):
        o=self.d['observations'][0]
        o.update(author='a',review='accepted',reviewer='a',review_record='mock',reviewed_brief_revision=1)
        self.assertEqual('REVIEW',self.one('Q01'))
        o['reviewer']='b';self.assertEqual('SUPPORTED',self.one('Q01'))
        self.d['revision']=2;self.assertEqual('REVIEW',self.one('Q01'))
    def test_measure(self):
        self.d['observations'][7]['kind']='measured'
        self.assertEqual('GAP',self.one('Q06'))
    def test_loop(self):
        self.d['sources'][0]['parents']=['S01']
        with self.assertRaises(ValueError):audit(self.d)
if __name__=='__main__':unittest.main(verbosity=2)
