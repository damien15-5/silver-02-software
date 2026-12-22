#!/usr/bin/env bash
# Reproducible Silver 02 OSS Clone & CPU-Friendly Environment Setup Script
# Safe to re-run (idempotent): skips repos that already contain .git.
# Strictly EXCLUDES Tier 3 copyleft / huge-engine / EOL repos:
#   ultralytics, boxmot, yolov9, carla, AWSIM, Colosseum, grafana, influxdb, ionic_demo, opencv
set -euo pipefail

OSS_DIR="${OSS_DIR:-/home/antigravity/silver-02-oss}"
VENV_DIR="${VENV_DIR:-/home/antigravity/silver-02-software/.venv}"
INSTALL_APT="${INSTALL_APT:-0}"

export GIT_TERMINAL_PROMPT=0

clone_shallow() {
  local tier="$1" rel="$2" url="$3" mode="$4"
  shift 4
  local dest="${OSS_DIR}/${rel}"
  if [[ -d "${dest}/.git" ]]; then
    echo "[SKIP] ${tier} ${rel} (already cloned)"
    return 0
  fi
  mkdir -p "$(dirname "${dest}")"
  echo "[CLONE] ${tier} ${rel} <- ${url} (${mode})"
  case "${mode}" in
    std)
      git clone --depth 1 --single-branch "${url}" "${dest}"
      ;;
    blobless)
      git clone --depth 1 --single-branch --filter=blob:none "${url}" "${dest}"
      ;;
    sparse)
      git clone --depth 1 --single-branch --filter=blob:none --no-checkout "${url}" "${dest}"
      git -C "${dest}" sparse-checkout init --cone
      git -C "${dest}" sparse-checkout set "$@"
      git -C "${dest}" checkout
      ;;
    *)
      echo "Unknown mode: ${mode}" >&2
      return 1
      ;;
  esac
}

echo "=== Silver 02 OSS Setup: ${OSS_DIR} ==="
mkdir -p "${OSS_DIR}"

# --- Tier 1: Must-Clone Core Stack (36 repos) ---
clone_shallow T1 sim/gz-harmonic             https://github.com/gazebosim/gz-harmonic.git std
clone_shallow T1 sim/sumo                    https://github.com/eclipse-sumo/sumo.git sparse src tools data build_config docs
clone_shallow T1 embedded/FreeRTOS-Kernel    https://github.com/FreeRTOS/FreeRTOS-Kernel.git std
clone_shallow T1 embedded/platformio-core    https://github.com/platformio/platformio-core.git std
clone_shallow T1 embedded/foxbms-2           https://github.com/foxBMS/foxbms-2.git blobless
clone_shallow T1 embedded/OVMS3              https://github.com/openvehicles/Open-Vehicle-Monitoring-System-3.git blobless
clone_shallow T1 can/can-utils               https://github.com/linux-can/can-utils.git std
clone_shallow T1 can/cantools                https://github.com/cantools/cantools.git std
clone_shallow T1 can/python-can              https://github.com/hardbyte/python-can.git std
clone_shallow T1 can/SavvyCAN                https://github.com/collin80/SavvyCAN.git std
clone_shallow T1 can/opendbc                 https://github.com/commaai/opendbc.git std
clone_shallow T1 battery/PyBaMM              https://github.com/pybamm-team/PyBaMM.git blobless
clone_shallow T1 autonomy/navigation2        https://github.com/ros-navigation/navigation2.git std
clone_shallow T1 autonomy/robot_localization https://github.com/cra-ros-pkg/robot_localization.git std
clone_shallow T1 autonomy/autoware_msgs      https://github.com/autowarefoundation/autoware_msgs.git std
clone_shallow T1 autonomy/openpilot          https://github.com/commaai/openpilot.git blobless
clone_shallow T1 autonomy/rosbag2            https://github.com/ros2/rosbag2.git std
clone_shallow T1 autonomy/mcap               https://github.com/foxglove/mcap.git std
clone_shallow T1 perception/RT-DETR          https://github.com/lyuwenyu/RT-DETR.git std
clone_shallow T1 perception/YOLOPv2          https://github.com/CAIC-AD/YOLOPv2.git blobless
clone_shallow T1 perception/YOLOP            https://github.com/hustvl/YOLOP.git blobless
clone_shallow T1 perception/ByteTrack        https://github.com/FoundationVision/ByteTrack.git blobless
clone_shallow T1 perception/image_pipeline   https://github.com/ros-perception/image_pipeline.git std
clone_shallow T1 ad_models/UniAD             https://github.com/OpenDriveLab/UniAD.git blobless
clone_shallow T1 ad_models/VAD               https://github.com/hustvl/VAD.git blobless
clone_shallow T1 ad_models/SparseDrive       https://github.com/swc-17/SparseDrive.git blobless
clone_shallow T1 ad_models/BEVFormer         https://github.com/fundamentalvision/BEVFormer.git blobless
clone_shallow T1 ad_models/MapTR             https://github.com/hustvl/MapTR.git blobless
clone_shallow T1 ad_models/waymo-open-dataset https://github.com/waymo-research/waymo-open-dataset.git blobless
clone_shallow T1 ad_models/waymax            https://github.com/waymo-research/waymax.git std
clone_shallow T1 ad_models/nuscenes-devkit   https://github.com/nutonomy/nuscenes-devkit.git std
clone_shallow T1 hmi/lvgl                    https://github.com/lvgl/lvgl.git blobless
clone_shallow T1 hmi/maplibre-gl-js          https://github.com/maplibre/maplibre-gl-js.git blobless
clone_shallow T1 hmi/PMTiles                 https://github.com/protomaps/PMTiles.git std
clone_shallow T1 hmi/lichtblick              https://github.com/lichtblick-suite/lichtblick.git blobless
clone_shallow T1 ota/rauc                    https://github.com/rauc/rauc.git std

