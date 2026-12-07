"""Local research service. No wallet, orders, or public exposure by default."""
import json, os, time, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multitask import scan_batch
lock=threading.Lock()
state={"status":"starting","markets":[],"analysis":{}}
def refresh():
    while True:
        try:
            with urllib.request.urlopen("https://api.dexscreener.com/latest/dex/search?q=SOL",timeout=12) as response:
                data=json.load(response)
            markets=[]
            for p in data.get("pairs",[])[:100]:
                if p.get("chainId")!="solana" or not p.get("pairAddress"): continue
                tx=p.get("txns",{}).get("m5",{})
                markets.append(dict(market_id=p["pairAddress"],symbol=p.get("baseToken",{}).get("symbol"),liquidity=p.get("liquidity",{}).get("usd"),change5m=p.get("priceChange",{}).get("m5"),change1h=p.get("priceChange",{}).get("h1"),buys=tx.get("buys"),sells=tx.get("sells"),cost_pct=None,age_seconds=None,security_verified=False,cost_verified=False,halt=False))
            result=scan_batch(markets)
            new={"status":"observations_only","received_at":time.time(),"markets":markets,"analysis":result}
        except Exception:
            new={"status":"feed_unavailable","markets":[],"analysis":{}}
        with lock:
            state.clear();state.update(new)
        time.sleep(30)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/health","/research"):
            self.send_error(404);return
        with lock:
            snapshot=dict(state)
        if time.time()-snapshot.get("received_at",0)>60:
            snapshot={"status":"stale_or_unavailable","markets":[],"analysis":{}}
        if self.path=="/health": snapshot={"status":snapshot["status"],"mode":"research_only"}
        body=json.dumps(snapshot,allow_nan=False).encode()
        self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
if __name__=="__main__":
    threading.Thread(target=refresh,daemon=True).start()
    ThreadingHTTPServer((os.getenv("BIND","127.0.0.1"),int(os.getenv("PORT","8080"))),Handler).serve_forever()
