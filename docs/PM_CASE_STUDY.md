# PM Case Study: ad-roas-simulator

A 2-minute read for recruiters and interviewers: problem, approach, monetization link, trade-offs, and how we'd measure and test it.

---

## Problem

Sellers on a marketplace often overspend or underinvest in ads because they lack a simple way to see **break-even CPC** (the maximum CPC that still hits their target ROAS) and a clear **action** (scale / hold / reduce). That hurts both seller ROI and platform ad revenue: sellers either burn budget at low ROAS or leave scale on the table when they could profitably spend more.

---

## Approach

Build a lightweight **simulator + decisioning layer** that:

- Computes **historical ROAS** from observed clicks, orders, AOV, and spend.
- Simulates the **funnel** (impressions → CTR → clicks → CVR → orders → AOV → revenue) for planning.
- Computes **break-even CPC** for a target ROAS.
- Returns a **deterministic recommendation** (ON_TRACK / BORDERLINE / OFF_TRACK) with suggested levers and guardrails.
- Optionally shows a **sensitivity table** (ROAS across CPC and CVR ranges).

No UI or live data; the goal is to demonstrate the logic and PM thinking in code and config.

---

## Monetization angle

When sellers use ROAS and break-even CPC correctly, they tend to **scale spend when efficient** and **cut waste when not**. That improves:

- **Platform ad revenue:** More sustainable spend from healthy sellers; fewer drop-offs from sellers who overspend and churn.
- **Seller retention:** Fewer sellers quitting ads after bad ROAS; clearer guidance reduces support and confusion.

This project focuses on **seller-side ROAS and break-even CPC**. It does not model platform take rate, auction dynamics, or ad revenue attribution. The link is: *seller efficiency and confidence → sustainable ad spend → marketplace monetization*.

---

## Trade-offs (what we did not build)

- **No incrementality or multi-touch attribution:** Single-touch / last-click only; keeps the model simple and interview-friendly.
- **No UI or dashboard:** Output is CLI and optional export; demonstrates logic and product thinking without front-end scope.
- **No time series or trends:** Each run is a snapshot; CVR/CTR trends would be a natural next step for a real product.
- **No segment-level logic:** Scenarios are global; segment-level ROAS (e.g. by placement or audience) is on the roadmap.

Explicit scope control shows prioritization and clarity on what the artifact is for.

---

## If this were a real product: metrics and experimentation

### North Star (example)

- **% of active ad sellers with ROAS above target**, or  
- **Ad revenue from sellers who received a recommendation** (to tie adoption to monetization).

### Guardrail metrics

- CVR and AOV by segment (so we don't scale bad creatives or low-AOV segments).
- Spend cap and budget pacing (avoid runaway spend when we recommend "scale cautiously").

### How we'd test it

**A/B test:** Treatment sees break-even CPC + recommendation (e.g. in a seller dashboard or API); control sees only current ROAS. Measure: change in ROAS, ad spend, and repeat usage. Hypothesis: treatment increases spend among efficient sellers and reduces spend among inefficient ones, with net positive impact on platform ad revenue and seller satisfaction.

---

## Summary

| Element | Summary |
|--------|----------|
| Problem | Sellers lack simple break-even CPC and clear scale/hold/reduce guidance. |
| Approach | Simulator + decisioning: historical ROAS, funnel simulation, break-even CPC, recommendations, sensitivity. |
| Monetization | Seller efficiency and confidence → sustainable ad spend → platform ad revenue and retention. |
| Trade-offs | No incrementality, no UI, no time series; scope kept tight. |
| Success (if real) | North Star: % sellers above target ROAS or ad revenue from recommended sellers; guardrails: CVR/AOV by segment, spend cap. |
| Test | A/B: break-even CPC + recommendation vs current ROAS only; measure ROAS, spend, repeat usage. |
