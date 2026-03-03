"""Load and resolve scenarios from JSON."""

from __future__ import annotations

import json
import os


def load_scenarios(path: str) -> dict:
    """
    Load scenarios from a JSON file.

    Expected top-level structure: object with scenario names as keys and
    scenario configs as values. Each scenario must have "mode" and "target_roas".

    Args:
        path: File path to the JSON file.

    Returns:
        Parsed JSON dict (scenario name -> scenario config).

    Raises:
        FileNotFoundError: If path does not exist.
        ValueError: If file is not valid JSON or structure is invalid.
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Scenarios file not found: {path}")

    with open(path, encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {path}: {e}") from e

    if not isinstance(data, dict):
        raise ValueError(
            f"Scenarios file must be a JSON object (keyed by scenario name), got {type(data).__name__}"
        )

    for name, scenario in data.items():
        if not isinstance(scenario, dict):
            raise ValueError(
                f"Scenario '{name}' must be a JSON object, got {type(scenario).__name__}"
            )
        if "mode" not in scenario:
            raise ValueError(f"Scenario '{name}' is missing required key 'mode'")
        if scenario["mode"] not in ("simulation", "observed"):
            raise ValueError(
                f"Scenario '{name}' has invalid mode '{scenario['mode']}'; must be 'simulation' or 'observed'"
            )
        if "target_roas" not in scenario:
            raise ValueError(f"Scenario '{name}' is missing required key 'target_roas'")
        if scenario["mode"] == "simulation":
            required = ["impressions", "ctr", "conversion_rate", "aov", "cpc"]
            for key in required:
                if key not in scenario:
                    raise ValueError(
                        f"Scenario '{name}' (simulation) is missing required key '{key}'"
                    )
        else:
            required = ["clicks", "orders", "aov", "spend"]
            for key in required:
                if key not in scenario:
                    raise ValueError(
                        f"Scenario '{name}' (observed) is missing required key '{key}'"
                    )

    return data


def get_scenario(scenarios: dict, name: str) -> dict:
    """
    Return a single scenario by name.

    Args:
        scenarios: Dict from load_scenarios.
        name: Scenario key (e.g. "healthy", "borderline").

    Returns:
        Scenario config dict.

    Raises:
        KeyError: If name is not in scenarios.
    """
    if name not in scenarios:
        available = ", ".join(sorted(scenarios.keys()))
        raise KeyError(f"Scenario '{name}' not found. Available: {available}")
    return scenarios[name].copy()
