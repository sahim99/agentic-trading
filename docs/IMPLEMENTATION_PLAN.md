# Agentic Trading: implementation plan, v2
**Purpose:** a reproducible, API-free, paper-only Indian derivatives research prototype. Real exchange credentials and order execution are deliberately outside the application. All synthetic examples are explicitly labeled. No performance or profitability guarantee.

## Decision
Select a modular, event-oriented architecture implemented in a local Docker Compose deployment. Use a single-instrument deterministic replay pipeline first, then prove data and execution contracts. Avoid distributed infrastructure until load justifies it. Keep Next.js presentation separate: public Vercel demo uses synthetic fixture reports, while local UI can submit a user-supplied CSV to the loopback FastAPI backend. Do not expose the private API or market data to the public demo.

## Reuse inventory and limits
- OpenAlgo: reference Indian broker adapter, quotes/option-chain schemas and Analyzer sandbox; not needed to run the API-free MVP and not imported as live execution code. AGPL requires review before redistribution.
- TradingAgents: inspiration for analyst/skeptic/reviewer separation; no unverified trading outcomes or model-training claims.
- NautilusTrader: future event-driven, multi-instrument simulator evaluation; validate India contract and fee coverage first. Current prototype owns a small auditable simulator instead.
- QuantStats: future richer risk reports. MVP computes explicit net P&L, win rate, drawdown and expectancy directly.
- VectorBT: research candidate for signal baselines, not a full expired-option chain simulator.
- Freqtrade/FreqAI: lookahead and walk-forward research patterns only; crypto-focused.
- FastAPI, Next.js, React, SQLite and Python standard library: concrete dependencies in first release.
- Future LangGraph adapter if its dependency can be pinned and tested. Current agents are deterministic, not LLM-powered; describe this truthfully.

## Scope and data contracts
Input CSV columns timestamp (ISO 8601 timezone), symbol, bid, ask, close, lot_size, expiry. Single contract per run, lot and expiry immutable; strict time order; positive finite quote; bid <= close <= ask; data bounded. Imported datasets remain unverified until provenance/licensing and actual market metadata are checked. Incomplete/incorrect data is rejected with row-level reason.
Action intents use signal timestamp and index; next observation determines fill, never the same candle. Exit rules, fees and mark-to-liquidation assumptions are documented. A same-contract one-lot long-only simulator avoids leverage and naked shorts. Capital starts at configurable ₹5,000 paper cash; no order when cash/exposure cannot afford one lot. Bid/ask fills assume the displayed quote can fill one entire lot. Historical CSV lacks depth and cannot model partial fills; this is an explicit first-release limitation. A future higher-fidelity replay must validate quote size and partial fills separately; configurable fee model is not a statutory fee calculator.
Risk check runs both at signal and fill. Drawdown blocks new positions, liquidation modeled at next quote; no claim of guaranteed stop-loss. Terminal position closed before final observation where available; no fabricated orders. Event log and deterministic SHA run ID use raw input and config. Duplicate replay writes idempotently.

## Implementation gates (in order)
G0 Validate environment and source: Python/FastAPI, Node/Next.js and browser availability; Docker, git write and Vercel restrictions measured separately. No credential requests for MVP.
G1 Data/replay: deterministic CSV parser, synthetic fixtures (trending, choppy, unaffordable), temporal contract, evidence trail.
G2 Risk/simulator: event-oriented technical, liquidity, strategy and risk agents; fees, whole lots, spread, drawdown, cash, next quote, final liquidation, no live order endpoint.
G3 API/persistence: validated POST /replay, GET /runs/{id}, GET /health; local CORS; idempotent SQLite run store. No network calls to a broker.
G4 Dashboard: load exported synthetic reports; local CSV upload when explicitly enabled, replay controls, equity/price chart, metrics, agent event table, fill list and limitations. On mobile no horizontal clipping; keyboard, reduced-motion and loading/error states.
G5 Test: unit invariants plus API end-to-end, UI browser at desktop/mobile, static build smoke, verify demo labels and absence of secrets/order endpoints. Document every failed or unrun test.
G6 Deliver: package source without DB, node_modules, secrets or build caches; sign SHA and test results. GitHub write and Vercel live deployment only when platform access works; never bypass 403 or 2FA. Docker runtime test marked pending if unavailable.
G7 Future predictive work: collect lawful true historical data including expired contracts and timestamps; train/validation/test chronological splits, walk-forward, unseen regimes and costs, compare simple/no-trade baselines; volatility/technical ensembles evaluated for calibrated uncertainty, not merely agreement; evaluate net expectancy and drawdown before any consideration of real money. No automatic live order implementation, no automated training promotion.
G8 Professional demo after working build: genuine screen recording; label synthetic or paper data, animate architecture, show failures and evidence; user reviews before social publication.

