"""Parametric Blender 4.0+ builder for the Silver 02 urban autonomous EV.

Coordinate system:
    ROS right-handed frame (rear-axle origin, metres), matching D01/E13:
        x_m = (2095 - X_mm) / 1000   (+X forward, nose +2.095, tail -0.405)
        y_m = -Y_mm / 1000           (+Y left,    LH  +0.750, RH   -0.750)
        z_m = Z_mm / 1000            (+Z up,      ground 0.0, roof  1.650)

Run headless:
    blender --background --python blender/build_silver02.py

Exports:
    blender/outputs/silver02_full.blend
    blender/outputs/silver02.glb   (glTF 2.0, Y-up for Three.js/web viewers)
"""

from __future__ import annotations

import math
import os
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# ---------------------------------------------------------------------------
# Paths & A01 Controlling Dimensions (metres, ROS frame)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
OUT_DIR = SCRIPT_DIR / "outputs"
CONFIG_CAMERAS = REPO_ROOT / "configs" / "cameras_e11.yaml"

X_NOSE = 2.095
X_TAIL = -0.405
LENGTH = X_NOSE - X_TAIL  # 2.500 m
HALF_W = 0.750            # 1.500 m wide
HEIGHT = 1.650            # 1.650 m tall

X_FRONT_AXLE = 1.690
X_REAR_AXLE = 0.000
TRACK_HALF = 0.650        # 1.300 m track
TYRE_RADIUS = 0.285       # Ø0.570 m
TYRE_WIDTH = 0.145
AXLE_Z = TYRE_RADIUS      # 0.285 m

GROUND_CLEARANCE = 0.160
FLOOR_Z = 0.370

DOOR_X_MIN = 0.405
DOOR_X_MAX = 1.265        # 0.860 m long
DOOR_SLIDE_OUT = 0.110
DOOR_SLIDE_AFT = 0.870


# ---------------------------------------------------------------------------
# Clean scene & helper utilities
# ---------------------------------------------------------------------------
def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_empty(name: str, loc=(0.0, 0.0, 0.0), col=None, parent=None) -> bpy.types.Object:
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "ARROWS"
    emp.empty_display_size = 0.12
    emp.location = Vector(loc)
    if col is not None:
        col.objects.link(emp)
    else:
        bpy.context.scene.collection.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


def set_bsdf(bsdf, name: str, value) -> None:
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def smooth_shade(obj: bpy.types.Object, auto_angle_deg: float | None = None) -> None:
    mesh = obj.data
    if not isinstance(mesh, bpy.types.Mesh):
        return
    n_polys = len(mesh.polygons)
    if n_polys > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * n_polys)
    if auto_angle_deg is not None and hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(auto_angle_deg)
    mesh.update()


def create_mesh_object(name: str, bm: bmesh.types.BMesh, mat, col, parent=None, smooth=True, auto_angle=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        mesh.materials.append(mat)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if smooth:
        smooth_shade(obj, auto_angle)
    return obj


def add_box(name: str, center, size, mat, col, parent=None, bevel=0.0, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=2,
            affect="EDGES",
            clamp_overlap=True,
        )
    obj = create_mesh_object(name, bm, mat, col, parent=parent, smooth=(bevel > 0.0), auto_angle=45.0 if bevel > 0 else None)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rot, "XYZ")
    return obj


