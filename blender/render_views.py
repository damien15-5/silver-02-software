"""Headless Blender 4.0+ multi-view renderer for Silver 02.

Renders four 960x540 studio PNGs into blender/outputs/:
    - hero_3_4.png
    - rear_solar.png
    - cabin_view.png
    - exploded.png

Run:
    blender --background blender/outputs/silver02_full.blend --python blender/render_views.py
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR / "outputs"
BLEND_PATH = OUT_DIR / "silver02_full.blend"

RES_X = 960
RES_Y = 540
SAMPLES = 28


def configure_render(scene: bpy.types.Scene) -> None:
    import os
    use_eevee = bool(os.environ.get("DISPLAY")) or os.environ.get("SILVER02_ENGINE") == "EEVEE"
    if use_eevee:
        scene.render.engine = "BLENDER_EEVEE"
        ee = scene.eevee
        ee.taa_render_samples = 16
        ee.use_gtao = True
        ee.gtao_distance = 0.65
        ee.gtao_factor = 1.25
        ee.use_bloom = True
        ee.bloom_intensity = 0.08
        ee.bloom_threshold = 2.2
        ee.use_ssr = True
        ee.use_ssr_refraction = False
        ee.use_soft_shadows = True
        ee.shadow_cube_size = "1024"
        ee.shadow_cascade_size = "1024"
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 48
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.025
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.cycles.transmission_bounces = 4
        scene.cycles.transparent_max_bounces = 6
        scene.cycles.sample_clamp_indirect = 8.0
        try:
            scene.cycles.use_denoising = True
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            scene.cycles.use_denoising = False

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    # Clean filmic/AgX tone mapping
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = 0.15


def setup_studio_environment(scene: bpy.types.Scene) -> None:
    # Subtle warm-neutral architectural studio world gradient
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.16, 0.17, 0.19, 1.0)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (0.68, 0.72, 0.78, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    col = bpy.data.collections.new("Studio_Rig")
    scene.collection.children.link(col)

    # Matte light-stone architectural floor plane
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.85, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    for c in list(floor.users_collection):
        c.objects.unlink(floor)
    col.objects.link(floor)
    fmat = bpy.data.materials.new("Studio_Floor_Mat")
    fmat.use_nodes = True
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.58, 0.59, 0.61, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.52
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.35
    floor.data.materials.append(fmat)

    def add_area(name, loc, target, energy, size_x, size_y, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col.objects.link(lobj)
        return lobj

    # Softbox 3-point + overhead automotive sweep strip
    add_area("Key_Light", (4.8, 3.6, 3.4), (0.85, 0.0, 0.78), 260.0, 4.2, 2.6, (1.0, 0.97, 0.93))
    add_area("Overhead_Strip", (0.85, 0.3, 4.8), (0.85, 0.0, 0.85), 180.0, 5.5, 2.0, (0.96, 0.98, 1.0))
    add_area("Fill_Light", (3.2, -4.4, 2.0), (0.85, 0.0, 0.72), 115.0, 4.5, 2.4, (0.86, 0.92, 1.0))
    add_area("Rim_Rear", (-3.6, 2.4, 2.6), (0.65, 0.0, 0.85), 190.0, 3.6, 2.2, (1.0, 0.95, 0.90))
    # Subtle warm interior fill so charcoal fabric reads rich with crisp contours
    add_area("Cabin_Fill", (0.60, 0.0, 1.44), (1.18, 0.0, 0.84), 3.5, 0.65, 0.45, (1.0, 0.95, 0.88))


def make_camera(name: str, loc, target, lens_mm: float = 35.0) -> bpy.types.Object:
    cdata = bpy.data.cameras.new(name=name)
    cdata.lens = lens_mm
    cdata.clip_start = 0.05
    cdata.clip_end = 100.0
    cobj = bpy.data.objects.new(name=name, object_data=cdata)
    cobj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cobj)
    return cobj


def render_view(scene: bpy.types.Scene, cam: bpy.types.Object, filename: str) -> None:
    scene.camera = cam
    out_path = OUT_DIR / filename
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    kb = out_path.stat().st_size / 1024.0
    print(f"[Render] Saved {out_path} ({kb:.1f} KB)")


def save_positions() -> dict[str, Vector]:
    return {obj.name: obj.location.copy() for obj in bpy.data.objects if obj.parent is None}


def restore_positions(saved: dict[str, Vector]) -> None:
    for name, loc in saved.items():
        if name in bpy.data.objects:
            bpy.data.objects[name].location = loc.copy()


def apply_exploded_offsets() -> None:
    """Clean architectural exploded layout exposing spaceframe, battery, motor, cabin & solar."""
    def shift(obj_name: str, dx=0.0, dy=0.0, dz=0.0):
        obj = bpy.data.objects.get(obj_name)
        if obj is not None and obj.parent is None:
            obj.location += Vector((dx, dy, dz))

    def shift_col(col_name: str, dx=0.0, dy=0.0, dz=0.0):
        col = bpy.data.collections.get(col_name)
        if col is None:
            return
        for obj in col.objects:
            if obj.parent is None:
                obj.location += Vector((dx, dy, dz))

    # Raise exterior body shell & canopy cleanly above chassis
    shift("Body_Lower_Silver", dz=0.95)
    shift("Canopy_Glazing", dz=1.42)
    shift("Front_Visor_Band", dx=0.32, dz=1.28)
    shift("Rear_Solar_Bezel", dx=-0.28, dz=1.18)
    shift("Rear_Window_Frame", dx=-0.30, dz=1.32)
    shift("Body_Side_Arch_L", dy=0.22, dz=1.30)
    shift("Body_Side_Arch_R", dy=-0.22, dz=1.30)
    shift("LED_Blade_Front", dx=0.38, dz=0.98)
    shift("LED_Blade_Rear", dx=-0.34, dz=0.96)
    shift("ChargePort_Bezel", dx=-0.25, dy=0.35, dz=0.95)
    shift("ChargePort_Recess", dx=-0.25, dy=0.35, dz=0.95)
    shift("ChargePort_Socket", dx=-0.25, dy=0.35, dz=0.95)

    # Slide articulated doors out cleanly outboard & slightly aft
    shift("Door_L", dx=-0.20, dy=0.88, dz=0.62)
    shift("Door_R", dx=-0.20, dy=-0.88, dz=0.62)

    # Wheel well liners lifted lightly
    for tag, s in (("FL", 1), ("FR", -1), ("RL", 1), ("RR", -1)):
        shift(f"WheelWell_{tag}", dy=0.18 * s, dz=0.88)

    # Wheels splayed outward cleanly
    shift("Steer_FL", dy=0.44, dz=0.0)
    shift("Steer_FR", dy=-0.44, dz=0.0)
    shift("Wheel_RL", dy=0.44, dz=0.0)
    shift("Wheel_RR", dy=-0.44, dz=0.0)

    # Cabin lifted slightly above chassis rails
    shift_col("06_Cabin_Controls", dz=0.44)

    # Solar islands fanned aft behind rear bezel
    for i in range(1, 9):
        shift(f"Solar_Island_{i}", dx=-0.56, dz=1.22)

    # Underfloor battery dropped down on showcase plinth offset? Keep above ground z>=0.02!
    for nm in ("LFP_Pack_Body", "LFP_Pack_Lid", "LFP_Carrier_Guard", "LFP_HV_Connector"):
        shift(nm, dz=-0.10)
    for ry in (-0.28, 0.0, 0.28):
        shift(f"LFP_LidRib_{ry:+.2f}", dz=-0.10)

    # Nose electronics & rear inverter/OBC lifted slightly for clear readability
    for nm in ("Rear_INV_Box", "Rear_INV_HV_Port", "Rear_OBC_Box", "Rear_OBC_HV_Port"):
        shift(nm, dx=-0.22, dz=0.22)
    for nm in ("Nose_LV_Battery", "Nose_LV_Lid", "Nose_VCU_Box", "Nose_AI_Compute"):
        shift(nm, dx=0.30, dz=0.26)
    for ri in range(6):
        shift(f"AI_Fin_{ri}", dx=0.30, dz=0.26)

    # Sensors raised with canopy
    shift_col("07_Sensors", dz=1.25)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if bpy.data.filepath != str(BLEND_PATH) and BLEND_PATH.exists():
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))

    scene = bpy.context.scene
    configure_render(scene)
    setup_studio_environment(scene)

    saved_locs = save_positions()

    # 1. Hero Front-Left 3/4 (matching 01-Exterior.png)
    cam_hero = make_camera("Cam_Hero", (4.55, 2.85, 1.48), (0.82, 0.0, 0.78), lens_mm=42.0)
    render_view(scene, cam_hero, "hero_3_4.png")

    # 2. Rear-Left 3/4 Solar & Charge Port (matching 02-Solar.png)
    cam_rear = make_camera("Cam_Rear", (-3.15, 2.20, 1.46), (0.45, 0.0, 0.85), lens_mm=40.0)
    render_view(scene, cam_rear, "rear_solar.png")

    # 3. Cabin Interior POV (matching 03-Cabin.png)
    cam_cabin = make_camera("Cam_Cabin", (0.18, 0.00, 1.22), (1.38, 0.04, 0.86), lens_mm=22.0)
    render_view(scene, cam_cabin, "cabin_view.png")

    # 4. Exploded Assembly View (all sub-assemblies separated cleanly)
    apply_exploded_offsets()
    cam_expl = make_camera("Cam_Exploded", (5.95, 4.95, 3.15), (0.78, 0.0, 1.25), lens_mm=34.0)
    render_view(scene, cam_expl, "exploded.png")

    restore_positions(saved_locs)


if __name__ == "__main__":
    main()
