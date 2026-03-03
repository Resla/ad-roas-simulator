"""Recommendations and decisioning based on current vs target ROAS and CPC."""

from __future__ import annotations


def recommend_action(
    current_roas: float,
    target_roas: float,
    current_cpc: float,
    break_even_cpc: float,
    context: dict | None = None,
) -> dict:
    """
    Recommend an action based on current ROAS vs target and CPC vs break-even.

    Deterministic, interview-friendly logic:
    - ON_TRACK: current_roas >= target_roas -> scale cautiously.
    - BORDERLINE: current_roas within 10% below target -> optimize before raising bids.
    - OFF_TRACK: else -> reduce CPC or fix efficiency.

    Args:
        current_roas: Actual or simulated ROAS.
        target_roas: Target ROAS (e.g. 2.0).
        current_cpc: Current cost per click.
        break_even_cpc: Max CPC to hit target ROAS.
        context: Optional extra context (unused in core logic).

    Returns:
        Dict with status, recommendation, explanation (list), suggested_next_levers,
        and guardrails.
    """
    _ = context  # reserved for future use

    if target_roas <= 0:
        threshold = 0.0
    else:
        threshold = target_roas * 0.9  # 10% below target

    if current_roas >= target_roas:
        status = "ON_TRACK"
        recommendation = "Scale cautiously"
        explanation = [
            "Current ROAS meets or exceeds target; you have headroom to grow spend.",
            "Scale incrementally and monitor CVR and AOV to avoid efficiency drop.",
        ]
        suggested_next_levers = [
            "Improve CTR for scale",
            "Increase budget within ROAS guardrails",
            "Test new audiences or creatives",
        ]
        guardrails = [
            "Avoid scaling bids if CVR is trending down",
            "Watch spend cap and daily budget",
        ]
    elif current_roas >= threshold:
        status = "BORDERLINE"
        recommendation = "Hold bids; improve conversion"
        explanation = [
            "ROAS is within 10% of target; small improvements can get you on track.",
            "Optimize CVR and AOV before raising bids to protect margin.",
        ]
        suggested_next_levers = [
            "Improve CVR",
            "Increase AOV",
            "Reduce CPC",
            "Improve CTR for scale",
        ]
        guardrails = [
            "Avoid scaling bids if CVR is trending down",
            "Revisit break-even CPC before increasing spend",
        ]
    else:
        status = "OFF_TRACK"
        recommendation = "Reduce bids / pause"
        explanation = [
            "ROAS is below target; reduce CPC or pause underperforming segments.",
            "Focus on conversion and AOV before scaling; use break-even CPC as ceiling.",
        ]
        suggested_next_levers = [
            "Reduce CPC",
            "Improve CVR",
            "Increase AOV",
            "Pause low-ROAS campaigns or placements",
        ]
        guardrails = [
            "Avoid scaling bids if CVR is trending down",
            "Watch spend cap",
            "Do not bid above break-even CPC until efficiency improves",
        ]

    return {
        "status": status,
        "recommendation": recommendation,
        "explanation": explanation,
        "suggested_next_levers": suggested_next_levers,
        "guardrails": guardrails,
    }