def add_cylinder(name: str, center, radius, depth, mat, col, parent=None, segs=24, rot=(0.0, 0.0, 0.0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    if bevel > 0.0:
        cap_edges = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    obj = create_mesh_object(name, bm, mat, col, parent=parent, smooth=True, auto_angle=50.0)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rot, "XYZ")
    return obj


def add_tube_along_points(name: str, points, radius, mat, col, parent=None, segs=12, closed=False, cap_ends=True, scale_xy=(1.0, 1.0)):
    """Sweep a circular/elliptical profile cleanly along a 3D polyline."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    n = len(pts)
    rings = []
    up_hint = Vector((0.0, 0.0, 1.0))

    prev_n = None
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if t.length < 1e-8:
            t = Vector((1.0, 0.0, 0.0))

        if prev_n is None:
            ref = up_hint if abs(t.dot(up_hint)) < 0.92 else Vector((0.0, 1.0, 0.0))
            n_vec = (ref - t * ref.dot(t)).normalized()
        else:
            n_vec = prev_n - t * prev_n.dot(t)
            if n_vec.length < 1e-6:
                ref = up_hint if abs(t.dot(up_hint)) < 0.92 else Vector((0.0, 1.0, 0.0))
                n_vec = (ref - t * ref.dot(t)).normalized()
            else:
                n_vec.normalize()
        prev_n = n_vec
        b_vec = t.cross(n_vec).normalized()

        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            offset = n_vec * (math.cos(ang) * radius * scale_xy[0]) + b_vec * (math.sin(ang) * radius * scale_xy[1])
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    ring_count = n if closed else n - 1
    for i in range(ring_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if not closed and cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    return create_mesh_object(name, bm, mat, col, parent=parent, smooth=True)


def add_rounded_rect_beam(name: str, points, width, height, mat, col, parent=None, closed=False, cap_ends=True):
    """Sweep a chamfered rectangular section along a 3D curve (for structural arches & sills)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    n = len(pts)
    hw = width * 0.5
    hh = height * 0.5
    c = min(hw, hh) * 0.28
    profile = [
        (-hw + c, -hh),
        (hw - c, -hh),
        (hw, -hh + c),
        (hw, hh - c),
        (hw - c, hh),
        (-hw + c, hh),
        (-hw, hh - c),
        (-hw, -hh + c),
    ]
    segs = len(profile)
    rings = []
    lat_ref = Vector((0.0, 1.0, 0.0))

    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        # Keep local lateral axis aligned with vehicle Y when sweeping in X-Z plane
        y_ax = lat_ref - t * lat_ref.dot(t)
        if y_ax.length < 1e-5:
            y_ax = Vector((0.0, 0.0, 1.0))
        y_ax.normalize()
        z_ax = t.cross(y_ax).normalized()
        ring = [bm.verts.new(p + y_ax * py + z_ax * pz) for (py, pz) in profile]
        rings.append(ring)

    ring_count = n if closed else n - 1
    for i in range(ring_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if not closed and cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    return create_mesh_object(name, bm, mat, col, parent=parent, smooth=True, auto_angle=45.0)


# ---------------------------------------------------------------------------
# Procedural Textures (packed compactly into .blend / .glb)
# ---------------------------------------------------------------------------
def make_solar_texture() -> bpy.types.Image:
    """Create a crisp 512x512 dark monocrystalline solar cell texture with busbars."""
    w, h = 512, 512
    img = bpy.data.images.new("SolarCellsTex", width=w, height=h, alpha=False)
    pixels = [0.0] * (w * h * 4)
    # 8 cells across, 3 cells tall per island with subtle dark-navy/charcoal silicon + thin silver lines
    for y in range(h):
        cy = (y / h) * 3.0
        fy = cy - math.floor(cy)
        row_gap = fy < 0.028 or fy > 0.972
        busbar_h = abs(fy - 0.50) < 0.009
        for x in range(w):
            cx = (x / w) * 8.0
            fx = cx - math.floor(cx)
            col_gap = fx < 0.025 or fx > 0.975
            finger = (x % 8 == 0)
            idx = (y * w + x) * 4
            if row_gap or col_gap:
                # Silver/charcoal cell border
                r, g, b = 0.015, 0.018, 0.025
            elif busbar_h:
                r, g, b = 0.28, 0.31, 0.36
            elif finger:
                r, g, b = 0.055, 0.068, 0.095
            else:
                # Deep solar monocrystalline charcoal-blue
                shimmer = 0.006 * math.sin((x + y) * 0.04)
                r = 0.022 + shimmer
                g = 0.028 + shimmer
                b = 0.048 + shimmer * 1.4
            pixels[idx] = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b
            pixels[idx + 3] = 1.0
    img.pixels.foreach_set(pixels)
    img.pack()
    return img


def make_dash_display_texture() -> bpy.types.Image:
    """Create a sleek 512x128 panoramic curved dash HMI display texture."""
    w, h = 512, 128
    img = bpy.data.images.new("DashDisplayTex", width=w, height=h, alpha=False)
    pixels = [0.0] * (w * h * 4)
    for y in range(h):
        ny = y / (h - 1)
        for x in range(w):
            nx = x / (w - 1)
            idx = (y * w + x) * 4
            # Deep obsidian UI background
            r, g, b = 0.025, 0.032, 0.046
            # Subtle bezel border
            if ny < 0.05 or ny > 0.95 or nx < 0.01 or nx > 0.99:
                r, g, b = 0.01, 0.012, 0.018
            # Section 1: Left cluster / speed gauge (0.04..0.28)
            elif 0.03 <= nx <= 0.27:
                dx = (nx - 0.15) / 0.10
                dy = (ny - 0.50) / 0.36
                dist = math.sqrt(dx * dx + dy * dy)
                if 0.78 < dist < 0.90 and ny > 0.30:
                    r, g, b = 0.18, 0.76, 0.92
                elif 0.18 < dist < 0.28 and 0.45 < ny < 0.62:
                    r, g, b = 0.85, 0.92, 0.98
                # SOC bar at bottom
                if 0.12 < ny < 0.18 and 0.06 < nx < 0.24:
                    r, g, b = 0.15, 0.80, 0.52 if nx < 0.20 else 0.10
            # Section 2: Center Lagos Lagoon map panel (0.30..0.64)
            elif 0.30 <= nx <= 0.64:
                r, g, b = 0.04, 0.07, 0.11
                # Water body tint on left of map
                if nx < 0.40 + 0.04 * math.sin(ny * 8.0):
                    r, g, b = 0.04, 0.12, 0.22
                # Subtle road grid
                if abs((nx * 24) % 1.0 - 0.5) < 0.04 or abs((ny * 10) % 1.0 - 0.5) < 0.05:
                    r, g, b = 0.10, 0.15, 0.21
                # Cyan navigation route line
                route_x = 0.46 + 0.06 * math.sin((ny - 0.2) * 5.0)
                if abs(nx - route_x) < 0.008 and 0.14 < ny < 0.90:
                    r, g, b = 0.16, 0.74, 0.98
                # Vehicle chevron marker
                if abs(nx - 0.46) < (0.024 * (1.0 - abs(ny - 0.25) * 8.0)) and 0.18 < ny < 0.30:
                    r, g, b = 0.95, 0.98, 1.0
            # Section 3: Rear camera feed preview (0.66..0.84)
            elif 0.66 <= nx <= 0.84:
                # Sky/road gradient
                if ny > 0.52:
                    r, g, b = 0.16, 0.22, 0.28
                else:
                    r, g, b = 0.08, 0.09, 0.10
                # Yellow/red guideline rails
                guide_off = 0.07 * (1.0 - ny * 1.4)
                if guide_off > 0.008:
                    cx = 0.75
                    if abs(abs(nx - cx) - guide_off) < 0.004 and ny < 0.50:
                        if ny < 0.18:
                            r, g, b = 0.92, 0.20, 0.18
                        else:
                            r, g, b = 0.95, 0.78, 0.18
            # Section 4: Weather / climate card (0.86..0.97)
            elif 0.86 <= nx <= 0.97:
                r, g, b = 0.035, 0.045, 0.065
                # Sun icon glow
                sd = math.sqrt(((nx - 0.915) / 0.03) ** 2 + ((ny - 0.64) / 0.16) ** 2)
                if sd < 0.55:
                    r, g, b = 0.98, 0.82, 0.35
                # Simple bar readout simulating "28°C"
                if 0.26 < ny < 0.38 and 0.885 < nx < 0.945 and (x % 6 < 4):
                    r, g, b = 0.90, 0.93, 0.98
            # Dividers
            if abs(nx - 0.285) < 0.003 or abs(nx - 0.65) < 0.003 or abs(nx - 0.85) < 0.003:
                r, g, b = 0.02, 0.02, 0.03

            pixels[idx] = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b
            pixels[idx + 3] = 1.0
    img.pixels.foreach_set(pixels)
    img.pack()
    return img


# ---------------------------------------------------------------------------
# PBR Materials Library
# ---------------------------------------------------------------------------
def build_materials() -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def new_pbr(name, color, metallic=0.0, roughness=0.4, coat=0.0, coat_rough=0.1,
                alpha=1.0, transmission=0.0, ior=1.45, emission=None, emission_strength=0.0,
                spec=0.5, tex_img=None, tex_emission=False):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (400, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        set_bsdf(bsdf, "Base Color", (*color, 1.0))
        set_bsdf(bsdf, "Metallic", metallic)
        set_bsdf(bsdf, "Roughness", roughness)
        set_bsdf(bsdf, "IOR", ior)
        set_bsdf(bsdf, "Specular IOR Level", spec)
        set_bsdf(bsdf, "Coat Weight", coat)
        set_bsdf(bsdf, "Coat Roughness", coat_rough)
        set_bsdf(bsdf, "Transmission Weight", transmission)
        set_bsdf(bsdf, "Alpha", alpha)
        if emission is not None and emission_strength > 0.0:
            set_bsdf(bsdf, "Emission Color", (*emission, 1.0))
            set_bsdf(bsdf, "Emission Strength", emission_strength)

        if tex_img is not None:
            tex_node = nt.nodes.new("ShaderNodeTexImage")
            tex_node.location = (-340, 120)
            tex_node.image = tex_img
            nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
            if tex_emission:
                nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
                set_bsdf(bsdf, "Emission Strength", 1.8)

        if alpha < 1.0:
            mat.blend_method = "BLEND"
            if hasattr(mat, "shadow_method"):
                mat.shadow_method = "HASHED"
        mats[name] = mat
        return mat

    # Signature Silver 02 Satin Liquid Silver paint (01-Exterior.png)
    new_pbr("Silver_Body", (0.72, 0.73, 0.75), metallic=0.88, roughness=0.26, coat=0.55, coat_rough=0.12)
    # Brushed Aero Wheel Silver (slightly brighter metallic)
    new_pbr("Silver_Aero_Wheel", (0.78, 0.79, 0.81), metallic=0.92, roughness=0.24, coat=0.25, coat_rough=0.16)
    # Tinted curved canopy glass (glossy dark smoke, semi-translucent with backface culling to prevent sorting facets)
    tg = new_pbr("Tinted_Glass", (0.025, 0.032, 0.042), metallic=0.10, roughness=0.06, coat=0.95, coat_rough=0.03, alpha=0.46, ior=1.52, spec=0.80)
    tg.use_backface_culling = True
    # Darker gloss black surround bezel / solar glass backing
    new_pbr("Gloss_Black_Bezel", (0.015, 0.017, 0.021), metallic=0.12, roughness=0.08, coat=0.9, coat_rough=0.04)
    # Slightly clearer rear oval window
    rw = new_pbr("Rear_Window_Glass", (0.03, 0.04, 0.05), metallic=0.05, roughness=0.06, coat=1.0, coat_rough=0.03, alpha=0.58, ior=1.52)
    rw.use_backface_culling = True
    # Matte rubber tyres & CV boots
    new_pbr("Rubber_Tyre", (0.040, 0.042, 0.045), metallic=0.0, roughness=0.86, spec=0.22)
    # Dark wheel-arch liner & underside composite guard
    new_pbr("Dark_Composite", (0.048, 0.050, 0.056), metallic=0.05, roughness=0.72)
    # Anodized structural aluminum (spaceframe, suspension arms, housings)
    new_pbr("Aluminum_Anodized", (0.60, 0.62, 0.65), metallic=0.90, roughness=0.34)
    # Machined steel / brake discs / shafts
    new_pbr("Machined_Steel", (0.66, 0.67, 0.69), metallic=0.96, roughness=0.22)
    # Dark anodized gunmetal (caliper bracket, spring coils, brackets, sensor housings)
    new_pbr("Dark_Anodized", (0.12, 0.13, 0.15), metallic=0.72, roughness=0.38)
    # HV Copper / Orange connectors & cables (06-Motor-and-battery.png, 07-Brakes-and-electronics.png)
    new_pbr("HV_Orange", (0.90, 0.29, 0.04), metallic=0.08, roughness=0.36, coat=0.25, coat_rough=0.22)
    new_pbr("Copper_Winding", (0.76, 0.36, 0.16), metallic=0.95, roughness=0.28)
    # Battery pack anodized dark casing + brushed lid
    new_pbr("LFP_Casing_Dark", (0.10, 0.11, 0.13), metallic=0.55, roughness=0.45)
    # Solar cells with procedural grid texture
    solar_img = make_solar_texture()
    new_pbr("Solar_Cells", (0.03, 0.04, 0.07), metallic=0.30, roughness=0.14, coat=0.95, coat_rough=0.04, tex_img=solar_img)
    # Cabin rich charcoal woven fabric seats (03-Cabin.png)
    new_pbr("Cabin_Fabric", (0.038, 0.040, 0.045), metallic=0.0, roughness=0.90, spec=0.12)
    # Seat contrast piping & trim accents
    new_pbr("Trim_Piping", (0.78, 0.80, 0.82), metallic=0.20, roughness=0.40)
    # Cabin leather / dash dark satin trim
    new_pbr("Cabin_Trim_Dark", (0.052, 0.055, 0.062), metallic=0.10, roughness=0.58, spec=0.25)
    # Cabin metallic satin trim (console bezels, cup rims, steering spokes, paddle)
    new_pbr("Cabin_Trim_Silver", (0.58, 0.59, 0.61), metallic=0.82, roughness=0.32)
    # Dash curved ultrawide display
    dash_img = make_dash_display_texture()
    new_pbr("Dash_Display", (0.02, 0.03, 0.04), metallic=0.05, roughness=0.08, coat=0.9, coat_rough=0.04, tex_img=dash_img, tex_emission=True)
    # LED emissives
    new_pbr("LED_Front_White", (0.95, 0.98, 1.0), metallic=0.0, roughness=0.1, emission=(0.94, 0.97, 1.0), emission_strength=9.0)
    new_pbr("LED_Rear_Red", (0.95, 0.08, 0.06), metallic=0.0, roughness=0.1, emission=(1.0, 0.06, 0.04), emission_strength=8.5)
    new_pbr("LED_Ambient_Warm", (1.0, 0.88, 0.72), metallic=0.0, roughness=0.15, emission=(1.0, 0.86, 0.66), emission_strength=4.0)
    # Camera lens glass & radar cover
    new_pbr("Lens_Glass", (0.02, 0.04, 0.09), metallic=0.25, roughness=0.04, coat=1.0, coat_rough=0.01)
    new_pbr("Radar_Cover", (0.09, 0.10, 0.11), metallic=0.18, roughness=0.42)
    new_pbr("GNSS_Ceramic", (0.82, 0.83, 0.80), metallic=0.0, roughness=0.35)

    return mats


# ---------------------------------------------------------------------------
# Parametric Silver 02 Pod Silhouette Math (exact D01 / D03 envelope)
# ---------------------------------------------------------------------------
def pod_z_bounds(x: float) -> tuple[float, float]:
    """Return (z_bot, z_top) for longitudinal coordinate x in [-0.405, +2.095].

    Matches D01 side profile:
        - Nose x = +2.095, Tail x = -0.405
        - Roof crown z = 1.650 near x = +0.58
        - Ground clearance z = 0.160 between wheel arches
    """
    u = max(0.0, min(1.0, (x - X_TAIL) / LENGTH))  # 0 at tail, 1 at nose

    # Skewed smooth pod arch peaking around u = 0.39 (x = +0.57 m)
    # Using smooth rounded power curve that stays steep at nose & tail
    u_peak = 0.40
    if u <= u_peak:
        t = (u_peak - u) / u_peak  # 0 at peak, 1 at tail
        z_top = 0.52 + 1.130 * math.pow(max(0.0, 1.0 - math.pow(t, 2.08)), 0.48)
        z_bot = 0.172 + 0.068 * math.pow(t, 3.2)
    else:
        t = (u - u_peak) / (1.0 - u_peak)  # 0 at peak, 1 at nose
        z_top = 0.48 + 1.170 * math.pow(max(0.0, 1.0 - math.pow(t, 1.92)), 0.48)
        z_bot = 0.172 + 0.065 * math.pow(t, 3.4)

    # Keep exact roof crown cap at 1.650 and sill around 0.172
    return z_bot, min(HEIGHT, z_top)


def pod_half_width(x: float, z: float, include_arch_recess: bool = True) -> float:
    """Return symmetric outer half-width |y| at (x, z) on the Silver 02 pod."""
    z_bot, z_top = pod_z_bounds(x)
    if z_top <= z_bot + 1e-5:
        return 0.0

    u = max(0.0, min(1.0, (x - X_TAIL) / LENGTH))
    # Plan view taper: broad full width across cabin & axles, smoothly rounded nose & tail
    # Matches D02 plan outline (1.500 m max width)
    du = (u - 0.49) / 0.51
    plan_env = math.pow(max(0.0, 1.0 - math.pow(abs(du), 3.15)), 0.36)
    # Slight flare at rear haunches & slight trim toward nose
    if u > 0.55:
        plan_env *= 1.0 - 0.03 * ((u - 0.55) / 0.45) ** 2

    # Vertical cross-section arch (D03 front/rear sections)
    v = max(0.0, min(1.0, (z - z_bot) / (z_top - z_bot)))
    # Lower body flares cleanly out from sill, peaks around beltline (v~0.34), arches gracefully to roof
    if v < 0.30:
        t = (0.30 - v) / 0.30
        vert_env = 1.0 - 0.11 * (t ** 2.2)
    else:
        t = (v - 0.30) / 0.70
        vert_env = math.pow(max(0.0, 1.0 - math.pow(t, 2.02)), 0.52)

    hw = HALF_W * plan_env * vert_env

    if include_arch_recess:
        # Subtle sculpted wheel-arch tuck right at tyres so wheels sit cleanly in dark wells
        for ax_x in (X_FRONT_AXLE, X_REAR_AXLE):
            dx = x - ax_x
            dz = z - AXLE_Z
            r = math.sqrt(dx * dx + dz * dz)
            r_well = 0.326
            if r < r_well and z < AXLE_Z + r_well:
                blend = 1.0 - (r / r_well) ** 2
                # Recess to stay inboard of inner tyre face / arch lip (~0.56 m)
                hw = min(hw, hw - 0.19 * blend)

    return max(0.0, hw)


def door_top_z(x: float) -> float:
    """Upper curved arch of the sliding door panel (01-Exterior.png, D01)."""
    t = (x - 0.855) / 0.460
    return 1.085 - 0.155 * (t * t) - 0.03 * max(0.0, t) ** 3


def door_bot_z(x: float) -> float:
    """Lower curved edge of the sliding door panel."""
    t = (x - 0.835) / 0.430
    return 0.250 + 0.070 * (t ** 4)


def side_beltline_z(x: float) -> float:
    """Dividing beltline between tinted canopy glazing and silver lower pod."""
    if x >= 1.265:
        # Sweeps smoothly down from front door shoulder to front LED light blade at nose
        t = max(0.0, min(1.0, (x - 1.265) / (X_NOSE - 1.265)))
        return 0.905 - 0.275 * math.pow(t, 1.32)
    elif x >= 0.405:
        return door_top_z(x) + 0.015
    else:
        # Rear quarter sweeps sharply upward along the rear arch pillar
        t = max(0.0, min(1.0, (0.405 - x) / (0.405 - X_TAIL)))
        return 0.880 - 0.220 * math.pow(t, 1.25)


# ---------------------------------------------------------------------------
# Sub-assembly Builders
# ---------------------------------------------------------------------------
def build_exterior_body(mats: dict, col: bpy.types.Collection) -> dict[str, bpy.types.Object]:
    """Build smooth rounded high-arch pod body, canopy glass, LED blades, arch rails, doors & charge port."""
    objs = {}

    # 1. Lower sculpted silver body tub (rear bumper, rockers, wheel-well fenders, front nose apron)
    # Parameterize longitudinal station x and angular wrap around the lower pod u_s in [-1, 1]
    nx = 56
    nv = 18
    xs = [X_TAIL + (LENGTH * i / (nx - 1)) for i in range(nx)]

    def build_shell_strip(name, mat, z_start_fn, z_end_fn, y_offset=0.0, both_sides=True, recess=True, solid_thick=0.0):
        bm = bmesh.new()
        rings = []
        for i, x in enumerate(xs):
            z0, z1 = z_start_fn(x), z_end_fn(x)
            if z1 < z0 + 0.008:
                z1 = z0 + 0.008
            ring = []
            for j in range(nv):
                v = j / (nv - 1)
                z = z0 + (z1 - z0) * v
                hw = pod_half_width(x, z, include_arch_recess=recess) + y_offset
                # Left side (+Y)
                ring.append(bm.verts.new((x, hw, z)))
            rings.append(ring)
        for i in range(nx - 1):
            for j in range(nv - 1):
                bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))

        if both_sides:
            rings_r = []
            for i, x in enumerate(xs):
                z0, z1 = z_start_fn(x), z_end_fn(x)
                if z1 < z0 + 0.008:
                    z1 = z0 + 0.008
                ring = []
                for j in range(nv):
                    v = j / (nv - 1)
                    z = z0 + (z1 - z0) * v
                    hw = pod_half_width(x, z, include_arch_recess=recess) + y_offset
                    ring.append(bm.verts.new((x, -hw, z)))
                rings_r.append(ring)
            for i in range(nx - 1):
                for j in range(nv - 1):
                    bm.faces.new((rings_r[i][j + 1], rings_r[i + 1][j + 1], rings_r[i + 1][j], rings_r[i][j]))

        obj = create_mesh_object(name, bm, mat, col, smooth=True)
        if solid_thick > 0.0:
            mod = obj.modifiers.new("Solidify", "SOLIDIFY")
            mod.thickness = solid_thick
            mod.offset = -1.0
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return obj

    # Lower body full continuous silver shell wrapped around front nose & rear tail
    bm_lower = bmesh.new()
    n_u = 60
    n_v = 20
    # Use full polar angle theta around the cross section for lower body + nose/tail wrap
    rings_lo = []
    for i in range(n_u):
        # Cosine spacing gives crisp curvature at nose & tail!
        t = 0.5 * (1.0 - math.cos(math.pi * i / (n_u - 1)))
        x = X_TAIL + LENGTH * t
        zb, zt = pod_z_bounds(x)
        # Skip interior door aperture cut later via face culling
        z_cut = side_beltline_z(x)
        z_max = min(zt, z_cut)
        ring = []
        for j in range(n_v):
            # s goes from -1 (right beltline) through 0 (bottom centerline) to +1 (left beltline)
            s = -1.0 + 2.0 * j / (n_v - 1)
            as_ = abs(s)
            if as_ < 0.28:
                # Smooth underbelly flat floor section
                z = zb
                hw_edge = pod_half_width(x, zb + 0.02, include_arch_recess=True) * 0.78
                y = math.copysign(hw_edge * (as_ / 0.28), s)
            else:
                vt = (as_ - 0.28) / 0.72
                # Smooth curve up the lower side flank
                z = zb + (z_max - zb) * math.pow(vt, 1.08)
                hw = pod_half_width(x, z, include_arch_recess=True)
                y = math.copysign(hw, s)
            ring.append(bm_lower.verts.new((x, y, z)))
        rings_lo.append(ring)

    for i in range(n_u - 1):
        xc = 0.5 * (rings_lo[i][0].co.x + rings_lo[i + 1][0].co.x)
        for j in range(n_v - 1):
            yc = 0.5 * (rings_lo[i][j].co.y + rings_lo[i][j + 1].co.y)
            zc = 0.5 * (rings_lo[i][j].co.z + rings_lo[i][j + 1].co.z)
            # Leave clean door opening on both sides between DOOR_X_MIN..DOOR_X_MAX above sill (z > 0.245)
            in_door_x = (DOOR_X_MIN + 0.015) < xc < (DOOR_X_MAX - 0.015)
            in_door_z = zc > door_bot_z(xc) + 0.01 and zc < door_top_z(xc) + 0.01
            if in_door_x and in_door_z and abs(yc) > 0.45:
                continue
            bm_lower.faces.new((rings_lo[i][j], rings_lo[i + 1][j], rings_lo[i + 1][j + 1], rings_lo[i][j + 1]))

    body_lower = create_mesh_object("Body_Lower_Silver", bm_lower, mats["Silver_Body"], col, smooth=True)
    # Give slight realistic sheet thickness
    mod = body_lower.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = 0.018
    mod.offset = -1.0
    bpy.context.view_layer.objects.active = body_lower
    bpy.ops.object.modifier_apply(modifier=mod.name)
    objs["Body_Lower_Silver"] = body_lower

    # 2. Front nose glossy black mask + continuous tinted panoramic canopy dome (front windshield + roof + rear)
    # Built on the exact upper pod surface from beltline up over the crown
    bm_glass = bmesh.new()
    bm_rear_panel = bmesh.new()
    n_gu = 56
    n_gv = 24
    g_rings = []
    for i in range(n_gu):
        t = 0.5 * (1.0 - math.cos(math.pi * i / (n_gu - 1)))
        x = X_TAIL + LENGTH * t
        zb, zt = pod_z_bounds(x)
        z_belt = min(zt, side_beltline_z(x))
        ring = []
        for j in range(n_gv):
            # ang sweeps 0 (right beltline) -> pi/2 (roof crown) -> pi (left beltline)
            ang = math.pi * j / (n_gv - 1)
            sa = math.sin(ang)
            ca = math.cos(ang)  # +1 right, -1 left
            z = z_belt + (zt - z_belt) * math.pow(max(0.0, sa), 0.88)
            hw = pod_half_width(x, z, include_arch_recess=False)
            # Inset slightly at edges to nest cleanly inside the silver arch hoops
            inset = 0.004
            y = -ca * max(0.0, hw - inset)
            ring.append(bm_glass.verts.new((x, y, z)))
        g_rings.append(ring)

    # Also build rear solar dark gloss panel as separate clean mesh for exact material split
    r_rings_map = {}
    for i in range(n_gu - 1):
        xc = 0.25 * (g_rings[i][0].co.x + g_rings[i + 1][0].co.x + g_rings[i][n_gv - 1].co.x + g_rings[i + 1][n_gv - 1].co.x)
        for j in range(n_gv - 1):
            v00 = g_rings[i][j].co
            v10 = g_rings[i + 1][j].co
            v11 = g_rings[i + 1][j + 1].co
            v01 = g_rings[i][j + 1].co
            zc = 0.25 * (v00.z + v10.z + v11.z + v01.z)
            yc = 0.25 * (v00.y + v10.y + v11.y + v01.y)
            # Rear dark solar surround below rear oval window (x < 0.08, z < 1.32)
            is_rear_solar = (xc < 0.05 and zc < 1.34 and abs(yc) < 0.62)
            if is_rear_solar:
                verts_r = []
                for vc in (v00, v10, v11, v01):
                    key = (round(vc.x, 5), round(vc.y, 5), round(vc.z, 5))
                    if key not in r_rings_map:
                        # push outward 1.5 mm so zero z-fighting
                        n_push = Vector((-0.002, math.copysign(0.001, vc.y), 0.001))
                        r_rings_map[key] = bm_rear_panel.verts.new(vc + n_push)
                    bv = r_rings_map[key]
                    if bv not in verts_r:
                        verts_r.append(bv)
                if len(verts_r) >= 3:
                    bm_rear_panel.faces.new(verts_r)
            else:
                g_verts = []
                for gv in (g_rings[i][j], g_rings[i + 1][j], g_rings[i + 1][j + 1], g_rings[i][j + 1]):
                    if gv not in g_verts:
                        g_verts.append(gv)
                if len(g_verts) >= 3:
                    bm_glass.faces.new(g_verts)

    # Remove unused verts from glass
    for v in list(bm_glass.verts):
        if len(v.link_faces) == 0:
            bm_glass.verts.remove(v)

    objs["Canopy_Glazing"] = create_mesh_object("Canopy_Glazing", bm_glass, mats["Tinted_Glass"], col, smooth=True)
    objs["Rear_Solar_Bezel"] = create_mesh_object("Rear_Solar_Bezel", bm_rear_panel, mats["Gloss_Black_Bezel"], col, smooth=True)

    def surface_x_at(y: float, z: float, is_front: bool) -> float:
        ay = abs(y)
        best = 1.60 if is_front else -0.10
        if is_front:
            for k in range(140):
                tx = X_NOSE - 0.85 * (k / 139.0)
                zb, zt = pod_z_bounds(tx)
                if zb <= z <= zt and pod_half_width(tx, z, include_arch_recess=False) >= ay:
                    best = tx
                    break
        else:
            for k in range(140):
                tx = X_TAIL + 0.75 * (k / 139.0)
                zb, zt = pod_z_bounds(tx)
                if zb <= z <= zt and pod_half_width(tx, z, include_arch_recess=False) >= ay:
                    best = tx
                    break
        return best

    # 3. Sleek nose gloss-black visor band right above the white LED blade (01-Exterior.png)
    bm_nose_blk = bmesh.new()
    nb_rows = []
    for k in range(8):
        vz = k / 7.0
        row = []
        for s_i in range(29):
            frac = -1.0 + 2.0 * s_i / 28.0
            y = frac * 0.56
            z_lo = 0.585 + 0.115 * (frac * frac)
            z_hi = z_lo + 0.155
            z = z_lo + (z_hi - z_lo) * vz
            x = surface_x_at(y, z, is_front=True) + 0.005
            row.append(bm_nose_blk.verts.new((x, y, z)))
        nb_rows.append(row)
    for k in range(len(nb_rows) - 1):
        for s_i in range(len(nb_rows[k]) - 1):
            bm_nose_blk.faces.new((nb_rows[k][s_i], nb_rows[k][s_i + 1], nb_rows[k + 1][s_i + 1], nb_rows[k + 1][s_i]))
    objs["Front_Visor_Band"] = create_mesh_object("Front_Visor_Band", bm_nose_blk, mats["Gloss_Black_Bezel"], col, smooth=True)

    # 4. Iconic sculptural Silver Side Arch Hoops (smooth, continuous sweep into front & rear fenders!)
    for side_label, sign in (("L", 1.0), ("R", -1.0)):
        arch_pts = []
        n_arch = 52
        for i in range(n_arch):
            t = i / (n_arch - 1)
            x = 1.56 - 1.72 * t
            _, zt = pod_z_bounds(x)
            # Smooth continuous canopy frame sweeping cleanly into beltline at both ends
            z_edge = side_beltline_z(x)
            blend = math.pow(math.sin(math.pi * t), 0.72)
            z_on_dome = z_edge + (zt - 0.032 - z_edge) * blend
            hw_dome = pod_half_width(x, z_on_dome, include_arch_recess=False)
            y = sign * max(0.32, min(0.715, hw_dome - 0.008))
            arch_pts.append((x, y, z_on_dome))
        objs[f"Body_Side_Arch_{side_label}"] = add_rounded_rect_beam(
            f"Body_Side_Arch_{side_label}",
            arch_pts,
            width=0.056,
            height=0.042,
            mat=mats["Silver_Body"],
            col=col,
        )

    # 5. Front White LED Light Blade (crisp, uninterrupted smile across nose curvature)
    f_led_pts = []
    for i in range(33):
        frac = -1.0 + 2.0 * i / 32.0
        y = frac * 0.61
        z = 0.595 + 0.125 * (frac * frac)
        x = surface_x_at(y, z, is_front=True) + 0.006
        f_led_pts.append((x, y, z))
    objs["LED_Blade_Front"] = add_tube_along_points(
        "LED_Blade_Front", f_led_pts, radius=0.011, mat=mats["LED_Front_White"], col=col, segs=10, scale_xy=(0.8, 1.35)
    )

    # 6. Rear Red LED Light Blade (crisp curved smile right below the 8 solar panels)
    r_led_pts = []
    for i in range(31):
        frac = -1.0 + 2.0 * i / 30.0
        y = frac * 0.52
        z = 0.635 + 0.055 * (frac * frac)
        x = surface_x_at(y, z, is_front=False) - 0.008
        r_led_pts.append((x, y, z))
    objs["LED_Blade_Rear"] = add_tube_along_points(
        "LED_Blade_Rear", r_led_pts, radius=0.011, mat=mats["LED_Rear_Red"], col=col, segs=10, scale_xy=(0.8, 1.35)
    )

    # 7. Rear Upper Oval Window bezel outline flush on exact rear dome surface (02-Solar.png)
    rw_pts = []
    for i in range(36):
        ang = 2.0 * math.pi * i / 36.0
        # Slight narrower oval nested cleanly inside the curved rear crown width
        y = 0.255 * math.cos(ang)
        z = 1.365 + 0.078 * math.sin(ang)
        x = surface_x_at(y, z, is_front=False) + 0.002
        rw_pts.append((x, y, z))
    objs["Rear_Window_Frame"] = add_tube_along_points(
        "Rear_Window_Frame", rw_pts, radius=0.011, mat=mats["Gloss_Black_Bezel"], col=col, segs=8, closed=True
    )

    # 8. Articulated Sliding Doors: Door_L (+Y) and Door_R (-Y)
    # Closed x in [0.405, 1.265] (0.860 m long). Empty pivot allows JS to translate out +-0.11 m & aft -0.87 m!
    for side_label, sign in (("L", 1.0), ("R", -1.0)):
        pivot_x = 0.5 * (DOOR_X_MIN + DOOR_X_MAX)  # 0.835
        pivot_y = sign * 0.725
        pivot_z = 0.650
        door_root = make_empty(f"Door_{side_label}", loc=(pivot_x, pivot_y, pivot_z), col=col)
        # Store exact articulation metadata as custom properties (exported to glTF extras!)
        door_root["articulation"] = "sliding_door"
        door_root["slide_out_y_m"] = float(sign * DOOR_SLIDE_OUT)
        door_root["slide_aft_x_m"] = float(-DOOR_SLIDE_AFT)
        door_root["door_length_m"] = float(DOOR_X_MAX - DOOR_X_MIN)

        bm_d = bmesh.new()
        dnx, dnz = 24, 14
        grid = []
        for i in range(dnx):
            u = i / (dnx - 1)
            wx = DOOR_X_MIN + (DOOR_X_MAX - DOOR_X_MIN) * u
            z0 = door_bot_z(wx)
            z1 = door_top_z(wx)
            # Round front/rear lower corners gracefully like D01 / 08-Entry-and-controls.png
            corner_r = 0.0
            if u < 0.14:
                corner_r = (0.14 - u) / 0.14
            elif u > 0.86:
                corner_r = (u - 0.86) / 0.14
            z0 += 0.08 * (corner_r ** 2.2)
            z1 -= 0.045 * (corner_r ** 2.4)
            col_verts = []
            for j in range(dnz):
                v = j / (dnz - 1)
                wz = z0 + (z1 - z0) * v
                hw = pod_half_width(wx, wz, include_arch_recess=False) + 0.002
                wy = sign * hw
                col_verts.append(bm_d.verts.new((wx - pivot_x, wy - pivot_y, wz - pivot_z)))
            grid.append(col_verts)

        for i in range(dnx - 1):
            for j in range(dnz - 1):
                if sign > 0:
                    bm_d.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
                else:
                    bm_d.faces.new((grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j], grid[i][j]))

        door_panel = create_mesh_object(f"Door_{side_label}_Skin", bm_d, mats["Silver_Body"], col, parent=door_root, smooth=True)
        # Ensure all normals point strictly outboard before applying inward Solidify
        bm_chk = bmesh.new()
        bm_chk.from_mesh(door_panel.data)
        for f in bm_chk.faces:
            f.normal_update()
            if f.normal.y * sign < 0.0:
                f.normal_flip()
        bm_chk.to_mesh(door_panel.data)
        bm_chk.free()
        dmod = door_panel.modifiers.new("Solidify", "SOLIDIFY")
        dmod.thickness = 0.044
        dmod.offset = -1.0
        bpy.context.view_layer.objects.active = door_panel
        bpy.ops.object.modifier_apply(modifier=dmod.name)

        # Flush horizontal pill door handle near top-aft edge (x=0.58..0.76, z=0.95)
        hx = 0.64
        hz = 0.945
        hy = sign * (pod_half_width(hx, hz, include_arch_recess=False) + 0.012)
        add_box(
            f"Door_{side_label}_Handle",
            (hx - pivot_x, hy - pivot_y, hz - pivot_z),
            (0.18, 0.016, 0.032),
            mats["Dark_Anodized"],
            col,
            parent=door_root,
            bevel=0.007,
        )
        add_box(
            f"Door_{side_label}_Handle_Cap",
            (hx - pivot_x, hy + sign * 0.004 - pivot_y, hz - pivot_z),
            (0.165, 0.012, 0.022),
            mats["Silver_Body"],
            col,
            parent=door_root,
            bevel=0.005,
        )
        objs[f"Door_{side_label}"] = door_root

    # 9. Sculpted Dark Wheel-Arch Liners (strictly tucked inside outer fender lip!)
    for tag, ax_x, sign in (("FL", X_FRONT_AXLE, 1.0), ("FR", X_FRONT_AXLE, -1.0), ("RL", X_REAR_AXLE, 1.0), ("RR", X_REAR_AXLE, -1.0)):
        bm_w = bmesh.new()
        n_ang = 20
        r_in = 0.304
        y_in = sign * 0.500
        ring_out = []
        ring_in = []
        for k in range(n_ang):
            ang = 0.04 * math.pi + 0.92 * math.pi * k / (n_ang - 1)
            px = ax_x + r_in * math.cos(ang)
            pz = max(GROUND_CLEARANCE + 0.025, AXLE_Z + r_in * math.sin(ang))
            hw_lim = pod_half_width(px, pz, include_arch_recess=False) - 0.014
            y_out = sign * max(0.515, min(0.695, hw_lim))
            ring_out.append(bm_w.verts.new((px, y_out, pz)))
            ring_in.append(bm_w.verts.new((px, y_in, pz)))
        for k in range(n_ang - 1):
            bm_w.faces.new((ring_out[k], ring_out[k + 1], ring_in[k + 1], ring_in[k]))
        # Back plate
        c_back = bm_w.verts.new((ax_x, y_in, AXLE_Z + 0.05))
        for k in range(n_ang - 1):
            bm_w.faces.new((ring_in[k], ring_in[k + 1], c_back))
        objs[f"WheelWell_{tag}"] = create_mesh_object(f"WheelWell_{tag}", bm_w, mats["Dark_Composite"], col, smooth=True)

    # 10. Rear Left Charge Port (tucked cleanly flush on rear-left quarter, per D09 & 02-Solar.png)
    cp_z = 0.695
    cp_y = 0.555
    cp_x = surface_x_at(cp_y, cp_z, is_front=False) + 0.008
    cp_rot = (math.radians(90), 0.0, math.radians(-46))
    add_cylinder("ChargePort_Bezel", (cp_x, cp_y, cp_z), 0.064, 0.022, mats["Silver_Body"], col, segs=24, rot=cp_rot, bevel=0.004)
    add_cylinder("ChargePort_Recess", (cp_x - 0.004, cp_y + 0.004, cp_z), 0.050, 0.018, mats["Dark_Anodized"], col, segs=24, rot=cp_rot)
    add_cylinder("ChargePort_Socket", (cp_x - 0.006, cp_y + 0.006, cp_z), 0.028, 0.020, mats["HV_Orange"], col, segs=16, rot=cp_rot)

    return objs


