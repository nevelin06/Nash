"""Bounded parallel research batches; never submits orders."""
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
from time import monotonic
from research import assess

def scan_batch(markets, workers=4, limit=100):
    if type(workers) is not int or not 1<=workers<=8:
        raise ValueError("workers must be 1..8")
    if type(limit) is not int or not 1<=limit<=1000:
        raise ValueError("limit must be 1..1000")
    started=monotonic()
    unique={}
    for market in islice(markets,limit):
        if not isinstance(market,dict): continue
        key=market.get("market_id")
        if isinstance(key,str) and key.strip() and key not in unique:
            unique[key]=dict(market)
    def evaluate(item):
        key,m=item
        try:
            result=assess(m)
        except Exception:
            result={"decision":"WAIT","reason":"Evaluation failed"}
        return {"market_id":key,**result}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(evaluate,unique.items()))
    results.sort(key=lambda r:r["decision"]!="RESEARCH_CANDIDATE")
    return {"mode":"RESEARCH_ONLY","evaluated":len(results),"elapsed_ms":round((monotonic()-started)*1000,2),"results":results}
