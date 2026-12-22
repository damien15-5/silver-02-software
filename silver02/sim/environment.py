"""Weather, road surface, solar, wind, thermal, load/CG, and pothole physics for Silver 02.

Provides realistic Lagos environmental presets and physics functions used by
`silver02.sim.world_sim` to couple weather, traction, aerodynamics, D11 solar
harvest, HVAC/thermal load, camera/radar degradation, occupant/cargo weight
distribution (dynamic axle split + SSF rollover index), road grade, and pothole
vertical impulses directly into closed-loop simulation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yaml

DEFAULT_VEHICLE_YAML = Path(__file__).resolve().parents[2] / "configs" / "vehicle_a01.yaml"

# Physical constants (A01 single source of truth fallbacks)
G_M_S2 = 9.81
WHEELBASE_M = 1.690
TRACK_M = 1.300
FRONT_AXLE_X_MM = 405.0
REAR_AXLE_X_MM = 2095.0
AIR_DENSITY_REF_KG_M3 = 1.20
CDA_M2 = 0.72
CLAT_A_M2 = 2.65  # Approximate side projected area for crosswind disturbance (~2.5 * 1.45 * 0.73)
YAW_WIND_ARM_M = 0.38  # Centre-of-pressure offset ahead of CG for pod body

# D11 8-panel rear solar carrier (configs/vehicle_a01.yaml)
PV_MODULE_COUNT = 8
PV_MODULE_W_M = 0.470
PV_MODULE_H_M = 0.165
PV_CELL_AREA_M2 = PV_MODULE_COUNT * PV_MODULE_W_M * PV_MODULE_H_M  # 0.6204 m^2
PV_BOOK_AREA_M2 = 0.85
PV_PEAK_DENSITY_W_M2 = 200.0  # W/m^2 at 1000 W/m^2 STC (20% cell eff)
PV_NET_YIELD_FRAC = 0.75

# Default A01 mass budget items [kg, x_mm (nose->tail), z_mm (ground->up)]
_DEFAULT_EMPTY_MASS_ITEMS: Dict[str, Tuple[float, float, float]] = {
    "spaceframe_and_cradles": (95.0, 1260.0, 590.0),
    "closures_and_glazing": (68.0, 1280.0, 980.0),
    "wheels_and_tyres": (44.0, 1250.0, 285.0),
    "suspension_and_hubs": (42.0, 1250.0, 325.0),
    "rack_and_column": (12.0, 530.0, 540.0),
    "friction_brakes": (23.0, 1100.0, 300.0),
    "pack_and_bms": (86.0, 1250.0, 275.0),
    "carrier_and_guard": (14.0, 1250.0, 205.0),
    "drive_and_shafts": (42.0, 2070.0, 365.0),
    "conversion_and_lv": (28.0, 510.0, 530.0),
    "cabin_and_restraints": (42.0, 1360.0, 710.0),
    "hvac_and_fluids": (21.0, 540.0, 470.0),
    "harness_and_lights": (14.0, 1180.0, 760.0),
    "pv_and_carrier": (7.0, 2180.0, 1150.0),
    "automation_option": (18.0, 870.0, 850.0),
    "growth_reserve": (26.0, 1250.0, 600.0),
}


@dataclass
class RoadSurfaceEvent:
    """Localized road feature such as a pothole, standing puddle, or speed bump."""

    x_m: float
    length_m: float
    kind: str  # "pothole" | "puddle" | "speed_bump"
    severity: float = 1.0  # depth factor (0.04-0.12 m equivalent for pothole)
    y_center_m: float = 0.0
    width_m: float = 2.2

    def contains(self, x_m: float, y_m: float = 0.0) -> bool:
        return (
            self.x_m <= x_m <= self.x_m + self.length_m
            and abs(y_m - self.y_center_m) <= 0.5 * self.width_m
        )


@dataclass
class WeatherPreset:
    """Named environmental preset capturing Lagos weather conditions."""

    name: str
    ambient_temp_c: float  # 22..42 C
    rain_intensity: float  # 0.0 dry .. 1.0 torrential
    puddle_factor: float  # 0.0 none .. 1.0 widespread standing water
    haze_density: float  # 0.0 clear .. 1.0 thick Harmattan dust
    sun_irradiance_w_m2: float  # 0..1000 W/m^2 clear-sky normal irradiance
    cloud_cover: float  # 0.0 clear .. 1.0 overcast
    sun_elevation_deg: float  # 0 night .. 90 zenith
    glare_factor: float  # 0.0 none .. 1.0 severe low-sun/headlight glare
    darkness_factor: float  # 0.0 daylight .. 1.0 pitch night
    wind_speed_m_s: float  # m/s ambient wind speed
    wind_dir_deg: float  # 0 = headwind, 90 = from left (crosswind), 180 = tailwind
    description: str = ""


WEATHER_PRESETS: Dict[str, WeatherPreset] = {
    "sunny_lagos": WeatherPreset(
        name="sunny_lagos",
        ambient_temp_c=32.0,
        rain_intensity=0.0,
        puddle_factor=0.0,
        haze_density=0.10,
        sun_irradiance_w_m2=920.0,
        cloud_cover=0.15,
        sun_elevation_deg=68.0,
        glare_factor=0.10,
        darkness_factor=0.0,
        wind_speed_m_s=3.5,
        wind_dir_deg=30.0,
        description="Typical bright dry Lagos day (~32 C, strong solar, dry grip).",
    ),
    "heavy_rain": WeatherPreset(
        name="heavy_rain",
        ambient_temp_c=25.0,
        rain_intensity=0.92,
        puddle_factor=0.75,
        haze_density=0.05,
        sun_irradiance_w_m2=650.0,
        cloud_cover=0.92,
        sun_elevation_deg=45.0,
        glare_factor=0.15,
        darkness_factor=0.25,
        wind_speed_m_s=10.5,
        wind_dir_deg=70.0,
        description="Monsoon downpour with spray, crosswind gusts, puddles, and reduced mu.",
    ),
    "harmattan_haze": WeatherPreset(
        name="harmattan_haze",
        ambient_temp_c=27.0,
        rain_intensity=0.0,
        puddle_factor=0.0,
        haze_density=0.78,
        sun_irradiance_w_m2=780.0,
        cloud_cover=0.35,
        sun_elevation_deg=52.0,
        glare_factor=0.25,
        darkness_factor=0.10,
        wind_speed_m_s=6.5,
        wind_dir_deg=15.0,
        description="Dry dusty Harmattan winds degrading camera visibility with dry road grip.",
    ),
    "night_clear": WeatherPreset(
        name="night_clear",
        ambient_temp_c=24.0,
        rain_intensity=0.0,
        puddle_factor=0.0,
        haze_density=0.08,
        sun_irradiance_w_m2=0.0,
        cloud_cover=0.10,
        sun_elevation_deg=0.0,
        glare_factor=0.35,
        darkness_factor=0.92,
        wind_speed_m_s=2.0,
        wind_dir_deg=45.0,
        description="Clear humid Lagos night: zero PV, heavy camera darkness loss, radar unaffected.",
    ),
    "low_sun_glare": WeatherPreset(
        name="low_sun_glare",
        ambient_temp_c=31.0,
        rain_intensity=0.0,
        puddle_factor=0.0,
        haze_density=0.20,
        sun_irradiance_w_m2=680.0,
        cloud_cover=0.12,
        sun_elevation_deg=9.0,
        glare_factor=0.88,
        darkness_factor=0.18,
        wind_speed_m_s=3.0,
        wind_dir_deg=10.0,
        description="Dusk/dawn low sun directly blinding forward cameras while radar holds track.",
    ),
    "heatwave_soak": WeatherPreset(
        name="heatwave_soak",
        ambient_temp_c=41.0,
        rain_intensity=0.0,
        puddle_factor=0.0,
        haze_density=0.22,
        sun_irradiance_w_m2=980.0,
        cloud_cover=0.05,
        sun_elevation_deg=76.0,
        glare_factor=0.20,
        darkness_factor=0.0,
        wind_speed_m_s=1.8,
        wind_dir_deg=20.0,
        description="Peak 41 C thermal soak: max HVAC load, elevated pack R, tight cooling headroom.",
    ),
}


@dataclass
class LoadConfig:
    """Occupant and cargo loading configuration for axle-split & SSF physics."""

    occupants: int = 2  # 1 or 2
    occupant_mass_kg: float = 75.0
    occupant_side: str = "left"  # "left" (LH driver, +0.33m ROS y) | "right" (-0.33m)
    cargo_mass_kg: float = 10.0  # 0..40 kg
    cargo_y_m: float = 0.0
    cargo_x_mm: float = 1500.0
    cargo_z_mm: float = 520.0


@dataclass
class MassProperties:
    """Static mass, CG position, axle split, and Static Stability Factor (SSF)."""

    empty_mass_kg: float
    total_mass_kg: float
    cg_x_mm: float  # D02 nose->tail
    cg_y_m: float  # ROS +left / -right
    cg_z_m: float  # height above ground
    static_front_kg: float
    static_rear_kg: float
    front_share_pct: float
    rear_share_pct: float
    ssf_nominal: float
    ssf_effective_min: float  # Accounts for lateral Y-CG offset (worst side)


@dataclass
class DynamicLoadState:
    """Corner and axle vertical loads under longitudinal & lateral acceleration."""

    front_kg: float
    rear_kg: float
    left_kg: float
    right_kg: float
    fl_kg: float
    fr_kg: float
    rl_kg: float
    rr_kg: float
    load_transfer_x_kg: float
    load_transfer_y_kg: float
    rollover_ratio: float  # |a_y| / (g * ssf_effective_min)


@dataclass
class WindDisturbance:
    """Headwind/crosswind aerodynamic drag and yaw moment disturbance."""

    headwind_m_s: float
    crosswind_m_s: float
    aero_drag_n: float
    baseline_drag_n: float
    drag_delta_n: float
    lateral_force_n: float
    yaw_moment_nm: float
    yaw_rate_disturb_rad_s: float


@dataclass
class PotholeImpulse:
    """Vertical shock event computed when crossing a pothole or speed bump."""

    active: bool
    kind: str
    vertical_accel_g: float
    peak_force_n: float
    speed_loss_m_s: float
    sensor_blur_factor: float  # 0 = crisp, up to ~0.7 heavy camera shake


@dataclass
class EnvironmentSnapshot:
    """Complete instantaneous environment outputs consumed by world_sim."""

    preset_name: str
    ambient_temp_c: float
    rain_intensity: float
    puddle_active: bool
    road_mu: float
    road_grade_pct: float
    hvac_load_kw: float
    cooling_headroom_pct: float
    pack_r_factor: float
    effective_pack_r_ohm: float
    effective_irradiance_w_m2: float
    pv_gross_w: float
    pv_net_w: float
    camera_visibility: float  # 0.05..1.0
    radar_attenuation: float  # 0.0..0.65 (fraction lost)
    camera_max_range_m: float
    radar_max_range_m: float
    air_density_kg_m3: float
    wind: WindDisturbance
    pothole: PotholeImpulse


def load_empty_mass_items(vehicle_yaml: Path = DEFAULT_VEHICLE_YAML) -> Dict[str, Tuple[float, float, float]]:
    """Load empty vehicle mass budget from vehicle_a01.yaml with safe fallback."""
    if not vehicle_yaml.exists():
        return dict(_DEFAULT_EMPTY_MASS_ITEMS)
    with open(vehicle_yaml, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    items = data.get("mass_budget", {}).get("items", {})
    if not items:
        return dict(_DEFAULT_EMPTY_MASS_ITEMS)
    return {k: (float(v[0]), float(v[1]), float(v[2])) for k, v in items.items()}


def compute_road_mu(rain_intensity: float, in_puddle: bool = False, puddle_factor: float = 0.0) -> float:
    """Compute tyre-road friction coefficient: dry 0.80 -> rain 0.35 -> puddle 0.25."""
    rain = max(0.0, min(1.0, rain_intensity))
    # Smoothly transition dry (0.80) down to wet rain (0.35)
    mu = 0.80 - 0.45 * (rain ** 0.85)
    if in_puddle:
        mu = min(mu, 0.25)
    elif puddle_factor > 0.0:
        puddle_mu = 0.80 - 0.55 * max(rain, puddle_factor)
        mu = min(mu, max(0.25, puddle_mu + 0.06))
    return round(max(0.25, min(0.80, mu)), 4)


def compute_hvac_and_thermal(
    ambient_temp_c: float,
    base_pack_r_ohm: float = 0.020,
    max_ambient_c: float = 45.0,
) -> Tuple[float, float, float, float]:
    """Compute HVAC electrical load (0-1.5 kW), cooling headroom %, pack R factor, and R_ohm.

    Ambient temp range clamped smoothly around 22-42 C design window.
    """
    t_c = max(15.0, min(50.0, ambient_temp_c))
    # HVAC compressor + blower curve: 0 kW at <=22 C, ramps smoothly to 1.50 kW at >=42 C
    if t_c <= 22.0:
        hvac_kw = 0.0
    else:
        frac = min(1.0, (t_c - 22.0) / 20.0)
        hvac_kw = 1.50 * (frac ** 1.15)

    # Cooling headroom drops linearly as ambient approaches cell thermal ceiling (~48-55 C coolant delta)
    headroom_pct = max(5.0, min(100.0, 100.0 * (max_ambient_c - t_c) / (max_ambient_c - 20.0)))

    # LFP internal resistance increases moderately at elevated thermal soak (above 30 C)
    # and more steeply below 20 C (cold electrolyte). Minimum around 25 C.
    if t_c >= 25.0:
        r_factor = 1.0 + 0.014 * (t_c - 25.0)
    else:
        r_factor = 1.0 + 0.025 * (25.0 - t_c)

    eff_r_ohm = base_pack_r_ohm * r_factor
    return round(hvac_kw, 4), round(headroom_pct, 2), round(r_factor, 4), round(eff_r_ohm, 5)


def compute_pv_power_w(
    sun_irradiance_w_m2: float,
    cloud_cover: float,
    sun_elevation_deg: float,
    ambient_temp_c: float,
    haze_density: float = 0.0,
) -> Tuple[float, float, float]:
    """Compute effective irradiance, gross PV watts, and net D11 8-panel PV watts."""
    irr = max(0.0, min(1000.0, sun_irradiance_w_m2))
    clouds = max(0.0, min(1.0, cloud_cover))
    haze = max(0.0, min(1.0, haze_density))
    elev = max(0.0, min(90.0, sun_elevation_deg))

    if elev <= 0.5 or irr <= 0.0:
        return 0.0, 0.0, 0.0

    # Cloud attenuation (thick overcast retains ~18% diffuse irradiance)
    cloud_trans = 1.0 - 0.82 * clouds
    haze_trans = 1.0 - 0.35 * haze
    # Rear-mounted slightly sloped panels capture both direct & diffuse components
    elev_factor = 0.25 + 0.75 * math.sin(math.radians(elev))
    eff_irr = irr * cloud_trans * haze_trans * elev_factor

    # Panel cell temperature rises above ambient under sun; silicon derates ~0.4%/C above 25 C
    cell_temp_c = ambient_temp_c + 0.028 * eff_irr
    temp_derate = max(0.78, 1.0 - 0.004 * max(0.0, cell_temp_c - 25.0))

    gross_w = PV_CELL_AREA_M2 * (PV_PEAK_DENSITY_W_M2 / 1000.0) * eff_irr
    net_w = gross_w * PV_NET_YIELD_FRAC * temp_derate
    return round(eff_irr, 2), round(gross_w, 2), round(net_w, 2)


def compute_sensor_degradation(
    rain_intensity: float,
    darkness_factor: float,
    glare_factor: float,
    haze_density: float,
    pothole_blur: float = 0.0,
) -> Tuple[float, float, float, float]:
    """Compute camera visibility factor, radar attenuation, and effective sensor ranges.

    Returns (camera_visibility [0.05..1], radar_attenuation [0..0.65],
             camera_max_range_m, radar_max_range_m).
    """
    rain = max(0.0, min(1.0, rain_intensity))
    dark = max(0.0, min(1.0, darkness_factor))
    glare = max(0.0, min(1.0, glare_factor))
    haze = max(0.0, min(1.0, haze_density))
    blur = max(0.0, min(0.8, pothole_blur))

    cam_vis = (
        1.0
        * (1.0 - 0.58 * rain)
        * (1.0 - 0.65 * dark)
        * (1.0 - 0.55 * glare)
        * (1.0 - 0.52 * haze)
        * (1.0 - 0.50 * blur)
    )
    cam_vis = max(0.05, min(1.0, cam_vis))

    # 77 GHz automotive radar punches through darkness/glare/dust; rain adds moderate loss
    radar_atten = min(0.65, 0.22 * (rain ** 1.1) + 0.03 * haze + 0.02 * dark)

    cam_range_m = 45.0 * cam_vis
    radar_range_m = 60.0 * (1.0 - radar_atten)
    return round(cam_vis, 4), round(radar_atten, 4), round(cam_range_m, 2), round(radar_range_m, 2)


def compute_wind_disturbance(
    ego_speed_m_s: float,
    wind_speed_m_s: float,
    wind_dir_deg: float,
    air_density_kg_m3: float,
    mass_kg: float = 742.0,
) -> WindDisturbance:
    """Compute longitudinal aero drag delta, crosswind force, and yaw disturbance."""
    rad = math.radians(wind_dir_deg)
    v_head = wind_speed_m_s * math.cos(rad)
    v_cross = wind_speed_m_s * math.sin(rad)

    v_rel = ego_speed_m_s + v_head
    drag = 0.5 * air_density_kg_m3 * CDA_M2 * v_rel * abs(v_rel)
    base_drag = 0.5 * air_density_kg_m3 * CDA_M2 * ego_speed_m_s * abs(ego_speed_m_s)
    f_lat = 0.5 * air_density_kg_m3 * CLAT_A_M2 * v_cross * abs(v_cross)
    yaw_m = f_lat * YAW_WIND_ARM_M
    # Approximate yaw inertia I_zz ~ 0.14 * m * L^2 for compact urban pod
    i_zz = max(150.0, 0.14 * mass_kg * (WHEELBASE_M ** 2) * 1.45)
    yaw_rate_disturb = (yaw_m / i_zz) * 0.25  # damped equivalent steady perturbation

    return WindDisturbance(
        headwind_m_s=round(v_head, 3),
        crosswind_m_s=round(v_cross, 3),
        aero_drag_n=round(drag, 2),
        baseline_drag_n=round(base_drag, 2),
        drag_delta_n=round(drag - base_drag, 2),
        lateral_force_n=round(f_lat, 2),
        yaw_moment_nm=round(yaw_m, 2),
        yaw_rate_disturb_rad_s=round(yaw_rate_disturb, 5),
    )


def compute_mass_properties(
    load: LoadConfig,
    vehicle_yaml: Path = DEFAULT_VEHICLE_YAML,
) -> MassProperties:
    """Compute total mass, 3D CG (with +-0.33 m offset Y-CG), static axle split, and SSF."""
    items = load_empty_mass_items(vehicle_yaml)
    empty_m = sum(v[0] for v in items.values())
    mx = sum(v[0] * v[1] for v in items.values())
    my = 0.0  # empty vehicle assumed laterally symmetric
    mz = sum(v[0] * v[2] for v in items.values())

    n_occ = max(1, min(2, int(load.occupants)))
    occ_m_each = max(40.0, min(130.0, float(load.occupant_mass_kg)))
    cargo_m = max(0.0, min(40.0, float(load.cargo_mass_kg)))

    # Seat hip reference matches vehicle_a01.yaml occupants: [150 kg, 1380 mm, 800 mm]
    occ_x_mm = 1380.0
    occ_z_mm = 800.0
    if n_occ == 1:
        occ_y_m = 0.33 if load.occupant_side == "left" else -0.33
        mx += occ_m_each * occ_x_mm
        my += occ_m_each * occ_y_m
        mz += occ_m_each * occ_z_mm
        occ_total_m = occ_m_each
    else:
        occ_total_m = 2.0 * occ_m_each
        mx += occ_total_m * occ_x_mm
        # Balanced Y (+0.33 and -0.33 cancel out)
        mz += occ_total_m * occ_z_mm

    mx += cargo_m * load.cargo_x_mm
    my += cargo_m * max(-0.45, min(0.45, load.cargo_y_m))
    mz += cargo_m * load.cargo_z_mm

    total_m = empty_m + occ_total_m + cargo_m
    cg_x_mm = mx / total_m
    cg_y_m = my / total_m
    cg_z_m = (mz / total_m) / 1000.0

    rear_kg = total_m * (cg_x_mm - FRONT_AXLE_X_MM) / (WHEELBASE_M * 1000.0)
    front_kg = total_m - rear_kg

    ssf_nom = TRACK_M / (2.0 * cg_z_m)
    ssf_eff_min = max(0.1, (0.5 * TRACK_M - abs(cg_y_m)) / cg_z_m)

    return MassProperties(
        empty_mass_kg=round(empty_m, 2),
        total_mass_kg=round(total_m, 2),
        cg_x_mm=round(cg_x_mm, 2),
        cg_y_m=round(cg_y_m, 4),
        cg_z_m=round(cg_z_m, 4),
        static_front_kg=round(front_kg, 2),
        static_rear_kg=round(rear_kg, 2),
        front_share_pct=round(100.0 * front_kg / total_m, 2),
        rear_share_pct=round(100.0 * rear_kg / total_m, 2),
        ssf_nominal=round(ssf_nom, 3),
        ssf_effective_min=round(ssf_eff_min, 3),
    )


def compute_dynamic_axle_loads(
    mass_props: MassProperties,
    long_accel_m_s2: float,
    lat_accel_m_s2: float,
) -> DynamicLoadState:
    """Compute dynamic front/rear and corner loads under acceleration and cornering."""
    m = mass_props.total_mass_kg
    h = mass_props.cg_z_m
    # Under positive acceleration, load shifts rearwards; under braking (a_x < 0), forwards
    transfer_x_kg = (m * long_accel_m_s2 * h) / (WHEELBASE_M * G_M_S2)
    # Lateral acceleration (+left) shifts weight to right side
    transfer_y_kg = (m * lat_accel_m_s2 * h) / (TRACK_M * G_M_S2)

    front_kg = max(20.0, min(m - 20.0, mass_props.static_front_kg - transfer_x_kg))
    rear_kg = m - front_kg

    # Base left/right split includes static Y-CG offset
    static_right_frac = 0.5 - (mass_props.cg_y_m / TRACK_M)
    right_kg = max(20.0, min(m - 20.0, m * static_right_frac + transfer_y_kg))
    left_kg = m - right_kg

    l_frac = left_kg / m
    r_frac = right_kg / m
    rollover_ratio = abs(lat_accel_m_s2) / (G_M_S2 * mass_props.ssf_effective_min)

    return DynamicLoadState(
        front_kg=round(front_kg, 2),
        rear_kg=round(rear_kg, 2),
        left_kg=round(left_kg, 2),
        right_kg=round(right_kg, 2),
        fl_kg=round(front_kg * l_frac, 2),
        fr_kg=round(front_kg * r_frac, 2),
        rl_kg=round(rear_kg * l_frac, 2),
        rr_kg=round(rear_kg * r_frac, 2),
        load_transfer_x_kg=round(transfer_x_kg, 2),
        load_transfer_y_kg=round(transfer_y_kg, 2),
        rollover_ratio=round(rollover_ratio, 4),
    )


@dataclass
class EnvironmentModel:
    """Stateful environmental simulator wrapping weather preset, road grade, and road events."""

    preset: WeatherPreset
    base_grade_pct: float = 0.0
    grade_amplitude_pct: float = 0.0
    grade_wavelength_m: float = 80.0
    events: List[RoadSurfaceEvent] = field(default_factory=list)
    base_pack_r_ohm: float = 0.020

    @classmethod
    def from_preset(
        cls,
        preset_name: str,
        *,
        base_grade_pct: float = 0.0,
        grade_amplitude_pct: float = 0.0,
        events: Optional[List[RoadSurfaceEvent]] = None,
    ) -> "EnvironmentModel":
        if preset_name not in WEATHER_PRESETS:
            raise ValueError(f"Unknown weather preset {preset_name!r}; expected one of {list(WEATHER_PRESETS)}")
        return cls(
            preset=WEATHER_PRESETS[preset_name],
            base_grade_pct=base_grade_pct,
            grade_amplitude_pct=grade_amplitude_pct,
            events=list(events or []),
        )

    def road_grade_pct(self, x_m: float) -> float:
        if self.grade_amplitude_pct == 0.0:
            return self.base_grade_pct
        return self.base_grade_pct + self.grade_amplitude_pct * math.sin(2.0 * math.pi * x_m / self.grade_wavelength_m)

    def evaluate_road_events(self, x_m: float, y_m: float, ego_speed_m_s: float, mass_kg: float) -> Tuple[bool, PotholeImpulse]:
        in_puddle = False
        impulse = PotholeImpulse(False, "none", 0.0, 0.0, 0.0, 0.0)
        for ev in self.events:
            if not ev.contains(x_m, y_m):
                continue
            if ev.kind == "puddle":
                in_puddle = True
            elif ev.kind in ("pothole", "speed_bump"):
                speed_factor = min(2.0, max(0.25, abs(ego_speed_m_s) / 4.0))
                sign = -1.0 if ev.kind == "pothole" else 1.0
                az_g = sign * (1.1 + 1.8 * ev.severity) * speed_factor
                peak_f_n = abs(az_g) * mass_kg * G_M_S2 * 0.35
                v_loss = min(0.6, 0.08 * ev.severity * speed_factor)
                blur = min(0.7, 0.25 * ev.severity * speed_factor)
                impulse = PotholeImpulse(
                    active=True,
                    kind=ev.kind,
                    vertical_accel_g=round(az_g, 2),
                    peak_force_n=round(peak_f_n, 1),
                    speed_loss_m_s=round(v_loss, 3),
                    sensor_blur_factor=round(blur, 3),
                )
        return in_puddle, impulse

    def sample(
        self,
        t_s: float,
        ego_x_m: float,
        ego_y_m: float,
        ego_speed_m_s: float,
        mass_kg: float = 742.0,
    ) -> EnvironmentSnapshot:
        p = self.preset
        # Gentle realistic wind gust modulation
        gust_m_s = p.wind_speed_m_s * (1.0 + 0.18 * math.sin(0.7 * t_s) + 0.08 * math.cos(1.9 * t_s))
        # Ideal gas air density adjustment for Lagos ambient temp (1.20 kg/m^3 at 27 C ref)
        rho = AIR_DENSITY_REF_KG_M3 * (300.15 / (273.15 + p.ambient_temp_c))

        in_puddle, pothole = self.evaluate_road_events(ego_x_m, ego_y_m, ego_speed_m_s, mass_kg)
        mu = compute_road_mu(p.rain_intensity, in_puddle=in_puddle, puddle_factor=p.puddle_factor)
        grade_pct = self.road_grade_pct(ego_x_m)
        hvac_kw, headroom_pct, r_factor, eff_r = compute_hvac_and_thermal(p.ambient_temp_c, self.base_pack_r_ohm)
        eff_irr, pv_gross_w, pv_net_w = compute_pv_power_w(
            p.sun_irradiance_w_m2, p.cloud_cover, p.sun_elevation_deg, p.ambient_temp_c, p.haze_density
        )
        cam_vis, radar_atten, cam_rng, radar_rng = compute_sensor_degradation(
            p.rain_intensity, p.darkness_factor, p.glare_factor, p.haze_density, pothole.sensor_blur_factor
        )
        wind = compute_wind_disturbance(ego_speed_m_s, gust_m_s, p.wind_dir_deg, rho, mass_kg=mass_kg)

        return EnvironmentSnapshot(
            preset_name=p.name,
            ambient_temp_c=p.ambient_temp_c,
            rain_intensity=p.rain_intensity,
            puddle_active=in_puddle,
            road_mu=mu,
            road_grade_pct=round(grade_pct, 2),
            hvac_load_kw=hvac_kw,
            cooling_headroom_pct=headroom_pct,
            pack_r_factor=r_factor,
            effective_pack_r_ohm=eff_r,
            effective_irradiance_w_m2=eff_irr,
            pv_gross_w=pv_gross_w,
            pv_net_w=pv_net_w,
            camera_visibility=cam_vis,
            radar_attenuation=radar_atten,
            camera_max_range_m=cam_rng,
            radar_max_range_m=radar_rng,
            air_density_kg_m3=round(rho, 4),
            wind=wind,
            pothole=pothole,
        )
