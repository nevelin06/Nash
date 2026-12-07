import unittest
from autopilot import Portfolio
class AutopilotTests(unittest.TestCase):
    def test_missing_evidence(self):
        p=Portfolio(100)
        self.assertEqual(p.step({"market_id":"x"},1),"WAIT")
        self.assertEqual(p.cash,100)
    def test_roundtrip(self):
        p=Portfolio(100)
        m=dict(market_id="x",liquidity=200000,change5m=4,change1h=5,buys=20,sells=5,cost_pct=.2,age_seconds=1,security_verified=True,cost_verified=True,halt=False)
        self.assertEqual(p.step(m,100),"PAPER_BUY")
        self.assertEqual(p.step(m,107),"PAPER_SELL")
        self.assertGreater(p.cash,100)
    def test_halt(self):
        p=Portfolio(100)
        self.assertEqual(p.step({"market_id":"x","halt":True},1),"WAIT")
        self.assertTrue(p.halted)
