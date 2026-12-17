# Venue RF & Wi-Fi Channel Planning Specification (ZH / EN)

Offline rules enforced by `unitree-rf-plan` (`v1.0.0`).

## 1. Spectral Overlap & RSSI Weighting / 频谱重叠与场强加权

1. Candidate control channels use `20 MHz` bandwidth centered at standard `2.4 GHz` (`1, 6, 11`), `5 GHz` (`36, 40, 44, 48, 149, 153, 157, 161, 165`), and optional `6 GHz` PSC slots.
2. Each scanned AP contributes `max(1.0, (rssi_dbm + 100.0) * 0.45) * overlap_ratio` based on center-frequency separation against half-widths (`10 MHz + ap_width_mhz / 2`).
3. On `2.4 GHz`, fleets with `> 2` robots receive an airtime surcharge `(robot_count - 2) * 2.5`.

## 2. Drop-Risk & Offline Fallback Trigger / 50 Hz 丢包风险与离线兜底判定

1. `primary_interference_score <= 15.0`: `LOW` drop risk (`PASS`, or `WARN` if `2.4 GHz` BLE advisory or `robot_count >= 6`).
2. `15.0 < score <= 35.0`: `ELEVATED` risk (`WARN`, `offline_fallback_recommended = True`).
3. `score > 35.0`: `HIGH` risk (`REJECT`, `offline_fallback_recommended = True` — switch to wired Ethernet or onboard pre-loaded playback).
