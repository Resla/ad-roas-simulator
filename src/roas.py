"""ROAS (Return on Ad Spend) calculations: funnel simulation and observed metrics."""

from __future__ import annotations


def _validate_rate(name: str, value: float, allow_zero: bool = False) -> None:
    """Ensure a rate is in [0, 1]. Raises ValueError if invalid."""
    if value < 0 or value > 1:
        raise ValueError(f"{name} must be between 0 and 1, got {value}")
    if not allow_zero and value == 0:
        raise ValueError(f"{name} must be positive for this calculation, got 0")


def _validate_non_negative(name: str, value: float, allow_zero: bool = True) -> None:
    """Ensure value is non-negative. Raises ValueError if invalid."""
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    if not allow_zero and value == 0:
        raise ValueError(f"{name} must be positive, got 0")


def simulate_funnel(
    impressions: int | float,
    ctr: float,
    conversion_rate: float,
    aov: float,
    cpc: float,
) -> dict[str, float]:
    """
    Simulate the ad funnel from impressions to revenue and ROAS.

    From a seller/marketplace perspective: impressions * CTR = clicks;
    clicks * CVR = orders; orders * AOV = revenue; clicks * CPC = cost.
    ROAS = revenue / cost. Used for planning and what-if analysis.

    Args:
        impressions: Number of ad impressions.
        ctr: Click-through rate (0–1).
        conversion_rate: Conversion rate, clicks to orders (0–1).
        aov: Average order value (e.g. INR per order).
        cpc: Cost per click (e.g. INR).

    Returns:
        Dict with impressions, ctr, clicks, conversion_rate, orders, aov,
        revenue, cpc, cost, and roas. ROAS is 0.0 if cost is 0.
    """
    _validate_non_negative("impressions", impressions, allow_zero=True)
    _validate_rate("ctr", ctr)
    _validate_rate("conversion_rate", conversion_rate)
    _validate_non_negative("aov", aov)
    _validate_non_negative("cpc", cpc)

    clicks = impressions * ctr
    orders = clicks * conversion_rate
    revenue = orders * aov
    cost = clicks * cpc
    roas = (revenue / cost) if cost > 0 else 0.0

    return {
        "impressions": float(impressions),
        "ctr": ctr,
        "clicks": clicks,
        "conversion_rate": conversion_rate,
        "orders": orders,
        "aov": aov,
        "revenue": revenue,
        "cpc": cpc,
        "cost": cost,
        "roas": roas,
    }


def roas_from_observed(
    clicks: float,
    orders: float,
    aov: float,
    spend: float,
) -> dict[str, float]:
    """
    Compute ROAS from observed funnel outcomes (historical mode).

    For a seller: given actual clicks, orders, AOV, and ad spend, compute
    revenue and ROAS. Used when you have real campaign data.

    Args:
        clicks: Observed number of clicks.
        orders: Observed number of orders (conversions).
        aov: Average order value.
        spend: Total ad spend (cost).

    Returns:
        Dict with clicks, orders, aov, revenue, cost (spend), and roas.
        ROAS is 0.0 if spend is 0.
    """
    _validate_non_negative("clicks", clicks)
    _validate_non_negative("orders", orders)
    _validate_non_negative("aov", aov)
    _validate_non_negative("spend", spend)

    revenue = orders * aov
    roas = (revenue / spend) if spend > 0 else 0.0

    return {
        "clicks": clicks,
        "orders": orders,
        "aov": aov,
        "revenue": revenue,
        "cost": spend,
        "roas": roas,
    }


def break_even_cpc(
    conversion_rate: float,
    aov: float,
    target_roas: float,
) -> float:
    """
    Maximum CPC that keeps ROAS at or above target (break-even CPC).

    ROAS = (CVR * AOV) / CPC, so break-even CPC = (CVR * AOV) / target_roas.
    From a seller perspective: bidding above this CPC will miss the target ROAS.

    Args:
        conversion_rate: Conversion rate (0–1).
        aov: Average order value.
        target_roas: Desired ROAS (e.g. 2.0 for 2x).

    Returns:
        Break-even CPC. Returns 0.0 if target_roas is 0 (avoids divide-by-zero).
    """
    _validate_rate("conversion_rate", conversion_rate)
    _validate_non_negative("aov", aov)
    _validate_non_negative("target_roas", target_roas)

    if target_roas == 0:
        return 0.0
    return (conversion_rate * aov) / target_roas