def build_wheels_and_brakes(mats: dict, col: bpy.types.Collection) -> None:
    """Build articulated Steer_FL/FR, Wheel_FL/FR/RL/RR with Ø0.570 m tyres, 4-slot silver aero covers, discs & calipers."""
    specs = [
        ("FL", X_FRONT_AXLE, TRACK_HALF, True, 1.0),
        ("FR", X_FRONT_AXLE, -TRACK_HALF, True, -1.0),
        ("RL", X_REAR_AXLE, TRACK_HALF, False, 1.0),
        ("RR", X_REAR_AXLE, -TRACK_HALF, False, -1.0),
    ]
    for tag, wx, wy, is_front, sign in specs:
        parent_for_wheel = None
        if is_front:
            steer_node = make_empty(f"Steer_{tag}", loc=(wx, wy, AXLE_Z), col=col)
            steer_node["articulation"] = "steering_knuckle"
            steer_node["max_steer_deg"] = 36.0 if sign > 0 else 25.0
            parent_for_wheel = steer_node
            wheel_node = make_empty(f"Wheel_{tag}", loc=(0.0, 0.0, 0.0), col=col, parent=steer_node)
            caliper_parent = steer_node
            caliper_loc_base = Vector((0.0, 0.0, 0.0))
        else:
            wheel_node = make_empty(f"Wheel_{tag}", loc=(wx, wy, AXLE_Z), col=col)
            caliper_parent = None
            caliper_loc_base = Vector((wx, wy, AXLE_Z))

        wheel_node["articulation"] = "wheel_spin"
        wheel_node["radius_m"] = TYRE_RADIUS
        wheel_node["width_m"] = TYRE_WIDTH

        # Tyre profile revolved cleanly around local Y axis (axle direction)
        bm_t = bmesh.new()
        n_circ = 36
        # Cross-section profile (radius, y_local)
        hw = TYRE_WIDTH * 0.5
        r_outer = TYRE_RADIUS
        r_rim = 0.212
        prof = [
            (r_rim, -hw * 0.86),
            (r_rim + 0.025, -hw),
            (r_outer - 0.022, -hw),
            (r_outer - 0.004, -hw * 0.84),
            (r_outer, -hw * 0.55),
            (r_outer, hw * 0.55),
            (r_outer - 0.004, hw * 0.84),
            (r_outer - 0.022, hw),
            (r_rim + 0.025, hw),
            (r_rim, hw * 0.86),
        ]
        rings = []
        for i in range(n_circ):
            ang = 2.0 * math.pi * i / n_circ
            ca, sa = math.cos(ang), math.sin(ang)
            rings.append([bm_t.verts.new((r * ca, yp, r * sa)) for (r, yp) in prof])
        np = len(prof)
        for i in range(n_circ):
            r0 = rings[i]
            r1 = rings[(i + 1) % n_circ]
            for j in range(np):
                jn = (j + 1) % np
                bm_t.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
        create_mesh_object(f"Tyre_{tag}", bm_t, mats["Rubber_Tyre"], col, parent=wheel_node, smooth=True)

        # Dark inner barrel rim
        add_cylinder(
            f"RimBarrel_{tag}",
            (0.0, 0.0, 0.0),
            0.214,
            TYRE_WIDTH * 0.84,
            mats["Dark_Anodized"],
            col,
            parent=wheel_node,
            segs=32,
            rot=(math.radians(90), 0.0, 0.0),
        )

        # Sleek brushed silver aero wheel cover (outer face at y = sign * (hw - 0.008))
        face_y = sign * (hw - 0.009)
        add_cylinder(
            f"AeroCover_{tag}",
            (0.0, face_y, 0.0),
            0.216,
            0.016,
            mats["Silver_Aero_Wheel"],
            col,
            parent=wheel_node,
            segs=36,
            rot=(math.radians(90), 0.0, 0.0),
            bevel=0.005,
        )
        # Flush circular center cap (01-Exterior.png)
        add_cylinder(
            f"AeroCap_{tag}",
            (0.0, face_y + sign * 0.009, 0.0),
            0.048,
            0.006,
            mats["Silver_Body"],
            col,
            parent=wheel_node,
            segs=24,
            rot=(math.radians(90), 0.0, 0.0),
            bevel=0.002,
        )
        # Iconic 4 radial dark aero slots at 45°, 135°, 225°, 315°
        for si, deg in enumerate((45.0, 135.0, 225.0, 315.0)):
            rad = math.radians(deg)
            dist = 0.130
            sx = dist * math.cos(rad)
            sz = dist * math.sin(rad)
            add_box(
                f"AeroSlot_{tag}_{si}",
                (sx, face_y + sign * 0.008, sz),
                (0.092, 0.010, 0.022),
                mats["Dark_Anodized"],
                col,
                parent=wheel_node,
                bevel=0.006,
                rot=(0.0, -rad, 0.0),
            )

        # Brake disc (spins with wheel)
        disc_y = -sign * 0.012
        add_cylinder(
            f"BrakeDisc_{tag}",
            (0.0, disc_y, 0.0),
            0.138,
            0.020,
            mats["Machined_Steel"],
            col,
            parent=wheel_node,
            segs=28,
            rot=(math.radians(90), 0.0, 0.0),
            bevel=0.002,
        )
        add_cylinder(
            f"BrakeHat_{tag}",
            (0.0, disc_y - sign * 0.010, 0.0),
            0.068,
            0.028,
            mats["Dark_Anodized"],
            col,
            parent=wheel_node,
            segs=20,
            rot=(math.radians(90), 0.0, 0.0),
        )

        # Brake caliper (fixed to steering knuckle for front, chassis for rear!)
        add_box(
            f"BrakeCaliper_{tag}",
            caliper_loc_base + Vector((-0.118, disc_y, 0.025)),
            (0.068, 0.056, 0.128),
            mats["Aluminum_Anodized"],
            col,
            parent=caliper_parent,
            bevel=0.008,
            rot=(0.0, math.radians(-12), 0.0),
        )


