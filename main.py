#!/usr/bin/env python3
"""
ad-roas-simulator: Run a scenario and print a decisioning report.
"""

import argparse
import json
import os
import sys

from src.io_utils import get_scenario, load_scenarios
from src.recommendations import recommend_action
from src.roas import break_even_cpc, roas_from_observed, simulate_funnel
from src.sensitivity import format_table, generate_roas_sensitivity_table


def _scenarios_path() -> str:
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "examples", "scenarios.json")


def _run_report(scenario_name: str, show_sensitivity: bool) -> dict:
    """Run scenario logic and return a structured report dict (and optional sensitivity)."""
    path = _scenarios_path()
    scenarios = load_scenarios(path)
    scenario = get_scenario(scenarios, scenario_name)
    mode = scenario["mode"]
    target_roas = float(scenario["target_roas"])

    if mode == "simulation":
        result = simulate_funnel(
            scenario["impressions"],
            scenario["ctr"],
            scenario["conversion_rate"],
            scenario["aov"],
            scenario["cpc"],
        )
        current_roas = result["roas"]
        current_cpc = scenario["cpc"]
        conv_rate = scenario["conversion_rate"]
        aov = scenario["aov"]
        report = {
            "scenario_name": scenario_name,
            "mode": mode,
            "target_roas": target_roas,
            "funnel": {
                "impressions": result["impressions"],
                "ctr": result["ctr"],
                "clicks": result["clicks"],
                "conversion_rate": result["conversion_rate"],
                "orders": result["orders"],
            },
            "observed": None,
            "economics": {
                "revenue": result["revenue"],
                "cost": result["cost"],
                "roas": result["roas"],
            },
            "current_cpc": current_cpc,
            "sensitivity": None,
        }
        show_sens = show_sensitivity
    else:
        result = roas_from_observed(
            scenario["clicks"],
            scenario["orders"],
            scenario["aov"],
            scenario["spend"],
        )
        current_cpc = (
            result["cost"] / result["clicks"] if result["clicks"] > 0 else 0.0
        )
        conv_rate = (
            result["orders"] / result["clicks"]
            if result["clicks"] > 0
            else 0.0
        )
        aov = scenario["aov"]
        current_roas = result["roas"]
        report = {
            "scenario_name": scenario_name,
            "mode": mode,
            "target_roas": target_roas,
            "funnel": None,
            "observed": {
                "clicks": result["clicks"],
                "orders": result["orders"],
                "aov": result["aov"],
                "spend": result["cost"],
            },
            "economics": {
                "revenue": result["revenue"],
                "cost": result["cost"],
                "roas": result["roas"],
            },
            "current_cpc": current_cpc,
            "sensitivity": None,
        }
        show_sens = False

    be_cpc = break_even_cpc(conv_rate, aov, target_roas)
    report["break_even_cpc"] = be_cpc

    rec = recommend_action(
        current_roas, target_roas, current_cpc, be_cpc
    )
    report["recommendation"] = rec

    if show_sens and mode == "simulation":
        s = scenario
        table = generate_roas_sensitivity_table(
            base_impressions=s["impressions"],
            base_ctr=s["ctr"],
            base_cvr=s["conversion_rate"],
            base_aov=s["aov"],
            cpc_values=[s["cpc"] * 0.8, s["cpc"], s["cpc"] * 1.2],
            cvr_multipliers=[0.7, 1.0, 1.3],
        )
        report["sensitivity"] = table

    return report


def _format_report_text(report: dict) -> str:
    """Format report dict as human-readable text."""
    lines = []
    r = report
    lines.append("=" * 60)
    lines.append("SCENARIO SUMMARY")
    lines.append("=" * 60)
    lines.append(f"  Scenario: {r['scenario_name']}")
    lines.append(f"  Mode:     {r['mode']}")
    lines.append(f"  Target ROAS: {r['target_roas']}")
    lines.append("")

    if r["funnel"]:
        f = r["funnel"]
        lines.append("FUNNEL METRICS")
        lines.append("-" * 40)
        lines.append(f"  Impressions:     {f['impressions']:,.0f}")
        lines.append(f"  CTR:             {f['ctr']:.2%}")
        lines.append(f"  Clicks:          {f['clicks']:,.0f}")
        lines.append(f"  Conversion rate: {f['conversion_rate']:.2%}")
        lines.append(f"  Orders:          {f['orders']:,.0f}")
        lines.append("")
    else:
        o = r["observed"]
        lines.append("OBSERVED INPUTS")
        lines.append("-" * 40)
        lines.append(f"  Clicks: {o['clicks']:,.0f}  Orders: {o['orders']:,.0f}")
        lines.append(f"  AOV:    {o['aov']:,.0f}  Spend: {o['spend']:,.0f}")
        lines.append("")

    ec = r["economics"]
    lines.append("ECONOMICS")
    lines.append("-" * 40)
    lines.append(f"  Revenue:  {ec['revenue']:,.2f}")
    lines.append(f"  Cost:     {ec['cost']:,.2f}")
    lines.append(f"  ROAS:     {ec['roas']:.2f}")
    lines.append("")

    lines.append("TARGET ROAS & BREAK-EVEN CPC")
    lines.append("-" * 40)
    lines.append(f"  Target ROAS:   {r['target_roas']}")
    lines.append(f"  Break-even CPC: {r['break_even_cpc']:.2f}")
    lines.append(f"  Current CPC:   {r['current_cpc']:.2f}")
    lines.append("")

    rec = r["recommendation"]
    lines.append("RECOMMENDATION")
    lines.append("-" * 40)
    lines.append(f"  Status: {rec['status']}")
    lines.append(f"  Action: {rec['recommendation']}")
    lines.append("  Explanation:")
    for bullet in rec["explanation"]:
        lines.append(f"    - {bullet}")
    lines.append("  Next levers: " + ", ".join(rec["suggested_next_levers"]))
    lines.append("  Guardrails: " + "; ".join(rec["guardrails"]))
    lines.append("")

    if r.get("sensitivity"):
        lines.append("SENSITIVITY (ROAS by CVR multiplier vs CPC)")
        lines.append("-" * 40)
        lines.append(format_table(r["sensitivity"]))
        lines.append("")

    return "\n".join(lines)


def _report_to_json_serializable(report: dict) -> dict:
    """Return a copy of report safe for json.dumps (no non-float values in sensitivity.rows)."""
    out = {}
    for k, v in report.items():
        if k == "sensitivity" and v is not None:
            out[k] = {
                "row_labels": v["row_labels"],
                "column_labels": v["column_labels"],
                "rows": v["rows"],
                }
        elif isinstance(v, dict) and k != "recommendation":
            out[k] = dict(v)
        else:
            out[k] = v
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run an ad ROAS scenario and print a decisioning report."
    )
    parser.add_argument(
        "--scenario",
        default="healthy",
        help="Scenario name (e.g. healthy, borderline, inefficient)",
    )
    parser.add_argument(
        "--show-sensitivity",
        type=str,
        default="true",
        choices=("true", "false"),
        help="Print sensitivity table (simulation mode only; default: true)",
    )
    parser.add_argument(
        "--output",
        "-o",
        metavar="PATH",
        default=None,
        help="Write report to file: .json for structured data, .txt for plain text",
    )
    args = parser.parse_args()
    show_sensitivity = args.show_sensitivity.lower() == "true"

    try:
        report = _run_report(args.scenario, show_sensitivity)
        text = _format_report_text(report)
        print(text)

        if args.output:
            path = args.output
            if path.endswith(".json"):
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(_report_to_json_serializable(report), f, indent=2)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
