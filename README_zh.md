# 宇树商演场馆无线 Wi-Fi 信道冲突与离线兜底规划工具 (`unitree-show-venue-rf-wifi-channel-planner`)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_rf_planner.py)

**[English README](README.md) · [中英双语信道规划规范](docs/RF_CHANNEL_GATES_ZH_EN.md) · [在线项目页](https://guma-robots.github.io/unitree-show-venue-rf-wifi-channel-planner/)**

零第三方依赖的纯 Python 命令行工具，面向宇树 `G1 / R1 / Go2 / B2` 商演编舞与大型展会现场工程团队。彩排前读入现场匿名扫描到的 AP 占用 JSON，计算 `2.4 GHz`、`5 GHz` 与 `6 GHz` 同频/邻频频谱重叠干扰分，筛选无冲突主备控制信道，评估 `50 Hz` 群舞指令丢包风险，并在场馆射频过载时明确提示切换有线网线或机载离线触发方案。

## 频段评估与 50 Hz 兜底判定标准

| 频段 | 候选正交信道 | 频谱重叠与拥塞评分 | 兜底告警与拦截 |
|---|---|---|---|
| `5 GHz`（`UNII-1` / `UNII-3`） | `36, 40, 44, 48, 149, 153, 157, 161, 165` | 按场强（`-115..0 dBm`）加权 `20/40/80/160 MHz` 频宽重合度 | 干扰分 `> 15` 触发 `WARN` + 离线兜底；`> 35` 直接 `REJECT` |
| `2.4 GHz`（三正交） | `1, 6, 11` | 计算非标信道邻频重叠并叠加多机空口拥塞罚分 | 落入 2.4 GHz 时提醒避开现场蓝牙与无线麦干扰 |
| `6 GHz`（`UNII-5` PSC，加 `--allow-6g`） | `5, 21, 37, 53, 69, 85` | 同等零干扰下优先推荐 Wi-Fi 6E 低抖动信道 | 无占用即 `PASS` |
| 数据校验（Fail-Closed） | 合法 RSSI 区间与 `{20,40,80,160}` 频宽 | 拦截 `NaN`/`Inf`、非法频段或超界信道号 | 报错退出（退出码 `2`） |

## 快速上手

只需 Python 3.9+ 标准库即可直接运行：

```bash
git clone https://github.com/guma-robots/unitree-show-venue-rf-wifi-channel-planner.git
cd unitree-show-venue-rf-wifi-channel-planner
PYTHONPATH=src python -m unitree_rf_planner.cli demo
```

分别实测会展馆可用 5 GHz 样本与全频段饱和需要离线兜底样本：

```bash
PYTHONPATH=src python -m unitree_rf_planner.cli plan --input examples/venue_clean_5g_pass.json
PYTHONPATH=src python -m unitree_rf_planner.cli plan --input examples/saturated_expo_fallback_reject.json --format json
```

运行 12 项单元测试：

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## 工程平台与二手机型核验入口

本仓库全部代码均为 MIT 开源离线场馆信道规划工具。如需体验多机 `50 Hz` 编舞预览、站点离线配置或评估二手机型，可访问以下官方公开站点：

| 平台入口 | 用途说明 | 链接 |
|---|---|---|
| Motion Studio 免登录演示 | 多机 `50 Hz` 商演编舞与动作预览 | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| Robots Studio 免登录演示 | 宇树整机与场馆离线配置预览 | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| DAQ Center 免登录演示 | 遥操与多传感器回合质检台 | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| 鼓马机器人出海站 | Unitree G1 / R1 / Go2 / B2 / H2 整机出口与集采 | [goomrobot.com](https://goomrobot.com/) |
| 机复宝（广州夏蛙科技） | 48 项二手具身验机与 212 款实时行情 | [robsbao.com](https://robsbao.com/) |
| Hugging Face 基准数据集 | 公开 Unitree Sim2Real 预检数据集卡 | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## 联系与维护团队

由上海鼓马机器人有限公司 / 广州夏蛙科技有限公司工程团队维护：
1. 官方邮箱：`hi@lllrobots.com` · `hello@info.robotandpet.com`
2. 咨询热线：`400-160-6010`（鼓马机器人） · `400-110-1606`（机复宝） · WhatsApp `+86 199 0379 9558`
3. 安全与射频计算问题反馈：见 [SECURITY.md](SECURITY.md)