def build_chassis(mats: dict, col: bpy.types.Collection) -> None:
    """Spaceframe sills, A-pillar arch, roof hoop, rear posts, seat bridges & front/rear cradles (05-Chassis-and-frame.png)."""
    alum = mats["Aluminum_Anodized"]
    dark = mats["Dark_Anodized"]

    # Longitudinal side sills flanking the battery pack (Y +-0.525, Z=0.22..0.36)
    for tag, sign in (("L", 1.0), ("R", -1.0)):
        add_box(f"Chassis_Sill_{tag}", (0.845, sign * 0.535, 0.285), (1.060, 0.070, 0.140), alum, col, bevel=0.006)
        # Front subframe longitudinal rail
        add_box(f"Chassis_FrontRail_{tag}", (1.600, sign * 0.360, 0.320), (0.580, 0.060, 0.090), alum, col, bevel=0.005)
        # Rear subframe longitudinal rail
        add_box(f"Chassis_RearRail_{tag}", (0.040, sign * 0.380, 0.340), (0.640, 0.060, 0.090), alum, col, bevel=0.005)

        # Soaring spaceframe arch hoop (A-pillar -> roof crown -> rear post)
        pts = []
        for i in range(28):
            t = i / 27.0
            x = 1.56 - 1.62 * t
            _, zt = pod_z_bounds(x)
            z = zt - 0.055 - 0.56 * math.pow(abs(t - 0.5) * 2.0, 2.25)
            z = max(0.42, z)
            hw = pod_half_width(x, z, include_arch_recess=False)
            y = sign * max(0.28, hw - 0.085)
            pts.append((x, y, z))
        add_rounded_rect_beam(f"Chassis_ArchHoop_{tag}", pts, 0.046, 0.044, alum, col)

        # Vertical B/C rear door post at x=+0.395
        add_box(f"Chassis_RearPost_{tag}", (0.375, sign * 0.535, 0.660), (0.055, 0.055, 0.640), alum, col, bevel=0.005)
        # Vertical A-pillar stub rising from sill
        add_box(f"Chassis_FrontPost_{tag}", (1.345, sign * 0.520, 0.580), (0.055, 0.055, 0.480), alum, col, bevel=0.005)
        # Door sill upper rail (visible in 05-Chassis-and-frame.png)
        add_box(f"Chassis_UpperSill_{tag}", (0.860, sign * 0.535, 0.375), (1.020, 0.045, 0.025), dark, col, bevel=0.003)

    # Crossmembers (fore and aft of Option A battery pack: x=+1.345 and x=+0.305)
    add_box("Chassis_Cross_FrontPack", (1.355, 0.0, 0.275), (0.065, 1.060, 0.110), alum, col, bevel=0.005)
    add_box("Chassis_Cross_RearPack", (0.315, 0.0, 0.275), (0.065, 1.060, 0.110), alum, col, bevel=0.005)
    add_box("Chassis_Cross_FrontBumper", (1.810, 0.0, 0.365), (0.065, 0.720, 0.075), alum, col, bevel=0.005)
    add_box("Chassis_Cross_RearBumper", (-0.210, 0.0, 0.395), (0.065, 0.740, 0.080), alum, col, bevel=0.005)

    # Independent seat & seatbelt bridges above finished floor z=0.370
    add_box("Chassis_SeatBridge_F", (0.945, 0.0, 0.388), (0.060, 1.020, 0.036), dark, col, bevel=0.004)
    add_box("Chassis_SeatBridge_R", (0.525, 0.0, 0.388), (0.060, 1.020, 0.036), dark, col, bevel=0.004)

    # Upper roof transverse tie bars & rear cross brace
    add_box("Chassis_RoofCross_Mid", (0.640, 0.0, 1.565), (0.065, 0.780, 0.038), alum, col, bevel=0.004)
    add_box("Chassis_RoofCross_Rear", (0.140, 0.0, 1.385), (0.048, 0.820, 0.036), alum, col, bevel=0.004)
    add_box("Chassis_RearUpperBrace", (0.285, 0.0, 0.880), (0.052, 0.960, 0.042), alum, col, bevel=0.004)
    add_box("Chassis_CowlBrace", (1.375, 0.0, 0.830), (0.060, 1.020, 0.048), alum, col, bevel=0.005)

    # Flat cabin finished floor tray (z=0.362..0.372)
    add_box("Chassis_FloorDeck", (0.845, 0.0, 0.366), (1.020, 1.020, 0.014), mats["Dark_Composite"], col, bevel=0.002)

    # Front & rear suspension cradle bulkheads
    for tag, cx in (("Front", X_FRONT_AXLE), ("Rear", X_REAR_AXLE)):
        add_box(f"Chassis_Cradle_{tag}", (cx, 0.0, 0.360), (0.240, 0.740, 0.140), alum, col, bevel=0.008)


