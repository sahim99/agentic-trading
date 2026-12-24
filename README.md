# Agentic Trading
A paper-only, API-free research workspace for replaying transactional quote CSVs. It is a deterministic technical/liquidity/risk multi-agent baseline, **not a trained predictive model**, not financial advice, and not a live auto-trading system. No broker credentials or order network endpoints. The demo quotes are synthetic engineering fixtures, not historical market results.

![Architecture](docs/architecture.svg)

## Run locally using Docker Compose (container test pending)
```sh
docker compose up --build
```
Open http://localhost:3000, use the provided synthetic scenarios or upload a CSV. Backend http://localhost:8000/health. Persisted run data stays in a Docker volume. Local ports are bound to loopback. For a private cloud VM use the same Docker Compose manifest; connect through a VPN/SSH tunnel or a separately authenticated TLS proxy, never expose this unauthenticated API publicly. Export/restore the persistent volume for migration. Docker Compose is portable across compatible AWS/VM/local environments; hosting cost and runtime depend on provider.

## Without Docker
From project root (Python 3.12 and Node 24 tested):
```sh
python -m venv .venv
# activate it; then:
pip install -r backend/requirements.txt
python -m backend.demo
python -m unittest discover -s tests
uvicorn backend.api:app --host 127.0.0.1 --port 8000
# separate shell, from ui:
npm install
NEXT_PUBLIC_LOCAL_API=http://localhost:8000 npm run dev
```
PowerShell: run `$env:NEXT_PUBLIC_LOCAL_API="http://localhost:8000"` before `npm run dev`.
Public Vercel personal demo: Root Directory = `ui`, Next.js build output `out`, leave NEXT_PUBLIC_LOCAL_API **unset**. Only synthetic reports are included. No real credentials/data go to Vercel. Local upload is enabled only in the local build.

## Data
CSV requires timestamp (ISO 8601 with timezone), symbol, bid, ask, close, lot_size, expiry. One instrument, lot and expiry per run; quotes strictly ordered. Sample CSVs in data/ are synthetic. The simulator uses configurable **assumed** fees (default 20 bps per side), whole-lot fill at displayed ask/bid of next observation, no leverage or short selling, drawdown/spread/cash limits, and deterministic event evidence. It does not have depth/partial-fill modeling, tax calculator or licensed historical chain datasets; actual market accuracy is unverified. User-supplied data provenance is not verified by this software.

## Plan and tests
See [implementation plan](docs/IMPLEMENTATION_PLAN.md) including four review passes and layer ratings, [pre-implementation checks](docs/PRE_IMPLEMENTATION_CHECKS.txt) and [test results](docs/TEST_RESULTS.md). An external deployment is not assumed simply because a local build works.

### Daily offline batches
No live feed is included. If properly sourced quote CSVs are delivered daily, schedule the replay command with Windows Task Scheduler or cron:
```sh
python -m backend.replay_cli data --out data/replays
```
The same input and assumptions produce the same report ID; finished files are written atomically and not duplicated. Schedule this only for the paper dataset inbox, never a broker order workflow.

### Parallel paper portfolio
Open /paper/positions/ to inspect the synthetic concurrent positions and event lanes. The local UI can import 2–6 distinct aligned contract CSVs. Fixed capital sleeves run independently in parallel, aggregate into one virtual budget; there is no dynamic cross-margin or global portfolio stop. No live orders are executed.

## Research lab v2 (paper-only)
The backend calculates TA-Lib quote-series RSI/EMA when installed and runs parallel research specialists through LangGraph (deterministic fallback available). It has a point-in-time RAG context, an optional Neon PostgreSQL/pgvector methodology store and an optional schema-validated Groq shadow reviewer. No provider influences the independent simulated execution engine. No market feed, broker execution, trained predictive model or calibrated probability is active.

Run backend locally with `pip install -r backend/requirements.txt -r backend/requirements-research.txt` and `uvicorn backend.api:app --host 127.0.0.1 --port 8000`. For a private frontend, build with `NEXT_PUBLIC_LOCAL_API=http://localhost:8000` (or use Docker Compose); the public Vercel export stays synthetic and has no private backend URL. Import a CSV, start **Backend replay**, then choose **Analyze selected snapshot** in Research Lab. The SSE transport streams actual stored paper events and snapshots, not live quotes.

Optional Neon: use an isolated database named `agentic_trading`, apply `backend/migrations/001_research_vectors.sql`, and provision a read-only role with SELECT on `research_documents`. Set `AGENTIC_NEON_DATABASE_URL` locally (never commit it). The cloud demo corpus contains original synthetic methodology notes and uses transparent token-hash vectors, not pretrained semantic embeddings or market history. No uploaded CSV is stored there; the backend falls back locally if the database is disconnected. For a locally issued secret file, run `docker compose --env-file .env.neon.local up --build`. An optional separate Groq key and `AGENTIC_LLM_DATA_OPT_IN=1` enable a shadow review only when the API request explicitly sets `enable_provider:true`; free quota and provider policy must be checked independently.

