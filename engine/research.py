"""Research-only consensus; no execution or wallet access."""
import math
def assess(m):
    keys=('liquidity','change5m','change1h','buys','sells','cost_pct','age_seconds')
    if any(type(m.get(k)) not in (int,float) or not math.isfinite(m[k]) for k in keys):
        return {'decision':'WAIT','reason':'Missing or invalid evidence','votes':{}}
    l,p,h,b,s,c,a=(m[k] for k in keys)
    if min(l,b,s,c,a)<0 or a>30:
        return {'decision':'WAIT','reason':'Invalid or stale evidence','votes':{}}
    votes={'SNIPER': 2<p<10 and b>s*1.5,'TREND':0<p<10 and h>3,'REVERSAL':h<0 and 1<p<5,'GUARDIAN':l>=100000 and m.get('security_verified') is True,'COST':m.get('cost_verified') is True and p>3*c}
    candidate=votes['GUARDIAN'] and votes['COST'] and sum(votes[k] for k in ('SNIPER','TREND','REVERSAL'))>=2 and m.get('halt') is False
    return {'decision':'RESEARCH_CANDIDATE' if candidate else 'WAIT','votes':votes,'mode':'RESEARCH_ONLY'}