def build_suspension_and_steering(mats: dict, col: bpy.types.Collection) -> None:
    """Front MacPherson coilover struts, lower arms, knuckles, rack+column; rear trailing links & coilovers."""
    alum = mats["Aluminum_Anodized"]
    dark = mats["Dark_Anodized"]
    rubber = mats["Rubber_Tyre"]
    steel = mats["Machined_Steel"]

    for tag, sign in (("L", 1.0), ("R", -1.0)):
        # Front coilover strut from knuckle (1.690, +-0.545, 0.33) up to tower (1.66, +-0.46, 0.70)
        add_tube_along_points(
            f"Susp_F_Damper_{tag}",
            [(1.690, sign * 0.545, 0.310), (1.650, sign * 0.445, 0.690)],
            radius=0.022,
            mat=steel,
            col=col,
            segs=12,
        )
        # Coil spring sleeve around damper
        spring_pts = []
        n_sp = 42
        for k in range(n_sp):
            t = k / (n_sp - 1)
            ang = 2.0 * math.pi * 6.5 * t
            cx = 1.682 - 0.028 * t
            cy = sign * (0.525 - 0.068 * t)
            cz = 0.390 + 0.250 * t
            spring_pts.append((cx + 0.044 * math.cos(ang), cy + 0.044 * math.sin(ang), cz))
        add_tube_along_points(f"Susp_F_Spring_{tag}", spring_pts, radius=0.0085, mat=dark, col=col, segs=6, cap_ends=True)

        # Front lower A-arm
        add_tube_along_points(
            f"Susp_F_ArmF_{tag}",
            [(1.790, sign * 0.340, 0.220), (1.690, sign * 0.575, 0.215)],
            radius=0.017,
            mat=dark,
            col=col,
            segs=10,
        )
        add_tube_along_points(
            f"Susp_F_ArmR_{tag}",
            [(1.545, sign * 0.340, 0.220), (1.690, sign * 0.575, 0.215)],
            radius=0.017,
            mat=dark,
            col=col,
            segs=10,
        )
        # Front upright/knuckle
        add_box(f"Susp_F_Knuckle_{tag}", (1.690, sign * 0.580, 0.285), (0.095, 0.055, 0.165), alum, col, bevel=0.008)
        # Steering tie-rod + bellows boot
        add_tube_along_points(
            f"Steer_TieRod_{tag}",
            [(1.600, sign * 0.320, 0.295), (1.640, sign * 0.560, 0.295)],
            radius=0.009,
            mat=steel,
            col=col,
            segs=8,
        )
        add_cylinder(
            f"Steer_Boot_{tag}",
            (1.610, sign * 0.365, 0.295),
            0.024,
            0.085,
            rubber,
            col,
            segs=12,
            rot=(math.radians(90), 0.0, math.radians(-sign * 9)),
        )

        # Rear trailing link & coilover strut
        add_tube_along_points(
            f"Susp_R_TrailingLink_{tag}",
            [(0.310, sign * 0.440, 0.265), (0.000, sign * 0.565, 0.245)],
            radius=0.020,
            mat=dark,
            col=col,
            segs=10,
        )
        add_tube_along_points(
            f"Susp_R_LowerLink_{tag}",
            [(0.020, sign * 0.350, 0.220), (0.000, sign * 0.575, 0.225)],
            radius=0.016,
            mat=dark,
            col=col,
            segs=10,
        )
        add_tube_along_points(
            f"Susp_R_Damper_{tag}",
            [(0.000, sign * 0.545, 0.310), (0.020, sign * 0.455, 0.675)],
            radius=0.022,
            mat=steel,
            col=col,
            segs=12,
        )
        rsp_pts = []
        for k in range(36):
            t = k / 35.0
            ang = 2.0 * math.pi * 6.0 * t
            cx = 0.004 + 0.014 * t
            cy = sign * (0.525 - 0.060 * t)
            cz = 0.385 + 0.235 * t
            rsp_pts.append((cx + 0.042 * math.cos(ang), cy + 0.042 * math.sin(ang), cz))
        add_tube_along_points(f"Susp_R_Spring_{tag}", rsp_pts, radius=0.008, mat=dark, col=col, segs=6, cap_ends=True)

    # Steering rack housing & LH steering column (connecting rack to LH wheel at 1.315, +0.330, 0.960)
    add_cylinder("Steer_Rack", (1.600, 0.0, 0.295), 0.032, 0.640, alum, col, segs=16, rot=(math.radians(90), 0.0, 0.0))
    add_tube_along_points(
        "Steer_Column",
        [(1.600, 0.310, 0.305), (1.510, 0.325, 0.620), (1.335, 0.330, 0.950)],
        radius=0.020,
        mat=dark,
        col=col,
        segs=12,
    )


