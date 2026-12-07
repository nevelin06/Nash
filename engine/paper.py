"""Paper accounting only, explicit simulated fills, no execution."""
from decimal import Decimal
def amount(x):
    d=Decimal(str(x))
    if not d.is_finite() or d<=0: raise ValueError("positive finite amount required")
    return d
def round_trip(quantity, entry, exit, entry_fee, exit_fee):
    q,b,s=map(amount,(quantity,entry,exit))
    f,g=map(lambda x:Decimal(str(x)),(entry_fee,exit_fee))
    if any(not x.is_finite() or not 0<=x<1 for x in (f,g)): raise ValueError("invalid fee fraction")
    spent=q*b*(1+f)
    received=q*s*(1-g)
    return {"mode":"SIMULATED","cost":str(spent),"proceeds":str(received),"net_pnl":str(received-spent),"return_pct":str((received-spent)/spent*100)}
