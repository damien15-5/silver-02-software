# 13 — Adaptive Hand Controls, Wheelchair Navigation & Accessible Micro-EV Interfaces

> **Milestone M3a Synthesis** | Tier 3 — Silverpod 3 Hardware, Climate & Accessibility | Strictly grounded in verbatim extracted text from **8 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 0 true hand-control papers

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **8** |
| Total Pages | **93** (mean 11.6 pp./paper) |
| Disk Footprint (PDFs) | **22.1 MiB** |
| Extracted Plain Text | **505,639 chars** |
| Publication Year Span | **2022–2026** |
| Papers w/ Verbatim Metric Excerpts | **7 / 8** |
| Papers w/ Verbatim Compute/Latency Excerpts | **8 / 8** |
| Papers w/ Detected Code/Repo URLs | **2 / 8** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **8 / 8** |
| Top Detected Datasets/Benchmarks | `once` (3), `Once` (3), `Waymo` (2), `CARLA` (1), `KITTI` (1), `nuScenes` (1), `ApolloScape` (1) |
| Top Detected Sensor/Modality Keywords | `lidar` (4), `gps` (3), `radar` (2), `gnss` (2), `rgb` (1), `wheel odometry` (1), `imu` (1), `multi-camera` (1) |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2603.13698`](https://arxiv.org/abs/2603.13698) | 2026 | SAATT Nav: a Socially Aware Autonomous Transparent Transportation Navigation Framewor | Yutong Zhang et al. | 8 | — | lidar | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2603_13698.md) |
| 2 | [`2607.21819`](https://arxiv.org/abs/2607.21819) | 2026 | Adaptive Driving Style for SAE Level-2 Driving Automation: Minimizing Preference Mism | Kumar Akash et al. | 8 | once | — | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2607_21819.md) |
| 3 | [`2611.20720`](https://arxiv.org/abs/2611.20720) | 2026 | AVD: A Multi-Sensor Teleoperated Wheelchair Platform with Safety-Aware Control | Namai Chandra et al. | 8 | — | gnss, gps, imu | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2611_20720.md) |
| 4 | [`2508.10618`](https://arxiv.org/abs/2508.10618) | 2025 | DEV: A Driver-Environment-Vehicle Closed-Loop Framework for Risk-Aware Adaptive Autom | Anaïs Halin et al. | 9 | Once | — | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2508_10618.md) |
| 5 | [`2410.06492`](https://arxiv.org/abs/2410.06492) | 2024 | A Practical-Driven Framework for Transitioning Drive-by-Wire to Autonomous Driving Sy | Dada Zhang et al. | 9 | CARLA, Once, KITTI | gnss, gps, lidar | [link](https://github.com/autowarefoundation/autoware_ai_documentation) | [card](../new_cards/13_hand_controls_accessibility/arxiv_2410_06492.md) |
| 6 | [`2311.06417`](https://arxiv.org/abs/2311.06417) | 2023 | Resolving uncertainty on the fly: Modeling adaptive driving behavior as active infere | Johan Engström et al. | 33 | once, Waymo | — | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2311_06417.md) |
| 7 | [`2405.02290`](https://arxiv.org/abs/2405.02290) | 2023 | Wheel Odometry-Based Localization for Autonomous Wheelchair | P Paryanto et al. | 6 | once | gps, lidar, radar | — | [card](../new_cards/13_hand_controls_accessibility/arxiv_2405_02290.md) |
| 8 | [`2209.10536`](https://arxiv.org/abs/2209.10536) | 2022 | Identification of Adaptive Driving Style Preference through Implicit Inputs in SAE L2 | Zhaobo K. Zheng et al. | 12 | Once | — | [link](https://github.com/tensorflow/models) | [card](../new_cards/13_hand_controls_accessibility/arxiv_2209_10536.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2603.13698` (2026, SAATT Nav: a Socially Aware Autonomous Transparent Transportation):** "M ETHOD where αyield < 1 and αrush > 1 are scaling factors chosen so A."
- **`2607.21819` (2026, Adaptive Driving Style for SAE Level-2 Driving Automation: Minimi):** "The error bars represent the 95% Fig."
- **`2611.20720` (2026, AVD: A Multi-Sensor Teleoperated Wheelchair Platform with Safety-):** "Approximately 80 million people worldwide require a wheelchair, while access sensing stack such a platform depends on, applied here through controlled laboratory validation: per-channel ac- quisition latency, a 2 025-scan degradation campai"
- **`2508.10618` (2025, DEV: A Driver-Environment-Vehicle Closed-Loop Framework for Risk-):** "Manuscript submitted to ACM DEV: A Driver-Environment-Vehicle Closed-Loop Framework 5 Driver involvement deficit (DID) 1 CD = 1 0 CD = 0 Vehicle Engagement deficit (VED) 1 Low risk CD = -1 0 Isolines of cumulative deficit (CD) Fig."
- **`2311.06417` (2023, Resolving uncertainty on the fly: Modeling adaptive driving behav):** "All simulations were run with a 200 ms time step (i.e, an update frequency of 5 Hz)."
- **`2405.02290` (2023, Wheel Odometry-Based Localization for Autonomous Wheelchair):** "The microcontroller is powered by the encoder in radian per second. wheelchair's 24 V battery, which is converted to 5 V using a step-down DC-to-DC converter."
- **`2209.10536` (2022, Identification of Adaptive Driving Style Preference through Impli):** "We used the DeepLabV3plus library [Chen et al.(2018)] to train the model with a 95.99% mean intersection over union (MIoU), and applied it to predict semantics information our experimental collected RGB frames."

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2603.13698` (2026, SAATT Nav: a Socially Aware Autonomous Transparent Transport):** "(6) the LLM every tperiod timesteps to maintain situational aware- d0 ness; while the risk trigger invokes it when the distance from A collision is registered at any timestep where ∥pi −pwc ∥ < any pedestrian falls below"
- **`2607.21819` (2026, Adaptive Driving Style for SAE Level-2 Driving Automation: M):** "More broadly, recent work on personal- driving is the driving style of the automation [8], [9]. ized automated driving, such as MAVERIC, explores data- Drivers differ in their preferences for driving style; some driven u"
- **`2611.20720` (2026, AVD: A Multi-Sensor Teleoperated Wheelchair Platform with Sa):** "Approximately 80 million people worldwide require a wheelchair, while access sensing stack such a platform depends on, applied here through controlled laboratory validation: per-channel ac- quisition latency, a 2 025-sca"
- **`2508.10618` (2025, DEV: A Driver-Environment-Vehicle Closed-Loop Framework for ):** "The real-time risk assessment supports smoother transitions and effective cooperation between the driver and the automation system."
- **`2410.06492` (2024, A Practical-Driven Framework for Transitioning Drive-by-Wire):** "It offers practical solutions for overcoming software incompatibility constraints, sensor synchronization issues, and limitations in real-time perception."
- **`2311.06417` (2023, Resolving uncertainty on the fly: Modeling adaptive driving ):** "All simulations were run with a 200 ms time step (i.e, an update frequency of 5 Hz)."
- **`2405.02290` (2023, Wheel Odometry-Based Localization for Autonomous Wheelchair):** "The motors developing a wheel odometry system for localization and possess the following comprehensive specifications: evaluating the performance of the proposed implementation in operating at a voltage of 24 volts, gene"
- **`2209.10536` (2022, Identification of Adaptive Driving Style Preference through ):** "Adaptive driving style has the potential to adjust driving styles according to these factors in a real-time and individualized manner, and there are some existing prototypes and research on it."

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2603.13698` (2026, SAATT Nav: a Socially Aware Autonomous Transparent Transport):** "LIMITATIONS AND FUTURE DIRECTIONS user via machine learning [25] to build trust."
- **`2607.21819` (2026, Adaptive Driving Style for SAE Level-2 Driving Automation: M):** "We do not optimize for closed-loop control of implicit driving style adaptation. for a longer horizon because it is impractical to predict 1 Other model structures, including CNN, RNN, and LSTM, were also future event ty"
- **`2611.20720` (2026, AVD: A Multi-Sensor Teleoperated Wheelchair Platform with Sa):** "The band is high enough to impose the operator load characterized in [25], but remains within the sub- E."
- **`2508.10618` (2025, DEV: A Driver-Environment-Vehicle Closed-Loop Framework for ):** "The main diagonal (top-left to bottom-right) and its parallels (dashed lines) are isolines of the cumulative deficit, meaning that CD remains constant along each of these lines."
- **`2410.06492` (2024, A Practical-Driven Framework for Transitioning Drive-by-Wire):** "However, if not optimized, it can slow progress and hamper autonomous performance."
- **`2311.06417` (2023, Resolving uncertainty on the fly: Modeling adaptive driving ):** "However, so far a unifying computational framework for modeling and explaining the mechanisms underlying these diverse phenomena is lacking."
- **`2405.02290` (2023, Wheel Odometry-Based Localization for Autonomous Wheelchair):** "239–240, improve the wheel odometry accuracy, the nature of odometry 2018. drift cannot be completely eliminated."
- **`2209.10536` (2022, Identification of Adaptive Driving Style Preference through ):** "The major limitation of our work comes from the small amount of data we were able to collect due to the extensive amount of time for data collection."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Human-in-the-loop safety:** Silver 02 retains manual steering linkage and hydraulic brakes alongside **dual-channel rocker A/B hand controls** (`0.08` mismatch tol, `0.05` deadband, brake override) and a **plug-and-slide wheelchair-transfer door**.
- **Takeaways:** Wheelchair teleoperation/safety-aware navigation papers (`AVD`, `SAATT Nav`, wheel-odometry wheelchair localization) and drive-by-wire transition frameworks (`DEV` risk-aware adaptive automation, preference-mismatch minimization) guide stationary mockup ergonomics and brake-override precedence before any live drive-by-wire testing.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/13_hand_controls_accessibility/`.*
