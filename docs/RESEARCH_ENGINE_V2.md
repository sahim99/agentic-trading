# Agentic Trading — final research engine and model roadmap
**Status:** reviewed proposal, not implemented. Current deployed app is an offline paper-only deterministic research baseline. This document incorporates an independent high-reasoning architecture review; no claim that it came from Claude. No broker order endpoint or guaranteed return.

## Core architecture: separate research and execution
```
Authorized market data + permitted timestamped public events
  -> append-only event store / gap detection / event-time watermark
  -> deterministic point-in-time feature snapshot
     | FAST: numerical model (shadow) -> deterministic paper risk supervisor
     | SLOW: bounded LangGraph research specialists -> evidence review (shadow)
  -> validated proposal/evidence trace -> paper simulator -> audit ledger
  -> replay/live-paper UI + offline evaluation / model registry
```
The LLM does not calculate quotes, place orders, control risk or silently change policy. Research recommendations are evaluated in shadow mode. Deterministic paper policies are independently versioned. Any actual securities transaction is the account owner's own action.

## P0 — mandatory foundations
1. **Entitlements and data security:** obtain Flattrade account-owner authorization and confirm quote/history, storage/replay, LLM-provider transfer and display/redistribution terms. No public real quote data, no API secrets in UI, logs or LLM. Whitelist only read-only endpoints and isolate connector. Use official RBI RSS and NSE disclosures where lawful; do not scrape around restrictions. News is untrusted input, never instructions.
2. **Point-in-time ingestion:** canonical event contract includes source, immutable event ID, exchange timestamp, receive timestamp, first observed/published timestamp, sequence, full contract identity/expiry/lot/tick version, session, bid/ask, depth if entitled, and quality flags. Append corrections rather than rewriting history. Reconnect/backfill, dedup, order out-of-sequence data within measured tolerance; gap or stale contract -> explicit abstention. Multi-contract pipelines use event-time watermark and freshness policy; never silently forward-fill stale legs. Persist only permitted history.
3. **Fast/slow scheduling:** fast feature and risk path runs locally, independent of the LLM. Calculate rolling features/volatility/returns, liquidity, and option Greeks/OI only when genuine inputs support them. Fast numeric prediction (shadow) uses versioned snapshots. Slow LangGraph branches use evidence snapshots for event/market regime interpretation, independent skeptic, synthesis. Coalesce changes, cache by snapshot/model/prompt hash, bound concurrency and deadlines, label expired outputs. Slack time or downtime is represented explicitly; no every-tick LLM. 
4. **LLM provider and contract:** Groq free plan candidate, local Ollama optional if hardware supports it; neither paid fallback nor cross-project secret reuse. Groq public limits for gpt-oss-20b and Qwen3.8-27B advertise 10 RPM/100 RPD per model; check account-specific limits. Four calls per review implies about 25 bundles/day at 100 calls before reserving retries and testing; use daily budgets, token ceilings, backoff and circuit breakers. Typed output includes snapshot ID, evidence IDs, hypothesis, counterevidence, uncertainty, invalidation and abstention. Validate both schema AND factual grounding. Malformed, unsupported or stale -> abstain. No unrestricted web search tools or broker write tools.
5. **Atomic portfolio paper ledger:** fixed sleeves currently prevent cross-borrowing but do not model dynamic shared margin or global halt. Before dynamic paper allocation, implement one supervisor that reserves simulated cash and worst-case exposure atomically, tracks pending intents, lot/tick constraints, correlated instruments, portfolio/daily loss limits, kill switch and rejects duplicate or late events. No capital borrowing. Deterministic idempotency, reconciliation and restart recovery. Simulated pending orders cancelled by halt; real order endpoints remain absent.
6. **Realistic paper execution:** next observable bid/ask after measured decision latency; available depth if entitled, partial/no fills, lot/tick rounding, conservative marking, expiry/settlement and versioned fee/tax schedule. Historical candles without depth cannot validate microstructure; flag assumptions. Explicit out-of-hours, feed gaps and unavailable data. No unrealistic fallbacks or synthetic data presented as market history.
7. **Predictive model evaluation:** define a timestamped, versioned label and horizon before any training; target net-of-cost outcomes as a research measure, not a daily profit promise. Freeze the point-in-time feature and contract universe including expired/illiquid series to avoid survivorship bias. Purge overlaps and embargo adjacent samples; nested chronological selection, untouched holdout, no future news retrospectively added. Compare no-trade/simple rules, logistic/tree models, and only then stronger models. Calibration measured with Brier/log-loss/reliability; evaluate coverage/abstention, regime performance, drawdown, expectancy net of costs and uncertainty. Backtests and forward paper can disagree. No automatic live reinforcement or model promotion.
8. **Audit and governance:** immutable data/feature/model/prompt version and evidence snapshots; append-only trace from data -> features -> inference -> research -> gate -> simulator. Record actual model, latency, status, token count, evidence IDs and validation outcome; never present mock results as actual model calls. Local storage retention, secret redaction, replay and rollback. Human/owner review of changes; paper only.

