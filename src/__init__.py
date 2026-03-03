"""ad-roas-simulator: PM-friendly ROAS simulation and decisioning for e-commerce ads."""

from src.roas import (
    simulate_funnel,
    roas_from_observed,
    break_even_cpc,
)
from src.recommendations import recommend_action
from src.sensitivity import generate_roas_sensitivity_table, format_table
from src.io_utils import load_scenarios, get_scenario

__all__ = [
    "simulate_funnel",
    "roas_from_observed",
    "break_even_cpc",
    "recommend_action",
    "generate_roas_sensitivity_table",
    "format_table",
    "load_scenarios",
    "get_scenario",
]