See [Research lab verification](docs/RESEARCH_LAB_VERIFICATION.md) for tested behavior and still-blocked release gates.

**Neon HTTP transport**: On networks without Postgres TCP access, use the official Neon JS driver via the bounded local Python bridge. Run `cd backend/neon_http && npm ci`, set `AGENTIC_NEON_TRANSPORT=http` and the separate read-only DSN. Dockerfile includes the pinned driver. The bridge issues only a fixed parameterized SELECT against the synthetic evidence corpus. [Official Neon serverless driver](https://neon.com/docs/serverless/serverless-driver).

## Private live-quote research (not a live trading engine)
[Provider evaluation and local research setup](docs/MARKET_DATA_PROVIDER.md) covers Nubra, Upstox Analytics Token and Coinbase spot public quote smoke. The opt-in local-only `/market/research` endpoint is protected by a separate local token and returns source, timestamps and freshness. Public Vercel remains synthetic; provider data never goes to remote LLMs or Neon. A real offline llama.cpp/Qwen local reviewer was smoke-tested; Ollama is an optional shadow-only alternative requiring a separately verified local model. No Indian-market credentials or live fills are assumed.

### Market Intelligence workspace

Open /intelligence/ in the Next.js app (linked from the paper terminal). The synthetic market atlas groups 24 symbols by sector; one shared replay clock drives a candidate shortlist, sector charts, OHLC/VWAP and volume, and six-specialist Jarvis-inspired evidence graph. The static export uses a compressed deterministic Python fixture; private local builds read the same data through GET /intelligence/demo. Generate the fixture with python -m backend.intelligence. No live market credentials, model call, or order execution are enabled. This screen is research-only; the existing paper portfolio remains a separate workspace. See [hybrid UI plan](docs/MARKET_INTELLIGENCE_HYBRID_PLAN.md).

The workspace is split into dedicated pages: Market Flow, Stock Scanner, Jarvis Agents, Chart Workbench, Evidence & Risk, Paper Overview, Paper Agents, Parallel Positions, Performance, Paper Ledger, Research Lab and Methodology. The market flow plots per-instrument price movement from completed bars (not institutional capital flow). Market pages share one replay clock and selected stock; paper pages share their own replay state. Direct URLs are statically exported with trailing slashes for nginx and Vercel. See [workspace page plan](docs/WORKSPACE_PAGES_PLAN.md).

### Command dashboard and Jarvis voice (paper replay)
The home page is a compact, scoped dashboard with wallet equity, cash, P&L, drawdown, wins/losses, open positions, fees, risk and a clickable six-agent orbit. Choose single-contract or parallel portfolio; the two virtual budgets are never summed. Voice input is push-to-talk in browsers supporting the Web Speech API, with typed fallback, locally resolved questions and optional on-device speech output. The browser may handle microphone recognition using its service after explicit activation; no app audio recording, external LLM call or trade access. Pipecat is the preferred open-source future streaming layer for a private authenticated Python service, not yet active. See [dashboard plan](docs/COMMAND_DASHBOARD_PLAN.md).

### Order-flow research terminal

Open **Order flow lab** at `/intelligence/orderflow/` from any workspace. It is an independently written, read-only specialist using five directional checks (VWAP, POC, aggressor buy share, cumulative volume delta, order-book imbalance), relative setup strength, completed-candle order-block zones and their lifecycle. The professional market terminal includes the sector-to-stock flow graph, ranked symbol tiles, candlesticks and price-level volume profile, and an Edge Report with 5/15/30/60-minute directional alert outcomes. Flow checks share some input data and are correlated; neither the rank nor the strength score is a probability of winning.

The public fixture covers 24 synthetic instruments and 75 completed five-minute observations, with simulated prints and depth. It never claims an actual NSE feed or execution. Regenerate with `python -m backend.orderflow`; the static export and local read-only `GET /orderflow/demo` use the same fixture schema. Operator-authorized recorded observations can be evaluated privately via `POST /orderflow/research`, using the existing private-market gate; it never calls providers, persists imported tapes, or routes them to the LLM. See the [implementation and data contract](docs/ORDERFLOW_INTEGRATION.md) and [release plan](docs/ORDERFLOW_RELEASE_PLAN.md).

The reference repository described in the supplied videos has an empty tracked license file despite its MIT README claim. Our own code and visuals implement general published concepts without vendoring that code or copying a proprietary site. Actual Indian live-data authorization, tape ingestion, instrument/contract validation, cost-aware and forward-paper evaluation are future gates. The Edge Report records directional price changes, not realized trade P&L; the existing paper wallet is independent.
