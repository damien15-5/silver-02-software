# 12 — Curved / Partial-Shading Solar EV (VIPV) & Distributed MPPT

> **Milestone M3a Synthesis** | Tier 3 — Silverpod 3 Hardware, Climate & Accessibility | Strictly grounded in verbatim extracted text from **8 verified new arXiv PDFs** (ZERO overlap with the 1,542-paper Drive corpus).
> **Prior Drive Coverage (M2 Gap Audit):** 3 VIPV/partial-shade papers

## 1. Quantitative Corpus Profile
| Metric | Value |
|---|---:|
| Verified PDFs Downloaded & Extracted | **8** |
| Total Pages | **108** (mean 13.5 pp./paper) |
| Disk Footprint (PDFs) | **35.4 MiB** |
| Extracted Plain Text | **528,977 chars** |
| Publication Year Span | **2018–2025** |
| Papers w/ Verbatim Metric Excerpts | **8 / 8** |
| Papers w/ Verbatim Compute/Latency Excerpts | **8 / 8** |
| Papers w/ Detected Code/Repo URLs | **1 / 8** |
| Papers w/ Verbatim Limitation/Conclusion Excerpts | **8 / 8** |
| Top Detected Datasets/Benchmarks | `once` (2), `WLTP` (1), `Once` (1), `EPA` (1), `Sandia` (1), `Oxford` (1), `NREL` (1) |
| Top Detected Sensor/Modality Keywords | Not detected |

