"""Verification tests for Silver 02 world simulator, GLB assets, external sims, and WebGL HMI."""

from __future__ import annotations

import json
import py_compile
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from silver02.sim.environment import (
    EnvironmentModel,
    LoadConfig,
    RoadSurfaceEvent,
    compute_dynamic_axle_loads,
    compute_mass_properties,
)
from silver02.sim.traffic import RoadActor, TrafficWorld
from silver02.sim.world_sim import build_presets, run_world_preset


ROOT = Path(__file__).resolve().parents[1]


def _sample_env(preset_name: str, x_m: float = 0.0, speed_m_s: float = 5.0, events=None):
    model = EnvironmentModel.from_preset(preset_name, events=events or [])
    return model.sample(t_s=0.0, ego_x_m=x_m, ego_y_m=0.0, ego_speed_m_s=speed_m_s)


def _quat_to_mat(q):
    x, y, z, w = q
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0.0],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0.0],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def _matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _node_matrix(node):
    if "matrix" in node:
        m = node["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = node.get("translation", [0.0, 0.0, 0.0])
    r = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    s = node.get("scale", [1.0, 1.0, 1.0])
    mat = _quat_to_mat(r)
    for i in range(3):
        for j in range(3):
            mat[i][j] *= s[j]
        mat[i][3] = t[i]
    return mat


def _transform_point(mat, pt):
    return [
        mat[i][0] * pt[0] + mat[i][1] * pt[1] + mat[i][2] * pt[2] + mat[i][3]
        for i in range(3)
    ]


def test_environment_weather_and_thermal_monotonicity():
    sunny = _sample_env("sunny_lagos")
    rain = _sample_env("heavy_rain")
    puddle = _sample_env(
        "heavy_rain",
        x_m=12.0,
        events=[RoadSurfaceEvent(x_m=10.0, length_m=5.0, kind="puddle")],
    )
    haze = _sample_env("harmattan_haze")
    night = _sample_env("night_clear")
    glare = _sample_env("low_sun_glare")
    heat = _sample_env("heatwave_soak")

    # Friction monotonicity: dry > rain > puddle
    assert sunny.road_mu > rain.road_mu > puddle.road_mu
    assert abs(sunny.road_mu - 0.80) < 0.02
    assert abs(rain.road_mu - 0.35) < 0.02
    assert abs(puddle.road_mu - 0.25) < 0.02

    # Solar PV harvest monotonicity: sunny > rain > night == 0
    assert sunny.pv_net_w > rain.pv_net_w > night.pv_net_w == 0.0

    # Ambient temperature (25 C rain < 32 C sunny < 42 C heatwave)
    assert rain.hvac_load_kw < sunny.hvac_load_kw < heat.hvac_load_kw
    assert rain.cooling_headroom_pct > sunny.cooling_headroom_pct > heat.cooling_headroom_pct
    assert rain.effective_pack_r_ohm <= sunny.effective_pack_r_ohm <= heat.effective_pack_r_ohm

    # Sensor degradation: sunny camera visibility beats all adverse conditions; rain attenuates radar
    assert sunny.camera_visibility > max(
        haze.camera_visibility,
        glare.camera_visibility,
        rain.camera_visibility,
        night.camera_visibility,
    )
    assert rain.radar_attenuation > sunny.radar_attenuation


def test_mass_cg_ssf_and_dynamic_axle_load_shift():
    single_occ = compute_mass_properties(LoadConfig(occupants=1, cargo_mass_kg=0.0, occupant_side="left"))
    dual_cargo = compute_mass_properties(LoadConfig(occupants=2, cargo_mass_kg=40.0))

    assert dual_cargo.total_mass_kg > single_occ.total_mass_kg
    assert abs(single_occ.cg_y_m) > abs(dual_cargo.cg_y_m)
    assert single_occ.ssf_effective_min < single_occ.ssf_nominal

    braking = compute_dynamic_axle_loads(dual_cargo, long_accel_m_s2=-4.0, lat_accel_m_s2=0.0)
    accel = compute_dynamic_axle_loads(dual_cargo, long_accel_m_s2=+2.0, lat_accel_m_s2=0.0)
    assert braking.front_kg > accel.front_kg
    assert braking.rear_kg < accel.rear_kg


def test_rtdetr_ground_truth_export():
    env = _sample_env("sunny_lagos")
    world = TrafficWorld(
        actors=[
            RoadActor(1, "okada", x_m=12.0, y_m=0.2, vx_m_s=2.0),
            RoadActor(2, "pedestrian", x_m=8.0, y_m=-0.5),
            RoadActor(3, "danfo_bus", x_m=18.0, y_m=1.2, vx_m_s=3.5),
        ]
    )
    gt = world.export_detection_gt(ego_x=0.0, ego_y=0.0, ego_yaw=0.0, env=env, t_s=0.5, frame_index=10)
    assert gt["format"] == "rtdetr_yolopv2_bytetrack_v1"
    assert len(gt["rtdetr_boxes"]) == 3
    assert "boxes_3d" in gt and len(gt["boxes_3d"]) == 3
    assert "drivable_lane_poly_px" in gt and len(gt["drivable_lane_poly_px"]) >= 3
    for box in gt["rtdetr_boxes"]:
        assert len(box["xywh_norm"]) == 4
        assert all(0.0 <= v <= 1.0 for v in box["xywh_norm"])
        assert box["track_id"] in {1, 2, 3}
        assert "class_id" in box and "class_name" in box


def test_world_sim_5_preset_matrix_zero_collisions():
    presets = build_presets()
    expected = {
        "sunny_rush_hour",
        "heavy_rain_okada_cutin",
        "night_glare_pedestrian",
        "private_test_lane_10kmh",
        "fault_stress_test",
    }
    assert {p.name for p in presets} == expected

    results = {}
    for cfg in presets:
        out = run_world_preset(cfg)
        summary = out["summary"]
        assert summary["collision"] is False, f"Collision occurred in {cfg.name}"
        assert summary["passed"] is True, f"Preset {cfg.name} failed safety criteria"
        assert len(out["gt_samples"]) >= 1
        results[cfg.name] = summary

    assert results["private_test_lane_10kmh"]["max_speed_kmh"] <= 10.0
    assert results["private_test_lane_10kmh"]["veto_count"] == 0
    assert results["fault_stress_test"]["brake_fade_active_seen"] is True
    assert results["fault_stress_test"]["bms_anomaly_count"] > 0
    assert results["fault_stress_test"]["pothole_hits"] > 0
    assert results["fault_stress_test"]["veto_count"] > 0


def test_world_sim_report_and_replay_artifacts():
    report_path = ROOT / "docs" / "world_sim_report.json"
    replay_path = ROOT / "docs" / "world_sim_replay.json"
    assert report_path.exists()
    assert replay_path.exists()

    report = json.loads(report_path.read_text(encoding="utf-8"))
    replay = json.loads(replay_path.read_text(encoding="utf-8"))
    assert report["all_passed"] is True
    assert report["total_presets"] == 5
    assert report["total_collisions"] == 0
    assert len(report["presets"]) == 5
    assert len(report["sample_rtdetr_gt"]) == 5
    assert replay_path.stat().st_size < 2 * 1024 * 1024
    assert len(replay["presets"]) == 5


def test_blender_glb_blend_and_renders_valid():
    out_dir = ROOT / "blender" / "outputs"
    blend_path = out_dir / "silver02_full.blend"
    glb_path = out_dir / "silver02.glb"

    assert blend_path.exists() and blend_path.stat().st_size > 100_000
    assert glb_path.exists()
    glb_bytes = glb_path.read_bytes()
    assert len(glb_bytes) < 10 * 1024 * 1024, "GLB must remain under 10 MB"

    magic, version, total_len = struct.unpack_from("<4sII", glb_bytes, 0)
    assert magic == b"glTF"
    assert version == 2
    assert total_len == len(glb_bytes)

    chunk_len, chunk_type = struct.unpack_from("<I4s", glb_bytes, 12)
    assert chunk_type == b"JSON"
    gltf = json.loads(glb_bytes[20 : 20 + chunk_len].decode("utf-8"))

    nodes = gltf["nodes"]
    node_names = {n.get("name") for n in nodes if n.get("name")}
    required_nodes = {
        "Wheel_FL",
        "Wheel_FR",
        "Wheel_RL",
        "Wheel_RR",
        "Door_L",
        "Door_R",
        "Steer_FL",
        "Steer_FR",
    }
    assert required_nodes.issubset(node_names), f"Missing nodes: {required_nodes - node_names}"

    # Verify GLB world bounding box matches A01 (2.50 x 1.50 x 1.65 m +-0.03 m)
    parent_of = {}
    for idx, node in enumerate(nodes):
        for child in node.get("children", []):
            parent_of[child] = idx

    def world_mat(idx):
        mat = _node_matrix(nodes[idx])
        p = parent_of.get(idx)
        while p is not None:
            mat = _matmul(_node_matrix(nodes[p]), mat)
            p = parent_of.get(p)
        return mat

    accessors = gltf["accessors"]
    meshes = gltf["meshes"]
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]
    for idx, node in enumerate(nodes):
        if "mesh" not in node:
            continue
        mat = world_mat(idx)
        for prim in meshes[node["mesh"]]["primitives"]:
            acc = accessors[prim["attributes"]["POSITION"]]
            lo, hi = acc["min"], acc["max"]
            for cx in (lo[0], hi[0]):
                for cy in (lo[1], hi[1]):
                    for cz in (lo[2], hi[2]):
                        wp = _transform_point(mat, (cx, cy, cz))
                        for axis in range(3):
                            gmin[axis] = min(gmin[axis], wp[axis])
                            gmax[axis] = max(gmax[axis], wp[axis])

    length_m = gmax[0] - gmin[0]
    height_m = gmax[1] - gmin[1]
    width_m = gmax[2] - gmin[2]
    assert abs(length_m - 2.50) <= 0.03, f"Length {length_m:.4f} m outside A01 tolerance"
    assert abs(width_m - 1.50) <= 0.03, f"Width {width_m:.4f} m outside A01 tolerance"
    assert abs(height_m - 1.65) <= 0.03, f"Height {height_m:.4f} m outside A01 tolerance"

    for png_name in ("hero_3_4.png", "rear_solar.png", "cabin_view.png", "exploded.png"):
        png_path = out_dir / png_name
        assert png_path.exists() and png_path.stat().st_size > 10_000
        assert png_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_external_simulators_xml_and_python_valid():
    ext_root = ROOT / "sim_external"

    # Gazebo SDF
    sdf_path = ext_root / "gazebo" / "silver02_lagos.sdf"
    sdf_text = sdf_path.read_text(encoding="utf-8")
    assert "../../blender/outputs/silver02.glb" in sdf_text
    sdf_root = ET.parse(sdf_path).getroot()
    sensors = [s.attrib.get("name", "").lower() for s in sdf_root.findall(".//sensor")]
    for cam in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"):
        assert any(cam in name for name in sensors), f"Missing {cam} in Gazebo SDF"

    # SUMO XML + cross-references
    nod_ids = {
        n.attrib["id"]
        for n in ET.parse(ext_root / "sumo" / "lagos_lane.nod.xml").getroot().findall("node")
    }
    edg_root = ET.parse(ext_root / "sumo" / "lagos_lane.edg.xml").getroot()
    edg_ids = set()
    for edge in edg_root.findall("edge"):
        edg_ids.add(edge.attrib["id"])
        assert edge.attrib["from"] in nod_ids
        assert edge.attrib["to"] in nod_ids

    rou_root = ET.parse(ext_root / "sumo" / "lagos_mixed_traffic.rou.xml").getroot()
    vtypes = {v.attrib["id"] for v in rou_root.findall("vType")}
    assert len(vtypes) >= 5
    for route in rou_root.findall("route"):
        for eid in route.attrib["edges"].split():
            assert eid in edg_ids
    for actor in list(rou_root.findall("vehicle")) + list(rou_root.findall("flow")):
        assert actor.attrib["type"] in vtypes
        if "from" in actor.attrib:
            assert actor.attrib["from"] in edg_ids
        if "to" in actor.attrib:
            assert actor.attrib["to"] in edg_ids

    # CARLA client Python compile check (no carla package required)
    carla_py = ext_root / "carla" / "run_silver02_carla.py"
    py_compile.compile(str(carla_py), doraise=True)