# --- Tier 2: Key Reference Clones (16 repos) ---
clone_shallow T2 ad_models/bevfusion         https://github.com/mit-han-lab/bevfusion.git blobless
clone_shallow T2 ad_models/CRN               https://github.com/youngskkim/CRN.git blobless
clone_shallow T2 ad_models/Occ3D             https://github.com/Tsinghua-MARS-Lab/Occ3D.git blobless
clone_shallow T2 ad_models/DriveVLM          https://github.com/Tsinghua-MARS-Lab/DriveVLM.git blobless
clone_shallow T2 ad_models/DriveLM           https://github.com/OpenDriveLab/DriveLM.git blobless
clone_shallow T2 ad_models/BEVDet            https://github.com/HuangJunJie2017/BEVDet.git blobless
clone_shallow T2 ad_models/StreamPETR        https://github.com/exiawsh/StreamPETR.git blobless
clone_shallow T2 ad_models/FlashOcc          https://github.com/Yzichen/FlashOcc.git blobless
clone_shallow T2 ad_models/Sparse4D          https://github.com/HorizonRobotics/Sparse4D.git blobless
clone_shallow T2 ad_models/DiffusionDrive    https://github.com/hustvl/DiffusionDrive.git blobless
clone_shallow T2 autonomy/apollo             https://github.com/ApolloAuto/apollo.git sparse modules/planning modules/control modules/perception modules/map
clone_shallow T2 autonomy/autoware_universe  https://github.com/autowarefoundation/autoware_universe.git blobless
clone_shallow T2 datasets/bdd100k            https://github.com/ucbdrive/bdd100k.git std
clone_shallow T2 embedded/Stm32-vcu          https://github.com/damienmaguire/Stm32-vcu.git blobless
clone_shallow T2 embedded/libopencm3         https://github.com/libopencm3/libopencm3.git blobless
clone_shallow T2 perception/kalibr           https://github.com/ethz-asl/kalibr.git blobless

# --- Delta Addition (M4b — from Drive 05_OSS_and_Datasets Audit) ---
# Permissive T1 net-new additions (Apache-2.0 / BSD-3-Clause)
clone_shallow T1 battery/FASTSim                   https://github.com/NatLabRockies/fastsim.git blobless
clone_shallow T1 charging/EVerest                  https://github.com/EVerest/EVerest.git blobless
clone_shallow T1 embedded/Libre-Solar-BMS-firmware https://github.com/LibreSolar/bms-firmware.git std
clone_shallow T1 powertrain/ElectroMechanicalDrives https://github.com/christiankral/ElectroMechanicalDrives.git std
# GPL-3.0 RED-REF-ONLY T2 reference additions (do NOT embed in proprietary FW)
clone_shallow T2 charging/OpenEVSE                 https://github.com/OpenEVSE/open_evse.git std
clone_shallow T2 powertrain/OpenInverter-stm32-sine https://github.com/jsphuebner/stm32-sine.git std
# Explicitly NOT cloned (HV/current mismatch vs Silver 02 Pack A 32S/102.4V/116.8V max/184.5A peak):
#   Cheap-FOCer-2 (12S/50.4V max, 35A cont/70A peak), Libre-Solar-BMS-C1 (16S max, 70-100A cont)
# Referenced locally (not duplicated here): EPA Drive Cycles, OpenPodcar-selected-hardware


# --- Optional System CLI Packages (set INSTALL_APT=1 to run) ---
if [[ "${INSTALL_APT}" == "1" ]]; then
  echo "=== Installing apt CLI tools ==="
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ffmpeg p7zip-full can-utils
fi

# --- CPU-Friendly Python Packages in existing .venv ---
if [[ -x "${VENV_DIR}/bin/pip" ]]; then
  echo "=== Installing CPU-friendly packages into ${VENV_DIR} ==="
  "${VENV_DIR}/bin/pip" install --upgrade-strategy only-if-needed \
    pymupdf pypdf arxiv beautifulsoup4 lxml feedparser \
    onnx onnxruntime opencv-python-headless \
    mcap mcap-ros2-support rosbags shapely pyproj geojson pmtiles \
    osqp casadi trimesh duckdb platformio pybamm
  "${VENV_DIR}/bin/pip" check
else
  echo "[WARN] Venv pip not found at ${VENV_DIR}/bin/pip; skipping Python installs."
fi

echo "=== Done ==="
du -sh "${OSS_DIR}"