def build_powertrain_and_energy(mats: dict, col: bpy.types.Collection) -> None:
    """Option A LFP pack + guard, rear transverse motor+10:1 gearbox+diff+half-shafts, INV/OBC, LV/VCU/AI, 8-island solar."""
    alum = mats["Aluminum_Anodized"]
    hv = mats["HV_Orange"]
    dark_lfp = mats["LFP_Casing_Dark"]
    dark = mats["Dark_Anodized"]
    rubber = mats["Rubber_Tyre"]

    # 1. Option A Sealed Underfloor LFP Pack (0.980 x 0.960 x 0.150 m, x=+0.355..+1.335, y=+-0.480, z=0.200..0.350)
    add_box("LFP_Pack_Body", (0.845, 0.0, 0.270), (0.980, 0.960, 0.135), dark_lfp, col, bevel=0.014)
    # Brushed aluminum top lid with 3 structural stiffening ribs (06-Motor-and-battery.png)
    add_box("LFP_Pack_Lid", (0.845, 0.0, 0.342), (0.970, 0.950, 0.018), alum, col, bevel=0.008)
    for ry in (-0.28, 0.0, 0.28):
        add_box(f"LFP_LidRib_{ry:+.2f}", (0.845, ry, 0.353), (0.860, 0.055, 0.010), alum, col, bevel=0.004)
    # Underside stone guard & carrier tray (z=0.160..0.200)
    add_box("LFP_Carrier_Guard", (0.845, 0.0, 0.178), (1.020, 1.000, 0.036), mats["Dark_Composite"], col, bevel=0.006)
    # Orange HV front connector on LFP pack
    add_box("LFP_HV_Connector", (1.350, 0.0, 0.275), (0.048, 0.095, 0.064), hv, col, bevel=0.006)

    # 2. Rear Transverse Motor + 10:1 Gearbox + Differential + Half-shafts (x=-0.245..+0.225, y=+-0.340, z=0.230..0.550)
    motor_y = -0.100
    add_cylinder("Rear_Motor_Body", (-0.010, motor_y, 0.385), 0.138, 0.310, alum, col, segs=28, rot=(math.radians(90), 0.0, 0.0), bevel=0.010)
    # Cooling fins along motor drum
    for fi in range(7):
        fy = motor_y - 0.120 + fi * 0.040
        add_cylinder(f"Motor_Fin_{fi}", (-0.010, fy, 0.385), 0.146, 0.012, alum, col, segs=28, rot=(math.radians(90), 0.0, 0.0))
    # 10:1 reduction gearbox & differential housing bolted on left side
    add_box("Rear_Gearbox_Case", (-0.010, 0.160, 0.365), (0.285, 0.240, 0.255), alum, col, bevel=0.024)
    add_cylinder("Rear_Diff_Drum", (0.000, 0.260, 0.285), 0.108, 0.145, alum, col, segs=24, rot=(math.radians(90), 0.0, 0.0), bevel=0.010)
    # Copper stator glimpse window / terminal box + orange HV cables
    add_box("Motor_HV_Terminal", (-0.010, -0.060, 0.535), (0.105, 0.115, 0.048), alum, col, bevel=0.006)
    add_tube_along_points(
        "HV_Cable_Bat_to_INV",
        [(1.350, 0.0, 0.280), (1.350, 0.060, 0.420), (0.350, 0.080, 0.440), (-0.040, 0.040, 0.610)],
        radius=0.013,
        mat=hv,
        col=col,
        segs=8,
    )
    add_tube_along_points(
        "HV_Cable_INV_to_Motor",
        [(-0.080, -0.140, 0.610), (-0.080, -0.120, 0.540), (-0.020, -0.080, 0.525)],
        radius=0.012,
        mat=hv,
        col=col,
        segs=8,
    )
    # Two CV half-shafts + rubber boots (x=0.0, y=+-0.32..+-0.58, z=0.285)
    for tag, sign in (("L", 1.0), ("R", -1.0)):
        add_cylinder(
            f"HalfShaft_{tag}",
            (0.0, sign * 0.455, AXLE_Z),
            0.020,
            0.290,
            mats["Machined_Steel"],
            col,
            segs=14,
            rot=(math.radians(90), 0.0, 0.0),
        )
        add_cylinder(f"CV_Boot_In_{tag}", (0.0, sign * 0.340, AXLE_Z), 0.044, 0.072, rubber, col, segs=14, rot=(math.radians(90), 0.0, 0.0))
        add_cylinder(f"CV_Boot_Out_{tag}", (0.0, sign * 0.560, AXLE_Z), 0.044, 0.072, rubber, col, segs=14, rot=(math.radians(90), 0.0, 0.0))

    # 3. Rear Inverter (INV) + Onboard Charger (OBC) + DC/DC shelf (z=0.580..0.810, D09)
    add_box("Rear_INV_Box", (-0.020, -0.175, 0.675), (0.310, 0.270, 0.135), alum, col, bevel=0.010)
    add_box("Rear_INV_HV_Port", (0.145, -0.220, 0.670), (0.036, 0.068, 0.052), hv, col, bevel=0.005)
    add_box("Rear_OBC_Box", (-0.020, 0.185, 0.675), (0.310, 0.255, 0.145), alum, col, bevel=0.010)
    add_box("Rear_OBC_HV_Port", (0.145, 0.200, 0.670), (0.036, 0.064, 0.050), hv, col, bevel=0.005)
    # Charge-port cable routing to OBC
    add_tube_along_points(
        "Charge_Cable_Internal",
        [(-0.245, 0.565, 0.715), (-0.180, 0.420, 0.695), (-0.120, 0.285, 0.680)],
        radius=0.012,
        mat=hv,
        col=col,
        segs=8,
    )

    # 4. Nose LV Auxiliary Battery (x=+1.615..+1.915, y=+-0.290) + VCU & AI Compute Zone (x=+1.375..+1.535)
    add_box("Nose_LV_Battery", (1.765, 0.0, 0.640), (0.280, 0.560, 0.175), dark_lfp, col, bevel=0.010)
    add_box("Nose_LV_Lid", (1.765, 0.0, 0.732), (0.270, 0.550, 0.014), dark, col, bevel=0.005)
    add_box("Nose_VCU_Box", (1.455, -0.180, 0.635), (0.155, 0.280, 0.095), alum, col, bevel=0.008)
    add_box("Nose_AI_Compute", (1.455, 0.180, 0.640), (0.160, 0.290, 0.105), alum, col, bevel=0.008)
    # Finned heatsink ribs on AI compute box
    for ri in range(6):
        ry = 0.070 + ri * 0.044
        add_box(f"AI_Fin_{ri}", (1.455, ry, 0.698), (0.140, 0.010, 0.018), alum, col)

    # 5. 8-Island Rear Solar Carrier (4 rows x 2 columns, each 0.470 x 0.165 m, curved onto rear panel below window)
    # Solve exact rear outer surface coordinates so every solar panel sits flush on the dark rear bezel
    row_z_centers = [0.745, 0.900, 1.055, 1.205]
    col_y_ranges = [(0.018, 0.455), (-0.455, -0.018)]
    panel_h = 0.128  # clean separation between the 4 rows on curved rear bezel

    def rear_surface_x(y: float, z: float) -> float:
        # Find rear-most x on pod where pod_half_width(x, z) >= |y|
        best = X_TAIL + 0.30
        for k in range(120):
            tx = X_TAIL + 0.55 * (k / 119.0)
            zb, zt = pod_z_bounds(tx)
            if zb <= z <= zt:
                hw = pod_half_width(tx, z, include_arch_recess=False)
                if hw >= abs(y):
                    best = tx
                    break
        return best

    panel_idx = 0
    for r_i, zc in enumerate(row_z_centers):
        z0 = zc - panel_h * 0.5
        z1 = zc + panel_h * 0.5
        for c_i, (y0, y1) in enumerate(col_y_ranges):
            panel_idx += 1
            bm_p = bmesh.new()
            uv_layer = bm_p.loops.layers.uv.new("UVMap")
            nu, nv = 8, 4
            grid = []
            for iu in range(nu):
                u = iu / (nu - 1)
                py = y0 + (y1 - y0) * u
                row_v = []
                for iv in range(nv):
                    v = iv / (nv - 1)
                    pz = z0 + (z1 - z0) * v
                    px = rear_surface_x(py, pz) - 0.009  # sit proud on gloss bezel
                    row_v.append(bm_p.verts.new((px, py, pz)))
                grid.append(row_v)

            for iu in range(nu - 1):
                for iv in range(nv - 1):
                    f = bm_p.faces.new((grid[iu][iv], grid[iu][iv + 1], grid[iu + 1][iv + 1], grid[iu + 1][iv]))
                    u0, u1 = iu / (nu - 1), (iu + 1) / (nu - 1)
                    v0, v1 = iv / (nv - 1), (iv + 1) / (nv - 1)
                    for loop, uv in zip(f.loops, ((u0, v0), (u0, v1), (u1, v1), (u1, v0))):
                        loop[uv_layer].uv = uv

            create_mesh_object(f"Solar_Island_{panel_idx}", bm_p, mats["Solar_Cells"], col, smooth=True)


