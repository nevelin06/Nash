"""Read-only research dashboard and paper autopilot. No live orders."""
import json, os, time, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multitask import scan_batch
from discovery import discover
from autopilot import Portfolio
lock=threading.Lock()
portfolio=Portfolio(20)
state={"status":"starting","markets":[],"analysis":{},"portfolio":portfolio.snapshot()}
def refresh():
    while True:
        try:
            markets,errors=discover()
            result=scan_batch(markets,limit=300)
            # No verified timestamps, cost, or security from this feed. Entries abstain.
            for m in markets: portfolio.step(m,m["price"])
            new={"status":"observations_only" if markets else "feed_unavailable","received_at":time.time(),"markets":markets,"analysis":result,"portfolio":portfolio.snapshot(),"feed_errors":errors}
        except Exception:
            new={"status":"feed_unavailable","markets":[],"analysis":{},"portfolio":portfolio.snapshot()}
        with lock:
            state.clear();state.update(new)
        time.sleep(30)
ROOT=Path(__file__).resolve().parent.parent/"mobile"
if not ROOT.is_dir(): ROOT=Path(__file__).resolve().parent/"mobile"
STATIC={"/":"index.html","/index.html":"index.html","/app.js":"app.js","/sw.js":"sw.js","/icon.svg":"icon.svg","/manifest.json":"manifest.json"}
MIME={".html":"text/html; charset=utf-8",".js":"text/javascript; charset=utf-8",".svg":"image/svg+xml",".json":"application/json"}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in STATIC:
            path=ROOT/STATIC[self.path]
            if not path.is_file(): self.send_error(404);return
            body=path.read_bytes(); mime=MIME[path.suffix]
        elif self.path in ("/health","/research"):
            with lock: snapshot=dict(state)
            if snapshot.get("received_at") and time.time()-snapshot["received_at"]>90:
                snapshot.update(status="stale_or_unavailable",markets=[],analysis={})
            if self.path=="/health": snapshot={"status":snapshot["status"],"mode":"research_only"}
            body=json.dumps(snapshot,allow_nan=False).encode();mime="application/json"
        else:
            self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        if self.path=="/research" and self.headers.get("Origin")=="https://appassets.androidplatform.net":
            self.send_header("Access-Control-Allow-Origin","https://appassets.androidplatform.net")
            self.send_header("Vary","Origin")
        self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
if __name__=="__main__":
    threading.Thread(target=refresh,daemon=True).start()
    ThreadingHTTPServer((os.getenv("BIND","127.0.0.1"),int(os.getenv("PORT","8080"))),Handler).serve_forever()
