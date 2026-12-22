# UI redesign audit and implementation plan
Live Vercel confirmed successful by GitHub status. User supplied the live alias https://agentic-trading-five.vercel.app/ and a mobile screenshot. Cloud-browser navigation timed out, so findings are based on the screenshot and verified deployed source, not an independent live visual test.

## Audit
1. Desktop sidebar occupies too much horizontal space in the supplied mobile screenshot; the whole page reads as a long series of small panels.
2. Both charts have no numerical Y-axis labels or real-time X-axis; the "Observation 1 / observation 3" labels obscure time and magnify trivial movements. No execution markers, cursor or exact value.
3. Similar panel weights, low emphasis and repeated micro-labels create an AI-dashboard/template appearance. Main agent visualization is too small relative to the data.
4. Parallel replay is useful but isolated. It needs visible, truthful handoffs/active state, not generic glowing decoration.
5. Accessibility: preserve legible labels, focus and reduced motion; avoid spinning essential text.

## Revision 1 (design system)
Use a deliberate financial terminal hierarchy: stronger title, larger financial plots, compact and consistent technical labels, calmer conversation about simulation, accessible mobile header/nav, no ornate gradients on every card. Central orbit communicates the orchestration; financial metrics stay high-contrast and static.

## Revision 2 (data visualization)
Replace bare sparklines with actual time- and rupee-scaled chart plots, horizontal grid, five Y labels, three to four IST timestamps, crosshair and exact value for historical observation on pointer/focus, simulated entry/exit markers on quote chart, and current marker; no invented plotted data. On narrow screens enlarge one plot to full width, prevent visual clipping. Plot all visible replay observations; use true observed price/equity, no interpolation masquerading as candles. Cash-flow donut/win/loss metrics retain actual calculations.

## Revision 3 (orchestration, motion, responsiveness)
Six satellites surround central orchestrator. Highlight the specialist whose actual evidence was recorded at the current step; lines animate only while replay runs. Existing independent specialist explanation buttons and evidence remain. Orbital movement is a conceptual visualization, not proof of simultaneous LLM conversation. Keep text upright and reduced-motion override. Preserve parallel lanes, actual portfolio positions, and independent virtual replay controls.

## Acceptance
1. Next production build and static HTTP asset/data smoke; retain 14 backend tests and fixture matches.
2. Chart shows ₹ scale and IST timestamps, selected-observation hover values and markers tied to actual simulated fills; no invented financial returns.
3. Existing replay/portfolio, position state, tabs and risk explanations remain intact.
4. Desktop and mobile visual/interactive check after deployment with a functional browser; if browser unavailable, disclose unverified and request user's screenshot, not a fabricated pass.
5. No backend semantics changed in this UI-only update. GitHub main single reviewed commit and Vercel success verified before claiming deployed.