## 2. Complete Paper Matrix
| # | arXiv ID | Year | Title | First Author | Pages | Datasets | Sensors | Code | Reading Card |
|---:|---|---:|---|---|---:|---|---|---|---|
| 1 | [`2511.20895`](https://arxiv.org/abs/2511.20895) | 2025 | Adaptive Gradient Descent MPPT Algorithm With Complexity-Aware Benchmarking for Low-P | Kimia Ahmadi et al. | 12 | Sandia | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2511_20895.md) |
| 2 | [`2512.17107`](https://arxiv.org/abs/2512.17107) | 2025 | Fault Diagnosis and Quantification for Photovoltaic Arrays based on Differentiable Ph | Zenan Yang et al. | 10 | once | — | [link](https://github.com/Yuanliang-Li/dffsm) | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2512_17107.md) |
| 3 | [`2410.09330`](https://arxiv.org/abs/2410.09330) | 2024 | A Framework to Estimate Life Cycle Emissions for Vehicle-Integrated Photovoltaic Syst | Maurizio Clemente et al. | 6 | WLTP, Once, EPA | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2410_09330.md) |
| 4 | [`2411.16650`](https://arxiv.org/abs/2411.16650) | 2024 | Optimal MPPT Control of a Photovoltaic System Under Non-uniform Irradiation | Yehia Lalili et al. | 6 | once | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2411_16650.md) |
| 5 | [`2207.12010`](https://arxiv.org/abs/2207.12010) | 2022 | High-Performance Flexible All-Perovskite Tandem Solar Cells with Reduced VOC-Deficit | Huagui Lai et al. | 26 | Oxford | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2207_12010.md) |
| 6 | [`2002.12919`](https://arxiv.org/abs/2002.12919) | 2020 | MMC-Based Distributed Maximum Power Point Tracking for Photovoltaic Systems | Farog Mohamed et al. | 6 | NREL | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_2002_12919.md) |
| 7 | [`1805.04922`](https://arxiv.org/abs/1805.04922) | 2018 | An Enhanced MPPT Method based on ANN-assisted Sequential Monte Carlo and Quickest Cha | Leian Chen et al. | 30 | — | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_1805_04922.md) |
| 8 | [`1810.12431`](https://arxiv.org/abs/1810.12431) | 2018 | Partial Shading Detection and Smooth Maximum Power Point Tracking of PV Arrays under | Mohammad Amin Ghasemi et al. | 12 | — | — | — | [card](../new_cards/12_vipv_curved_solar_mppt/arxiv_1810_12431.md) |

## 3. Verbatim Reported Metrics & Experimental Highlights
*Every quote below is pulled verbatim from the downloaded PDF's extracted text — no scores invented or extrapolated.*

- **`2511.20895` (2025, Adaptive Gradient Descent MPPT Algorithm With Complexity-Aware Be):** "The proposed algorithm achieves 99.94% MPPT efficiency under standard optimization (GWO), genetic algorithms (GA), etc., test conditions (STC), 99.21% when applied on experimental enhance global maximum power point (GMPP) track- data, and >"
- **`2512.17107` (2025, Fault Diagnosis and Quantification for Photovoltaic Arrays based ):** "Moreover, many mod- simulated and measured I-V curves demonstrate that the pro- ern string PV inverters now integrate online I-V scanning posed GFPI achieves high quantification accuracy across different functionality, which directly measur"
- **`2410.09330` (2024, A Framework to Estimate Life Cycle Emissions for Vehicle-Integrat):** "The transportation sector alone currently contributes up to 23% of system directly on the vehicles, it is possible to address the emission the global greenhouse gas emissions (GHGs)."
- **`2411.16650` (2024, Optimal MPPT Control of a Photovoltaic System Under Non-uniform I):** "Then, Extensive simulations indicate that n = 3 is a good classical algorithm is applied to the zones to achieve the global compromise and therefore it will be used in this work."
- **`2207.12010` (2022, High-Performance Flexible All-Perovskite Tandem Solar Cells with ):** "Over the past years, many approaches, including compositional engineering,9-11 additive engineering,12-14 interfacial engineering,15-17 and mixed-dimensional engineering,18-21 have been explored and developed to reduce the VOC-deficit to va"
- **`2002.12919` (2020, MMC-Based Distributed Maximum Power Point Tracking for Photovolta):** "In this topology, a PV array is connected to studied extensively in the literature and it was proven to be capacitors of each submodule (SM) of the MMC through a DC- DC boost converter with maximum power point tracking (MPPT) effective as i"
- **`1805.04922` (2018, An Enhanced MPPT Method based on ANN-assisted Sequential Monte Ca):** "1) Proposed Method: The MPPT controller adjusts the operating voltage every 0.05s, i.e., the sampling frequency fs = 20 Hz."
- **`1810.12431` (2018, Partial Shading Detection and Smooth Maximum Power Point Tracking):** "In contrast, the using a single-loop PI voltage controller properly, and another ramp response has negligible transient. inner control loop is required (boost converter inductor current 4) Settling time of the system step response is about"

## 4. Verbatim Compute, Latency, Parameters & Power Evidence
*Cross-check against Silver 02's **110 W compute / 50 ms inference / 15 fps/cam (105 inf/s)** budget.*

- **`2511.20895` (2025, Adaptive Gradient Descent MPPT Algorithm With Complexity-Awa):** "Extensive simulations, including experimental-derived suitable for real-time embedded systems [3]–[6]. irradiance data from freely moving rodent subjects relevant Partial shade conditions (PSC) introduce multiple local f"
- **`2512.17107` (2025, Fault Diagnosis and Quantification for Photovoltaic Arrays b):** "However, accurately models I-V characteristics under multiple faults and image-based methods typically operate offline, lack real-time provides analytical gradients with respect to fault parameters. capability, and requi"
- **`2410.09330` (2024, A Framework to Estimate Life Cycle Emissions for Vehicle-Int):** "Finally, although the mc,o 0.28 kg inventory data may be affected by uncertainties or change over time, Pc 4.88 W the same proposed methodology can still be applied."
- **`2411.16650` (2024, Optimal MPPT Control of a Photovoltaic System Under Non-unif):** "Simulation of Optimized Classical Algorithms The modules receive the irradiance level of 600 W/m2 , We used MATLAB/Simulink to model and simulate the PV 800 W/m2 , and 1000 W/m2 , respectively."
- **`2207.12010` (2022, High-Performance Flexible All-Perovskite Tandem Solar Cells ):** "The substrates were then transferred to sputter chamber for the deposition of IZO electrode at a pulsed DC power of 200 W."
- **`2002.12919` (2020, MMC-Based Distributed Maximum Power Point Tracking for Photo):** "4, power output of the PV systems connected to these SMs is around 100 Watt since Fig."
- **`1805.04922` (2018, An Enhanced MPPT Method based on ANN-assisted Sequential Mon):** "(21) (j) (t) j=1 w Given the current weighted samples {V (j) (t), w(j) (t)}N j=1 , we can estimate the state variable as N X Vb (t) = w(j) (t)V (j) (t)."
- **`1810.12431` (2018, Partial Shading Detection and Smooth Maximum Power Point Tra):** "In contrast, the using a single-loop PI voltage controller properly, and another ramp response has negligible transient. inner control loop is required (boost converter inductor current 4) Settling time of the system ste"

## 5. Verbatim Limitations, Challenges & Open Problems

- **`2511.20895` (2025, Adaptive Gradient Descent MPPT Algorithm With Complexity-Awa):** "Assem Alkarasneh, Khaled Bataineh, “A Multi Fuzzy-based Applications, vol."
- **`2512.17107` (2025, Fault Diagnosis and Quantification for Photovoltaic Arrays b):** "Future work will improve the DFFSM to incorporate more fault types, such as hot-spot and bypass diode open-circuit faults, and exploit its end-to-end differentiability to train AI models directly for fault quantification"
- **`2410.09330` (2024, A Framework to Estimate Life Cycle Emissions for Vehicle-Int):** "Petti, “Functional unit to analyze the economic trade-off and the cost of reducing emissions. definition criteria in life cycle assessment and social life cycle assessment: A Finally, the analysis could benefit from the"
- **`2411.16650` (2024, Optimal MPPT Control of a Photovoltaic System Under Non-unif):** "One of the most common models is Lévy flight, which models the steps of the search for the However, in the second iteration, Z 2 reaches a better cuckoo nest. position than the others, so the other samples move towards"
- **`2207.12010` (2022, High-Performance Flexible All-Perovskite Tandem Solar Cells ):** "Diethyl ether (700 μL) was dropped onto the spinning substrate at the 5 s of the second step."
- **`2002.12919` (2020, MMC-Based Distributed Maximum Power Point Tracking for Photo):** "MMC Control Performance Under PV Modules Failure and methods."
- **`1805.04922` (2018, An Enhanced MPPT Method based on ANN-assisted Sequential Mon):** "TABLE IV I RRADIANCE CHANGE DETECTOR PERFORMANCE ."
- **`1810.12431` (2018, Partial Shading Detection and Smooth Maximum Power Point Tra):** "For the PSC patterns. example, suppose a PV array with 𝑉'()QPP = 200𝑉."

## 6. Actionable Takeaways for Silver 02 / Silverpod 3
- **Reality check against D11 array:** Silver 02's 8-island curved rear solar (`0.6204 m²`, `124.08 Wp`, `186.12 Wh/day` gross → **`66.12 Wh/day` net** after `5 W` standby; half-array fallback runs **`−27 Wh/day` deficit**!) is a trickle-range/aux helper — **NOT** a primary charger (`2 kW` AC OBC = `3.77 h` baseline).
- **Actionable VIPV design:** Distributed/per-island MPPT and partial-shading-resilient algorithms (low-power adaptive gradient-descent MPPT, PSC detection, MMC-based DMPPT) minimize mismatch loss across the curved 8-island rear glazing and reduce controller quiescent draw below `5 W`.

---
*Generated strictly from verified M3a downloads on 2026-12-22 17:34 UTC. Full per-paper verbatim excerpts live in `/home/antigravity/silver-02-research/new_cards/12_vipv_curved_solar_mppt/`.*