def test_webgl_3d_sim_js_syntax_and_oss_matrix():
    html_path = ROOT / "hmi" / "silver02_3d_sim.html"
    assert html_path.exists()
    html = html_path.read_text(encoding="utf-8")
    assert "silver02.glb" in html
    assert "Door_L" in html and "Door_R" in html and "Wheel_FL" in html

    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S | re.I)
    assert len(scripts) >= 1
    if shutil.which("node"):
        for code in scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
                tmp.write(code)
                tmp_path = Path(tmp.name)
            try:
                proc = subprocess.run(["node", "--check", str(tmp_path)], capture_output=True, text=True)
                assert proc.returncode == 0, f"node --check failed: {proc.stderr}"
            finally:
                tmp_path.unlink(missing_ok=True)

    oss_doc = (ROOT / "docs" / "COMPLETE_OSS_MATRIX.md").read_text(encoding="utf-8")
    for heading in (
        "## 1. Simulation & Environment",
        "## 2. Powertrain, EV, Embedded & CAN",
        "## 3. Autonomy, Perception & Calibration",
        "## 4. HMI, Connectivity, Telemetry, Security & Signed OTA",
        "## 5. Driving Datasets",
    ):
        assert heading in oss_doc
    for keyword in ("Solo-Builder Pick", "AGPL-3.0", "GPL-3.0", "CC BY-NC"):
        assert keyword in oss_doc
