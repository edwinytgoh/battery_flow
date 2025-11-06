"""Command-line interface for battery flow optimization.

This module provides validate and run commands for checking configuration/data
and running the optimization workflow.
"""

import argparse
from pathlib import Path
from typing import List

from .config import load_config
from .data_loader import load_workbook
from .optimizer import solve_year_linprog
from .scoring import build_score_dataframe, validate_score_coverage


def run_validate(config_path: Path) -> None:
    """Validate configuration and workbook without running optimization.

    Args:
        config_path: Path to the YAML configuration file.

    Raises:
        SystemExit: If validation fails.
    """
    cfg = load_config(config_path)
    supply, demand, template, years = load_workbook(cfg)
    score = build_score_dataframe(cfg)
    missing = validate_score_coverage(template, score)
    print("Validation summary:", flush=True)
    print(f"  Years: {years}", flush=True)
    print(
        f"  Supply rows: {len(supply)}  Demand rows: {len(demand)}  Template rows: {len(template)}",
        flush=True,
    )
    if missing:
        print(
            "  ERROR: Missing score entries for these (Importer, Exporter) pairs in template:",
            flush=True,
        )
        for imp, exp in missing:
            print(f"    - Importer='{imp}', Exporter='{exp}'", flush=True)
        raise SystemExit(1)
    print("  OK: Score coverage complete.", flush=True)


def run_optimize(config_path: Path) -> None:
    """Run the optimization workflow and write the output Excel file.

    Args:
        config_path: Path to the YAML configuration file.

    Raises:
        SystemExit: If validation fails before optimization.
    """
    cfg = load_config(config_path)
    supply_df, demand_df, template_df, years = load_workbook(cfg)
    score_df = build_score_dataframe(cfg)

    missing_scores = validate_score_coverage(template_df, score_df)
    if missing_scores:
        print(
            "ERROR: Missing score entries for some template pairs. Run 'validate' to see details.",
            flush=True,
        )
        for imp, exp in missing_scores:
            print(f"  - Importer='{imp}', Exporter='{exp}'", flush=True)
        raise SystemExit(1)

    loss_rate = float(cfg.get("loss_rate", 0.05))
    output_path = Path(cfg["paths"]["output_excel"]).expanduser().resolve()

    optimized_flows_df = template_df.copy()

    for year in years:
        print(f"Solving year {year} …", flush=True)
        flow_results = solve_year_linprog(
            template=optimized_flows_df,
            supply=supply_df,
            demand=demand_df,
            score=score_df,
            year=year,
            loss_rate=loss_rate,
        )
        optimized_flows_df[year] = flow_results
        print(f"  done {year}", flush=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    optimized_flows_df.to_excel(output_path, index=False)
    print(f"Wrote: {output_path}", flush=True)


def main(argv: List[str] | None = None) -> None:
    """Main CLI entry point.

    Args:
        argv: Command-line arguments (defaults to sys.argv if None).
    """
    ap = argparse.ArgumentParser(
        prog="battery-flow",
        description=(
            "Optimize trade flows year-by-year using a score matrix under supply/demand "
            "constraints. Beginner-friendly; see README.md for inputs."
        ),
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to YAML config file (see config/*.yaml)",
    )

    sub.add_parser("validate", parents=[common], help="Validate config and workbook")
    sub.add_parser("run", parents=[common], help="Validate and run optimization")

    args = ap.parse_args(argv)

    if args.cmd == "validate":
        run_validate(args.config)
    elif args.cmd == "run":
        run_optimize(args.config)
    else:
        ap.print_help()
