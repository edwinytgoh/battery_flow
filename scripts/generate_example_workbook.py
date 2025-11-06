"""Generate a small example Excel workbook for testing battery flow optimization.

This script creates a three-sheet workbook with dummy supply, demand, and template
data for three regions and two years, suitable for quick validation and testing.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def main() -> None:
    """Generate and write example workbook to examples/example_workbook.xlsx."""
    base = Path(__file__).resolve().parents[1]
    out_dir = base / "examples"
    out_dir.mkdir(parents=True, exist_ok=True)
    xlsx = out_dir / "example_workbook.xlsx"

    regions = ["Mainland China", "North America", "Europe"]
    years = [2018, 2019]

    # Supply sheet: Exporter in 'Years' column
    supply_rows = []
    for exp in regions:
        row = {"Unnamed: 0": "Supply", "Years": exp}
        if exp == "Mainland China":
            row[2018] = 100
            row[2019] = 110
        elif exp == "North America":
            row[2018] = 50
            row[2019] = 55
        elif exp == "Europe":
            row[2018] = 40
            row[2019] = 45
        supply_rows.append(row)
    df_supply = pd.DataFrame(supply_rows)

    # Demand sheet: Importer in 'Unnamed: 1'
    demand_rows = []
    for imp in regions:
        row = {"Unnamed: 0": "Demand", "Unnamed: 1": imp}
        if imp == "Mainland China":
            row[2018] = 80
            row[2019] = 85
        elif imp == "North America":
            row[2018] = 60
            row[2019] = 60
        elif imp == "Europe":
            row[2018] = 35
            row[2019] = 45
        demand_rows.append(row)
    df_demand = pd.DataFrame(demand_rows)

    # Template sheet: one row per (Exporter, Importer)
    tmpl_rows = []
    for exp in regions:
        for imp in regions:
            row = {
                "Unnamed: 0": "Flow",
                "Unnamed: 1": imp,  # Importer
                "Years": exp,  # Exporter
                2018: 0,
                2019: 0,
            }
            tmpl_rows.append(row)
    df_tmpl = pd.DataFrame(tmpl_rows)

    with pd.ExcelWriter(xlsx, engine="openpyxl") as writer:
        df_supply.to_excel(writer, sheet_name="1 - Supply", index=False)
        df_demand.to_excel(writer, sheet_name="1 - Demand", index=False)
        df_tmpl.to_excel(writer, sheet_name="1 - Output", index=False)

    print(f"Wrote example workbook: {xlsx}")


if __name__ == "__main__":
    main()
