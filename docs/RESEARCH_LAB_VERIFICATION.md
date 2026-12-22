# Research lab verification — 23 December 2026

## Verified engineering work
- 28 backend tests passed with actual TA-Lib, LangGraph and psycopg packages installed. The quote series indicators and deterministic parallel research graph ran; these are not LLM calls and not proof of predictive performance.
- HTTP loopback passed health, CSV replay, persisted run retrieval, research, CORS and actual SSE sequence (20 snapshots with final snapshot matching the stored ledger). This is private historical/synthetic replay, not live market streaming.
- Point-in-time RAG filters future/unlicensed documents, retrieves only prior completed nonoverlapping same-CSV windows and exposes feature availability. The confidence field is deliberately not a win probability; no calibrated win probability exists.
- Separate Neon Free PostgreSQL database `agentic_trading`: pgvector 0.8.7 enabled; three original synthetic methodology notes indexed and cosine ranking returned three rows. Runtime SELECT-only role proved SELECT=true, INSERT=false, UPDATE=false; credentials never enter source control. Cloud-computer direct TCP/DNS failed, so actual application query over the live connection remains unverified. The adapter falls back to local retrieval; SQL-side cloud vector search was verified independently. No DocOps database or connection was altered.
- Public UI presents actual precomputed synthetic research snapshots, specialist evidence, current dependency readiness, point-in-time context and missing data, not fabricated provider calls. Private local mode connects to the backend event stream. Public Vercel remains an isolated demo; no public tunnel to private data.

## Open release gates
- Docker runtime unavailable on the cloud host; Docker-specific tests not run. Compose, Dockerfiles and pinned dependency list included.
- Automatic browser visual/interaction verification remains blocked by unavailable Chromium executable and download restrictions. Production build/API smoke are not a substitute.
- No licensed actual market dataset, live market-feed API, broker or real orders. Data licensing, real OHLCV news/chain and live forward paper need separate validation.
- Kronos/FinBERT weights not loaded. Torch CPU dependency installation exceeded the bounded time limit. No actual Groq API call: separate trading key/opt-in not configured. The provider is shadow-only, with typed outputs and time budget.
- The Neon store is an isolated synthetic methodology fixture, with deterministic token-hash vectors (not neural semantic embeddings); production corpus ingestion / embedding model, point-in-time provenance, cost and accuracy benchmarks remain release gates.
- The real results of the independent baseline on synthetic fixtures are negative overall: trend/reversal -₹141, choppy -₹249.09, unaffordable ₹0 (no fills), parallel ₹5,000 fixed allocation -₹283.05 with two simultaneous positions. No demonstrated profitable edge. Must compare baseline vs RAG/model on unseen licensed data, including all trades, no cherry-picking, fees, slippage, drawdown and no-trade cases.
