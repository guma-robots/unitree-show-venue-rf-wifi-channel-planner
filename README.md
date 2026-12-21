# Unitree Show Venue RF & Wi-Fi Channel Planner (`unitree-show-venue-rf-wifi-channel-planner`)

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner)
> **Custom Dev & Shanghai Showroom**: [**G1 / R1 Event Choreography & Venue RF Dev**](https://www.lllrobots.com/motion-studio.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-show-venue-rf-wifi-channel-planner)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 / R1 multi-robot show fleets (no H2 dance) *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | 5 GHz Wi-Fi channel allocation & venue RF interference planner |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_rf_planner.py)

**[中文文档](README_zh.md) · [Bilingual RF & 50 Hz Fallback Spec](docs/RF_CHANNEL_GATES_ZH_EN.md) · [Interactive Project Page](https://guma-robots.github.io/unitree-show-venue-rf-wifi-channel-planner/)**

A pure-Python, zero-dependency CLI for Unitree `G1 / R1 / Go2 / B2` stage-show and exhibition engineering teams. Score scanned `2.4 GHz`, `5 GHz`, and `6 GHz` venue AP occupancy before rehearsal: catch co-channel and `40/80/160 MHz` adjacent overlap, pick non-overlapping primary and backup control channels, evaluate `50 Hz` choreography packet-drop risk, and flag when to switch to wired Ethernet or onboard pre-loaded playback triggers.


<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_illumina_ciie_show.webp" alt="Unitree crowded venue 5 GHz RF planning 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_fleet_choreography_sync.webp" alt="Unitree G1 multi-robot RF spectrum isolation 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-show-venue-rf-wifi-channel-planner.git &amp;&amp; cd unitree-show-venue-rf-wifi-channel-planner &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-show-venue-rf-wifi-channel-planner"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->
## Band Scoring & Fallback Gates

| Band | Candidate Channels | Overlap & Congestion Scoring | Fallback Trigger |
|---|---|---|---|
| `5 GHz` (`UNII-1` / `UNII-3`) | `36, 40, 44, 48, 149, 153, 157, 161, 165` | Spectral overlap across `20/40/80/160 MHz` APs weighted by RSSI (`-115..0 dBm`) | Score `> 15` (`WARN` + fallback); `> 35` (`REJECT`) |
| `2.4 GHz` (Orthogonal) | `1, 6, 11` | Penalizes adjacent non-1/6/11 channels plus multi-robot airtime surcharge | Warns on BLE/stage wireless mic crowding |
| `6 GHz` (`UNII-5` PSC, `--allow-6g`) | `5, 21, 37, 53, 69, 85` | Preferred on exact zero-interference ties for clean Wi-Fi 6E control | `PASS` when unobstructed |
| Integrity Check | Finite RSSI (`[-115, 0] dBm`), valid widths `{20,40,80,160}` | Rejects `NaN`/`Inf` and invalid channel numbers fail-closed | `ERROR` (`exit 2`) |

## Quick Start

Run directly with Python 3.9+ standard library only:

```bash
git clone https://github.com/guma-robots/unitree-show-venue-rf-wifi-channel-planner.git
cd unitree-show-venue-rf-wifi-channel-planner
PYTHONPATH=src python -m unitree_rf_planner.cli demo
```

Plan a real trade-show scan vs. inspect a saturated RF fallback failure:

```bash
PYTHONPATH=src python -m unitree_rf_planner.cli plan --input examples/venue_clean_5g_pass.json
PYTHONPATH=src python -m unitree_rf_planner.cli plan --input examples/saturated_expo_fallback_reject.json --format json
```

Run the 12-case unit test suite (`unittest` or `pytest`):

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## GUMA Robots Engineering & Pre-Owned Hardware Portal

This repository contains 100% standalone open-source MIT channel planning code. For choreography simulation previews, offline show configuration demos, DAQ inspection, or tested pre-owned Unitree show fleets:

| Workbench / Resource | Purpose | Access |
|---|---|---|
| Motion Studio (No-Login Web Demo) | Multi-robot `50 Hz` stage choreography preview | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| Robots Studio (No-Login Web Demo) | Offline Unitree fleet & venue configuration preview | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| DAQ Center (No-Login Web Demo) | Telemetry & episode quality audit portal | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| GUMA Robots Global Site | Unitree G1 / R1 / Go2 / B2 / H2 enterprise integration & export | [goomrobot.com](https://goomrobot.com/) |
| JiFuBao (Guangzhou Xiawa Tech) | 48-point used robot inspection & 212-SKU live pricing index | [robsbao.com](https://robsbao.com/) |
| Sim2Real Preflight Dataset | Public Unitree deployment preflight benchmark on Hugging Face | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## Contact & Maintainers

Maintained by GUMA Robots Engineering (Shanghai GUMA Robots Co., Ltd. / Guangzhou Xiawa Technology Co., Ltd.):
1. Email (China / Global): `hi@lllrobots.com` · `hello@info.robotandpet.com`
2. Phone / WhatsApp: `400-160-6010` (GUMA Robots) · `400-110-1606` (JiFuBao) · `+86 199 0379 9558`
3. Security & RF edge-case reports: see [SECURITY.md](SECURITY.md)