def build_cabin_and_controls(mats: dict, col: bpy.types.Collection) -> None:
    """2 bucket seats (hip x=+0.715, y=+-0.330, z=0.590), console w/ twin cup wells, curved dash display, LH wheel w/ rocker & paddle."""
    fabric = mats["Cabin_Fabric"]
    piping = mats["Trim_Piping"]
    trim_d = mats["Cabin_Trim_Dark"]
    trim_s = mats["Cabin_Trim_Silver"]

    def add_sculpted_pad(name, center, size, mat, rot=(0.0, 0.0, 0.0), bevel=0.055):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=4, affect="EDGES", clamp_overlap=True)
        obj = create_mesh_object(name, bm, mat, col, smooth=True)
        obj.location = Vector(center)
        obj.rotation_euler = Euler(rot, "XYZ")
        return obj

    # Interior dark bulkhead firewall closing off front suspension/VCU bays from cabin view
    add_box("Cabin_Firewall", (1.390, 0.0, 0.590), (0.045, 1.180, 0.480), trim_d, col, bevel=0.015)

    # 1. Twin Sculpted Bucket Seats (03-Cabin.png, D02: 0.480 m wide, hip x=+0.715, y=+-0.330, z=0.590)
    for tag, sign in (("LH", 1.0), ("RH", -1.0)):
        sy = sign * 0.330
        # Pedestal riser sitting cleanly on finished floor z=0.370
        add_box(f"Seat_{tag}_Pedestal", (0.760, sy, 0.440), (0.360, 0.360, 0.140), trim_d, col, bevel=0.020)
        # Cushion base (width 0.480 m) with generous rounded bolsters
        add_sculpted_pad(f"Seat_{tag}_Cushion", (0.815, sy, 0.555), (0.480, 0.480, 0.115), fabric, bevel=0.045)
        for bs in (-1.0, 1.0):
            add_sculpted_pad(f"Seat_{tag}_CushBolster_{bs:+.0f}", (0.810, sy + bs * 0.215, 0.605), (0.440, 0.072, 0.088), fabric, bevel=0.032)
        # Reclined backrest
        add_sculpted_pad(f"Seat_{tag}_Back", (0.560, sy, 0.895), (0.130, 0.455, 0.600), fabric, rot=(0.0, math.radians(-16), 0.0), bevel=0.056)
        # Crisp white/silver contrast piping hugging inner side contour of backrest
        for bs in (-1.0, 1.0):
            pipe_pts = [
                (0.618, sy + bs * 0.205, 0.640),
                (0.578, sy + bs * 0.202, 0.875),
                (0.525, sy + bs * 0.172, 1.115),
                (0.502, sy + bs * 0.095, 1.195),
            ]
            add_tube_along_points(f"Seat_{tag}_Pipe_{bs:+.0f}", pipe_pts, radius=0.0045, mat=piping, col=col, segs=6)
        # Integrated rounded headrest
        add_sculpted_pad(f"Seat_{tag}_Headrest", (0.480, sy, 1.215), (0.112, 0.250, 0.190), fabric, rot=(0.0, math.radians(-14), 0.0), bevel=0.052)

    # 2. Flowing Centre Console + Twin Cup Wells + Switch Pod (D02: X=1170 -> x=+0.925, Y=+-0.040)
    add_sculpted_pad("Console_Armrest", (0.690, 0.0, 0.665), (0.400, 0.155, 0.110), fabric, bevel=0.038)
    add_sculpted_pad("Console_Spine", (0.940, 0.0, 0.565), (0.640, 0.160, 0.300), trim_d, bevel=0.036)
    # Swept bridge curving gently INTO the underside of the dash (below z=0.80 so display stays 100% clear!)
    console_pts = [
        (0.960, 0.0, 0.640),
        (1.120, 0.0, 0.690),
        (1.255, 0.0, 0.755),
        (1.380, 0.0, 0.815),
    ]
    add_rounded_rect_beam("Console_Bridge", console_pts, 0.162, 0.072, trim_d, col)
    # Twin Ø72 mm silver-rimmed cup wells at x=+0.925, y=+-0.040
    for c_tag, cy in (("L", 0.040), ("R", -0.040)):
        add_cylinder(f"CupWell_Rim_{c_tag}", (0.925, cy, 0.716), 0.038, 0.014, trim_s, col, segs=24, bevel=0.002)
        add_cylinder(f"CupWell_Hole_{c_tag}", (0.925, cy, 0.708), 0.032, 0.030, mats["Gloss_Black_Bezel"], col, segs=24)
    # Central power/drive button pod sitting cleanly on the bridge
    add_box("Console_SwitchPod", (1.200, 0.0, 0.758), (0.145, 0.112, 0.028), trim_s, col, bevel=0.010, rot=(0.0, math.radians(-26), 0.0))
    add_box("Console_PowerBtn", (1.188, 0.0, 0.770), (0.042, 0.042, 0.018), trim_d, col, bevel=0.005, rot=(0.0, math.radians(-26), 0.0))

    # 3. Curved Dashboard Shell + Warm Ambient LED Light Strip + Ultrawide Panoramic Display
    bm_dash = bmesh.new()
    ndu, ndv = 24, 10
    d_grid = []
    for iu in range(ndu):
        frac = -1.0 + 2.0 * iu / (ndu - 1)
        y = frac * 0.62
        x_curve = 1.44 - 0.16 * (frac * frac)
        row = []
        for iv in range(ndv):
            v = iv / (ndv - 1)
            z = 0.79 + 0.24 * v - 0.03 * (frac * frac)
            x = x_curve + 0.14 * v
            row.append(bm_dash.verts.new((x, y, z)))
        d_grid.append(row)
    for iu in range(ndu - 1):
        for iv in range(ndv - 1):
            bm_dash.faces.new((d_grid[iu][iv], d_grid[iu][iv + 1], d_grid[iu + 1][iv + 1], d_grid[iu + 1][iv]))
    dash_obj = create_mesh_object("Cabin_Dashboard", bm_dash, trim_d, col, smooth=True)
    dm = dash_obj.modifiers.new("Solidify", "SOLIDIFY")
    dm.thickness = 0.045
    bpy.context.view_layer.objects.active = dash_obj
    bpy.ops.object.modifier_apply(modifier=dm.name)

    # Curved ambient warm LED light blade sweeping under the dash cowl (03-Cabin.png)
    amb_pts = []
    for i in range(25):
        frac = -1.0 + 2.0 * i / 24.0
        y = frac * 0.59
        x = 1.40 - 0.16 * (frac * frac)
        z = 0.875 + 0.012 * (1.0 - frac * frac)
        amb_pts.append((x, y, z))
    add_tube_along_points("Cabin_Ambient_LED", amb_pts, radius=0.0055, mat=mats["LED_Ambient_Warm"], col=col, segs=6)

    # Curved ultrawide HMI display screen with procedural UI texture
    bm_scr = bmesh.new()
    uv_layer = bm_scr.loops.layers.uv.new("UVMap")
    nsu, nsv = 18, 4
    s_grid = []
    for iu in range(nsu):
        u = iu / (nsu - 1)
        frac = -1.0 + 2.0 * u
        y = frac * 0.44
        x_base = 1.458 - 0.11 * (frac * frac)
        row = []
        for iv in range(nsv):
            v = iv / (nsv - 1)
            z = 0.905 + 0.105 * v
            x = x_base + 0.032 * v
            row.append(bm_scr.verts.new((x, y, z)))
        s_grid.append(row)
    for iu in range(nsu - 1):
        for iv in range(nsv - 1):
            # Face toward cabin (-X direction)
            f = bm_scr.faces.new((s_grid[iu][iv], s_grid[iu + 1][iv], s_grid[iu + 1][iv + 1], s_grid[iu][iv + 1]))
            u0, u1 = 1.0 - iu / (nsu - 1), 1.0 - (iu + 1) / (nsu - 1)
            v0, v1 = iv / (nsv - 1), (iv + 1) / (nsv - 1)
            for loop, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                loop[uv_layer].uv = uv
    create_mesh_object("Dash_Display_Screen", bm_scr, mats["Dash_Display"], col, smooth=True)

    # 4. LH Steering Wheel (x=+1.315, y=+0.330, z=0.960, width 0.320 m) w/ thumb rocker & hand brake paddle (08-Entry-and-controls.png)
    sw_root = make_empty("Steering_Wheel", loc=(1.315, 0.330, 0.960), col=col)
    sw_root.rotation_euler = Euler((0.0, math.radians(-22), 0.0), "XYZ")
    # Squircle flat-bottom steering rim
    rim_pts = []
    n_rim = 36
    for i in range(n_rim):
        ang = 2.0 * math.pi * i / n_rim
        ca, sa = math.cos(ang), math.sin(ang)
        # Superellipse squircle shape matching 03-Cabin.png
        sy = math.copysign(math.pow(abs(ca), 0.68), ca) * 0.160
        sz = math.copysign(math.pow(abs(sa), 0.68), sa) * 0.132
        rim_pts.append((0.0, sy, sz))
    add_tube_along_points("SW_Rim", rim_pts, radius=0.017, mat=fabric, col=col, parent=sw_root, segs=10, closed=True)
    # Padded airbag hub & metallic spoke bezel
    add_box("SW_Hub", (0.010, 0.0, 0.0), (0.052, 0.128, 0.095), fabric, col, parent=sw_root, bevel=0.022)
    add_box("SW_Spoke_Bar", (0.018, 0.0, 0.0), (0.026, 0.285, 0.044), trim_s, col, parent=sw_root, bevel=0.008)
    # Thumb rocker switch on left spoke (adaptive drive control!)
    add_box("SW_Thumb_Rocker", (0.002, 0.100, 0.0), (0.018, 0.036, 0.016), trim_d, col, parent=sw_root, bevel=0.004)
    # Brushed-silver adaptive hand brake paddle mounted behind the left spoke
    add_box(
        "SW_HandBrake_Paddle",
        (0.046, 0.088, 0.028),
        (0.010, 0.034, 0.145),
        trim_s,
        col,
        parent=sw_root,
        bevel=0.004,
        rot=(math.radians(6), 0.0, 0.0),
    )


