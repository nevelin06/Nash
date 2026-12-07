"""Public market observations; never certify token safety or executable prices."""
import json, math, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
BASE="https://api.dexscreener.com"
CHAINS={"base","solana","ethereum"}
def get(path):
    with urllib.request.urlopen(BASE+path,timeout=8) as response:
        return json.loads(response.read(4_000_001))
def obj(x):
    return x if isinstance(x,dict) else {}
def number(x):
    if isinstance(x,bool): return None
    try:
        n=float(x)
        return n if math.isfinite(n) else None
    except (TypeError,ValueError,OverflowError): return None
def address(chain,x):
    if not isinstance(x,str): return False
    return bool(re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}" if chain=="solana" else r"0x[0-9a-fA-F]{40}",x))
def normalize(p):
    p=obj(p); chain=p.get("chainId"); pair=p.get("pairAddress")
    if not isinstance(chain,str) or chain not in CHAINS or not address(chain,pair): return None
    price=number(p.get("priceUsd"))
    if price is None or price<=0: return None
    token=obj(p.get("baseToken")); tx=obj(obj(p.get("txns")).get("m5")); changes=obj(p.get("priceChange"))
    return dict(market_id=chain+":"+ (pair if chain=="solana" else pair.lower()),chain=chain,
        symbol=str(token.get("symbol","Unknown"))[:40],token_address=token.get("address") if address(chain,token.get("address")) else None,
        price=price,liquidity=number(obj(p.get("liquidity")).get("usd")),
        change5m=number(changes.get("m5")),change1h=number(changes.get("h1")),buys=number(tx.get("buys")),sells=number(tx.get("sells")),
        cost_pct=None,age_seconds=None,security_verified=False,cost_verified=False,halt=False)
def discover():
    paths=["/latest/dex/search?q=SOL","/latest/dex/search?q=ETH","/token-profiles/latest/v1"]
    errors=[]
    def safe(path):
        try: return get(path)
        except Exception: return None
    with ThreadPoolExecutor(max_workers=3) as pool:
        data=list(pool.map(safe,paths))
        pairs=[]
        for result in data[:2]:
            items=obj(result).get("pairs")
            if isinstance(items,list): pairs.extend(items[:100])
            else: errors.append("search unavailable")
        profiles=data[2]
        groups={c:[] for c in CHAINS}
        if isinstance(profiles,list):
            for item in profiles[:100]:
                item=obj(item); c=item.get("chainId"); a=item.get("tokenAddress")
                if isinstance(c,str) and c in groups and address(c,a) and a not in groups[c] and len(groups[c])<20: groups[c].append(a)
        else: errors.append("profiles unavailable")
        urls=["/tokens/v1/"+c+"/"+",".join(groups[c]) for c in sorted(groups) if groups[c]]
        for result in pool.map(safe,urls):
            if isinstance(result,list): pairs.extend(result[:200])
            else: errors.append("profile pools unavailable")
    unique={}
    for p in pairs:
        m=normalize(p)
        if m: unique.setdefault(m["market_id"],m)
    return list(unique.values())[:300],errors
