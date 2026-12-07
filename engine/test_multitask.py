import unittest
from multitask import scan_batch
class BatchTests(unittest.TestCase):
    def test_dedup_and_fail_closed(self):
        r=scan_batch([{"market_id":"a"},{"market_id":"a"},{"market_id":"b"},None])
        self.assertEqual(r["evaluated"],2)
        self.assertTrue(all(x["decision"]=="WAIT" for x in r["results"]))
    def test_limit(self):
        self.assertEqual(scan_batch(({"market_id":str(i)} for i in range(100)),limit=5)["evaluated"],5)
    def test_worker_bounds(self):
        with self.assertRaises(ValueError): scan_batch([],workers=100)
    def test_parallel_consistency(self):
        m=[{"market_id":str(i)} for i in range(20)]
        self.assertEqual(scan_batch(m,workers=1)["results"],scan_batch(m,workers=4)["results"])
