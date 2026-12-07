import unittest
from decimal import Decimal
from paper import round_trip
class PaperTests(unittest.TestCase):
    def test_profit(self): self.assertEqual(Decimal(round_trip(1,100,110,.01,.01)["net_pnl"]),Decimal("7.90"))
    def test_fee_loss(self): self.assertLess(Decimal(round_trip(1,100,100,.01,.01)["net_pnl"]),0)
    def test_invalid(self):
        for value in ("NaN",-1,0):
            with self.assertRaises(ValueError): round_trip(value,100,110,0,0)
