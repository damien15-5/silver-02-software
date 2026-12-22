# Silver 02 / Silverpod 2→3 — Project Deliverables Index

This index links all lightweight documentation, engineering syntheses, architecture & model recommendations, research paper catalogs & syntheses, OSS inventory, and Drive manifests synced to `silver-02-software`.

> **Artifact Boundary Note:** Large binary assets (multi-GB PDF packs, 1,088+ individual PDFs, `tiles.sqlite`, `lagos.net.part*`, MP4s, `.blend`, `Silver-02-Android.glb`, `Cheap-FOCer-2.zip`, and the 58 cloned OSS repositories) are stored locally and on Google Drive (`Silver-02-Master`) and are **intentionally excluded** from Git. Silverpod 1 (`SilverPod.blend`, `SilverPod.mp4`, `SilverPod.pdf`) is strictly excluded throughout.

## 1. Engineering Syntheses (`docs/synthesis/`)
- [EXECUTIVE_SUMMARY.md](synthesis/EXECUTIVE_SUMMARY.md) — High-level overview of Silverpod 2→3 evolution, simulations, OSS audit, and corpus gaps
- [SILVERPOD_2_TO_3_EVOLUTION_AND_SYNTHESIS.md](synthesis/SILVERPOD_2_TO_3_EVOLUTION_AND_SYNTHESIS.md) — Full V2 → V3 / Silverpod 2 → 3 spec & design evolution
- [LAGOS_SIMULATIONS_V1_TO_V4_ANALYSIS.md](synthesis/LAGOS_SIMULATIONS_V1_TO_V4_ANALYSIS.md) — Lagos simulator V1–V4 delta, `silver_env.py`, and evidence analysis
- [05_OSS_AND_DATASETS_AUDIT.md](synthesis/05_OSS_AND_DATASETS_AUDIT.md) — Audit of `05` OSS archives & datasets (including permissive OSS winners)
- [EXISTING_DRIVE_CORPUS_ANALYSIS_AND_GAPS.md](synthesis/EXISTING_DRIVE_CORPUS_ANALYSIS_AND_GAPS.md) — Analysis of the 1,088-paper existing Drive EV library and identified gaps
- [existing_corpus_dedup_keys.json](synthesis/existing_corpus_dedup_keys.json) — Deduplication keys for the existing Drive research corpus

## 2. Exact Model & Architecture Mapping (`docs/architecture/`)
- [SILVER02_END_TO_END_ARCHITECTURE.md](architecture/SILVER02_END_TO_END_ARCHITECTURE.md) — Full end-to-end vehicle, sensor, compute, perception, planning, control, BMS & safety architecture
- [EXACT_MODEL_RECOMMENDATIONS.md](architecture/EXACT_MODEL_RECOMMENDATIONS.md) — Exact recommended models for cameras, radar fusion, BEV/occupancy, mapping, forecasting, planning, and control
- [OEM_BENCHMARK_MATRIX.md](architecture/OEM_BENCHMARK_MATRIX.md) — Comparison against Waymo, Tesla, and Chinese AV makers
- [HARDWARE_SOFTWARE_BOM_MAPPING.md](architecture/HARDWARE_SOFTWARE_BOM_MAPPING.md) — Hardware/software BOM & compute/power/latency mapping
- [ARCHITECTURE_MANIFEST.json](architecture/ARCHITECTURE_MANIFEST.json) — Machine-readable architecture manifest

## 3. Research Corpus & Syntheses (`docs/research/`)
### Catalogs & Indexes (`docs/research/index/`)
- [new_papers_catalog.csv](research/index/new_papers_catalog.csv) — Catalog of newly acquired project-specific AV/Silver-02 open-access papers
- [new_papers_manifest.json](research/index/new_papers_manifest.json) — Manifest for newly downloaded research papers
- [existing_drive_read_catalog.csv](research/index/existing_drive_read_catalog.csv) — Catalog of the existing Drive EV research library

### New Project-Specific Paper Syntheses (`docs/research/new_syntheses/`)
- [NEW_PAPERS_SYNTHESIS_OVERVIEW.md](research/new_syntheses/NEW_PAPERS_SYNTHESIS_OVERVIEW.md) — Overview across all 14 new research clusters
- [01_e2e_vla_diffusion_driving.md](research/new_syntheses/01_e2e_vla_diffusion_driving.md)
- [02_waymo_benchmarks_forecasting.md](research/new_syntheses/02_waymo_benchmarks_forecasting.md)
- [03_bev_occupancy_edge_perception.md](research/new_syntheses/03_bev_occupancy_edge_perception.md)
- [04_camera_radar_fusion_fisheye.md](research/new_syntheses/04_camera_radar_fusion_fisheye.md)
- [05_chinese_av_stacks.md](research/new_syntheses/05_chinese_av_stacks.md)
- [06_online_hd_map_slam_loc.md](research/new_syntheses/06_online_hd_map_slam_loc.md)
- [07_unstructured_lagos_pothole_vru.md](research/new_syntheses/07_unstructured_lagos_pothole_vru.md)
- [08_world_models_sim2real.md](research/new_syntheses/08_world_models_sim2real.md)
- [09_sotif_runtime_safety_cbf.md](research/new_syntheses/09_sotif_runtime_safety_cbf.md)
- [10_ackermann_mpc_low_speed.md](research/new_syntheses/10_ackermann_mpc_low_speed.md)
- [11_tropical_lfp_bms_thermal.md](research/new_syntheses/11_tropical_lfp_bms_thermal.md)
- [12_vipv_curved_solar_mppt.md](research/new_syntheses/12_vipv_curved_solar_mppt.md)
- [13_hand_controls_accessibility.md](research/new_syntheses/13_hand_controls_accessibility.md)
- [14_time_sync_gptp_autonets.md](research/new_syntheses/14_time_sync_gptp_autonets.md)

### Existing Drive Library Deep-Read Syntheses (`docs/research/existing_drive_syntheses/`)
- [EXISTING_LIBRARY_DEEP_READ_OVERVIEW.md](research/existing_drive_syntheses/EXISTING_LIBRARY_DEEP_READ_OVERVIEW.md)
- [01_EV_SOFTWARE_SYNTHESIS.md](research/existing_drive_syntheses/01_EV_SOFTWARE_SYNTHESIS.md)
- [02_EV_HARDWARE_SYNTHESIS.md](research/existing_drive_syntheses/02_EV_HARDWARE_SYNTHESIS.md)
- [03_ROAD_HW_SW_INTEGRATION_SYNTHESIS.md](research/existing_drive_syntheses/03_ROAD_HW_SW_INTEGRATION_SYNTHESIS.md)
- [04_BROADER_EV_RESEARCH_SYNTHESIS.md](research/existing_drive_syntheses/04_BROADER_EV_RESEARCH_SYNTHESIS.md)

## 4. Open-Source Software Inventory (`docs/oss/`)
- [oss_cloned_inventory.csv](oss/oss_cloned_inventory.csv) — Inventory of 58 shallow-cloned OSS repositories in `/home/antigravity/silver-02-oss/`
- [setup_env.sh](oss/setup_env.sh) — Reproducible CPU-friendly environment setup script

## 5. Drive Download Manifests (`docs/manifests/`)
- [DOWNLOAD_MANIFEST.json](manifests/DOWNLOAD_MANIFEST.json) — Manifest of 274 core/sim/guide/OSS files cloned from Google Drive (excl. Silverpod 1)
- [PDF_DOWNLOAD_MANIFEST.json](manifests/PDF_DOWNLOAD_MANIFEST.json) — Manifest of 1,088 verified Drive EV research PDFs + 2 CSVs
