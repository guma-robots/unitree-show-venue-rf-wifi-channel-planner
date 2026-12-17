"""CLI entrypoint for Unitree Show Venue RF & Wi-Fi Channel Planner."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .planner import build_demo_venue_scan_json, plan_venue_scan_file, plan_venue_scan_json_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-rf-plan",
        description="Zero-dependency Unitree G1/R1/Go2 show-venue 2.4/5/6 GHz Wi-Fi channel interference & 50 Hz fallback planner.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Analyze an anonymized AP scan JSON file.")
    p_plan.add_argument("--input", "-i", required=True, help="Path to venue AP scan JSON file.")
    p_plan.add_argument("--robots", type=int, help="Override robot fleet count.")
    p_plan.add_argument("--allow-6g", action="store_true", help="Include 6 GHz UNII-5 PSC candidate channels.")
    p_plan.add_argument("--max-score", type=float, default=35.0, help="Max acceptable interference score before REJECT.")
    p_plan.add_argument("--strict", action="store_true", help="Exit non-zero on WARN as well as REJECT.")
    p_plan.add_argument("--format", choices=["text", "json"], default="text")
    p_plan.add_argument("--out", help="Optional output file path.")

    p_demo = sub.add_parser("demo", help="Run built-in exhibition hall scan sample.")
    p_demo.add_argument("--format", choices=["text", "json"], default="text")
    p_demo.add_argument("--out", help="Optional output file path.")
    return parser


def _emit(payload: str, out_path: Optional[str]) -> None:
    if out_path:
        dest = Path(out_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "demo":
            plan = plan_venue_scan_json_text(build_demo_venue_scan_json())
            strict_fail = False
        else:
            kwargs = {"max_acceptable_score": args.max_score}
            if args.robots is not None:
                kwargs["robot_count"] = args.robots
            if args.allow_6g:
                kwargs["allow_6g"] = True
            plan = plan_venue_scan_file(args.input, **kwargs)
            strict_fail = bool(args.strict and plan.status == "WARN")
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    output = json.dumps(plan.to_dict(), indent=2, ensure_ascii=False) if args.format == "json" else plan.to_text()
    _emit(output, getattr(args, "out", None))

    if plan.status == "REJECT" or strict_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