## UI and operational concerns
Dashboard shows data source, PAPER ONLY and current replay timestamp above equities. Empty/no-trade cases remain usable. Chart has textual totals, contrast, responsive cards and reduced-motion. Local service binds loopback / Docker host loopback; public static host has no financial account, API key or real market data. The UI must not imply real money P&L or predictive model accuracy.

## Four independent-lens review passes (before production implementation)
1. **Architecture and sequencing:** initial design conflated a broker sandbox and historical backtest. Fix: separate data parser/replay from OpenAlgo integration; minimal dependency; no API and no broker credentials. Separate G1/G2/G3 contracts before UI. 
2. **Data/model evaluation:** initial trend and news agents could conflate future information, invented news, and false precision. Fix: strictly past-only quotes; next-observation fills; synthetic examples labeled; no news agent without a trusted timestamped source. Out-of-sample and true expired-chain work deferred to G7; fees and data gaps explicit. 
3. **Reliability/security:** initial diagram lacked execution idempotency and API isolation. Fix: SHA run ID, unique SQLite index, invalid inputs fail closed, risk gate at action and fill, no live brokerage order endpoint, local-only API and no secrets in public artifacts. Recovery by replaying deterministic input rather than resuming an incomplete transaction. 
4. **UX, delivery, and test:** initial plan assumed Docker, GitHub and Vercel all accessible. Fix: environment gates, static demo fixtures, responsive verification, CLI/source delivery independent of platform access, actual tests and separate external blockers. No result claim until proven. No estimate of percent reuse until code inventory is measured. 

## Pre-implementation validation and acceptance matrix
The small preliminary feasibility spike is not production implementation. First run the plan-contract checks for dependencies, requirements and representative negative cases; then implement/test the actual code against the following acceptance matrix. A plan cannot prove production behavior without implementing and testing it.
- Invalid data: wrong schema, NaN, bid > ask, out-of-order dates, naive timestamps, mixed symbols, changed lot or expiry. All rejected.
- Replay: no same-observation fills; all BUY/SELL events link to previous signal; cash nonnegative; quantity exactly lot size; fee totals reconcile; terminal no position; immutable deterministic result.
- Risk: overly expensive lot and wide-spread market rejected, no exposure above cap, drawdown halts new entries. Test no-trade scenario; no forced profit.
- API: health reports paper-only; CSV replay success; duplicate input returns same hash; persisted run retrieves exact result; invalid CSV returns 422; no order routes.
- UI: desktop and mobile demo, scenario selection, playback/seek and metrics match fixture; local CSV run and error tested where API reachable; no browser horizontal overflow or console errors; reduced-motion.
- Build: static export succeeds, assets reachable via HTTP; Docker Compose syntax validated and container execution verified separately if Docker available.
- External: GitHub actual commit readback and Vercel public HTTP + visual QA, if available; otherwise explicit blocker, no fake deployment.

