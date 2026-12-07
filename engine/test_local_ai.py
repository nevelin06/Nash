import unittest
from unittest.mock import patch
from local_ai import research
class LocalAITests(unittest.TestCase):
    @patch("local_ai.urllib.request.urlopen",side_effect=TimeoutError)
    def test_failure(self, mock):
        result=research({"symbol":"TEST"},"test")
        self.assertEqual(result["decision"],"WAIT")
        self.assertEqual(len(result["reports"]),3)
        self.assertTrue(all(r["status"]=="unavailable" for r in result["reports"]))
