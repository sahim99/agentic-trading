# Agentic Trading — pre-trained model and multi-agent orchestration design
**Design addendum to [Research Engine V2](RESEARCH_ENGINE_V2.md). Proposed, not activated.** Reuse independently maintained, pre-trained systems rather than train a foundation model from scratch. Their published benchmarks are not proof of an Indian F&O edge. Paper research only.

## Reusable intelligence components
| Component | Upstream | Role |
|---|---|---|
| Kronos-mini / Kronos-small | https://github.com/shiyu-coder/Kronos ; https://huggingface.co/NeoQuasar/Kronos-small | Financial OHLC forecasting candidate (4.1M/24.7M parameters per upstream); forecast distributions in shadow mode, measure CPU/GPU latency and accuracy. |
| FinBERT | https://github.com/ProsusAI/finBERT | News/announcement sentiment classification. Never treat sentiment as a price signal without evaluation. |
| TA-Lib | https://github.com/TA-Lib/ta-lib-python | Deterministic candlestick and technical features; warmup and verified input requirements. |
| Chronos | https://github.com/amazon-science/chronos-forecasting | Independent generic time-series forecast baseline, optional challenger. |
| TradingAgents | https://github.com/TauricResearch/TradingAgents | Specialist research patterns, evidence-ledger and structured analysis. Reuse appropriate licensed interfaces and ideas, not order capabilities. |
| LangGraph | https://docs.langchain.com/oss/python/langgraph/overview | Stateful workflow, parallel research, checkpoints, bounded jobs and viewable event stream. |
| OpenAlgo | https://github.com/marketcalls/openalgo | Optional private read-only market data interface; isolated sandbox evaluated as comparison, not a historical backtesting engine. |
| Groq / Ollama | https://console.groq.com/docs/models ; https://docs.ollama.com/ | Hosted free-tier or local LLM research adapters, typed output, budgets and fail-closed deadlines. |

Pin code/model weight revisions and verify licenses and provenance before downloading/using weights. Do not load unreviewed remote code; prefer safe tensor weights. Keep dependencies in separate optional provider containers; CPU-only small models first. Evaluate actual hardware latency/memory. No automatic paid service or remote market-data transfer.

## Orchestrated specialists
```
Read-only market feed + permitted news
  -> Event store / feature snapshot / data quality supervisor
  -> parallel evidence producers
     [Chart & technicals | Kronos forecast | FinBERT event sentiment | Regime/volatility]
  -> asynchronous LLM analysis
     [Market Researcher | Independent Skeptic | Evidence Synthesizer]
  -> research-only proposals
     [Entry Researcher | Exit Researcher | Portfolio Review]
  -> centralized deterministic conflict resolver and paper risk supervisor
  -> simulated order ledger and independent fill model (paper only)
  -> replay/forward-paper dashboard, journal & shadow evaluation
```
- Market Researcher synthesizes a timestamped evidence bundle. Chart agent only reports computed features. Forecast specialist produces timestamped, model-versioned forecast with uncertainty; it never invents OHLC candles. Event agent reports source, publication time, sentiment and uncertainty.
- Entry Researcher/Exit Researcher produce structured paper hypotheses with evidence references, not broker commands. The portfolio reviewer tests aggregate exposure and correlated positions. Opposing/nondeterministic claims do not establish confidence by majority vote; the skeptic can expose contradiction, and missing/stale evidence results in abstention.
- All research outputs stay in shadow until separately evaluated. Risk and simulated order execution remain independent mandatory deterministic services. Exit management is an explicit paper policy independent of LLM silence; no direct account credentials or order methods available to research specialists.
- Multiple agents concurrently process independent evidence. One atomic paper ledger serializes reservations, prevents duplicate/cross-sleeve allocation, and tracks pending/no/partial simulated fills. Fixed-sleeve MVP remains until portfolio gate is implemented and tested.
- Actual agent events include snapshot, role, model hash, start/end, latency, retrieved evidence, output validation, rejection/expiry, model uncertainty, and reasoning summary. Show exactly these in orbital UI; no fake conversations or active states.

## Model improvement by evidence rather than model count
Start from a no-trade/simple-rule benchmark. Compare pre-trained models as frozen challengers using independently licensed point-in-time data and untouched chronological outcomes. Measure forecast error by horizon, calibrated probabilistic quality, abstention and coverage, and simulated net-of-cost expectancy and tail loss across regimes. Only fine-tune if enough data and a documented improvement; freeze each promoted version after a separate review. Pre-trained data might overlap historical test periods, so document training cutoffs and prioritize genuinely later unseen forward tests. Never continuously fine-tune on paper P&L without evaluation.

## Implementation sequence
1. Provider protocols and fixture/mock adapters, schema/timeout tests; retain current deterministic baseline unchanged.
2. TA-Lib feature engine + safe chart skill; test numeric outputs and warmup, missing volume/Greeks, future-lookahead.
3. FinBERT and Kronos offline model adapters, pin weights/version; no predictive performance claims from synthetic smoke tests. Benchmark inference and resource budgets.
4. LangGraph bounded research graph with real local provider configuration and provider-account-specific limits; typed evidence outputs verified, no broker order tools. Mock mode explicit.
5. Authorized read-only event-time live market data and permitted news, capture gaps/freshness, retain only licensed data. See R1–R3 gates in Research Engine V2. 
6. Implement paper portfolio reservation and realistic fill/depth/cost gates before dynamic paper allocation. Test conflicts, crashes, dedup, partial fills, latency and global halt.
7. Compare frozen baseline, pre-trained model challengers, LLM-shadow guidance and forward paper results; use untouched holdout, calibration and risk metrics, no guaranteed returns.
8. Add dashboard trace, candidate model status, confidence/evidence and per-agent failure; public Vercel remains synthetic while private Docker supports real-data paper research.
9. Record demo and post only after the working features are actually verified and reviewed.

**Acceptance:** data rights, deterministic reproducibility, all synthetic/real-data labels accurate, provider budgets enforced, no order capability, gate tests passed, genuine unseen evaluation before claims. No model guarantees profits or an arbitrary capital multiplication target.
