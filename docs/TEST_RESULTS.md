# Archived first MVP verification

This is the historical first local report. For the latest verified research, Neon, GitHub and deployment status see [Research lab verification](RESEARCH_LAB_VERIFICATION.md). Historical blockers in the table below were not all current as of December 23.

# Local verification report
**Status:** working API-free offline paper research baseline and production Next.js static export. No broker connection, no live Vercel URL, no actual market performance claim.

| Check | Outcome |
|---|---|
| Pre-implementation dependency/scope/review checklist | PASS after gap correction (explicit full-lot/partial-fill limitation) |
| Python unit/contract tests | 14/14 PASS (determinism, next-observation execution, full-lot/wallet reconciliation, invalid input, spread, expense and drawdown gate, API round trip & idempotency) |
| Running backend HTTP loopback | PASS health -> unaffordable fixture -> exact persisted GET; 70 rejected intents, no fills |
| Offline CLI batch | PASS three distinct deterministic output IDs after repeated batch |
| Compose manifest | PASS YAML parsed, backend + UI loopback ports, persistent volume |
| Next.js production static export | PASS Next.js 16.5.3; prerendered pages |
| Static HTTP smoke | PASS root, referenced JS/CSS assets, three matching synthetic backend results plus portfolio fixture |
| Full interactive desktop and mobile browser | BLOCKED missing Chromium binary; Playwright download returned 403. Test script included, not counted as passed. |
| Docker container runtime | NOT RUN; Docker executable unavailable on cloud host. Dockerfiles, pinned package versions, frontend lockfile, and Compose provided. |
| GitHub commit | BLOCKED GitHub contents API returned 403 write permission error; repository metadata verified. |
| Vercel deployment | BLOCKED pending account security and GitHub write access; export provided separately. |
| Historical real-market signal accuracy | NOT TESTED; only synthetic fixtures, no licensed historical quotes/chain. |
| LLM/trained ML agents | NOT IMPLEMENTED; typed deterministic research specialists used as initial baseline. |

## Synthetic engineering cases
| Fixture | Closed simulated positions | Net P&L (₹) | Risk rejects |
|---|---:|---:|---:|
| Trend/reversal | 8 | -141.00 | 0 |
| Choppy/wide-spread | 7 | -249.09 | 14 |
| Unaffordable full lot | 0 | 0.00 | 70 |

These outcomes are not real backtests, not recommendations, and not evidence of an edge. The simulator uses whole-lot long-only next-observation ask/bid fills without depth, simulated fee assumptions (not actual Indian tax schedule), and no broker order endpoints. The paper engine can import externally obtained properly licensed CSV data, but does not validate its provenance.

## Parallel simulation extension
The three synthetic paper sleeves receive ₹1,666.67, ₹1,666.67 and ₹1,666.66, totaling ₹5,000. The fixture had a maximum of two simultaneous open paper positions and a consolidated final net P&L of -₹283.05. Aligned timestamps, unique symbols, deterministic repeat, budget/cash conservation and portfolio API idempotency/retrieval passed. This is a fixed-budget parallel simulation, not a unified dynamic margin/risk supervisor. A global drawdown stop and concurrent dynamic risk reservations remain future work.

## UI scope
Responsive dark-glass command center with CSS 3D workflow (not WebGL/Three.js), replay progress, selectable specialist explanations and evidence; visible paper position, cash and position model, P&L, ROI, closed-trade win rate, profit factor, expectancy, fees, drawdown, simulated trade ledger and rejection counts; interactive 3D-style parallel lanes and central engine hub showing recorded specialist evidence, simulated positions, combined equity and budget allocations. Meaningful animation uses replay state with reduced-motion support. The browser visual test must still run on a system with a functional browser.
