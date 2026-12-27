from microstructure import *
def run():
    b=OrderBook()
    for id,s,q,p in [("A","buy",30,999),("B","sell",20,1001),("C","sell",35,1001),("D","sell",40,1003)]:
        b.submit(id,s,q,p)
    before=b.snapshot(); fill=b.submit("T","buy",65,1002); after=b.snapshot()
    return {"data":"synthetic order flow, integer ticks","before":before,"order":fill,"after":after,
            "events":b.events,"vwap_ticks":vwap(b.trades),
            "twap":schedule(1000,[1]*6).tolist(),"forecast_vwap":schedule(1000,[5,3,2,2,3,5]).tolist(),
            "risk_aware_schedule":optimal_liquidation(1000,6,1,.3).tolist()}

if __name__ == "__main__":
    import json
    print(json.dumps(run(),indent=2,allow_nan=False))
