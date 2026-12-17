"""Zero-dependency 2.4/5/6 GHz Wi-Fi channel interference & 50 Hz control fallback planner."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# Orthogonal primary channels by band
CANDIDATE_CHANNELS: Dict[str, List[int]] = {
    "2.4g": [1, 6, 11],
    "5g": [36, 40, 44, 48, 149, 153, 157, 161, 165],
    "6g": [5, 21, 37, 53, 69, 85],
}


def _channel_center_mhz(band: str, ch: int) -> float:
    if band == "2.4g":
        if ch == 14:
            return 2484.0
        if 1 <= ch <= 13:
            return 2407.0 + 5.0 * ch
        raise ValueError(f"Invalid 2.4g channel {ch}.")
    if band == "5g":
        if 32 <= ch <= 177:
            return 5000.0 + 5.0 * ch
        raise ValueError(f"Invalid 5g channel {ch}.")
    if band == "6g":
        if 1 <= ch <= 233:
            return 5950.0 + 5.0 * ch
        raise ValueError(f"Invalid 6g channel {ch}.")
    raise ValueError(f"Unsupported band '{band}'. Expected '2.4g', '5g', or '6g'.")


def _normalize_band(raw: Any) -> str:
    b = str(raw or "").strip().lower().replace("ghz", "g").replace(" ", "")
    if b in {"2.4", "2.4g", "2g"}:
        return "2.4g"
    if b in {"5", "5g"}:
        return "5g"
    if b in {"6", "6g"}:
        return "6g"
    raise ValueError(f"Unsupported Wi-Fi band '{raw}'. Expected '2.4g', '5g', or '6g'.")


@dataclass
class RfChannelPlan:
    venue_name: str
    robot_count: int
    ap_count_scanned: int
    recommended_band: str
    recommended_primary_channel: int
    recommended_backup_channel: Optional[int]
    primary_interference_score: float
    packet_drop_risk_level: str  # LOW | ELEVATED | HIGH
    offline_fallback_recommended: bool
    channel_rankings: List[Dict[str, Any]] = field(default_factory=list)
    status: str = "PASS"  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"Unitree Venue RF & Wi-Fi Channel Plan [{self.status}]",
            f"  Venue / Fleet    : {self.venue_name} | robots={self.robot_count} | scanned_APs={self.ap_count_scanned}",
            f"  Best Allocation  : band={self.recommended_band} | primary=ch{self.recommended_primary_channel} | backup=ch{self.recommended_backup_channel}",
            f"  50Hz Drop Risk   : {self.packet_drop_risk_level} (primary_score={self.primary_interference_score:.2f}) | offline_trigger_fallback={self.offline_fallback_recommended}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _finite_float(val: Any, context: str) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{context}: expected finite number, got '{val}'.") from exc
    if not math.isfinite(f):
        raise ValueError(f"{context}: non-finite NaN/Inf value (fail-closed).")
    return f


def _finite_int(val: Any, context: str) -> int:
    f = _finite_float(val, context)
    if not f.is_integer():
        raise ValueError(f"{context}: expected integer, got '{val}'.")
    return int(f)


def plan_venue_rf_channels(
    aps: List[Dict[str, Any]],
    *,
    venue_name: str = "exhibition_hall",
    robot_count: int = 4,
    allow_6g: bool = False,
    max_acceptable_score: float = 35.0,
    warn_score_threshold: float = 15.0,
) -> RfChannelPlan:
    n_robots = _finite_int(robot_count, "robot_count")
    if n_robots < 1:
        raise ValueError("robot_count must be >= 1.")
    if not isinstance(aps, list):
        raise ValueError("aps must be a list of AP records.")
    max_score = _finite_float(max_acceptable_score, "max_acceptable_score")
    warn_score = _finite_float(warn_score_threshold, "warn_score_threshold")

    parsed_aps: List[Tuple[str, int, float, float, float]] = []
    for idx, ap in enumerate(aps):
        if not isinstance(ap, dict):
            raise ValueError(f"aps[{idx}] must be an object.")
        band = _normalize_band(ap.get("band"))
        ch = _finite_int(ap.get("channel"), f"aps[{idx}].channel")
        center = _channel_center_mhz(band, ch)
        rssi = _finite_float(ap.get("rssi_dbm", -75.0), f"aps[{idx}].rssi_dbm")
        if rssi > 0.0 or rssi < -115.0:
            raise ValueError(f"aps[{idx}].rssi_dbm={rssi} out of physical Wi-Fi range [-115, 0] dBm.")
        width = _finite_float(ap.get("width_mhz", 20.0), f"aps[{idx}].width_mhz")
        if width not in {20.0, 40.0, 80.0, 160.0}:
            raise ValueError(f"aps[{idx}].width_mhz={width} must be one of 20, 40, 80, 160.")
        parsed_aps.append((band, ch, center, rssi, width))

    active_bands = ["5g", "2.4g"] + (["6g"] if allow_6g else [])
    candidates: List[Dict[str, Any]] = []

    for band in active_bands:
        for ch in CANDIDATE_CHANNELS[band]:
            c_mhz = _channel_center_mhz(band, ch)
            half_cand = 10.0  # 20 MHz narrow control channel
            co_count = 0
            adj_count = 0
            score = 0.0

            for ap_band, _ap_ch, ap_mhz, rssi, ap_w in parsed_aps:
                if ap_band != band:
                    continue
                sep = abs(c_mhz - ap_mhz)
                half_ap = ap_w * 0.5
                overlap = max(0.0, (half_cand + half_ap) - sep)
                if overlap <= 0.0:
                    continue
                overlap_ratio = min(1.0, overlap / (half_cand * 2.0))
                # Stronger RSSI (-30 dBm) weighs far higher than weak distant AP (-90 dBm)
                strength_pts = max(1.0, (rssi + 100.0) * 0.45)
                score += strength_pts * overlap_ratio
                if sep <= 2.5:
                    co_count += 1
                else:
                    adj_count += 1

            # Slight airtime congestion surcharge when fleet size is large on 2.4 GHz
            if band == "2.4g" and n_robots > 2:
                score += (n_robots - 2) * 2.5

            candidates.append(
                {
                    "band": band,
                    "channel": ch,
                    "center_mhz": c_mhz,
                    "co_channel_aps": co_count,
                    "adjacent_aps": adj_count,
                    "interference_score": round(score, 2),
                }
            )

    # Rank lowest interference first; prefer 5G/6G over 2.4G on exact tie for lower latency jitter
    band_rank = {"6g": 0, "5g": 1, "2.4g": 2}
    candidates.sort(key=lambda c: (c["interference_score"], band_rank[c["band"]], c["channel"]))

    best = candidates[0]
    backup = None
    for cand in candidates[1:]:
        if cand["band"] != best["band"] or abs(cand["center_mhz"] - best["center_mhz"]) >= 25.0:
            backup = cand
            break

    warnings: List[str] = []
    rejects: List[str] = []
    best_score = float(best["interference_score"])

    if best_score > max_score:
        risk = "HIGH"
        fallback = True
        rejects.append(
            f"Lowest interference channel {best['band']} ch{best['channel']} score={best_score:.2f} > {max_score:.1f}; 50 Hz wireless choreography unsafe without wired Ethernet / onboard pre-loaded playback."
        )
    elif best_score > warn_score:
        risk = "ELEVATED"
        fallback = True
        warnings.append(
            f"Moderate RF congestion on best channel {best['band']} ch{best['channel']} (score={best_score:.2f}); stage wired tether or onboard pre-loaded trigger fallback recommended."
        )
    else:
        risk = "LOW"
        fallback = False

    if best["band"] == "2.4g":
        warnings.append("Best clean slot landed on 2.4 GHz; avoid Bluetooth/BLE coexistence crowding near stage rigging.")

    if n_robots >= 6 and not fallback:
        warnings.append("Multi-robot fleet >= 6 units: lock AP bandwidth to 20 MHz and disable auto-channel hopping.")

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return RfChannelPlan(
        venue_name=venue_name,
        robot_count=n_robots,
        ap_count_scanned=len(parsed_aps),
        recommended_band=str(best["band"]),
        recommended_primary_channel=int(best["channel"]),
        recommended_backup_channel=int(backup["channel"]) if backup else None,
        primary_interference_score=best_score,
        packet_drop_risk_level=risk,
        offline_fallback_recommended=fallback,
        channel_rankings=candidates[:6],
        status=status,
        warnings=warnings,
        reject_reasons=rejects,
    )


def plan_venue_scan_json_text(text: str, **kwargs: Any) -> RfChannelPlan:
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed venue scan JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise ValueError("Root JSON must be an object.")
    aps = obj.get("aps")
    if not isinstance(aps, list):
        raise ValueError("Expected 'aps' list in venue scan JSON.")
    opts = {
        "venue_name": str(obj.get("venue_name") or "exhibition_hall"),
        "robot_count": obj.get("robot_count", 4),
        "allow_6g": bool(obj.get("allow_6g", False)),
    }
    opts.update(kwargs)
    return plan_venue_rf_channels(aps, **opts)


def plan_venue_scan_file(path: str | Path, **kwargs: Any) -> RfChannelPlan:
    return plan_venue_scan_json_text(Path(path).read_text(encoding="utf-8"), **kwargs)


def build_demo_venue_scan_json() -> str:
    """Return a realistic exhibition hall scan where 2.4 GHz & UNII-1 are busy but UNII-3 ch161 is clean."""
    demo = {
        "venue_name": "convention_hall_b_main_stage",
        "robot_count": 4,
        "allow_6g": False,
        "aps": [
            {"band": "2.4g", "channel": 1, "rssi_dbm": -54, "width_mhz": 20},
            {"band": "2.4g", "channel": 6, "rssi_dbm": -49, "width_mhz": 20},
            {"band": "2.4g", "channel": 11, "rssi_dbm": -58, "width_mhz": 20},
            {"band": "5g", "channel": 42, "rssi_dbm": -55, "width_mhz": 80},
            {"band": "5g", "channel": 151, "rssi_dbm": -62, "width_mhz": 40},
        ],
    }
    return json.dumps(demo, indent=2) + "\n"
