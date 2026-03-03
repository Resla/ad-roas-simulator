# ad-roas-simulator

**One-line pitch:** A PM-friendly simulation and decisioning engine for e-commerce ads: compute ROAS from history or from a funnel model, get break-even CPC and clear recommendations, and run sensitivity over CPC and CVR.

For a short PM-focused case study (problem, approach, monetization link, trade-offs, metrics and experimentation), see [docs/PM_CASE_STUDY.md](docs/PM_CASE_STUDY.md).

---

## Why this project exists

**Who it's for:** Seller success and ads teams at a marketplace, or PMs modeling ad economics and seller growth.

**Why it matters for monetization:** Helps sellers invest in ads in a sustainable way—scale when ROAS is healthy, hold or reduce when it is not—which supports platform ad revenue and seller retention.

Sellers and marketplace teams need to balance **scale** (impressions, clicks, spend) with **efficiency** (ROAS, CPA). This tool supports that decisioning by:

- Turning observed campaign data into ROAS and break-even CPC.
- Simulating the funnel (impressions → clicks → orders → revenue) for planning.
- Recommending actions (scale, hold, reduce) based on current vs target ROAS.
- Showing how ROAS changes with CPC and CVR in a compact sensitivity table.

No external data or APIs required; all logic is in code and config.

---

## Key concepts

| Term | Meaning |
|------|--------|
| **ROAS** | Return on Ad Spend = Revenue / Ad Cost. Target ROAS (e.g. 2.0) is the minimum efficiency goal. |
| **CPC** | Cost per click. Direct lever; lower CPC improves ROAS for a given CVR and AOV. |
| **CTR** | Click-through rate = Clicks / Impressions. Drives scale (clicks) for a given impression volume. |
| **CVR** | Conversion rate = Orders / Clicks. Core efficiency lever. |
| **AOV** | Average order value. Higher AOV improves ROAS for a given CVR and CPC. |
| **Impressions** | Number of ad impressions; with CTR they determine clicks. |

---

## Key insight

**ROAS efficiency** is driven mainly by **(CVR × AOV) / CPC**. For a fixed target ROAS, the maximum allowed CPC (break-even CPC) is:

`break_even_CPC = (CVR × AOV) / target_ROAS`

**Scale** is driven by impressions and CTR (clicks), and by how much you can spend while staying at or above target ROAS. So:

- To improve efficiency: improve CVR, increase AOV, or reduce CPC.
- To grow scale: improve CTR or impressions, and keep CPC at or below break-even.

---

## Features

- **Historical mode:** Compute ROAS from observed clicks, orders, AOV, and spend (`roas_from_observed`).
- **Simulation mode:** Estimate clicks from impressions × CTR, then orders and revenue; compute ROAS (`simulate_funnel`).
- **Decisioning:** Compute break-even CPC for a target ROAS and get a recommendation (ON_TRACK / BORDERLINE / OFF_TRACK) with next levers and guardrails (`recommend_action`).
- **Sensitivity:** Generate a small table of ROAS across a set of CPC values and CVR multipliers (`generate_roas_sensitivity_table`, `format_table`).

---

## Assumptions and caveats

- **Monetization scope:** This focuses on seller-side ROAS and break-even CPC; it does not model platform take rate, auction dynamics, or ad revenue attribution.
- **Attribution:** Single-touch or last-click style; no multi-touch or incrementality modeled.
- **Funnel:** Linear (impressions → clicks → orders). No separate view vs click, or post-view conversions.
- **Static inputs:** No time series or trend; each run is a snapshot.
- **Break-even CPC:** Assumes CVR and AOV are representative; in practice they vary by segment and creative.

---

## Project structure

```
/
  README.md
  main.py              # CLI entrypoint
  requirements.txt
  docs/
    PM_CASE_STUDY.md   # PM case study (problem, monetization, metrics, experimentation)
    PROFILE_WORDING.md # Copy for LinkedIn / resume
  src/
    __init__.py
    roas.py            # simulate_funnel, roas_from_observed, break_even_cpc
    recommendations.py # recommend_action
    sensitivity.py     # sensitivity table + format_table
    io_utils.py        # load_scenarios, get_scenario
  examples/
    scenarios.json     # healthy, borderline, inefficient
  tests/
    test_roas.py
    test_recommendations.py
```

---

## Quickstart

1. From the project root:
   ```bash
   python main.py --scenario healthy
   ```
2. Run another scenario and turn off the sensitivity table:
   ```bash
   python main.py --scenario borderline --show-sensitivity false
   ```
3. Export the report to a file (JSON or plain text):
   ```bash
   python main.py --scenario healthy --output report.json
   python main.py --scenario inefficient -o report.txt
   ```
4. Run tests:
   ```bash
   python -m unittest discover -s tests -v
   ```

---

## Example output

```
============================================================
SCENARIO SUMMARY
============================================================
  Scenario: healthy
  Mode:     simulation
  Target ROAS: 2.0

FUNNEL METRICS
----------------------------------------
  Impressions:     500,000
  CTR:             2.40%
  Clicks:          12,000.0
  Conversion rate: 4.20%
  Orders:          504.0

ECONOMICS
----------------------------------------
  Revenue:  932,400.00
  Cost:     216,000.00
  ROAS:     4.32

TARGET ROAS & BREAK-EVEN CPC
----------------------------------------
  Target ROAS:   2.0
  Break-even CPC: 38.85
  Current CPC:   18.00

RECOMMENDATION
----------------------------------------
  Status: ON_TRACK
  Action: Scale cautiously
  ...
```

---

## Roadmap / future improvements

- Support for segment-level ROAS (e.g. by placement or audience).
- Optional time-series inputs and trend checks (e.g. CVR trending down).
- Configurable BORDERLINE band (e.g. 5% or 15% below target).
- Document how recommendation adoption could be measured and how break-even CPC could be exposed in a seller dashboard or API.
