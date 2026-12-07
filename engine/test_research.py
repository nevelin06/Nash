import unittest
from research import assess
class TestResearch(unittest.TestCase):
    def setUp(self):
        self.m=dict(liquidity=200000,change5m=4,change1h=8,buys=50,sells=10,cost_pct=.5,age_seconds=2,security_verified=True,cost_verified=True,halt=False)
    def test_candidate(self): self.assertEqual(assess(self.m)['decision'],'RESEARCH_CANDIDATE')
    def test_vetoes(self):
        for k,v in [('security_verified','true'),('cost_verified',False),('halt',True),('age_seconds',31),('liquidity',1),('cost_pct',9),('buys',float('nan')),('sells',-1),('change5m',100)]:
            with self.subTest(k=k): self.assertEqual(assess(dict(self.m,**{k:v}))['decision'],'WAIT')
    def test_missing(self): self.assertEqual(assess({})['decision'],'WAIT')
if __name__=='__main__': unittest.main()
