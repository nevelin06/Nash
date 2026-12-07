"""Autonomous paper-only portfolio. No exchange execution."""
from decimal import Decimal
from paper import amount
from research import assess
class Portfolio:
    def __init__(self, capital):
        self.cash=amount(capital)
        self.initial=self.cash
        self.positions={}
        self.closed=[]
        self.halted=False
    def step(self, market, price, fee="0.005"):
        p=amount(price)
        f=Decimal(str(fee))
        if not f.is_finite() or not 0<=f<1: raise ValueError("invalid fee")
        key=market.get("market_id")
        if not isinstance(key,str) or not key.strip(): return "WAIT"
        if market.get("halt") is True: self.halted=True
        if key in self.positions:
            q,entry,cost=self.positions[key]
            if self.halted or p<=entry*Decimal(".97") or p>=entry*Decimal("1.06"):
                proceeds=q*p*(1-f)
                self.cash+=proceeds
                self.closed.append({"market_id":key,"net_pnl":str(proceeds-cost)})
                del self.positions[key]
                return "PAPER_SELL"
            return "HOLD"
        if self.halted or len(self.positions)>=3 or assess(market)["decision"]!="RESEARCH_CANDIDATE": return "WAIT"
        budget=min(self.cash,self.initial*Decimal(".02"))
        if budget<=0: return "WAIT"
        q=budget/(p*(1+f))
        self.cash-=budget
        self.positions[key]=(q,p,budget)
        return "PAPER_BUY"
    def snapshot(self):
        return {"mode":"PAPER_ONLY","cash":str(self.cash),"open_positions":len(self.positions),"closed":list(self.closed),"halted":self.halted}
