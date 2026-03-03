"""Sensitivity analysis: ROAS across CPC and CVR ranges."""

from __future__ import annotations

from src.roas import simulate_funnel


def generate_roas_sensitivity_table(
    base_impressions: int | float,
    base_ctr: float,
    base_cvr: float,
    base_aov: float,
    cpc_values: list[float],
    cvr_multipliers: list[float],
) -> dict:
    """
    Build a ROAS sensitivity table: rows = CVR multiplier, columns = CPC.

    Each cell is ROAS from simulate_funnel using base_impressions, base_ctr,
    (base_cvr * cvr_mult), base_aov, and the column CPC.

    Args:
        base_impressions: Impressions for simulation.
        base_ctr: Base click-through rate.
        base_cvr: Base conversion rate.
        base_aov: Average order value.
        cpc_values: List of CPC values (columns).
        cvr_multipliers: List of CVR multipliers, e.g. [0.7, 1.0, 1.3] (rows).

    Returns:
        Dict with:
        - row_labels: list of strings like "0.7x", "1.0x"
        - column_labels: list of strings (CPC values)
        - rows: list of lists of ROAS (rows[cvr_idx][cpc_idx])
    """
    row_labels = [f"{m:g}x" for m in cvr_multipliers]
    column_labels = [f"{c:.2f}" if isinstance(c, float) else str(c) for c in cpc_values]
    rows: list[list[float]] = []

    for mult in cvr_multipliers:
        adjusted_cvr = base_cvr * mult
        row: list[float] = []
        for cpc in cpc_values:
            result = simulate_funnel(
                base_impressions,
                base_ctr,
                adjusted_cvr,
                base_aov,
                cpc,
            )
            row.append(result["roas"])
        rows.append(row)

    return {
        "row_labels": row_labels,
        "column_labels": column_labels,
        "rows": rows,
    }


def format_table(table_dict: dict) -> str:
    """
    Format a sensitivity table dict as a clean monospaced string.

    Args:
        table_dict: From generate_roas_sensitivity_table (row_labels,
            column_labels, rows).

    Returns:
        Multiline string suitable for console print.
    """
    row_labels = table_dict["row_labels"]
    column_labels = table_dict["column_labels"]
    rows = table_dict["rows"]

    # Column widths: at least width of header/labels
    def pad(s: str, w: int) -> str:
        return str(s).rjust(w)

    label_w = max(len("CVR \\ CPC"), max(len(r) for r in row_labels))
    cell_w = 8
    col_widths = [max(cell_w, len(str(c))) for c in column_labels]
    header_w = label_w + 2
    for w in col_widths:
        header_w += w + 1

    lines: list[str] = []
    # Header row
    header = pad("CVR \\ CPC", label_w) + "  "
    for i, col in enumerate(column_labels):
        header += pad(col, col_widths[i]) + " "
    lines.append(header.rstrip())
    lines.append("-" * (len(header.rstrip())))

    for r_idx, label in enumerate(row_labels):
        line = pad(label, label_w) + "  "
        for c_idx, width in enumerate(col_widths):
            val = rows[r_idx][c_idx]
            line += pad(f"{val:.2f}", width) + " "
        lines.append(line.rstrip())

    return "\n".join(lines)