## Layer-level adversarial review and ratings
Scores are judgments of design completeness on a 5-point scale, not measured profitability or production readiness.
| Layer | Initial gap | Revised design | Release acceptance | Score |
|---|---|---|---|---|
| Data ingestion | Wrong expiries, duplicates, stale/impossible quotes, unreliable provenance | Strict single-symbol CSV schema and immutable snapshot; explicit synthetic/unverified provenance | Invalid schema, expiry and temporal tests; no invented data | 4/5 (real source pending) |
| Feature/agent orchestration | Future leakage or ungrounded LLM claims; logic hard to reproduce | Past-only deterministic signal/analysis; typed evidence and independent liquidity/risk checks; no fake LLM outputs | Next-quote fills and deterministic replay; future LLM adapter tested separately | 4/5 (LLM not built) |
| Risk | Cash/exposure breach after price movement, expensive lot, spread, drawdown | Whole lot checks at signal and fill, cap/spread/drawdown, no-new-position halt | Negative cash, expense, spread, drawdown tests | 4/5 (market gaps not bounded) |
| Paper execution | Candle midpoint fills, optimism about missing volume | Ask entry / bid exit, fee assumption, next-quote, no leverage, no broker endpoint | Reconciliation, no same-bar fill, terminal position closed | 3/5 (depth/partials not modeled) |
| Persistence | Duplicate runs on retry, incomplete state | Content hash ID, unique SQLite key, atomic transaction, deterministic rerun | Repeated POST returns same run; GET exact result, restart read | 4/5 |
| API | Unvalidated input, network exposure | Pydantic bounds, size caps, loopback bind, allowed local origins, no live trading routes | Valid/invalid requests, 404 for order route, local API connection | 4/5 |
| Presentation | Paper and live confusion, mobile overflow, unavailable API | Static mock-data dashboard, local-only replay upload, status/source labeling, keyboard/reduced motion | Desktop/mobile smoke, chart and totals fixture match, failure states | 4/5 target |
| Packaging/runtime | External network dependence, unsafe secrets, unsupported Docker | Pinned runtime versions, fixture report generated offline, Docker Compose, .gitignore, local source ZIP | Unit and build pass; container test if runtime available | 3/5 (Docker unverified) |
| Deployment | Public private-data confusion, GitHub 403, Vercel security | Static demo only; no credentials/data/real order endpoints; verify commit and deployment | GitHub readback + actual Vercel URL and browser checks | 2/5 until platform access |
| Learning/model evaluation | Overfitting, unreliable profit promises, unknown option history | Baselines, walk-forward/holdout, confidence calibration, fee sensitivity, provenance and regime evaluation; human version review | Genuine licensed data, independent evaluation and paper test not yet available | 2/5 evidence readiness |

### Decision after four reviews
Proceed with bounded offline paper MVP. This is not a trained LLM or profitable trading system. With the current data and access, the safe choice is a deterministic strategy research baseline that can be tested end-to-end. An actual predictive model requires sufficiently representative real datasets and evaluation before claims about accuracy. External deployment and live paper market feed are gates, not assumed achievements.

### UI refinement and cloud portability
The command-center UI displays replay progress, 3D CSS workflow cards, and selected specialist role and latest recorded evidence. Capital composition, ROI, win rate, profit factor, expectancy, total simulated fees and closed outcomes derive only from visible replay state. Ratios without sufficient observations remain unavailable. Motion tracks the current replay and respects reduced-motion preferences. Backend uses a container image, environment-based storage path, persistent Docker volume, health endpoint and loopback deployment; migration to a VM is a deployment change, not an application rewrite. This is not a 24/7 service on Vercel Hobby.

### Parallel portfolio extension — additional review
Demand for concurrent paper positions identified a single-contract limitation. MVP V2 adds independently computed paper sleeves in a ThreadPoolExecutor, each with its own fixed capital slice, immutable aligned timestamps, risk/fee rules and deterministic run ID. Fixed slices sum exactly to the configured budget (down to paise), never lend to another sleeve, and portfolio totals aggregate snapshots. Distinct contracts and aligned timestamps are required; mismatches fail closed. Parallel execution is simulation only. The dashboard displays actual recorded event lanes, allocations, active quantities and consolidated equity.
Global risk and dynamic cross-instrument margin are not implemented. A later unified event-time risk supervisor must atomically reserve shared risk, reconcile open exposures and enforce portfolio-level drawdown with correlation-aware constraints before allowing dynamic capital allocation, then test races, partial fills and restart reconciliation. The fixed-sleeve prototype does not claim those capabilities.
Research quality gate: avoid performance targets such as multiplying capital 1,000x. Compare no-trade and simple baselines on genuine held-out market data, test robustness to fees/spread, report calibrated probabilities only if appropriate, and measure loss tail, drawdown and no-trade coverage. Do not change risk rules to achieve a target return.