## Release sequence and acceptance gates
| Phase | Build | Acceptance gate | Stop condition |
|---|---|---|---|
| R0 | Preserve reproducible existing paper baseline | 14 tests and known synthetic results reproducible; document current simulator limitations | Any regression |
| R1 | Read-only adapter and private event store | Entitlements confirmed; fault injection for malformed, duplicate, stale, late and reconnect events; no write API or outgoing secrets | Missing rights, missing data or repeated disconnect |
| R2 | Forward paper baseline with deterministic event path | Market/session calendar checks; measured p50/p95 ingestion lag and age; no stale fill; restart reconciles; depth/partial/no-fill and cost/tax cases; conservative settlement | Unreliable data or execution assumptions |
| R3 | Bounded LangGraph research shadow | Typed outputs grounded in exact evidence; injections/contradictions/missing data tested; quotas, 429s, timeout and provenance checks; no broker order access | Invalid evidence, provider failure or missing data |
| R4 | Atomic portfolio-level paper supervisor | Simultaneous intents tested for cash conservation, order-independent replay, correlation limits, duplicate protection, pending cancellation and global halt | Any over-allocation or ledger mismatch |
| R5 | Numerical model research | Lawful genuine historical data; frozen feature/target definition, overlapping-label purge/embargo, untouched chronological holdout, calibration and cost sensitivity; compare no-trade and rules; forward shadow benchmark | Insufficient data or unstable/outperformed model |
| R6 | Dashboard evidence and operational hardening | Distinct synthetic/replay/live-data-paper labels, data/analysis age, actual graphs, agent failures/rejects/expired proposals and paper positions; p95 latency, provider/queue, drift and budget telemetry; mobile/desktop test | Unverified UI claims or visual failures |
| R7 | Human-reviewed model change | Immutable tested model version, rollback, independent evaluation and documented decision | No robust evidence of improvement |

R4 is a prerequisite for **dynamic** shared capital. Until then use fixed isolated paper allocations only. Select fresh regimes before discussing edge, never force a daily trade. ₹5,000 to 50 lakh or 100x in a month is not an engineering acceptance criterion.

## Four-review conclusion
- Data/time rights: prior plan mentioned timestamped feeds but did not freeze first-seen timestamps and data rights for storage/cloud LLM transfer. These are blockers, not optional.
- Research/ML: prior plan lacked explicit label horizon, purge/embargo, contract survivorship, calibrated uncertainty and champion/challenger promotion policy.
- Operations/risk: prior plan did not specify event-time watermarks, atomic shared reservations, next-quote latency, partial/no fills, expiry/tax model, restart or circuit-breaker behavior.
- UI/delivery: previous trace could look "live" when replaying synthetic data. Strict source/age/mode visuals, actual recorded events, rejected proposals and marked vs realized P&L now required.

**Recommendation:** proceed with R1–R3 in a private paper environment only when access and lawful data are available; keep R4–R7 gated. No predictive accuracy, real-time feed, or real profitability has been verified yet.

## Primary references
- Flattrade API: https://pi.flattrade.in/docs ; terms https://pi.flattrade.in/terms
- RBI feeds: https://www.rbi.org.in/Scripts/rss.aspx
- NSE announcements: https://www.nseindia.com/companies-listing/corporate-filings-announcements
- Groq limits: https://console.groq.com/docs/rate-limits ; structured output https://console.groq.com/docs/structured-outputs
- LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- Time-series split: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
- Calibration: https://scikit-learn.org/stable/modules/calibration.html