def parse_cameras_yaml(path: Path) -> tuple[dict, dict]:
    """Minimal dependency-free YAML reader for configs/cameras_e11.yaml (no PyYAML required in Blender)."""
    cameras = {}
    radars = {}
    if not path.exists():
        return cameras, radars
    text = path.read_text(encoding="utf-8")
    section = None
    cur_cam = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line:
            continue
        if line.startswith("cameras:"):
            section = "cameras"
            continue
        elif line.startswith("radars:"):
            section = "radars"
            continue
        elif line.startswith("bandwidth_study:") or line.startswith("coordinate_bridge:"):
            section = None
            continue

        if section == "cameras":
            m_key = re.match(r"^\s{2}(C\d+_\w+):\s*$", line)
            if m_key:
                cur_cam = m_key.group(1)
                cameras[cur_cam] = {}
            elif cur_cam:
                m_kv = re.match(r"^\s{4}(\w+):\s*([-\d.]+)", line)
                if m_kv:
                    cameras[cur_cam][m_kv.group(1)] = float(m_kv.group(2))
        elif section == "radars":
            m_rad = re.match(r"^\s{2}(R_\w+):\s*\{([^}]+)\}", line)
            if m_rad:
                rname = m_rad.group(1)
                body = m_rad.group(2)
                d = {}
                for k in ("x_mm", "y_mm", "z_mm"):
                    mk = re.search(rf"{k}:\s*([-\d.]+)", body)
                    if mk:
                        d[k] = float(mk.group(1))
                radars[rname] = d
    return cameras, radars


def build_sensors(mats: dict, col: bpy.types.Collection) -> None:
    """C1-C7 camera housings + 5 radar pucks (from configs/cameras_e11.yaml) + IMU/GNSS puck."""
    cameras, radars = parse_cameras_yaml(CONFIG_CAMERAS)
    housing_mat = mats["Dark_Anodized"]
    lens_mat = mats["Lens_Glass"]
    radar_mat = mats["Radar_Cover"]

    for name, c in cameras.items():
        # E13 ROS bridge (nominal coordinates preserved in extras)
        x_nom = (2095.0 - c["x_mm"]) / 1000.0
        y_nom = -c["y_mm"] / 1000.0
        z_nom = c["z_mm"] / 1000.0
        x, y, z = x_nom, y_nom, z_nom
        # Snap side cameras flush onto actual curved body skin (no floating housings)
        if name.startswith(("C3_", "C4_", "C5_", "C6_")):
            hw_skin = pod_half_width(x, z, include_arch_recess=False)
            y = math.copysign(max(0.10, min(abs(y), hw_skin + 0.004)), y_nom)
        elif name.startswith("C7_"):
            # Rear center camera flush on curved rear solar bezel
            for k in range(140):
                tx = X_TAIL + 0.70 * (k / 139.0)
                zb, zt = pod_z_bounds(tx)
                if zb <= z <= zt and pod_half_width(tx, z, include_arch_recess=False) >= 0.02:
                    x = tx - 0.006
                    break
        yaw_rad = math.radians(c.get("yaw_deg", 0.0))
        pitch_rad = math.radians(c.get("pitch_down_deg", 0.0))
        cam_root = make_empty(f"Sensor_{name}", loc=(x, y, z), col=col)
        cam_root["e11_nominal_ros_m"] = [float(x_nom), float(y_nom), float(z_nom)]
        cam_root.rotation_euler = Euler((0.0, pitch_rad, yaw_rad), "XYZ")
        # Compact anodized camera housing + glossy fisheye lens dome
        add_box(f"{name}_Housing", (-0.010, 0.0, 0.0), (0.048, 0.036, 0.032), housing_mat, col, parent=cam_root, bevel=0.006)
        add_cylinder(
            f"{name}_Lens",
            (0.016, 0.0, 0.0),
            0.011,
            0.012,
            lens_mat,
            col,
            parent=cam_root,
            segs=16,
            rot=(0.0, math.radians(90), 0.0),
        )

    for name, r in radars.items():
        x = (2095.0 - r["x_mm"]) / 1000.0
        y = -r["y_mm"] / 1000.0
        z = r["z_mm"] / 1000.0
        yaw = 0.0
        if "rear" in name:
            yaw = math.pi + (0.45 if y > 0 else -0.45)
        elif "left" in name:
            yaw = 0.45
        elif "right" in name:
            yaw = -0.45
        add_box(
            f"Sensor_{name}",
            (x, y, z),
            (0.022, 0.068, 0.056),
            radar_mat,
            col,
            bevel=0.006,
            rot=(0.0, 0.0, yaw),
        )

    # Roof/crown IMU + GNSS ceramic puck (inside/under glass top crown)
    add_cylinder("Sensor_GNSS_IMU_Puck", (0.600, 0.0, 1.605), 0.042, 0.022, mats["GNSS_Ceramic"], col, segs=24, bevel=0.004)
    add_cylinder("Sensor_GNSS_Base", (0.600, 0.0, 1.592), 0.048, 0.010, housing_mat, col, segs=24)


# ---------------------------------------------------------------------------
# Diagnostics & Export
# ---------------------------------------------------------------------------
def compute_scene_stats():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    mesh_count = 0
    total_verts = 0
    total_tris = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        mesh_count += 1
        eval_obj = obj.evaluated_get(depsgraph)
        me = eval_obj.to_mesh()
        total_verts += len(me.vertices)
        me.calc_loop_triangles()
        total_tris += len(me.loop_triangles)
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            xs.append(wc.x)
            ys.append(wc.y)
            zs.append(wc.z)
        eval_obj.to_mesh_clear()
    bbox_min = (min(xs), min(ys), min(zs))
    bbox_max = (max(xs), max(ys), max(zs))
    dims = (bbox_max[0] - bbox_min[0], bbox_max[1] - bbox_min[1], bbox_max[2] - bbox_min[2])
    return mesh_count, total_verts, total_tris, bbox_min, bbox_max, dims


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clear_scene()

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = build_materials()

    col_body = get_collection("01_Body_Exterior")
    col_wheels = get_collection("02_Wheels_Brakes")
    col_chassis = get_collection("03_Chassis_Spaceframe")
    col_susp = get_collection("04_Suspension_Steering")
    col_power = get_collection("05_Powertrain_Energy")
    col_cabin = get_collection("06_Cabin_Controls")
    col_sensors = get_collection("07_Sensors")

    build_exterior_body(mats, col_body)
    build_wheels_and_brakes(mats, col_wheels)
    build_chassis(mats, col_chassis)
    build_suspension_and_steering(mats, col_susp)
    build_powertrain_and_energy(mats, col_power)
    build_cabin_and_controls(mats, col_cabin)
    build_sensors(mats, col_sensors)

    bpy.context.view_layer.update()
    mesh_count, total_verts, total_tris, bmin, bmax, dims = compute_scene_stats()
    print("=" * 64)
    print(f"[Silver 02] Mesh parts : {mesh_count}")
    print(f"[Silver 02] Total objs : {len(bpy.data.objects)}")
    print(f"[Silver 02] Verts/Tris : {total_verts} / {total_tris}")
    print(f"[Silver 02] BBox min   : ({bmin[0]:.4f}, {bmin[1]:.4f}, {bmin[2]:.4f}) m")
    print(f"[Silver 02] BBox max   : ({bmax[0]:.4f}, {bmax[1]:.4f}, {bmax[2]:.4f}) m")
    print(f"[Silver 02] Dimensions : L={dims[0]:.4f} m  W={dims[1]:.4f} m  H={dims[2]:.4f} m")
    print(f"[Silver 02] Target A01 : L=2.5000 m  W=1.5000 m  H=1.6500 m")
    print("=" * 64)

    # Save full .blend
    blend_path = OUT_DIR / "silver02_full.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[Silver 02] Saved {blend_path} ({blend_path.stat().st_size / 1024:.1f} KB)")

    # Export compact glTF 2.0 binary (.glb), Y-up for Three.js/web viewers
    glb_path = OUT_DIR / "silver02.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_apply=False,      # keep empty pivots & hierarchy intact!
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_extras=True,      # exports door/wheel articulation custom properties!
        export_draco_mesh_compression_enable=False,
    )
    glb_mb = glb_path.stat().st_size / (1024 * 1024)
    print(f"[Silver 02] Exported {glb_path} ({glb_mb:.2f} MB)")


if __name__ == "__main__":
    main()
