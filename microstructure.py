"""Single-instrument, integer price-tick / quantity simulator."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize

@dataclass
class Order:
    id: str
    side: str
    price: int
    quantity: int
    sequence: int

class OrderBook:
    def __init__(self):
        self.orders={}; self.seen=set(); self.trades=[]; self.events=[]; self.sequence=0

    def submit(self,order_id,side,quantity,price=None):
        """Limit orders rest; market orders (price=None) cancel unfilled remainder."""
        if order_id in self.seen or side not in ("buy","sell") or type(quantity)!=int or quantity<=0 or (price is not None and (type(price)!=int or price<=0)):
            raise ValueError("invalid/duplicate order")
        self.seen.add(order_id); self.sequence+=1
        self.events.append({"event":"submit","id":order_id,"side":side,"quantity":quantity,"price":price})
        remaining=quantity; fills=[]
        opposite="sell" if side=="buy" else "buy"
        candidates=sorted((o for o in self.orders.values() if o.side==opposite),
                          key=lambda o:(o.price if side=="buy" else -o.price,o.sequence))
        for o in candidates:
            if price is not None and (o.price>price if side=="buy" else o.price<price): break
            size=min(remaining,o.quantity)
            trade={"maker":o.id,"taker":order_id,"price":o.price,"quantity":size,"aggressor":side}
            self.trades.append(trade); fills.append(trade); self.events.append({"event":"fill",**trade})
            remaining-=size; o.quantity-=size
            if o.quantity==0: del self.orders[o.id]
            if remaining==0: break
        if remaining and price is not None:
            self.orders[order_id]=Order(order_id,side,price,remaining,self.sequence)
        elif remaining:
            self.events.append({"event":"expire","id":order_id,"quantity":remaining})
        return {"filled":quantity-remaining,"remaining":remaining,"resting":bool(remaining and price is not None),"fills":fills}

    def cancel(self,order_id):
        if order_id not in self.orders: return False
        del self.orders[order_id]; self.events.append({"event":"cancel","id":order_id})
        return True

    def depth(self,side):
        if side not in ("buy","sell"): raise ValueError("invalid side")
        levels={}
        for o in self.orders.values():
            if o.side==side: levels[o.price]=levels.get(o.price,0)+o.quantity
        return sorted(levels.items(),reverse=side=="buy")

    def snapshot(self):
        b,a=self.depth("buy"),self.depth("sell")
        return {"bids":b,"asks":a,"spread":a[0][0]-b[0][0] if b and a else None,
                "mid":(a[0][0]+b[0][0])/2 if b and a else None,
                "imbalance":(b[0][1]-a[0][1])/(b[0][1]+a[0][1]) if b and a else None}

def vwap(trades):
    q=sum(t["quantity"] for t in trades)
    if q<=0: raise ValueError("no trades")
    return sum(t["price"]*t["quantity"] for t in trades)/q

def schedule(quantity,volumes):
    v=np.asarray(volumes,float)
    if type(quantity)!=int or quantity<0 or v.ndim!=1 or not np.isfinite(v).all() or (v<0).any() or v.sum()<=0: raise ValueError("invalid forecast")
    raw=quantity*v/v.sum(); qty=np.floor(raw).astype(int)
    qty[np.argsort(-(raw-qty),kind="stable")[:quantity-qty.sum()]]+=1
    return qty

def optimal_liquidation(quantity,periods,temporary_impact,risk_penalty):
    """Convex discrete execution: minimize eta sum(q²) + lambda sum(inventory²)."""
    if quantity<=0 or periods<2 or temporary_impact<=0 or risk_penalty<0: raise ValueError("invalid execution inputs")
    # Optimize normalized shares to reduce numerical conditioning problems.
    def objective(x): return temporary_impact*(x@x)+risk_penalty*np.sum((1-np.cumsum(x))**2)
    res=minimize(objective,np.ones(periods)/periods,bounds=[(0,1)]*periods,
                 constraints=[{"type":"eq","fun":lambda x:x.sum()-1}],method="SLSQP",options={"ftol":1e-12})
    if not res.success: raise RuntimeError(res.message)
    return quantity*res.x
