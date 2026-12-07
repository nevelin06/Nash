import unittest
from unittest.mock import patch,MagicMock
from discovery import normalize,discover
from uniswap_quote import quote
from autopilot import Portfolio
A="0x"+"a"*40
B="0x"+"b"*40
C="0x"+"c"*40
PAIR={"chainId":"base","pairAddress":A,"priceUsd":"1.2","baseToken":{"address":B,"symbol":"TEST"},"liquidity":None}
class IntegrationTests(unittest.TestCase):
    def test_normalize_and_veto(self):
        m=normalize(PAIR)
        self.assertEqual(m["price"],1.2)
        self.assertIsNone(m["liquidity"])
        self.assertEqual(Portfolio(20).step(m,m["price"]),"WAIT")
        self.assertIsNone(normalize(dict(PAIR,priceUsd="nan")))
        self.assertIsNone(normalize(dict(PAIR,chainId=[])))
    @patch("discovery.get")
    def test_discovery_dedup(self,get):
        get.side_effect=lambda path: [] if "profiles" in path else {"pairs":[PAIR,PAIR,None]}
        rows,errors=discover()
        self.assertEqual(len(rows),1)
        self.assertEqual(errors,[])
    @patch("uniswap_quote.urllib.request.urlopen")
    def test_quote(self,open_url):
        open_url.return_value.__enter__.return_value.read.return_value='{"routing":"CLASSIC","quote":{"output":{"amount":"1"}}}'
        self.assertEqual(quote(A,B,"100",C,"test")["mode"],"QUOTE_ONLY")
        with self.assertRaises(ValueError): quote(A,B,"0",C,"test")
        self.assertEqual(open_url.call_count,1)
