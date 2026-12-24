# Order-flow research specialist (synthetic replay, not trading advice)

## Provenance and licensing

The previously reviewed public repository [Tredye Order Block Terminal](https://github.com/rohitprasad-code/tredye-noti) documents a five-vote flow model, price-bin profiles, order-block lifecycle and forward alert measurements. Our module independently implements those published **quantitative methods** in Python; it does **not** contain upstream source, call a proprietary endpoint, embed the third-party UI, reuse market recordings, or claim equivalence to its live engine.

The audited upstream checkout was `c3c9d1761c91f46cc257eee7a0b83a12e9bbd4e3`. The README calls its code MIT-licensed, but the tracked LICENSE was empty at that commit and several code comments describe ports from a separate web bundle. Retaining a source attribution is appropriate; wholesale source reuse, copying a license with an invented copyright owner, or incorporating a third-party service is not. References: [README](https://github.com/rohitprasad-code/tredye-noti/blob/c3c9d1761c91f46cc257eee7a0b83a12e9bbd4e3/README.md), [upstream order-block validation](https://github.com/rohitprasad-code/tredye-noti/blob/c3c9d1761c91f46cc257eee7a0b83a12e9bbd4e3/docs/ORDER_BLOCK_BACKTEST.md), [ranking](https://github.com/rohitprasad-code/tredye-noti/blob/c3c9d1761c91f46cc257eee7a0b83a12e9bbd4e3/docs/ORDER_FLOW_RANKING.md). Upstream's reported order-block-only effect did not cover typical costs in its test; its flow-plus-order-block strategy remains unvalidated for our system.

## Research architecture

```
Completed candles + timestamped tape/depth
       -> validate -> cumulative grouped profile and five confluence votes
       -> confirmed zone lifecycle -> ranked research snapshot
       -> deduplicated illustrative alert -> matured outcomes ledger
       -> read-only specialist evidence (ABSTAIN)
```

The public API `GET /orderflow/demo` and static `ui/public/orderflow.json.gz` contain matching data. The demo's 24 imaginary instruments, six sectors and 75 completed five-minute observations are the existing deterministic candle fixture. A seeded simulator explicitly constructs discrete prices, integer quantities and aggressor-side labels totaling each completed bar's volume; it also generates independent simulated resting book sizes at five levels. **None are exchange observations**; fabricated aggressor labels are used to test data contracts, never infer real tape from candle direction. They are purposely not a realistic microstructure simulator or predictor.

- VWAP weights all complete tape prints by executed quantity. POC is the highest traded-volume bin, with stable lower-price tie breaking; fixed bin width uses the first opening price only (0.25%, at least one paise).
- Buying share is cumulative synthetic buyer-aggressor quantity divided by observed session quantity. CVD is that volume minus seller-aggressor quantity. Resting depth imbalance uses separate bid/ask quantity totals, on the `[-100,+100]` percent scale.
- Votes: price vs VWAP and POC neutral within 0.03%; buy-share neutral within one percentage point of 50%; CVD neutral within 0.1% of cumulative volume; depth imbalance neutral within 2 percentage points. Missing input remains MISSING; ties are FLAT. Signed score is bull votes minus bear votes; agreement is the larger direction count. **These votes are correlated**: buy share and CVD are algebraically linked for one complete session, VWAP and POC share prints. Five votes are not five statistically independent confirmations.
- 0–100 strength is a relative heuristic (40 agreement; 20 buy share; 15 cumulative rupee delta; 10 book imbalance; 15 VWAP deviation in trailing candle-range units). Scaling uses same-time universe P90 floors. No model probability, forecast or calibrated confidence. The private single-symbol endpoint omits cross-sectional strength.
- Order-block zones use the high/low of an opposite candle preceding a confirmed 1–3-bar structure-breaking impulse. The first qualifying close breaks the prior seven-bar extreme with movement of 1.8 times the average of the preceding up-to-14 candle ranges. The first break and impulse strength freeze. Retest uses observed subsequent candle intersection. IN_ZONE, UNTESTED, RETESTED_HELD and MITIGATED are distinct; a close beyond the invalidation edge is permanent. Quality and proximity screen are heuristic; invalidated/wide/out-of-range blocks can appear for context but are ineligible for alerts. Fresh, small aligned blocks outrank stale/excessively strong impulses.
- Alerts are exploratory: after six completed observations, four or more agreeing votes from five available fields, plus transition to strong flow or first matching valid retested zone; three-bar symbol cooldown. No paper or real order is created. At the alert's close, directional reference price is frozen. Only a later completed close at the requested 5/15/30/60-minute horizon counts (pending remains null). MFE/MAE only use observed subsequent highs/lows; they are not assumed fills or costs. Each frame shows the latest 24 alerts; full ledger summary counts all alerts as of that point. No future rows can alter an already-replayed frame.
- Every candidate has typed-compatible timestamped specialist evidence, explicit limitations, missing fields and an ABSTAIN stance. The original paper ledger, portfolio, risk gate, models and RAG stay separate. No synthetic rank can trigger a paper order or a broker action.

## Private recorded-replay input

`POST /orderflow/research` uses the existing fail-closed local private-market authorization (`AGENTIC_MARKET_PRIVATE_USE=1`, a >=24-char `AGENTIC_MARKET_LOCAL_TOKEN`, request header `X-Local-Market-Token`). The token is configured privately, never in public JS. It takes an explicitly supplied single-symbol recording and returns research only, `Cache-Control: no-store`; nothing is persisted, transmitted to a provider/LLM, or used to trade.

Example historical/import payload, not an assertion of real provider data:

```json
{
  "symbol": "EXAMPLE",
  "bars": [{
    "time": "2026-01-05T09:20:00+05:30",
    "open": 100, "high": 102, "low": 99, "close": 101, "volume": 10,
    "prints": [
      {"observed_at":"2026-01-05T09:19:59+05:30","price":101,"quantity":10,"side":"BUY"}
    ],
    "depth":{"observed_at":"2026-01-05T09:19:58+05:30","bid_quantity":150,"ask_quantity":50}
  }]
}
```

1–75 contiguous standard-session five-minute candle **close** times starting at 09:20 IST, with timezone (UTC or IST accepted; session checks convert to Asia/Kolkata), valid OHLC, nonnegative integer volumes, <=500 chronological prints inside each completed candle. Price must stay within the bar and supplied quantity cannot exceed bar volume; explicit BUY, SELL or UNKNOWN. A complete session tape is required for VWAP/POC/profile, and completely classified side labels for buying share/CVD. Missing tape, unknown aggressors and missing or stale book data become missing evidence; depth older than 30 seconds relative to the chosen bar close is stale, future depth rejected. A historical tape is deliberately labelled a recorded import, not live. The shared pure functions `aggregate_tape`, `evaluate_confluence`, `block_origins`, `classify_zone`, `order_block` can be called by a future validated streaming adapter.

## Release gates

Run from repository root, with backend requirements installed:

```sh
python -m backend.orderflow
python -m unittest discover -s tests -p 'test_orderflow.py'
```

Before any real NSE F&O paper validation: authorize official data provider for intended private use; record timestamps, bid/ask levels, executed-trade quantity and sufficiently classified aggressors; never mistake top-of-book liquidity or tick-direction approximations for measured execution; validate per-instrument lot, expiry, tick size, OI, exchange session/holidays, quotes, fees/slippage, partial fill/no-lookahead, stale and reconnect behavior. Run forward paper with matched baselines, net after realistic costs and untouched out-of-sample validation. The demo's forward directional returns and edge summaries are synthetic and not money earned, trade P&L, or predictive accuracy. No funded account or order routing here.
