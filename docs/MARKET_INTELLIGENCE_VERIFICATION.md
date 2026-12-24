# Market Intelligence hybrid verification (24 December 2026)

## Verified local source
- 52 Python regression tests passed (43 existing + 9 scanner tests). Includes deterministic universe, prefix-only invariant under truncation/future mutation, malformed/crossed/inconsistent-time rejection, breadth/sector count reconciliation, rank order, event evidence and unconditional order abstention, FastAPI response equivalence to compressed public fixture.
- Next.js 16.5.3 production build completed successfully and exported /, /_not-found and /intelligence. The existing paper terminal route and original fixtures are retained.
- Browser smoke against built static export in headless Chromium: desktop 1440×1000 and mobile 390×844, sector selection/filter, candidate detail, replay seek/play/pause, current-bar-only candlesticks, risk inspector, orbital view, no overflow or uncaught page errors. Separate motion test confirmed orbital animation enabled only while replay playing; legacy root loads and links to Market Intelligence. Mobile chart axis legibility improved with ResizeObserver-driven chart size. Screenshots visually inspected.
- Synthetic compressed fixture: 24 instruments, six sectors, 75 completed 5m bars; 6 recorded deterministic stages per instrument/time, ~266 KiB gzip. Source explicitly synthetic; public export does not fetch real quotes, transmit private data, call an LLM or execute orders.
- Native system Chromium was absent, and Playwright's download CDN unavailable; test used separately installed npm Chromium package in temporary test-only workspace. No Chromium package or model weights are included in app.

## Not verified
- No authenticated Indian F&O real-time or historical feed, no contract/lot/cost/depth validation. The scanner's deterministic research does not open or close any position, and none of its ranks are calibrated win probabilities.
- Local Docker runtime unavailable. Static build and FastAPI test-client/HTTP equivalence checked; actual container runtime and authorized live streaming remain separate work.
- Vercel production status and public URL must be checked after source push; do not infer deployment from local build.
