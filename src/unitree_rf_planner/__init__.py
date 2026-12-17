"""Public exports for unitree_rf_planner."""

from typing import List, Optional

from .planner import (
    CANDIDATE_CHANNELS,
    RfChannelPlan,
    build_demo_venue_scan_json,
    plan_venue_rf_channels,
    plan_venue_scan_file,
    plan_venue_scan_json_text,
)


def cli_main(argv: Optional[List[str]] = None) -> int:
    from .cli import main

    return main(argv)


__all__ = [
    "CANDIDATE_CHANNELS",
    "RfChannelPlan",
    "build_demo_venue_scan_json",
    "cli_main",
    "plan_venue_rf_channels",
    "plan_venue_scan_file",
    "plan_venue_scan_json_text",
]
__version__ = "1.0.0"
