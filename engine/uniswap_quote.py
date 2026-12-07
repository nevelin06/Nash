"""Official Uniswap Base quote client. No signing, approvals or submission."""
import argparse, json, os, re, urllib.request
URL="https://trade-api.gateway.uniswap.org/v1/quote"
def quote(token_in,token_out,amount,swapper,api_key):
    for a in (token_in,token_out,swapper):
        if not isinstance(a,str) or not re.fullmatch(r"0x[0-9a-fA-F]{40}",a): raise ValueError("invalid EVM address")
    if token_in.lower()==token_out.lower(): raise ValueError("same token")
    if not isinstance(amount,str) or not re.fullmatch(r"[1-9][0-9]{0,77}",amount) or int(amount)>=2**256: raise ValueError("invalid atomic amount")
    if not api_key: raise ValueError("UNISWAP_API_KEY not configured")
    payload={"type":"EXACT_INPUT","tokenInChainId":8453,"tokenOutChainId":8453,"tokenIn":token_in,"tokenOut":token_out,"amount":amount,"swapper":swapper}
    req=urllib.request.Request(URL,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","x-api-key":api_key},method="POST")
    with urllib.request.urlopen(req,timeout=12) as response:
        result=json.load(response)
    if not isinstance(result,dict) or not isinstance(result.get("quote"),dict): raise ValueError("invalid quote response")
    return {"mode":"QUOTE_ONLY","routing":result.get("routing"),"quote":result["quote"]}
if __name__=="__main__":
    p=argparse.ArgumentParser(description="Read-only Base quote, amount in token atomic units")
    for arg in ("token_in","token_out","amount","swapper"): p.add_argument(arg)
    args=p.parse_args()
    print(json.dumps(quote(args.token_in,args.token_out,args.amount,args.swapper,os.getenv("UNISWAP_API_KEY")),indent=2))
