# Research lab verification — 23 December 2026

## Verified engineering work
- 30 backend tests passed with actual TA-Lib, LangGraph and psycopg packages installed. The quote series indicators and deterministic parallel research graph ran; these are not LLM calls and not proof of predictive performance.
- HTTP loopback passed health, CSV replay, persisted run retrieval, research, CORS and actual SSE sequence (20 snapshots with final snapshot matching the stored ledger). This is private historical/synthetic replay, not live market streaming.
- Point-in-time RAG filters future/unlicensed documents, retrieves only prior completed nonoverlapping same-CSV windows and exposes feature availability. The confidence field is deliberately not a win probability; no calibrated win probability exists.
- Separate Neon Free PostgreSQL database `agentic_trading`: pgvector 0.8.7 enabled; three original synthetic methodology notes indexed and cosine ranking returned three rows. Runtime SELECT-only role proved SELECT=true, INSERT=false, UPDATE=false; credentials never enter source control. Direct TCP/DNS failed, but the official pinned Neon serverless driver over HTTPS succeeded from the actual private Python research path. Three vector rows were retrieved with the dedicated read-only role, zero before the fixture time, and a research snapshot combined three cloud notes and three prior local windows. The local fallback remains available. No DocOps database or connection was altered.
- Public UI presents actual precomputed synthetic research snapshots, specialist evidence, current dependency readiness, point-in-time context and missing data, not fabricated provider calls. Private local mode connects to the backend event stream. Public Vercel remains an isolated demo; no public tunnel to private data.

## Open release gates
- Docker runtime unavailable on the cloud host; Docker-specific tests not run. Compose, Dockerfiles and pinned dependency list included.
- Desktop cloud browser subsequently became available: public dashboard rendered, playback advanced through real stored fixture observations (76/76), visible positions, charts, agent evidence and research coverage changed, parallel replay advanced from ₹5,000 flat to an open 25-quantity paper position with a recorded unaffordable-lot risk rejection, and screenshot confirmed orbital UI. Mobile interactive viewport and local browser-to-backend test remain pending; private UI production build and backend HTTP SSE passed independently.
- No licensed actual market dataset, live market-feed API, broker or real orders. Data licensing, real OHLCV news/chain and live forward paper need separate validation.
- Kronos/FinBERT weights not loaded. Torch CPU dependency installation exceeded the bounded time limit. No actual Groq API call: separate trading key/opt-in not configured. The provider is shadow-only, with typed outputs and time budget.
- The Neon store is an isolated synthetic methodology fixture, with deterministic token-hash vectors (not neural semantic embeddings); production corpus ingestion / embedding model, point-in-time provenance, cost and accuracy benchmarks remain release gates.
- The real results of the independent baseline on synthetic fixtures are negative overall: trend/reversal -₹141, choppy -₹249.09, unaffordable ₹0 (no fills), parallel ₹5,000 fixed allocation -₹283.05 with two simultaneous positions. No demonstrated profitable edge. Must compare baseline vs RAG/model on unseen licensed data, including all trades, no cherry-picking, fees, slippage, drawdown and no-trade cases.

## Deployed evidence
Vercel public root and research JSON returned successfully; the 48-record research fixture matched source byte-for-byte. In the synthetic trend case, four closed winners each net ₹34.61 (25 quantity, entry 13.15, exit 14.59) were offset by four losses of ₹69.86 each; net -₹141.00, win rate 50%, profit factor 0.50. This is not a profitable aggregate strategy.

## Cloud database integration (additional verification)
The official Neon serverless driver 1.2.2 over HTTPS was integrated as an optional local bridge with a fixed parameterized SELECT and bounded timeout, using only the dedicated read-only role. Python research returned POINT_IN_TIME_NEON_PGVECTOR / ACTIVE_SYNTHETIC_PGVECTOR_HTTP and six evidence items (three cloud methodology notes and three earlier local synthetic windows). Direct native PostgreSQL TCP remains unavailable in this cloud environment; the HTTP transport is verified.

Private actual loopback HTTP /research endpoint verified the HTTPS Neon retrieval with six evidence rows and unchanged paper execution after preserving standard proxy environment settings. 30/30 backend tests passed.
