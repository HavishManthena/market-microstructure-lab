# Research notes: Market Microstructure Lab

Study price-time priority, order flow and the cost–risk trade-off in a transparent order simulator.

## Methodology
The book represents one instrument, with discrete ticks and integer quantities. Marketable orders consume the best opposite price, then oldest order at that price. Limit remainders rest; market remainders expire. The volume scheduler uses the largest-remainder method so integer allocations add to the order quantity. The liquidation objective is a simplified discrete quadratic temporary-impact term plus a penalty on inventory remaining after each interval.

## Research evidence
- [Almgren and Chriss (2001), Optimal Execution of Portfolio Transactions](https://www.risk.net/ja/node/2161150). Balances execution costs and uncertainty in liquidation; the implementation here is a simplified one-asset convex example, not full calibration.
- [SEC, Market Structure Data](https://www.sec.gov/marketstructure). Official market-structure information provides context for a future empirical exercise; no exchange-specific matching claims are made.

## Interpretation and failure conditions
No latency, queue cancellations outside submitted events, hidden liquidity, routing, auctions, exchange fees, maker rebates, or exchange-specific priority rules are simulated. Displayed imbalance is descriptive. Expected market volume must be forecast, not observed after placing orders. The liquidation objective is in normalized units, not a calibrated monetary implementation shortfall.

## Next experiment
Replay licensed order events with exchange timestamps and sequence IDs. Validate book snapshots against observed data, compare execution against arrival-price and VWAP benchmarks, and record model mismatch.
