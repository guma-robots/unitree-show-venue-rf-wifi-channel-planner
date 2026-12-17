import json
from pathlib import Path
import tempfile
import unittest

from unitree_rf_planner import (
    build_demo_venue_scan_json,
    cli_main,
    plan_venue_rf_channels,
    plan_venue_scan_json_text,
)


class TestRfPlanner(unittest.TestCase):
    def test_01_demo_convention_hall_selects_clean_unii3(self) -> None:
        plan = plan_venue_scan_json_text(build_demo_venue_scan_json())
        self.assertEqual(plan.status, "PASS")
        self.assertEqual(plan.recommended_band, "5g")
        self.assertIn(plan.recommended_primary_channel, [157, 161, 165])
        self.assertEqual(plan.primary_interference_score, 0.0)
        self.assertFalse(plan.offline_fallback_recommended)

    def test_02_empty_scan_prefers_5g_over_24g(self) -> None:
        plan = plan_venue_rf_channels([], robot_count=4)
        self.assertEqual(plan.status, "PASS")
        self.assertEqual(plan.recommended_band, "5g")
        self.assertEqual(plan.recommended_primary_channel, 36)

    def test_03_wide_80mhz_5g_blocks_neighbor_channels_and_picks_clear_slot(self) -> None:
        # 5g ch42 (80MHz centered at 5210 -> covers 5170..5250, hits 36,40,44,48) + ch155 (80MHz -> hits 149,153,157,161)
        aps = [
            {"band": "5g", "channel": 42, "rssi_dbm": -45, "width_mhz": 80},
            {"band": "5g", "channel": 155, "rssi_dbm": -48, "width_mhz": 80},
            {"band": "2.4g", "channel": 1, "rssi_dbm": -50, "width_mhz": 20},
            {"band": "2.4g", "channel": 6, "rssi_dbm": -50, "width_mhz": 20},
            {"band": "2.4g", "channel": 11, "rssi_dbm": -50, "width_mhz": 20},
        ]
        plan = plan_venue_rf_channels(aps, robot_count=4)
        self.assertEqual(plan.recommended_band, "5g")
        self.assertEqual(plan.recommended_primary_channel, 165)
        self.assertEqual(plan.primary_interference_score, 0.0)

    def test_04_6g_band_enabled_when_allow_6g_true(self) -> None:
        aps = [{"band": "5g", "channel": c, "rssi_dbm": -40, "width_mhz": 40} for c in (38, 46, 151, 159)]
        aps.append({"band": "5g", "channel": 165, "rssi_dbm": -40, "width_mhz": 20})
        plan = plan_venue_rf_channels(aps, robot_count=4, allow_6g=True)
        self.assertEqual(plan.recommended_band, "6g")
        self.assertEqual(plan.primary_interference_score, 0.0)

    def test_05_saturated_venue_triggers_reject_and_offline_fallback(self) -> None:
        aps = []
        for c in (1, 6, 11):
            aps.extend([{"band": "2.4g", "channel": c, "rssi_dbm": -35, "width_mhz": 20}] * 2)
        for c in (36, 40, 44, 48, 149, 153, 157, 161, 165):
            aps.extend([{"band": "5g", "channel": c, "rssi_dbm": -35, "width_mhz": 20}] * 2)
        plan = plan_venue_rf_channels(aps, robot_count=8)
        self.assertEqual(plan.status, "REJECT")
        self.assertEqual(plan.packet_drop_risk_level, "HIGH")
        self.assertTrue(plan.offline_fallback_recommended)

    def test_06_moderate_congestion_triggers_elevated_warn_and_fallback(self) -> None:
        aps = [{"band": "2.4g", "channel": c, "rssi_dbm": -45, "width_mhz": 20} for c in (1, 6, 11)]
        aps.extend([{"band": "5g", "channel": c, "rssi_dbm": -50, "width_mhz": 20} for c in (36, 40, 44, 48, 149, 153, 157, 161, 165)])
        plan = plan_venue_rf_channels(aps, robot_count=4)
        self.assertEqual(plan.status, "WARN")
        self.assertEqual(plan.packet_drop_risk_level, "ELEVATED")
        self.assertTrue(plan.offline_fallback_recommended)

    def test_07_falling_back_to_24g_warns_ble_coexistence(self) -> None:
        aps = [{"band": "5g", "channel": c, "rssi_dbm": -35, "width_mhz": 20} for c in (36, 40, 44, 48, 149, 153, 157, 161, 165)]
        plan = plan_venue_rf_channels(aps, robot_count=2)
        self.assertEqual(plan.recommended_band, "2.4g")
        self.assertEqual(plan.status, "WARN")
        self.assertTrue(any("BLE coexistence" in w for w in plan.warnings))

    def test_08_large_fleet_warns_to_lock_20mhz(self) -> None:
        plan = plan_venue_rf_channels([], robot_count=8)
        self.assertEqual(plan.status, "WARN")
        self.assertTrue(any("20 MHz" in w for w in plan.warnings))

    def test_09_adjacent_24g_channel_3_overlaps_1_and_6(self) -> None:
        # AP on ch3 (2422 MHz) overlaps ch1 (2412) and ch6 (2437 -> sep=15 < 20) -> ch11 should win!
        aps = [{"band": "2.4g", "channel": 3, "rssi_dbm": -40, "width_mhz": 20}]
        aps.extend([{"band": "5g", "channel": c, "rssi_dbm": -30, "width_mhz": 20} for c in (36, 40, 44, 48, 149, 153, 157, 161, 165)])
        plan = plan_venue_rf_channels(aps, robot_count=2)
        self.assertEqual(plan.recommended_band, "2.4g")
        self.assertEqual(plan.recommended_primary_channel, 11)

    def test_10_nan_rssi_or_invalid_band_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            plan_venue_rf_channels([{"band": "5g", "channel": 36, "rssi_dbm": "nan"}])
        with self.assertRaises(ValueError):
            plan_venue_rf_channels([{"band": "900mhz", "channel": 1, "rssi_dbm": -60}])

    def test_11_out_of_range_rssi_or_width_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            plan_venue_rf_channels([{"band": "5g", "channel": 36, "rssi_dbm": 5.0}])
        with self.assertRaises(ValueError):
            plan_venue_rf_channels([{"band": "5g", "channel": 36, "rssi_dbm": -60, "width_mhz": 30}])

    def test_12_cli_demo_plan_strict_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scan_p = Path(tmp) / "warn_scan.json"
            out_json = Path(tmp) / "plan.json"
            scan_p.write_text(json.dumps({"venue_name": "stage_warn", "robot_count": 8, "aps": []}), encoding="utf-8")
            self.assertEqual(cli_main(["demo"]), 0)
            self.assertEqual(cli_main(["plan", "--input", str(scan_p), "--format", "json", "--out", str(out_json)]), 0)
            payload = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "WARN")
            self.assertEqual(cli_main(["plan", "--input", str(scan_p), "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
