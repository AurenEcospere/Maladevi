"""Stage 4 Evolution Module 04: Continuous Asynchronous Weathering, GPU Monsoon Rainfall,
Staggered Moss/Jungle Growth, Pre-Baked Gravity Falling-Stone Physics & 20th-c. Conservation.

Strict Ownership: `scripts/stage4/mod_04_ageing_rain_physics.py`
Target Runtime: Blender 5.2.1 LTS (`bpy`, `bmesh`, `mathutils`, `numpy`, Eevee GPU `BLENDER_EEVEE`)

Public Interface (called by `scripts/stage4/run_stage4_build_and_render.py` right after `mod_03`):
  `build_ageing_rain_and_deterioration_timeline(stats_out: dict) -> dict`

Timeline Ownership (Frames 1–3,600 @ 24 FPS = 150.00 s):
  - Preserves `mod_03` Phases 1–5 (Frames 1–2,160) & fixed `CAM_Stage4_Architectural_Master` untouched!
  - Phase 6 (f2161–2640): Continuous passage of time & per-stone asynchronous sandstone ageing
  - Phase 7 (f2641–3120): 3-pulse lightweight GPU monsoon rainfall, wet puddles, sky/sun mood &
                          asynchronous staggered moss/vine/jungle/tree emergence
  - Phase 8 (f3121–3480, overlapping f2960–3345): Pre-baked deterministic Newtonian gravity/bounce
                          stone collapses (Wave 1 v704, Wave 2 Mandapa/Porch, Wave 3 Shikhara/Sukanasa),
                          solid breach core exposure, jungle clearance & 1934–2026 conservation install
  - Phase 9 (f3481–3600): Rock-steady Present-Day Temple (2026) final 5-second hold

Hard Invariants:
  - ZERO abrupt whole-model swaps, ZERO geometry teleportation, ZERO sudden moss/texture snaps.
  - All `hide_viewport`/`hide_render` flips use CONSTANT interpolation and occur ONLY while `scale <= 0.0001`.
  - Blender 5.2 slotted-action safe F-curve accessor (`action.layers -> strip -> channelbags -> fcurves`).
  - Zero `mod_03` animation_data cleared on `10_ERA_COMPLETE_ONLY` (uses pivot-compensated world-CoM tumble!).
  - Persists deterministic simulation data to:
      `simulations/ageing/weathering_curves.json`
      `simulations/stone_deterioration/collapse_trajectories.json`
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

try:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix, Vector
except ImportError:  # Allows pure-Python syntax & physics unit checks outside Blender
    bpy = None  # type: ignore[assignment]
    bmesh = None  # type: ignore[assignment]
    Euler = Matrix = Vector = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Workspace Paths & Shared Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
SIM_AGEING_DIR = REPO_ROOT / "simulations" / "ageing"
SIM_DETER_DIR = REPO_ROOT / "simulations" / "stone_deterioration"
WEATHERING_CURVES_JSON = SIM_AGEING_DIR / "weathering_curves.json"
COLLAPSE_TRAJ_JSON = SIM_DETER_DIR / "collapse_trajectories.json"

# Canonical Era Collections (from mod_01 / mod_02)
COL_COMPLETE_ONLY = "10_ERA_COMPLETE_ONLY"
COL_JUNGLE_DESTROYED = "11_ERA_JUNGLE_DESTROYED"
COL_DAMAGE_CORE = "11_12_DAMAGE_CORE_EXPOSED"
COL_PRESENT_2026 = "12_ERA_PRESENT_2026"
COL_ENV_SHARED = "13_ENV_SHARED_SITE"
COL_MIRRORED_NORTH = "09_OPTIONAL_MIRRORED_NORTH"
COL_OLD_VEG = "05_ESTIMATED_VEGETATION"

# New Stage 4 Lightweight Effect & Physics Collections
COL_STAGE4_RAINFALL = "15_STAGE4_RAINFALL"
COL_STAGE4_FALLING = "15_STAGE4_FALLING_FRAGMENTS"

# Shared Multi-Era PBR Sandstone Node Group & Value Node Names
NG_SANDSTONE_NAME = "NG_Maladevi_MultiEra_Sandstone"
VAL_WEATHERING = "MALADEVI_U_WEATHERING"
VAL_MOSS = "MALADEVI_U_MOSS"
VAL_LICHEN = "MALADEVI_U_LICHEN"
VAL_WETNESS = "MALADEVI_U_WETNESS"

FPS = 24
FRAME_START = 1
FRAME_END = 3600
TINY_SCALE = 0.0001

# 3 Monsoon Shower Windows (Phase 7: f2641–3120)
MONSOON_SHOWERS: tuple[tuple[int, int, float], ...] = (
    (2655, 2795, 0.50),  # Shower 1: onset heavy monsoon
    (2840, 2975, 0.56),  # Shower 2: peak monsoon downpour
    (3015, 3120, 0.52),  # Shower 3: late monsoon storm into early collapse
)

# Exact Weathering/Moss/Lichen/Wetness Keyframe Curves (f1..3600)
WEATHERING_CURVES: dict[str, list[tuple[int, float]]] = {
    VAL_WEATHERING: [
        (1, 0.00), (2160, 0.00), (2320, 0.16), (2480, 0.36), (2640, 0.52),
        (2800, 0.68), (2960, 0.82), (3120, 0.92), (3340, 0.90), (3480, 0.82), (3600, 0.82),
    ],
    VAL_LICHEN: [
        (1, 0.00), (2160, 0.00), (2340, 0.10), (2500, 0.26), (2640, 0.40),
        (2820, 0.60), (2980, 0.74), (3120, 0.82), (3340, 0.85), (3480, 0.84), (3600, 0.84),
    ],
    VAL_MOSS: [
        (1, 0.00), (2160, 0.00), (2360, 0.05), (2520, 0.14), (2640, 0.22),
        (2780, 0.48), (2940, 0.74), (3120, 0.90), (3340, 0.88), (3480, 0.58), (3600, 0.58),
    ],
    VAL_WETNESS: [
        (1, 0.00), (2160, 0.00), (2635, 0.05),
        # Pulse 1 (Shower 1: f2655-2795)
        (2690, 0.80), (2770, 0.78), (2820, 0.18),
        # Pulse 2 (Shower 2: f2840-2975)
        (2875, 0.88), (2950, 0.85), (2995, 0.22),
        # Pulse 3 (Shower 3: f3015-3120)
        (3050, 0.82), (3105, 0.78), (3160, 0.18),
        # Late deterioration & 2026 hold
        (3360, 0.18), (3480, 0.15), (3600, 0.15),
    ],
}


# ---------------------------------------------------------------------------
# Pure-Python Deterministic Physics & Surface Collision Engine
# ---------------------------------------------------------------------------

def deterministic_u01(key: str, salt: int = 2026) -> float:
    """Stable pseudo-random float in [0, 1) independent of Python hash randomization."""
    h = hashlib.sha256(f"{salt}:{key}".encode("utf-8")).digest()
    val = int.from_bytes(h[:8], "little")
    return (val % 10_000_000) / 10_000_000.0


def smoothstep(t: float) -> float:
    x = max(0.0, min(1.0, float(t)))
    return x * x * (3.0 - 2.0 * x)


def landing_surface_z(x: float, y: float, inside_hall: bool = False) -> float:
    """Estimate exact physical landing elevation Z (Blender meters) at world (x, y).

    Matches mod_01's raised plinth apron (Z=0.14), L-shaped terrace paving (Z=0.05),
    hall interior floor (Z=1.28), two-tier battered retaining bastion, and hillside slope.
    """
    if inside_hall and (-1.2 <= x <= 7.8) and (-3.8 <= y <= 3.8):
        return 1.28

    # Raised 1-step plinth apron immediately surrounding temple base
    if (-10.6 <= x <= 9.2) and (-6.9 <= y <= 5.5):
        if (-9.6 <= x <= 8.2) and (-5.6 <= y <= 4.6):
            # Inside plinth/roof projection: either lands on hall floor or porch/apron
            return 1.28 if x < 7.8 else 0.14
        return 0.14

    # L-shaped paved terrace & East forecourt (Z = 0.05)
    if (-10.5 <= x <= 18.0) and (-8.8 <= y <= 5.2):
        # Account for SE chamfer corner (11.6,-8.9) -> (14.2,-5.5) -> (18.2,-4.2)
        if x > 11.6 and y < -5.5:
            chamfer_y = -8.9 + (x - 11.6) * (3.4 / 2.6)
            if y >= chamfer_y:
                return 0.05
        elif x > 14.2 and y < -4.2:
            chamfer_y = -5.5 + (x - 14.2) * (1.3 / 4.0)
            if y >= chamfer_y:
                return 0.05
        else:
            return 0.05

    # NW rear stepped natural rock ledge (DJI_0030)
    if (-15.0 <= x < -9.5) and (-2.0 <= y <= 6.5):
        return 0.35 + max(0.0, y - 0.5) * 0.22 + max(0.0, -10.0 - x) * 0.18

    # Upper bastion ledge / lower bastion talus shelf on South & SW
    if (-14.5 <= x <= 15.0) and (-13.5 <= y < -8.6):
        dist_south = -8.6 - y
        if dist_south < 1.8:
            return max(-5.6, -0.4 - dist_south * 2.8)
        return max(-9.2, -5.2 - (dist_south - 1.8) * 1.15)

    # East downhill hillside slope beyond terrace parapet (X > 18)
    if x > 18.0:
        return max(-14.0, -0.3 - (x - 18.0) * 0.52)

    # Default downhill valley / slope fallback
    return max(-12.0, -0.4 - max(0.0, -y - 8.5) * 0.85)


def simulate_falling_block_trajectory(
    start_pos: tuple[float, float, float],
    init_vel: tuple[float, float, float],
    init_rot: tuple[float, float, float],
    init_ang_vel: tuple[float, float, float],
    half_height: float,
    start_frame: int,
    restitution: float = 0.26,
    friction: float = 0.58,
    inside_hall: bool = False,
    creep_frames: int = 8,
    creep_vec: tuple[float, float, float] = (0.0, 0.0, 0.0),
    max_sim_frames: int = 120,
) -> list[dict[str, Any]]:
    """Deterministic 24 FPS Newtonian gravity + multi-bounce + tumble + settle trajectory.

    Returns a list of per-frame samples:
      {"frame": int, "pos": [x,y,z], "rot": [rx,ry,rz]}
    """
    dt = 1.0 / float(FPS)
    g = 9.81
    samples: list[dict[str, Any]] = []

    px, py, pz = float(start_pos[0]), float(start_pos[1]), float(start_pos[2])
    rx, ry, rz = float(init_rot[0]), float(init_rot[1]), float(init_rot[2])

    # Pre-detachment creep phase (stone shifts outward & tilts subtly before tipping over edge)
    cx, cy, cz = float(creep_vec[0]), float(creep_vec[1]), float(creep_vec[2])
    tilt_sign_x = 1.0 if cy < 0 else (-1.0 if cy > 0 else 0.3)
    tilt_sign_y = -1.0 if cx < 0 else (1.0 if cx > 0 else 0.3)
    for k in range(creep_frames):
        u = smoothstep(k / max(1, creep_frames))
        samples.append({
            "frame": start_frame + k,
            "pos": [round(px + cx * u, 4), round(py + cy * u, 4), round(pz + cz * u, 4)],
            "rot": [round(rx + 0.09 * u * tilt_sign_x, 4), round(ry + 0.09 * u * tilt_sign_y, 4), round(rz, 4)],
        })

    # Active ballistic fall & multi-bounce integration
    px += cx
    py += cy
    pz += cz
    rx += 0.09 * tilt_sign_x
    ry += 0.09 * tilt_sign_y
    vx, vy, vz = float(init_vel[0]), float(init_vel[1]), float(init_vel[2])
    wx, wy, wz = float(init_ang_vel[0]), float(init_ang_vel[1]), float(init_ang_vel[2])

    settled_frames = 0
    for step in range(max_sim_frames):
        f_cur = start_frame + creep_frames + step
        vz -= g * dt
        # Mild air drag
        vx *= 0.996
        vy *= 0.996
        px += vx * dt
        py += vy * dt
        pz += vz * dt
        rx += wx * dt
        ry += wy * dt
        rz += wz * dt

        z_floor = landing_surface_z(px, py, inside_hall=inside_hall) + max(0.06, float(half_height))
        if pz <= z_floor:
            pz = z_floor
            if vz < -0.55:
                vz = -vz * restitution
                vx *= friction
                vy *= friction
                wx *= 0.52
                wy *= 0.52
                wz *= 0.55
                # Add slight kick to angular velocity from surface impact
                wx += vy * 0.25
                wy -= vx * 0.25
            else:
                vz = 0.0
                vx *= 0.45
                vy *= 0.45
                wx *= 0.35
                wy *= 0.35
                wz *= 0.35
                # Gently settle pitch/roll toward nearest flat resting face (multiple of pi/2)
                target_rx = round(rx / (math.pi * 0.5)) * (math.pi * 0.5)
                target_ry = round(ry / (math.pi * 0.5)) * (math.pi * 0.5)
                rx += (target_rx - rx) * 0.32
                ry += (target_ry - ry) * 0.32

        samples.append({
            "frame": f_cur,
            "pos": [round(px, 4), round(py, 4), round(pz, 4)],
            "rot": [round(rx, 4), round(ry, 4), round(rz, 4)],
        })

        speed = math.sqrt(vx * vx + vy * vy + vz * vz)
        ang_speed = math.sqrt(wx * wx + wy * wy + wz * wz)
        if pz <= z_floor + 0.005 and speed < 0.05 and ang_speed < 0.08:
            settled_frames += 1
            if settled_frames >= 4:
                break
        else:
            settled_frames = 0

    return samples


# ---------------------------------------------------------------------------
# Blender 5.2 Slotted-Action Safe Animation Helpers
# ---------------------------------------------------------------------------

def _iter_action_fcurves(anim_data: Any) -> list[Any]:
    """Return all FCurves from an AnimData datablock safely in both Blender 5.x (slotted) and 4.x."""
    if anim_data is None or anim_data.action is None:
        return []
    act = anim_data.action
    out: list[Any] = []
    # Blender 4.4 / 5.0 / 5.2 Slotted Actions API
    if hasattr(act, "layers"):
        slot = getattr(anim_data, "action_slot", None)
        for layer in act.layers:
            for strip in getattr(layer, "strips", []):
                for cb in getattr(strip, "channelbags", []):
                    if slot is not None and getattr(cb, "slot", None) not in (None, slot):
                        continue
                    out.extend(list(getattr(cb, "fcurves", [])))
        if out:
            return out
    # Legacy fallback
    if hasattr(act, "fcurves"):
        out.extend(list(act.fcurves))
    return out


def _set_fcurve_interp(
    anim_data: Any,
    data_path_filter: str | tuple[str, ...],
    frame_min: float = -1e9,
    frame_max: float = 1e9,
    interpolation: str = "BEZIER",
    handle_type: str | None = "AUTO_CLAMPED",
) -> None:
    """Configure keyframe interpolation & handle types safely across Blender 5.2 slotted actions."""
    filters = (data_path_filter,) if isinstance(data_path_filter, str) else data_path_filter
    for fc in _iter_action_fcurves(anim_data):
        dp = getattr(fc, "data_path", "")
        if not any(f in dp for f in filters):
            continue
        for kp in fc.keyframe_points:
            fx = float(kp.co.x)
            if frame_min <= fx <= frame_max:
                kp.interpolation = interpolation
                if interpolation == "BEZIER" and handle_type is not None:
                    kp.handle_left_type = handle_type
                    kp.handle_right_type = handle_type


def _key_hide(obj: Any, frame: int, hidden: bool) -> None:
    obj.hide_viewport = bool(hidden)
    obj.hide_render = bool(hidden)
    obj.keyframe_insert(data_path="hide_viewport", frame=int(frame))
    obj.keyframe_insert(data_path="hide_render", frame=int(frame))


def _key_scale(obj: Any, frame: int, sc: tuple[float, float, float]) -> None:
    obj.scale = Vector(sc)
    obj.keyframe_insert(data_path="scale", frame=int(frame))


def _key_loc_rot_scale(
    obj: Any,
    frame: int,
    loc: tuple[float, float, float],
    rot: tuple[float, float, float],
    sc: tuple[float, float, float],
) -> None:
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, "XYZ")
    obj.scale = Vector(sc)
    obj.keyframe_insert(data_path="location", frame=int(frame))
    obj.keyframe_insert(data_path="rotation_euler", frame=int(frame))
    obj.keyframe_insert(data_path="scale", frame=int(frame))


def _get_or_create_collection(name: str) -> Any:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    col.hide_viewport = False
    col.hide_render = False
    return col


def _include_collections_in_view_layer(layer_col: Any, names: set[str]) -> None:
    if layer_col.collection.name in names:
        layer_col.exclude = False
    for ch in layer_col.children:
        _include_collections_in_view_layer(ch, names)


def _object_world_bbox_and_center(obj: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mat = np.array(obj.matrix_world, dtype=np.float64)
    corners = np.array([list(c) for c in obj.bound_box], dtype=np.float64)
    w = corners @ mat[:3, :3].T + mat[:3, 3]
    bmin = w.min(axis=0)
    bmax = w.max(axis=0)
    return bmin, bmax, 0.5 * (bmin + bmax)


def _recenter_origin_in_place(obj: Any, pivot_mode: str = "bottom") -> bool:
    """Shift single-user un-animated object origin to its world bbox bottom-center or center without moving verts.

    Guarantees scaling 0.0001 -> 1.0 grows objects cleanly in place instead of flying from world (0,0,0)!
    """
    if obj.type != "MESH" or obj.data is None or obj.data.users != 1 or len(obj.data.vertices) == 0:
        return False
    if obj.animation_data is not None:
        return False
    me = obj.data
    nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)

    lmin = co.min(axis=0)
    lmax = co.max(axis=0)
    if pivot_mode == "bottom":
        pivot_local = np.array([0.5 * (lmin[0] + lmax[0]), 0.5 * (lmin[1] + lmax[1]), lmin[2]], dtype=np.float64)
    else:
        pivot_local = 0.5 * (lmin + lmax).astype(np.float64)

    if float(np.linalg.norm(pivot_local)) < 0.05:
        return False

    co_shifted = (co - pivot_local.astype(np.float32)).astype(np.float32)
    me.vertices.foreach_set("co", np.ascontiguousarray(co_shifted).ravel())
    me.update()

    # Compensate obj.location in world/parent space
    mat_w = obj.matrix_world.copy()
    delta_world = mat_w.to_3x3() @ Vector(pivot_local.tolist())
    obj.location = obj.location + delta_world
    return True


def _animate_emerge_and_optionally_retire(
    obj: Any,
    t_start: int,
    t_end: int,
    rest_scale: tuple[float, float, float],
    t_retire_start: int | None = None,
    t_retire_end: int | None = None,
    seat_dz: float = 0.0,
    rest_loc: tuple[float, float, float] | None = None,
) -> None:
    """Smoothly emerge an object from scale=0.0001 -> rest_scale (with optional seating drop & retirement).

    Guarantees CONSTANT hide_viewport/hide_render flips strictly while scale == 0.0001!
    """
    tiny = (TINY_SCALE, TINY_SCALE, TINY_SCALE)
    if obj.animation_data is not None:
        obj.animation_data_clear()

    # Hidden at frame 1 through t_start - 1
    _key_hide(obj, FRAME_START, True)
    _key_scale(obj, FRAME_START, tiny)
    if t_start > FRAME_START + 1:
        _key_hide(obj, t_start - 1, True)
        _key_scale(obj, t_start - 1, tiny)

    # Unhide at tiny scale, then grow smoothly to rest_scale
    _key_hide(obj, t_start, False)
    _key_scale(obj, t_start, tiny)
    _key_scale(obj, t_end, rest_scale)

    if abs(seat_dz) > 1e-4 and rest_loc is not None:
        lx, ly, lz = rest_loc
        obj.location = Vector((lx, ly, lz + seat_dz))
        obj.keyframe_insert(data_path="location", frame=int(t_start))
        obj.location = Vector((lx, ly, lz))
        obj.keyframe_insert(data_path="location", frame=int(t_end))
        obj.keyframe_insert(data_path="location", frame=FRAME_END)

    if t_retire_start is not None and t_retire_end is not None:
        _key_scale(obj, t_retire_start, rest_scale)
        _key_scale(obj, t_retire_end, tiny)
        _key_hide(obj, t_retire_end, False)
        _key_hide(obj, min(FRAME_END, t_retire_end + 1), True)
        _key_scale(obj, FRAME_END, tiny)
        _key_hide(obj, FRAME_END, True)
    else:
        _key_scale(obj, FRAME_END, rest_scale)
        _key_hide(obj, FRAME_END, False)

    _set_fcurve_interp(obj.animation_data, ("hide_viewport", "hide_render"), interpolation="CONSTANT")
    _set_fcurve_interp(obj.animation_data, ("scale", "location"), interpolation="BEZIER", handle_type="AUTO_CLAMPED")


# ---------------------------------------------------------------------------
# Phase 6: Asynchronous Multi-Era Sandstone Weathering Shader & Keyframes
# ---------------------------------------------------------------------------

def _add_async_phase_offset_to_sandstone_group(ng: Any) -> bool:
    """Inject lightweight per-stone + world-zone asynchronous phase offset (±0.16) into NG_Maladevi_MultiEra_Sandstone.

    Uses `u_async = clamp(u + offset * 4*u*(1-u), 0, 1)` so:
      - At u = 0.0 (f1–2160 Complete Temple): offset is strictly 0.0 (100% crisp fresh sandstone)
      - At u = 0.5 (mid-ageing/monsoon): ±0.16 stone-by-stone onset variation across blocks & zones
      - At u = 0.85–1.0: subtle realistic final patina differentiation across blocks
    """
    if ng is None:
        return False
    # Idempotency guard
    if ng.nodes.get("STAGE4_ASYNC_OFFSET") is not None:
        return True

    nodes = ng.nodes
    links = ng.links

    geom = next((n for n in nodes if n.type == "NEW_GEOMETRY"), None)
    obj_info = next((n for n in nodes if n.type == "OBJECT_INFO"), None)
    if geom is None or obj_info is None:
        return False

    # Build shared per-stone + low-freq world-zone asynchronous offset in [-0.16, +0.16]
    n_zone = nodes.new("ShaderNodeTexNoise")
    n_zone.name = "STAGE4_ASYNC_ZONE_NOISE"
    n_zone.inputs["Scale"].default_value = 0.22
    n_zone.inputs["Detail"].default_value = 3.0
    n_zone.inputs["Roughness"].default_value = 0.55
    n_zone.location = (-1380, 720)
    links.new(geom.outputs["Position"], n_zone.inputs["Vector"])

    # Combine 60% Object Info Random + 40% World Zone Noise -> [0, 1] -> [-0.16, +0.16]
    mix_src = nodes.new("ShaderNodeMix")
    mix_src.data_type = "FLOAT"
    mix_src.clamp_factor = True
    mix_src.name = "STAGE4_ASYNC_SRC_MIX"
    mix_src.inputs[0].default_value = 0.42
    mix_src.location = (-1180, 720)
    links.new(obj_info.outputs["Random"], mix_src.inputs[2])
    links.new(n_zone.outputs["Fac"], mix_src.inputs[3])

    mr_off = nodes.new("ShaderNodeMapRange")
    mr_off.name = "STAGE4_ASYNC_OFFSET"
    mr_off.clamp = True
    mr_off.inputs[1].default_value = 0.0
    mr_off.inputs[2].default_value = 1.0
    mr_off.inputs[3].default_value = -0.16
    mr_off.inputs[4].default_value = 0.16
    mr_off.location = (-980, 720)
    links.new(mix_src.outputs[0], mr_off.inputs["Value"])

    # Splice `u_async = clamp(u + offset * 4*u*(1-u), 0, 1)` downstream of weathering, moss, and lichen Value nodes
    for idx, (val_name, scale_mul) in enumerate([
        (VAL_WEATHERING, 1.00),
        (VAL_MOSS, 1.12),
        (VAL_LICHEN, 0.95),
    ]):
        vnode = nodes.get(val_name)
        if vnode is None or len(vnode.outputs) == 0:
            continue
        out_sock = vnode.outputs[0]
        existing_targets = [lk.to_socket for lk in list(out_sock.links)]
        if not existing_targets:
            continue
        for lk in list(out_sock.links):
            links.remove(lk)

        y_off = 520 - idx * 140
        # 1 - u
        n_one_minus = nodes.new("ShaderNodeMath")
        n_one_minus.operation = "SUBTRACT"
        n_one_minus.inputs[0].default_value = 1.0
        n_one_minus.location = (-1380, y_off)
        links.new(out_sock, n_one_minus.inputs[1])

        # u * (1 - u)
        n_prod = nodes.new("ShaderNodeMath")
        n_prod.operation = "MULTIPLY"
        n_prod.location = (-1220, y_off)
        links.new(out_sock, n_prod.inputs[0])
        links.new(n_one_minus.outputs[0], n_prod.inputs[1])

        # 4 * scale_mul * u * (1 - u)
        n_bell = nodes.new("ShaderNodeMath")
        n_bell.operation = "MULTIPLY"
        n_bell.inputs[1].default_value = 4.0 * scale_mul
        n_bell.location = (-1060, y_off)
        links.new(n_prod.outputs[0], n_bell.inputs[0])

        # offset * bell
        n_shift = nodes.new("ShaderNodeMath")
        n_shift.operation = "MULTIPLY"
        n_shift.location = (-900, y_off)
        links.new(mr_off.outputs["Result"], n_shift.inputs[0])
        links.new(n_bell.outputs[0], n_shift.inputs[1])

        # clamp(u + shift, 0, 1)
        n_add = nodes.new("ShaderNodeMath")
        n_add.operation = "ADD"
        n_add.use_clamp = True
        n_add.name = f"STAGE4_ASYNC_{val_name}"
        n_add.location = (-740, y_off)
        links.new(out_sock, n_add.inputs[0])
        links.new(n_shift.outputs[0], n_add.inputs[1])

        for tgt in existing_targets:
            links.new(n_add.outputs[0], tgt)

    try:
        ng.update_tag()
    except Exception:
        pass
    return True


def _keyframe_sandstone_weathering_curves(ng: Any) -> dict[str, Any]:
    """Keyframe all 4 Value nodes in NG_Maladevi_MultiEra_Sandstone across f1..3600 & export JSON."""
    if ng is None:
        raise RuntimeError(f"Missing required shader node group: {NG_SANDSTONE_NAME}")

    # Clear any stale animation on node group before keyframing cleanly
    if ng.animation_data is not None:
        ng.animation_data_clear()

    applied_counts: dict[str, int] = {}
    for val_name, pts in WEATHERING_CURVES.items():
        node = ng.nodes.get(val_name)
        if node is None:
            continue
        for f_num, val_num in pts:
            node.outputs[0].default_value = float(val_num)
            node.outputs[0].keyframe_insert(data_path="default_value", frame=int(f_num))
        applied_counts[val_name] = len(pts)

    _set_fcurve_interp(ng.animation_data, "default_value", interpolation="BEZIER", handle_type="AUTO_CLAMPED")

    # Persist deterministic weathering curves JSON
    SIM_AGEING_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "1.0",
        "fps": FPS,
        "frame_range": [FRAME_START, FRAME_END],
        "node_group": NG_SANDSTONE_NAME,
        "async_per_stone_offset_range": [-0.16, 0.16],
        "monsoon_showers": [
            {"index": i + 1, "start_frame": s, "end_frame": e, "peak_alpha": a}
            for i, (s, e, a) in enumerate(MONSOON_SHOWERS)
        ],
        "curves": {
            k: [{"frame": int(f), "value": float(v)} for f, v in pts]
            for k, pts in WEATHERING_CURVES.items()
        },
    }
    WEATHERING_CURVES_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {"keyframes_per_channel": applied_counts, "curves_json": str(WEATHERING_CURVES_JSON.relative_to(REPO_ROOT))}


# ---------------------------------------------------------------------------
# Phase 7A: Lightweight GPU Monsoon Rainfall, Wet Puddles & Sky/Sun Mood
# ---------------------------------------------------------------------------

def _build_monsoon_rainfall_and_puddles(col_rain: Any) -> dict[str, Any]:
    """Create 3 seamless periodic 3D rain-streak layers + animated courtyard wet puddles + subtle Sun/Sky mood.

    Total geometry < 10,000 tris; zero volumetrics; zero shadow casting; 100% Eevee GPU friendly!
    """
    rng = np.random.default_rng(202607)

    # Determine camera look vector (for orienting rain ribbons face-on toward CAM_Stage4_Architectural_Master)
    cam_obj = bpy.data.objects.get("CAM_Stage4_Architectural_Master") or bpy.context.scene.camera
    if cam_obj is not None:
        cam_pos = np.array([cam_obj.location.x, cam_obj.location.y, cam_obj.location.z], dtype=np.float64)
    else:
        cam_pos = np.array([36.0, -38.0, 24.0], dtype=np.float64)
    temple_ctr = np.array([1.5, -0.5, 5.5], dtype=np.float64)
    view_xy = cam_pos[:2] - temple_ctr[:2]
    vlen = float(np.linalg.norm(view_xy))
    if vlen > 1e-6:
        view_xy /= vlen
    else:
        view_xy = np.array([0.707, -0.707], dtype=np.float64)
    # Horizontal ribbon width axis perpendicular to camera ray
    side_vec = np.array([-view_xy[1], view_xy[0], 0.0], dtype=np.float64)
    # Slight monsoon wind slant along streak axis (downward -Z with subtle NE->SW wind lean)
    streak_dir = np.array([-0.14, -0.10, -1.0], dtype=np.float64)
    streak_dir /= float(np.linalg.norm(streak_dir))

    # 1. Translucent Monsoon Rain Material (driven by keyframed RAIN_ALPHA Value node)
    m_rain = bpy.data.materials.get("MAT_Stage4_Monsoon_Rain")
    if m_rain is None:
        m_rain = bpy.data.materials.new("MAT_Stage4_Monsoon_Rain")
    m_rain.use_nodes = True
    if hasattr(m_rain, "surface_render_method"):
        m_rain.surface_render_method = "BLENDED"
    if hasattr(m_rain, "show_transparent_back"):
        m_rain.show_transparent_back = False
    m_rain.use_backface_culling = False

    nt = m_rain.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (720, 0)

    uv = nt.nodes.new("ShaderNodeTexCoord")
    uv.location = (-860, 0)
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_uv.location = (-660, 0)
    nt.links.new(uv.outputs["UV"], sep_uv.inputs["Vector"])

    # Soft Gaussian-like tip/edge fade: 16 * u*(1-u) * v*(1-v)
    def _arch(sock: Any, x_loc: float, y_loc: float) -> Any:
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        sub.inputs[0].default_value = 1.0
        sub.location = (x_loc, y_loc)
        nt.links.new(sock, sub.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.location = (x_loc + 160, y_loc)
        nt.links.new(sock, mul.inputs[0])
        nt.links.new(sub.outputs[0], mul.inputs[1])
        sc = nt.nodes.new("ShaderNodeMath")
        sc.operation = "MULTIPLY"
        sc.use_clamp = True
        sc.inputs[1].default_value = 4.0
        sc.location = (x_loc + 320, y_loc)
        nt.links.new(mul.outputs[0], sc.inputs[0])
        return sc.outputs[0]

    u_fade = _arch(sep_uv.outputs["X"], -460, 120)
    v_fade = _arch(sep_uv.outputs["Y"], -460, -120)

    uv_mask = nt.nodes.new("ShaderNodeMath")
    uv_mask.operation = "MULTIPLY"
    uv_mask.use_clamp = True
    uv_mask.location = (60, 0)
    nt.links.new(u_fade, uv_mask.inputs[0])
    nt.links.new(v_fade, uv_mask.inputs[1])

    val_rain = nt.nodes.new("ShaderNodeValue")
    val_rain.name = "STAGE4_RAIN_ALPHA"
    val_rain.outputs[0].default_value = 0.0
    val_rain.location = (60, -220)

    fac_final = nt.nodes.new("ShaderNodeMath")
    fac_final.operation = "MULTIPLY"
    fac_final.use_clamp = True
    fac_final.location = (260, -60)
    nt.links.new(uv_mask.outputs[0], fac_final.inputs[0])
    nt.links.new(val_rain.outputs[0], fac_final.inputs[1])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (260, 220)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 440)
    bsdf.inputs["Base Color"].default_value = (0.78, 0.84, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.72, 0.78, 0.86, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.22

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.location = (520, 140)
    nt.links.new(fac_final.outputs[0], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # Keyframe RAIN_ALPHA across the 3 monsoon showers (strictly 0.0 outside Phase 7!)
    rain_keys: list[tuple[int, float]] = [(1, 0.0), (2645, 0.0)]
    for s_f, e_f, peak_a in MONSOON_SHOWERS:
        rain_keys.extend([
            (s_f, 0.0),
            (s_f + 22, peak_a),
            (e_f - 22, peak_a),
            (e_f, 0.0),
        ])
    rain_keys.append((FRAME_END, 0.0))
    for f_n, v_a in rain_keys:
        val_rain.outputs[0].default_value = float(v_a)
        val_rain.outputs[0].keyframe_insert(data_path="default_value", frame=int(f_n))
    _set_fcurve_interp(nt.animation_data, "default_value", interpolation="BEZIER", handle_type="AUTO_CLAMPED")

    # 2. Build 3 Staggered Seamless Periodic Rain Layers (period P = 12.0 m vertical, 1.0 m/frame drop)
    period_z = 12.0
    layer_specs = [
        # (name, n_base_streaks, x_range, y_range, z_copies, width_range, len_range, speed_m_per_f)
        ("S4_Rain_Layer_Near", 260, (10.0, 32.0), (-30.0, -6.0), (-1, 0, 1, 2), (0.014, 0.022), (1.05, 1.85), 1.00),
        ("S4_Rain_Layer_Mid", 360, (-12.0, 24.0), (-18.0, 10.0), (-1, 0, 1, 2), (0.018, 0.028), (1.25, 2.20), 1.00),
        ("S4_Rain_Layer_Far", 280, (-24.0, 18.0), (-6.0, 22.0), (-1, 0, 1, 2), (0.022, 0.034), (1.45, 2.50), 1.00),
    ]

    rain_tris = 0
    rain_objs: list[str] = []
    for l_idx, (lname, n_base, xr, yr, z_copies, wr, lr, speed) in enumerate(layer_specs):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for _ in range(n_base):
            bx = float(rng.uniform(xr[0], xr[1]))
            by = float(rng.uniform(yr[0], yr[1]))
            bz0 = float(rng.uniform(0.0, period_z))
            hw = 0.5 * float(rng.uniform(wr[0], wr[1]))
            hl = 0.5 * float(rng.uniform(lr[0], lr[1]))
            for kc in z_copies:
                ctr = np.array([bx, by, bz0 + kc * period_z], dtype=np.float64)
                p0 = ctr - side_vec * hw - streak_dir * hl
                p1 = ctr + side_vec * hw - streak_dir * hl
                p2 = ctr + side_vec * hw + streak_dir * hl
                p3 = ctr - side_vec * hw + streak_dir * hl
                verts = [bm.verts.new(Vector(pt.tolist())) for pt in (p0, p1, p2, p3)]
                try:
                    f = bm.faces.new(verts)
                    f.smooth = True
                    for lp, uvc in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                        lp[uv_layer].uv = uvc
                except ValueError:
                    pass

        me = bpy.data.meshes.new(f"{lname}_Mesh")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m_rain)
        me.update(calc_edges=True)
        obj = bpy.data.objects.new(lname, me)
        col_rain.objects.link(obj)
        if hasattr(obj, "visible_shadow"):
            obj.visible_shadow = False
        rain_tris += len(me.polygons) * 2
        rain_objs.append(lname)

        # Seamless periodic downward fall during all 3 showers + strictly hidden outside showers!
        _key_hide(obj, FRAME_START, True)
        obj.location = Vector((0.0, 0.0, 0.0))
        obj.keyframe_insert(data_path="location", frame=FRAME_START)

        period_frames = max(6, int(round(period_z / speed)))
        for s_f, e_f, _ in MONSOON_SHOWERS:
            _key_hide(obj, s_f - 1, True)
            _key_hide(obj, s_f, False)
            # Keyframe exact periodic wrap (step = -speed m/frame, wrap at period_frames with zero visual seam!)
            for f_cur in range(s_f, e_f + 1):
                phase = (f_cur + l_idx * 4) % period_frames
                dz = -phase * speed
                obj.location = Vector((0.0, 0.0, dz))
                obj.keyframe_insert(data_path="location", frame=f_cur)
            _key_hide(obj, e_f + 1, True)

        _key_hide(obj, FRAME_END, True)
        _set_fcurve_interp(obj.animation_data, ("hide_viewport", "hide_render", "location"), interpolation="CONSTANT")

    # 3. Animated Glossy Wet-Puddle Decals on East Forecourt & South Terrace
    m_pud = bpy.data.materials.get("MAT_Stage4_Wet_Puddle")
    if m_pud is None:
        m_pud = bpy.data.materials.new("MAT_Stage4_Wet_Puddle")
    m_pud.use_nodes = True
    if hasattr(m_pud, "surface_render_method"):
        m_pud.surface_render_method = "BLENDED"
    nt_p = m_pud.node_tree
    nt_p.nodes.clear()
    out_p = nt_p.nodes.new("ShaderNodeOutputMaterial")
    out_p.location = (740, 0)

    uv_p = nt_p.nodes.new("ShaderNodeTexCoord")
    uv_p.location = (-860, 0)
    # Radial distance from UV center (0.5, 0.5) perturbed by organic noise for irregular water puddles
    vec_sub = nt_p.nodes.new("ShaderNodeVectorMath")
    vec_sub.operation = "DISTANCE"
    vec_sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    vec_sub.location = (-620, 120)
    nt_p.links.new(uv_p.outputs["UV"], vec_sub.inputs[0])

    n_pud = nt_p.nodes.new("ShaderNodeTexNoise")
    n_pud.inputs["Scale"].default_value = 3.8
    n_pud.inputs["Detail"].default_value = 5.0
    n_pud.location = (-620, -140)
    nt_p.links.new(uv_p.outputs["Object"], n_pud.inputs["Vector"])

    n_shift = nt_p.nodes.new("ShaderNodeMapRange")
    n_shift.inputs[1].default_value = 0.0
    n_shift.inputs[2].default_value = 1.0
    n_shift.inputs[3].default_value = -0.14
    n_shift.inputs[4].default_value = 0.14
    n_shift.location = (-400, -140)
    nt_p.links.new(n_pud.outputs["Fac"], n_shift.inputs["Value"])

    r_pert = nt_p.nodes.new("ShaderNodeMath")
    r_pert.operation = "ADD"
    r_pert.location = (-200, 60)
    nt_p.links.new(vec_sub.outputs["Value"], r_pert.inputs[0])
    nt_p.links.new(n_shift.outputs["Result"], r_pert.inputs[1])

    edge_mr = nt_p.nodes.new("ShaderNodeMapRange")
    edge_mr.clamp = True
    edge_mr.inputs[1].default_value = 0.24
    edge_mr.inputs[2].default_value = 0.46
    edge_mr.inputs[3].default_value = 1.0
    edge_mr.inputs[4].default_value = 0.0
    edge_mr.location = (0, 60)
    nt_p.links.new(r_pert.outputs[0], edge_mr.inputs["Value"])

    val_pud = nt_p.nodes.new("ShaderNodeValue")
    val_pud.name = "STAGE4_PUDDLE_ALPHA"
    val_pud.outputs[0].default_value = 0.0
    val_pud.location = (0, -180)

    pud_fac = nt_p.nodes.new("ShaderNodeMath")
    pud_fac.operation = "MULTIPLY"
    pud_fac.use_clamp = True
    pud_fac.location = (220, -20)
    nt_p.links.new(edge_mr.outputs["Result"], pud_fac.inputs[0])
    nt_p.links.new(val_pud.outputs[0], pud_fac.inputs[1])

    tr_p = nt_p.nodes.new("ShaderNodeBsdfTransparent")
    tr_p.location = (240, 220)
    bsdf_p = nt_p.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_p.location = (240, 440)
    bsdf_p.inputs["Base Color"].default_value = (0.09, 0.085, 0.075, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.06
    if "Specular IOR Level" in bsdf_p.inputs:
        bsdf_p.inputs["Specular IOR Level"].default_value = 0.85
    if "Coat Weight" in bsdf_p.inputs:
        bsdf_p.inputs["Coat Weight"].default_value = 1.0

    mix_p = nt_p.nodes.new("ShaderNodeMixShader")
    mix_p.location = (520, 140)
    nt_p.links.new(pud_fac.outputs[0], mix_p.inputs["Fac"])
    nt_p.links.new(tr_p.outputs["BSDF"], mix_p.inputs[1])
    nt_p.links.new(bsdf_p.outputs["BSDF"], mix_p.inputs[2])
    nt_p.links.new(mix_p.outputs["Shader"], out_p.inputs["Surface"])

    # Puddles fill slightly after shower starts and dry gradually after shower ends
    pud_keys = [
        (1, 0.0), (2665, 0.0),
        (2715, 0.58), (2795, 0.62), (2835, 0.16),
        (2885, 0.66), (2975, 0.66), (3010, 0.20),
        (3055, 0.62), (3125, 0.58), (3210, 0.0),
        (FRAME_END, 0.0),
    ]
    for f_n, v_p in pud_keys:
        val_pud.outputs[0].default_value = float(v_p)
        val_pud.outputs[0].keyframe_insert(data_path="default_value", frame=int(f_n))
    _set_fcurve_interp(nt_p.animation_data, "default_value", interpolation="BEZIER", handle_type="AUTO_CLAMPED")

    bm_p = bmesh.new()
    uv_pl = bm_p.loops.layers.uv.new("UVMap")
    puddle_spots = [
        (13.2, -1.6, 0.058, 2.2, 1.6, 0.25),
        (15.2, 1.4, 0.058, 2.0, 1.5, -0.35),
        (11.4, -5.8, 0.058, 2.4, 1.4, 0.40),
        (5.6, -7.2, 0.058, 2.6, 1.3, 0.12),
        (-2.2, -7.4, 0.058, 2.2, 1.2, -0.18),
        (3.6, -6.0, 0.146, 1.7, 0.85, 0.05),
    ]
    for px, py, pz, sx, sy, rot_z in puddle_spots:
        ca, sa = math.cos(rot_z), math.sin(rot_z)
        corners = [(-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)]
        verts = [bm_p.verts.new(Vector((px + x * ca - y * sa, py + x * sa + y * ca, pz))) for x, y in corners]
        f = bm_p.faces.new(verts)
        f.smooth = True
        for lp, uvc in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            lp[uv_pl].uv = uvc

    me_p = bpy.data.meshes.new("S4_Wet_Puddles_Mesh")
    bm_p.to_mesh(me_p)
    bm_p.free()
    me_p.materials.append(m_pud)
    me_p.update(calc_edges=True)
    obj_p = bpy.data.objects.new("S4_Monsoon_Wet_Puddles", me_p)
    col_rain.objects.link(obj_p)
    if hasattr(obj_p, "visible_shadow"):
        obj_p.visible_shadow = False
    _key_hide(obj_p, FRAME_START, True)
    _key_hide(obj_p, 2664, True)
    _key_hide(obj_p, 2665, False)
    _key_hide(obj_p, 3212, True)
    _key_hide(obj_p, FRAME_END, True)
    _set_fcurve_interp(obj_p.animation_data, ("hide_viewport", "hide_render"), interpolation="CONSTANT")

    # 4. Subtle Sun Light & World Sky Monsoon Overcast Modulation during the 3 showers
    sun_modulated = None
    sun_objs = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data is not None and o.data.type == "SUN"]
    if sun_objs:
        sun_data = sun_objs[0].data
        base_e = float(sun_data.energy) if sun_data.energy > 0.5 else 4.8
        dip_e = round(base_e * 0.60, 3)
        if sun_data.animation_data is not None:
            sun_data.animation_data_clear()
        sun_keys = [(1, base_e), (2640, base_e)]
        for s_f, e_f, _ in MONSOON_SHOWERS:
            sun_keys.extend([(s_f - 10, base_e), (s_f + 24, dip_e), (e_f - 20, dip_e), (e_f + 18, base_e)])
        sun_keys.append((FRAME_END, base_e))
        for f_n, e_val in sun_keys:
            sun_data.energy = float(e_val)
            sun_data.keyframe_insert(data_path="energy", frame=int(f_n))
        _set_fcurve_interp(sun_data.animation_data, "energy", interpolation="BEZIER", handle_type="AUTO_CLAMPED")
        sun_modulated = {"object": sun_objs[0].name, "base_energy": base_e, "rain_energy": dip_e}

    world_modulated = False
    world = bpy.context.scene.world
    if world is not None and world.use_nodes and world.node_tree is not None:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None and len(bg.inputs) >= 2:
            base_str = float(bg.inputs[1].default_value)
            rain_str = max(0.35, base_str * 0.72)
            base_col = tuple(float(c) for c in bg.inputs[0].default_value)
            rain_col = (base_col[0] * 0.74, base_col[1] * 0.80, min(1.0, base_col[2] * 0.88), 1.0)
            # Only animate Color if unlinked
            color_unlinked = not bg.inputs[0].is_linked
            str_unlinked = not bg.inputs[1].is_linked
            w_keys = [(1, False), (2640, False)]
            for s_f, e_f, _ in MONSOON_SHOWERS:
                w_keys.extend([(s_f - 10, False), (s_f + 24, True), (e_f - 20, True), (e_f + 18, False)])
            w_keys.append((FRAME_END, False))
            for f_n, is_rain in w_keys:
                if str_unlinked:
                    bg.inputs[1].default_value = rain_str if is_rain else base_str
                    bg.inputs[1].keyframe_insert(data_path="default_value", frame=int(f_n))
                if color_unlinked:
                    bg.inputs[0].default_value = rain_col if is_rain else base_col
                    bg.inputs[0].keyframe_insert(data_path="default_value", frame=int(f_n))
            _set_fcurve_interp(world.node_tree.animation_data, "default_value", interpolation="BEZIER", handle_type="AUTO_CLAMPED")
            world_modulated = color_unlinked or str_unlinked

    return {
        "rain_layers": rain_objs,
        "rain_total_tris": rain_tris,
        "puddles_count": len(puddle_spots),
        "sun_modulated": sun_modulated,
        "world_modulated": world_modulated,
    }


# ---------------------------------------------------------------------------
# Phase 7B & 8C: Spatial Splitting of Breach Core + Asynchronous Jungle/Rubble
# ---------------------------------------------------------------------------

def _split_damage_core_by_wave_zone(col_damage: Any) -> dict[str, list[Any]]:
    """Split monolithic M02_Core_Shikhara_Mandapa_DryStone & M02_Core_Breach_Inner_Backings by collapse wave zone.

    Allows Wave 2 (Mandapa/Porch) and Wave 3 (Shikhara/Sukanasa) cores to reveal strictly as
    their matching outer masonry separates — zero premature pop-in, zero empty hollow shells!
    """
    zones: dict[str, list[Any]] = {"v704": [], "mandapa_porch": [], "shikhara": [], "crevice_flora": []}

    for obj in list(col_damage.objects):
        if obj.type != "MESH":
            continue
        nm = obj.name
        if "V704" in nm:
            zones["v704"].append(obj)
        elif "Crevice" in nm or "present-crevice-flora" in nm:
            zones["crevice_flora"].append(obj)
        elif "Tumbled_Lintels" in nm:
            zones["mandapa_porch"].append(obj)
        elif nm in ("M02_Core_Shikhara_Mandapa_DryStone", "M02_Core_Breach_Inner_Backings"):
            # Split polygons into X >= -0.75 (mandapa/porch) vs X < -0.75 (shikhara breaches)
            me = obj.data
            n_polys = len(me.polygons)
            if n_polys == 0:
                continue
            cents = np.empty(n_polys * 3, dtype=np.float32)
            me.polygons.foreach_get("center", cents)
            cents = cents.reshape(n_polys, 3)
            mw = np.array(obj.matrix_world, dtype=np.float64)
            w_cents = cents @ mw[:3, :3].T.astype(np.float32) + mw[:3, 3].astype(np.float32)

            mand_mask = w_cents[:, 0] >= -0.75
            n_mand = int(np.count_nonzero(mand_mask))
            if 0 < n_mand < n_polys:
                # Duplicate for shikhara vs mandapa using bmesh
                sh_me = me.copy()
                sh_me.name = f"{nm}_Shikhara_Mesh"
                bm_m = bmesh.new()
                bm_m.from_mesh(me)
                bm_m.faces.ensure_lookup_table()
                del_m = [bm_m.faces[int(i)] for i in np.flatnonzero(~mand_mask)]
                if del_m:
                    bmesh.ops.delete(bm_m, geom=del_m, context="FACES")
                    lv = [v for v in bm_m.verts if not v.link_faces]
                    if lv:
                        bmesh.ops.delete(bm_m, geom=lv, context="VERTS")
                bm_m.to_mesh(me)
                bm_m.free()
                me.update(calc_edges=True)

                bm_s = bmesh.new()
                bm_s.from_mesh(sh_me)
                bm_s.faces.ensure_lookup_table()
                del_s = [bm_s.faces[int(i)] for i in np.flatnonzero(mand_mask)]
                if del_s:
                    bmesh.ops.delete(bm_s, geom=del_s, context="FACES")
                    lv = [v for v in bm_s.verts if not v.link_faces]
                    if lv:
                        bmesh.ops.delete(bm_s, geom=lv, context="VERTS")
                bm_s.to_mesh(sh_me)
                bm_s.free()
                sh_me.update(calc_edges=True)

                sh_obj = bpy.data.objects.new(f"{nm}_Shikhara", sh_me)
                sh_obj.matrix_world = obj.matrix_world.copy()
                col_damage.objects.link(sh_obj)
                zones["mandapa_porch"].append(obj)
                zones["shikhara"].append(sh_obj)
            elif n_mand == n_polys:
                zones["mandapa_porch"].append(obj)
            else:
                zones["shikhara"].append(obj)
        else:
            zones["shikhara"].append(obj)

    return zones


def _split_mesh_object_by_region(
    obj: Any,
    col: Any,
    region_fn: Any,
    prefix: str,
) -> list[Any]:
    """Split a single-user multi-part mesh object cleanly into spatial sub-objects so each scales in place."""
    if obj.type != "MESH" or obj.data is None or obj.data.users != 1:
        return [obj]
    me = obj.data
    n_polys = len(me.polygons)
    if n_polys == 0:
        return [obj]
    cents = np.empty(n_polys * 3, dtype=np.float32)
    me.polygons.foreach_get("center", cents)
    cents = cents.reshape(n_polys, 3)
    mw = np.array(obj.matrix_world, dtype=np.float64)
    w_cents = cents @ mw[:3, :3].T.astype(np.float32) + mw[:3, 3].astype(np.float32)

    buckets: dict[str, list[int]] = {}
    for i in range(n_polys):
        rk = str(region_fn(float(w_cents[i, 0]), float(w_cents[i, 1]), float(w_cents[i, 2])))
        buckets.setdefault(rk, []).append(i)
    if len(buckets) <= 1:
        return [obj]

    created: list[Any] = []
    for rk, keep_indices in buckets.items():
        keep_set = set(keep_indices)
        sub_me = me.copy()
        sub_me.name = f"{prefix}_{rk}_Mesh"
        bm = bmesh.new()
        bm.from_mesh(sub_me)
        bm.faces.ensure_lookup_table()
        del_faces = [bm.faces[i] for i in range(len(bm.faces)) if i not in keep_set]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
            lv = [v for v in bm.verts if not v.link_faces]
            if lv:
                bmesh.ops.delete(bm, geom=lv, context="VERTS")
        bm.to_mesh(sub_me)
        bm.free()
        sub_me.update(calc_edges=True)
        sub_obj = bpy.data.objects.new(f"{prefix}_{rk}", sub_me)
        sub_obj.matrix_world = obj.matrix_world.copy()
        col.objects.link(sub_obj)
        created.append(sub_obj)

    bpy.data.objects.remove(obj, do_unlink=True)
    return created


def _animate_jungle_and_crevice_vegetation(
    col_jungle: Any,
    crevice_objs: list[Any],
) -> dict[str, Any]:
    """Animate asynchronous staggered botanical growth (f2560–3080) & 20th-c. clearance (f3345–3425).

    Splits sprawling single-user vine/root/scrub meshes into 4 spatial quadrants first so roots and vines
    creep organically across the monument from damp NW/West -> SW -> SE -> East without scaling from (0,0,0).
    Returns temporary jungle rubble objects separately so Phase 8 animates them synchronized to rockfall impacts!
    """
    veg_animated = 0
    rubble_objs: list[Any] = []

    def _quadrant_key(x: float, y: float, _z: float) -> str:
        if x < -2.0 and y >= -1.0:
            return "NW_West"
        if x < -2.0 and y < -1.0:
            return "SW_Bastion"
        if x >= -2.0 and y < 0.0:
            return "SE_South"
        return "NE_East"

    # Pre-split sprawling custom hero vine/root/scrub meshes into 4 local quadrants
    sprawling_names = (
        "M02_Jungle_Hero_Ficus_Roots",
        "M02_Jungle_Hero_Vine_Curtains",
        "M02_Jungle_Vines_TimelineV2",
        "M02_Jungle_Scrub_Sprays",
    )
    for obj in list(col_jungle.objects):
        if obj.name in sprawling_names:
            _split_mesh_object_by_region(obj, col_jungle, _quadrant_key, prefix=f"S4_{obj.name}")

    def _veg_sync_key(name: str) -> str:
        # Pair M02_Veg_<species>_bark_<idx> and M02_Veg_<species>_foliage_<idx> identically!
        return name.replace("_foliage_", "_PAIR_").replace("_bark_", "_PAIR_")

    for obj in list(col_jungle.objects):
        if obj.type != "MESH":
            continue
        nm = obj.name
        if any(tok in nm for tok in ("Rubble", "Debris")):
            rubble_objs.append(obj)
            continue

        # Recenter single-user custom vine/root/scrub meshes to their bottom-center so they sprout organically
        if obj.data is not None and obj.data.users == 1:
            _recenter_origin_in_place(obj, pivot_mode="bottom")

        _, _, ctr = _object_world_bbox_and_center(obj)
        is_foliage = "_foliage_" in nm
        sync_k = _veg_sync_key(nm)
        u_rand = deterministic_u01(sync_k, salt=2026)

        # Ecologically plausible staggered onset:
        # 1. Moisture-exposed North/West crevices, vines & grass sprout earliest (f2560–2740)
        # 2. Mid-terrace scrub, hanging vines & hero roots follow (f2680–2870)
        # 3. Terrace saplings & dense hillside expansion trees emerge latest (f2780–2935)
        if "vines" in nm.lower() or "grass" in nm.lower() or "roots" in nm.lower():
            base_onset = 2560 + int(u_rand * 170)
            if ctr[1] > 0.0 or ctr[0] < -4.0:
                base_onset = max(2555, base_onset - 25)
            dur = 95 + int(deterministic_u01(sync_k, salt=3001) * 50)
            clear_start = 3365 + int(u_rand * 25)
            clear_dur = 34
        elif "sapling" in nm.lower() or any(sp in nm.lower() for sp in ("neem", "palash", "teak")):
            base_onset = 2780 + int(u_rand * 150)
            dur = 115 + int(deterministic_u01(sync_k, salt=3002) * 45)
            clear_start = 3350 + int(u_rand * 35)
            clear_dur = 38
        else:
            # Scrub & leaf sprays
            base_onset = 2665 + int(u_rand * 185)
            dur = 100 + int(deterministic_u01(sync_k, salt=3003) * 50)
            clear_start = 3345 + int(u_rand * 35)
            clear_dur = 35

        if is_foliage:
            base_onset += 10  # Leaf canopy lags 10 frames behind woody trunk/stem sprout

        t_start = min(2960, max(2555, base_onset))
        t_end = min(3090, t_start + dur)
        t_c0 = min(3395, clear_start)
        t_c1 = min(3430, t_c0 + clear_dur)

        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        _animate_emerge_and_optionally_retire(
            obj, t_start, t_end, rest_sc, t_retire_start=t_c0, t_retire_end=t_c1
        )
        veg_animated += 1

    # Persistent crevice flora in 11_12_DAMAGE_CORE_EXPOSED: sprouts asynchronously in Phase 7 & STAYS through 2026!
    for obj in crevice_objs:
        u_r = deterministic_u01(obj.name, salt=4026)
        t_s = 2680 + int(u_r * 240)
        t_e = min(3080, t_s + 100 + int(u_r * 45))
        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        _animate_emerge_and_optionally_retire(obj, t_s, t_e, rest_sc)
        veg_animated += 1

    return {"vegetation_objects_animated": veg_animated, "rubble_objects": rubble_objs}


# ---------------------------------------------------------------------------
# Phase 8: Pre-Baked Falling-Stone Physics, Breach Core Exposure & 2026 Fixtures
# ---------------------------------------------------------------------------

def _create_falling_sandstone_block(
    name: str,
    size_xyz: tuple[float, float, float],
    mat: Any,
    col: Any,
    seed: int,
) -> Any:
    """Create a lightweight beveled irregular weathered sandstone falling fragment centered at its CoM."""
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    sx, sy, sz = size_xyz
    xf = Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    verts = ret["verts"]
    # Subtle fracture irregularity on corners
    for v in verts:
        v.co.x += float(rng.uniform(-0.04, 0.04)) * sx
        v.co.y += float(rng.uniform(-0.04, 0.04)) * sy
        v.co.z += float(rng.uniform(-0.04, 0.04)) * sz
    edges = list({e for v in verts for e in v.link_edges})
    b_amt = min(0.022, min(sx, sy, sz) * 0.16)
    if b_amt > 0.003:
        bmesh.ops.bevel(
            bm, geom=edges, offset=b_amt, offset_type="OFFSET",
            segments=1, profile=0.5, affect="EDGES", clamp_overlap=True,
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = False

    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    me.update(calc_edges=True)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    obj["epistemic_class"] = "illustrative"
    obj["zone"] = "stage4_falling_stone_physics"
    return obj


def _animate_complete_only_detachment_pivot_safe(
    obj: Any,
    t_detach: int,
    traj: list[dict[str, Any]],
    rest_loc: Vector,
    rest_rot: Euler,
    rest_scale: Vector,
    com_world: np.ndarray,
    t_retire_start: int | None = None,
    t_retire_end: int | None = None,
) -> None:
    """Append pivot-compensated collapse trajectory onto a `10_ERA_COMPLETE_ONLY` object WITHOUT wiping mod_03!

    Preserves all mod_03 keyframes (f1..1920) intact, locks a clean hold segment [1921..t_detach-1],
    tumbles cleanly around true world center-of-mass `com_world`, and retires smoothly if cleared in 1932–36.
    """
    # Anchor exact rest pose at f2160 and t_detach - 1 so ZERO Bezier bulge occurs during f1921..t_detach-1!
    for f_hold in (2160, max(2161, t_detach - 1)):
        _key_loc_rot_scale(
            obj, f_hold,
            (rest_loc.x, rest_loc.y, rest_loc.z),
            (rest_rot.x, rest_rot.y, rest_rot.z),
            (rest_scale.x, rest_scale.y, rest_scale.z),
        )
        _key_hide(obj, f_hold, False)

    r0_mat = rest_rot.to_matrix()
    com_v = Vector(com_world.tolist())
    offset_v = rest_loc - com_v
    p0 = np.array(traj[0]["pos"], dtype=np.float64)

    last_f = t_detach
    last_loc = rest_loc.copy()
    last_rot = rest_rot.copy()
    for smp in traj:
        f_cur = int(smp["frame"])
        dp = Vector((smp["pos"][0] - p0[0], smp["pos"][1] - p0[1], smp["pos"][2] - p0[2]))
        rd = Euler(tuple(smp["rot"]), "XYZ").to_matrix()
        new_loc = com_v + dp + (rd @ offset_v)
        new_rot = (rd @ r0_mat).to_euler("XYZ")
        _key_loc_rot_scale(
            obj, f_cur,
            (new_loc.x, new_loc.y, new_loc.z),
            (new_rot.x, new_rot.y, new_rot.z),
            (rest_scale.x, rest_scale.y, rest_scale.z),
        )
        last_f = f_cur
        last_loc = new_loc
        last_rot = new_rot

    # Smoothly retract collapsed outer veneer/roof shell into settled rubble mound (or at 1932 clearance)
    # Pivot-compensated shrink around its landed center-of-mass so it never slides toward world (0,0,0)!
    r_s = t_retire_start if t_retire_start is not None else min(3410, last_f + 6)
    r_e = t_retire_end if t_retire_end is not None else min(3440, r_s + 22)
    r_s = max(last_f + 1, r_s)
    r_e = max(r_s + 8, min(3455, r_e))

    landed_dp = Vector((traj[-1]["pos"][0] - p0[0], traj[-1]["pos"][1] - p0[1], traj[-1]["pos"][2] - p0[2]))
    landed_com = com_v + landed_dp

    _key_loc_rot_scale(
        obj, r_s,
        (last_loc.x, last_loc.y, last_loc.z),
        (last_rot.x, last_rot.y, last_rot.z),
        (rest_scale.x, rest_scale.y, rest_scale.z),
    )
    _key_hide(obj, r_s, False)

    # At tiny scale, object origin shifts cleanly to landed_com so shrink happens right into the impact rubble!
    tiny_s = (rest_scale.x * TINY_SCALE, rest_scale.y * TINY_SCALE, rest_scale.z * TINY_SCALE)
    _key_loc_rot_scale(
        obj, r_e,
        (landed_com.x, landed_com.y, landed_com.z),
        (last_rot.x, last_rot.y, last_rot.z),
        tiny_s,
    )
    _key_hide(obj, r_e, False)
    _key_hide(obj, min(FRAME_END, r_e + 1), True)
    _key_hide(obj, FRAME_END, True)

    _set_fcurve_interp(obj.animation_data, ("hide_viewport", "hide_render"), frame_min=2159, interpolation="CONSTANT")
    _set_fcurve_interp(obj.animation_data, ("location", "rotation_euler", "scale"), frame_min=2159, frame_max=t_detach, interpolation="LINEAR")
    _set_fcurve_interp(obj.animation_data, ("location", "rotation_euler", "scale"), frame_min=t_detach, interpolation="BEZIER", handle_type="AUTO_CLAMPED")


def _animate_complete_only_and_physics_waves(
    col_complete: Any,
    col_falling: Any,
    damage_zones: dict[str, list[Any]],
    rubble_objs: list[Any],
) -> dict[str, Any]:
    """Build 3 staggered physics collapse waves (f2960–3345), breach core reveals, and falling stone trajectories."""
    rng = np.random.default_rng(1871)
    mat_rubble = bpy.data.materials.get("MAT_Maladevi_Core_Rubble") or bpy.data.materials.get(
        "Rev36 Fresh hand-worked buff sandstone — interpretive finish"
    )
    mat_v704 = bpy.data.materials.get("MAT_Maladevi_V704_Infill") or mat_rubble

    trajectories_export: list[dict[str, Any]] = []
    wave_counts = {"wave1_v704": 0, "wave2_mandapa_porch": 0, "wave3_shikhara_sukanasa": 0, "complete_stairs": 0}
    falling_blocks_created = 0

    # --- 1. Reveal `11_12_DAMAGE_CORE_EXPOSED` strictly synchronized with each outer collapse wave ---
    # Wave 1 core (v704 reddish stacked infill): sits INSIDE pocket behind intact veneer -> reveal f2954-2960
    for obj in damage_zones["v704"]:
        _recenter_origin_in_place(obj, pivot_mode="bottom")
        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        _animate_emerge_and_optionally_retire(obj, 2954, 2962, rest_sc)

    # Wave 2 core (tumbled lintels, porch rubble courses, mandapa rim slabs): emerge smoothly f3090-3210
    for idx_m, obj in enumerate(damage_zones["mandapa_porch"]):
        _recenter_origin_in_place(obj, pivot_mode="bottom")
        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        _animate_emerge_and_optionally_retire(obj, 3090 + idx_m * 14, 3195 + idx_m * 14, rest_sc)

    # Wave 3 core (recessed West/East/South shikhara dry-laid tie-slabs & shadowed stone backings):
    # Completely inside intact shikhara veneer -> reveal cleanly right before Wave 3 detaches at f3202-3210!
    for obj in damage_zones["shikhara"]:
        _recenter_origin_in_place(obj, pivot_mode="center")
        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        _animate_emerge_and_optionally_retire(obj, 3202, 3212, rest_sc)

    # --- 2. Animate EVERY object in `10_ERA_COMPLETE_ONLY` cleanly by wave (preserving mod_03 f1..1920!) ---
    for obj in list(col_complete.objects):
        if obj.type != "MESH" or obj.data is None or len(obj.data.vertices) == 0:
            continue
        nm = obj.name
        rest_loc = obj.location.copy()
        rest_rot = obj.rotation_euler.copy()
        rest_sc = obj.scale.copy()
        bmin, bmax, com_w = _object_world_bbox_and_center(obj)
        u_r = deterministic_u01(nm, salt=1871)

        # Complete-only staircases: pivot-compensated in-place settle during 20th-c. ASI installation (NOT collapsed!)
        if "Complete_900CE_NE" in nm or "Complete_900CE_East" in nm:
            t_rs, t_re, dz_ret = (3398, 3430, -0.40) if "Complete_900CE_NE" in nm else (3428, 3452, -0.15)
            pivot_bot = Vector((float(com_w[0]), float(com_w[1]), float(bmin[2])))
            for fh in (2160, t_rs):
                _key_loc_rot_scale(obj, fh, (rest_loc.x, rest_loc.y, rest_loc.z), (rest_rot.x, rest_rot.y, rest_rot.z), (rest_sc.x, rest_sc.y, rest_sc.z))
                _key_hide(obj, fh, False)
            # Pivot-compensated shrink into pivot_bot so it settles straight down in place without sliding toward (0,0,0)!
            _key_loc_rot_scale(
                obj, t_re,
                (pivot_bot.x, pivot_bot.y, pivot_bot.z + dz_ret),
                (rest_rot.x, rest_rot.y, rest_rot.z),
                (rest_sc.x * TINY_SCALE, rest_sc.y * TINY_SCALE, rest_sc.z * TINY_SCALE),
            )
            _key_hide(obj, t_re, False)
            _key_hide(obj, t_re + 1, True)
            _key_hide(obj, FRAME_END, True)
            _set_fcurve_interp(obj.animation_data, ("hide_viewport", "hide_render"), frame_min=2159, interpolation="CONSTANT")
            _set_fcurve_interp(obj.animation_data, ("location", "scale"), frame_min=2159, frame_max=t_rs + 1, interpolation="LINEAR")
            _set_fcurve_interp(obj.animation_data, ("location", "scale"), frame_min=t_rs, interpolation="BEZIER", handle_type="AUTO_CLAMPED")
            wave_counts["complete_stairs"] += 1
            continue

        # Classify into Wave 1 (v704), Wave 2 (Mandapa/Porch), or Wave 3 (Shikhara/Sukanasa)
        is_wave1 = ("v704" in nm.lower() or "south central" in nm.lower() or "clipped base" in nm.lower() or (0.0 <= com_w[0] <= 2.5 and com_w[1] < -5.0 and com_w[2] < 2.8))
        is_wave3 = (not is_wave1) and (nm.startswith("M02_Detach_Rev25") or nm.startswith("M02_Detach_Rev27") or com_w[0] < -1.1)

        if is_wave1:
            t_det = 2960 + int(u_r * 55)
            hh = max(0.15, 0.5 * float(bmax[2] - bmin[2]))
            traj = simulate_falling_block_trajectory(
                start_pos=(float(com_w[0]), float(com_w[1]), float(com_w[2])),
                init_vel=(float(rng.uniform(-0.35, 0.35)), float(rng.uniform(-1.65, -0.95)), float(rng.uniform(-0.2, 0.25))),
                init_rot=(0.0, 0.0, 0.0),
                init_ang_vel=(float(rng.uniform(-2.6, -1.2)), float(rng.uniform(-0.7, 0.7)), float(rng.uniform(-0.6, 0.6))),
                half_height=hh,
                start_frame=t_det,
                restitution=0.24,
                inside_hall=False,
                creep_frames=8,
                creep_vec=(0.0, -0.10, -0.02),
            )
            _animate_complete_only_detachment_pivot_safe(obj, t_det, traj, rest_loc, rest_rot, rest_sc, com_w, t_retire_start=traj[-1]["frame"] + 12, t_retire_end=traj[-1]["frame"] + 34)
            wave_counts["wave1_v704"] += 1

        elif is_wave3:
            # Wave 3 staggered: South bhadra (f3210), East sukanasa (f3240), West bhadra (f3265)
            if com_w[1] < -2.5:
                t_det = 3210 + int(u_r * 35)
                vx0, vy0 = float(rng.uniform(-0.5, 0.5)), float(rng.uniform(-2.2, -1.3))
                cvec = (0.0, -0.12, -0.02)
            elif com_w[0] > -3.5:
                t_det = 3240 + int(u_r * 40)
                vx0, vy0 = float(rng.uniform(1.4, 2.5)), float(rng.uniform(-0.6, 0.6))
                cvec = (0.12, 0.0, -0.02)
            else:
                t_det = 3265 + int(u_r * 50)
                vx0, vy0 = float(rng.uniform(-2.4, -1.3)), float(rng.uniform(-0.7, 0.7))
                cvec = (-0.12, 0.0, -0.02)

            hh = max(0.22, min(0.85, 0.5 * float(bmax[2] - bmin[2])))
            traj = simulate_falling_block_trajectory(
                start_pos=(float(com_w[0]), float(com_w[1]), float(com_w[2])),
                init_vel=(vx0, vy0, float(rng.uniform(-0.3, 0.3))),
                init_rot=(0.0, 0.0, 0.0),
                init_ang_vel=(float(rng.uniform(-2.2, 2.2)), float(rng.uniform(-2.2, 2.2)), float(rng.uniform(-1.2, 1.2))),
                half_height=hh,
                start_frame=t_det,
                restitution=0.25,
                inside_hall=False,
                creep_frames=8,
                creep_vec=cvec,
                max_sim_frames=50,
            )
            # Retract smoothly right after descent finishes so individual falling blocks & rubble mounds take over cleanly!
            _animate_complete_only_detachment_pivot_safe(
                obj, t_det, traj, rest_loc, rest_rot, rest_sc, com_w,
                t_retire_start=t_det + 18, t_retire_end=t_det + 34,
            )
            wave_counts["wave3_shikhara_sukanasa"] += 1

        else:
            # Wave 2: Upper stepped phamsana mandapa roof, porch roof & ceilings (f3085–3225)
            # Top-down order: higher Z collapses slightly earlier than lower Z!
            z_norm = max(0.0, min(1.0, (9.4 - float(com_w[2])) / 5.4))
            t_det = 3085 + int(z_norm * 75 + u_r * 45)
            t_det = min(3210, max(3085, t_det))

            # Fast lean 5-keyframe collapse for tiny Rev34 roof flowers/lozenges (keeps .blend nimble & fast!)
            if nm.startswith("Rev34 ") and (" tier " not in nm.lower()):
                in_hall_drop = (-0.5 <= com_w[0] <= 5.5) and (abs(com_w[1]) <= 2.2)
                drop_z = -3.8 if in_hall_drop else -2.2
                out_x = 0.9 if com_w[0] > 6.5 else (-0.4 if com_w[0] < 0.5 else float(rng.uniform(-0.3, 0.3)))
                out_y = (-1.1 if com_w[1] < 0 else 1.1) if not in_hall_drop else float(rng.uniform(-0.3, 0.3))
                simp_traj = [
                    {"frame": t_det, "pos": [float(com_w[0]), float(com_w[1]), float(com_w[2])], "rot": [0.0, 0.0, 0.0]},
                    {"frame": t_det + 6, "pos": [float(com_w[0]) + out_x * 0.12, float(com_w[1]) + out_y * 0.12, float(com_w[2]) - 0.10], "rot": [0.15, -0.12, 0.05]},
                    {"frame": t_det + 20, "pos": [float(com_w[0]) + out_x, float(com_w[1]) + out_y, float(com_w[2]) + drop_z], "rot": [float(rng.uniform(-1.6, 1.6)), float(rng.uniform(-1.6, 1.6)), float(rng.uniform(-0.9, 0.9))]},
                ]
                _animate_complete_only_detachment_pivot_safe(
                    obj, t_det, simp_traj, rest_loc, rest_rot, rest_sc, com_w,
                    t_retire_start=t_det + 14, t_retire_end=t_det + 24,
                )
            else:
                # Hero mandapa/porch roof tiers & ceilings: full gravity drop
                in_hall_drop = (com_w[0] < 7.8) and (abs(com_w[1]) < 2.2)
                vx0 = 1.6 if com_w[0] >= 7.8 else float(rng.uniform(-0.5, 0.5))
                vy0 = (-1.4 if com_w[1] < -2.0 else (1.2 if com_w[1] > 2.0 else float(rng.uniform(-0.4, 0.4))))
                traj = simulate_falling_block_trajectory(
                    start_pos=(float(com_w[0]), float(com_w[1]), float(com_w[2])),
                    init_vel=(vx0, vy0, -0.25),
                    init_rot=(0.0, 0.0, 0.0),
                    init_ang_vel=(float(rng.uniform(-1.8, 1.8)), float(rng.uniform(-1.8, 1.8)), float(rng.uniform(-0.8, 0.8))),
                    half_height=0.22,
                    start_frame=t_det,
                    restitution=0.24,
                    inside_hall=in_hall_drop,
                    creep_frames=7,
                    creep_vec=(vx0 * 0.05, vy0 * 0.05, -0.05),
                    max_sim_frames=40,
                )
                _animate_complete_only_detachment_pivot_safe(
                    obj, t_det, traj, rest_loc, rest_rot, rest_sc, com_w,
                    t_retire_start=t_det + 16, t_retire_end=t_det + 30,
                )
            wave_counts["wave2_mandapa_porch"] += 1

    # --- 3. Spawn 64 Individually Modeled Gravity-Driven Falling Sandstone Blocks (`15_STAGE4_FALLING_FRAGMENTS`) ---
    # Every block gets a full deterministic per-frame baked Newtonian gravity + bounce + settle trajectory!
    fragment_specs: list[tuple[str, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float], int, bool, Any, bool]] = []

    # Wave 1 (12 blocks): South-central v704 basement veneer blocks tumbling onto South apron & bastion (f2965–3055)
    for i in range(12):
        sx = float(rng.uniform(0.55, 1.95))
        sy = -5.72
        sz = float(rng.uniform(0.55, 2.05))
        sz_dim = (float(rng.uniform(0.32, 0.58)), float(rng.uniform(0.24, 0.42)), float(rng.uniform(0.22, 0.38)))
        vel = (float(rng.uniform(-0.65, 0.65)), float(rng.uniform(-2.6, -1.1)), float(rng.uniform(0.0, 0.55)))
        t0 = 2965 + int((i / 12.0) * 78 + rng.uniform(-4, 6))
        fragment_specs.append((f"S4_Fall_W1_V704_{i:02d}", (sx, sy, sz), sz_dim, vel, t0, False, mat_v704, True))

    # Wave 2 (30 blocks): Upper mandapa phamsana & porch roof stones tumbling off East/South eaves & into hall (f3090–3220)
    for i in range(30):
        if i < 10:
            # Porch roof blocks tumbling onto East forecourt & SE terrace
            sx = float(rng.uniform(8.6, 11.1))
            sy = float(rng.uniform(-1.9, 1.9))
            sz = float(rng.uniform(4.45, 5.65))
            vel = (float(rng.uniform(1.4, 3.4)), float(rng.uniform(-1.8, 1.6)), float(rng.uniform(0.1, 0.7)))
            in_h = False
        elif i < 22:
            # Mandapa outer South & East eaves tumbling visibly across South terrace & bastion edge (hero camera view!)
            sx = float(rng.uniform(0.2, 7.8))
            sy = float(rng.uniform(-4.2, -1.8)) if i < 18 else float(rng.uniform(-1.5, 2.4))
            sz = float(rng.uniform(6.6, 8.9))
            vel = (
                float(rng.uniform(1.5, 3.2)) if i >= 18 else float(rng.uniform(-0.9, 1.2)),
                float(rng.uniform(-3.6, -1.6)) if i < 18 else float(rng.uniform(-1.2, 1.2)),
                float(rng.uniform(0.0, 0.65)),
            )
            in_h = False
        else:
            # Mandapa Hole #1 & Hole #2 dome stones plunging straight down into hall interior
            sx = float(rng.uniform(0.4, 4.8))
            sy = float(rng.uniform(-1.3, 1.3))
            sz = float(rng.uniform(6.1, 8.4))
            vel = (float(rng.uniform(-0.8, 0.8)), float(rng.uniform(-0.8, 0.8)), float(rng.uniform(-0.6, 0.1)))
            in_h = True
        sz_dim = (float(rng.uniform(0.38, 0.78)), float(rng.uniform(0.32, 0.62)), float(rng.uniform(0.22, 0.40)))
        t0 = 3090 + int((i / 30.0) * 115 + rng.uniform(-5, 6))
        fragment_specs.append((f"S4_Fall_W2_Roof_{i:02d}", (sx, sy, sz), sz_dim, vel, t0, in_h, mat_rubble, True))

    # Wave 3 (22 blocks): East sukanasa, South bhadra & West shikhara stones cascading down (f3215–3335)
    for i in range(22):
        if i < 8:
            # South lower bhadra stones falling onto South terrace & lower bastion talus (highly visible in SE cam!)
            sx = float(rng.uniform(-5.8, -3.9))
            sy = -4.65
            sz = float(rng.uniform(6.6, 8.9))
            vel = (float(rng.uniform(-0.9, 0.8)), float(rng.uniform(-3.5, -1.8)), float(rng.uniform(0.0, 0.6)))
            clear_1932 = (i % 2 == 0)  # Half land on terrace (cleared 1932), half on bastion talus (persist!)
        elif i < 16:
            # East sukanasa stones plunging down across mandapa roof rim & SE courtyard
            sx = -1.15
            sy = float(rng.uniform(-1.0, 1.0))
            sz = float(rng.uniform(8.2, 12.2))
            vel = (float(rng.uniform(1.8, 3.6)), float(rng.uniform(-1.8, 1.2)), float(rng.uniform(0.1, 0.8)))
            clear_1932 = True
        else:
            # West bhadra shikhara stones cascading onto NW rock ledge & SW talus
            sx = -8.55
            sy = float(rng.uniform(-0.9, 0.9))
            sz = float(rng.uniform(8.0, 13.6))
            vel = (float(rng.uniform(-3.0, -1.5)), float(rng.uniform(-1.6, 1.6)), float(rng.uniform(0.0, 0.5)))
            clear_1932 = False
        sz_dim = (float(rng.uniform(0.36, 0.74)), float(rng.uniform(0.30, 0.58)), float(rng.uniform(0.22, 0.38)))
        t0 = 3215 + int((i / 22.0) * 105 + rng.uniform(-5, 6))
        fragment_specs.append((f"S4_Fall_W3_Shikhara_{i:02d}", (sx, sy, sz), sz_dim, vel, t0, False, mat_rubble, clear_1932))

    for idx_f, (bname, spos, sdim, vel, t0, in_h, bmat, clear_1932) in enumerate(fragment_specs):
        blk = _create_falling_sandstone_block(bname, sdim, bmat, col_falling, seed=9000 + idx_f)
        init_rot = (float(rng.uniform(-0.15, 0.15)), float(rng.uniform(-0.15, 0.15)), float(rng.uniform(0.0, 3.14)))
        ang_v = (float(rng.uniform(-4.2, 4.2)), float(rng.uniform(-4.2, 4.2)), float(rng.uniform(-2.8, 2.8)))
        restit = float(rng.uniform(0.22, 0.32))
        creep_v = (vel[0] * 0.04, vel[1] * 0.04, -0.02)

        traj = simulate_falling_block_trajectory(
            start_pos=spos,
            init_vel=vel,
            init_rot=init_rot,
            init_ang_vel=ang_v,
            half_height=sdim[2] * 0.5,
            start_frame=t0,
            restitution=restit,
            friction=0.58,
            inside_hall=in_h,
            creep_frames=6,
            creep_vec=creep_v,
            max_sim_frames=110,
        )

        # Hidden strictly before t0; unhide at t0 (tiny -> full over 3 frames right inside breach crack!),
        # then follow exact baked gravity + bounce frames, then either persist or clear cleanly in 1932!
        _key_hide(blk, FRAME_START, True)
        _key_loc_rot_scale(blk, FRAME_START, spos, init_rot, (TINY_SCALE, TINY_SCALE, TINY_SCALE))
        _key_hide(blk, t0 - 1, True)
        _key_loc_rot_scale(blk, t0 - 1, spos, init_rot, (TINY_SCALE, TINY_SCALE, TINY_SCALE))
        _key_hide(blk, t0, False)
        _key_scale(blk, t0, (TINY_SCALE, TINY_SCALE, TINY_SCALE))
        _key_scale(blk, t0 + 3, (1.0, 1.0, 1.0))

        for smp in traj:
            f_c = int(smp["frame"])
            blk.location = Vector(smp["pos"])
            blk.rotation_euler = Euler(smp["rot"], "XYZ")
            blk.keyframe_insert(data_path="location", frame=f_c)
            blk.keyframe_insert(data_path="rotation_euler", frame=f_c)

        end_f = int(traj[-1]["frame"])
        end_p = tuple(traj[-1]["pos"])
        end_r = tuple(traj[-1]["rot"])
        if clear_1932:
            tc0 = max(end_f + 8, 3350 + int(deterministic_u01(bname, salt=55) * 45))
            tc1 = min(3428, tc0 + 26)
            _key_loc_rot_scale(blk, tc0, end_p, end_r, (1.0, 1.0, 1.0))
            _key_loc_rot_scale(blk, tc1, (end_p[0], end_p[1], end_p[2] - 0.12), end_r, (TINY_SCALE, TINY_SCALE, TINY_SCALE))
            _key_hide(blk, tc1, False)
            _key_hide(blk, min(FRAME_END, tc1 + 1), True)
            _key_hide(blk, FRAME_END, True)
        else:
            _key_loc_rot_scale(blk, FRAME_END, end_p, end_r, (1.0, 1.0, 1.0))
            _key_hide(blk, FRAME_END, False)

        _set_fcurve_interp(blk.animation_data, ("hide_viewport", "hide_render"), interpolation="CONSTANT")
        _set_fcurve_interp(blk.animation_data, ("location", "rotation_euler"), frame_min=t0, frame_max=end_f, interpolation="LINEAR")
        _set_fcurve_interp(blk.animation_data, "scale", interpolation="BEZIER", handle_type="AUTO_CLAMPED")

        trajectories_export.append({
            "block": bname,
            "start_frame": t0,
            "end_frame": end_f,
            "start_pos": [round(v, 3) for v in spos],
            "landed_pos": traj[-1]["pos"],
            "restitution": round(restit, 3),
            "cleared_1932": clear_1932,
            "frames_count": len(traj),
        })
        falling_blocks_created += 1

    # --- 4. Settle Peak-Ruin Rubble Mounds Smoothly ONLY As Falling Waves Strike Them (f3010–3340), Clear f3350–3420 ---
    for robj in rubble_objs:
        if robj.data is not None and robj.data.users == 1:
            _recenter_origin_in_place(robj, pivot_mode="bottom")
        rest_sc = (float(robj.scale.x), float(robj.scale.y), float(robj.scale.z))
        nm = robj.name
        if "Hall" in nm:
            t_s, t_e = 3105, 3225
        elif "Terrace" in nm:
            t_s, t_e = 3010, 3215
        elif "WestRear" in nm:
            t_s, t_e = 3230, 3335
        else:
            t_s, t_e = 3120, 3330
        _animate_emerge_and_optionally_retire(robj, t_s, t_e, rest_sc, t_retire_start=3350, t_retire_end=3420)

    # Persist deterministic physics summary JSON
    SIM_DETER_DIR.mkdir(parents=True, exist_ok=True)
    COLLAPSE_TRAJ_JSON.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "seed": 1871,
                "fps": FPS,
                "gravity_mps2": 9.81,
                "waves": {
                    "wave1_v704_frames": [2960, 3070],
                    "wave2_mandapa_porch_frames": [3085, 3230],
                    "wave3_shikhara_sukanasa_frames": [3210, 3345],
                },
                "complete_only_counts": wave_counts,
                "falling_blocks_count": falling_blocks_created,
                "trajectories": trajectories_export,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return {
        "complete_only_waves": wave_counts,
        "falling_blocks_created": falling_blocks_created,
        "rubble_mounds_animated": len(rubble_objs),
        "trajectories_json": str(COLLAPSE_TRAJ_JSON.relative_to(REPO_ROOT)),
    }


def _animate_present_2026_conservation_install(col_present: Any) -> dict[str, Any]:
    """Chronologically install all `12_ERA_PRESENT_2026` conservation & site fixtures (f3355–3478) & hold f3481–3600."""
    installed: list[dict[str, Any]] = []

    # Pre-split multi-location compound 2026 fixtures so East portal grille, ASI guard booth & solar poles
    # each emerge strictly in place at their own footprint rather than sharing one mid-courtyard pivot!
    for obj in list(col_present.objects):
        if obj.name == "M02_2026_Grille_Mesh_Fence_SolarPoles":
            _split_mesh_object_by_region(
                obj, col_present, lambda x, _y, _z: "Portal_Mesh" if x < 10.5 else "Solar_Poles",
                prefix="S4_2026_Fixtures",
            )
        elif obj.name == "M02_2026_ASI_Booth_Signboard_Markers":
            _split_mesh_object_by_region(
                obj, col_present, lambda x, _y, _z: "Plinth_Markers" if x < 11.0 else "ASI_Guard_Booth",
                prefix="S4_2026_ASI",
            )
        elif obj.name == "M02_2026_ASI_Blue_Plaques_And_Kiosk_Trim":
            _split_mesh_object_by_region(
                obj, col_present, lambda x, _y, _z: "Portal_Plaque" if x < 11.0 else "Booth_Roof_Trim",
                prefix="S4_2026_Blue",
            )

    for obj in list(col_present.objects):
        if obj.type != "MESH":
            continue
        # Recenter single-user fixture meshes to bottom-center so they rise/seat cleanly in place
        if obj.data is not None and obj.data.users == 1:
            _recenter_origin_in_place(obj, pivot_mode="bottom")
        nm = obj.name
        rest_sc = (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z))
        rest_loc = (float(obj.location.x), float(obj.location.y), float(obj.location.z))
        seat_dz = 0.0

        # Exact chronological conservation windows matching #50:
        if "Persistent_SW_Cliff" in nm or "Persistent_Boulders" in nm:
            # Persistent 2026 SW roots, NW boulders, SW bastion talus & loose lintel cross-settle cleanly as jungle clears
            t_s, t_e = 3355, 3395
        elif "1934_Ashlar" in nm or "1935_Ashlar" in nm or "1935_Iron" in nm:
            # 1934–36 Gwalior State interior leaning ashlar piers & iron doorway rails
            t_s, t_e = 3375, 3410
            seat_dz = -0.10
        elif "ASI_NE_3Flight" in nm or "ASI_NE_Stair_Kerb" in nm:
            # 1990–93 ASI 3-flight / 2-landing NE approach stairway & kerbs
            t_s, t_e = 3405, 3440
            seat_dz = -0.14
        elif "ASI_NE_White_GI" in nm:
            # White 3-bar GI pipe railings rise right after NE stair masonry seats
            t_s, t_e = 3422, 3452
            seat_dz = -0.10
        elif "Present_2026_East_Exposed_Doorway_Plinth" in nm:
            t_s, t_e = 3438, 3460
        elif "Present_2026_East_Step_Block_01" in nm:
            t_s, t_e, seat_dz = 3442, 3460, 0.14
        elif "Present_2026_East_Step_Block_02" in nm:
            t_s, t_e, seat_dz = 3448, 3466, 0.14
        elif "Present_2026_East_Step_Block_03" in nm:
            t_s, t_e, seat_dz = 3454, 3472, 0.14
        elif "Present_2026_East_Step_Block_04" in nm:
            t_s, t_e, seat_dz = 3460, 3478, 0.14
        elif "East_Grille_Frame" in nm or "Grille_Mesh" in nm:
            t_s, t_e, seat_dz = 3446, 3474, 0.08
        else:
            # ASI guard booth, blue enamel plaques & solar poles
            t_s, t_e, seat_dz = 3450, 3478, -0.08

        _animate_emerge_and_optionally_retire(
            obj, t_s, t_e, rest_sc, seat_dz=seat_dz, rest_loc=rest_loc
        )
        installed.append({"object": nm, "start_frame": t_s, "end_frame": t_e})

    return {"installed_count": len(installed), "schedule": installed}


# ---------------------------------------------------------------------------
# Cleanup Guard & Public Entrypoint
# ---------------------------------------------------------------------------

def _cleanup_previous_s4_objects() -> int:
    removed = 0
    for obj in list(bpy.data.objects):
        if obj.name.startswith("S4_"):
            bpy.data.objects.remove(obj, do_unlink=True)
            removed += 1
    return removed


def build_ageing_rain_and_deterioration_timeline(stats_out: dict[str, Any]) -> dict[str, Any]:
    """Build Stage 4 Phases 6–9 (Frames 2161–3600) on top of mod_03 inside the upgraded canonical .blend."""
    t_all = time.perf_counter()
    print("[MOD04] Building Stage 4 Phases 6-9 (weathering, monsoon rain, jungle, falling-stone physics, 2026 conservation)...", flush=True)

    prior_cleaned = _cleanup_previous_s4_objects()

    # Enforce timeline range & FPS
    scene = bpy.context.scene
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.fps = FPS

    # CRITICAL: Evaluate scene at Frame 2160 (Completed Temple c. 900 CE rest pose) BEFORE reading
    # any `10_ERA_COMPLETE_ONLY` transforms/bboxes so mod_03's f1..1920 rest invariant is read cleanly!
    scene.frame_set(2160)

    # Unhide all 5 era collections at the collection level so per-object keyframes control visibility smoothly!
    col_complete = _get_or_create_collection(COL_COMPLETE_ONLY)
    col_jungle = _get_or_create_collection(COL_JUNGLE_DESTROYED)
    col_damage = _get_or_create_collection(COL_DAMAGE_CORE)
    col_present = _get_or_create_collection(COL_PRESENT_2026)
    col_env = _get_or_create_collection(COL_ENV_SHARED)
    col_rain = _get_or_create_collection(COL_STAGE4_RAINFALL)
    col_falling = _get_or_create_collection(COL_STAGE4_FALLING)

    try:
        _include_collections_in_view_layer(
            bpy.context.view_layer.layer_collection,
            {COL_COMPLETE_ONLY, COL_JUNGLE_DESTROYED, COL_DAMAGE_CORE, COL_PRESENT_2026, COL_ENV_SHARED, COL_STAGE4_RAINFALL, COL_STAGE4_FALLING},
        )
    except Exception:
        pass

    # Strictly keep optional mirrored north & legacy provisional vegetation hidden across all 3,600 frames
    for hid_name in (COL_MIRRORED_NORTH, COL_OLD_VEG):
        c_hid = bpy.data.collections.get(hid_name)
        if c_hid is not None:
            c_hid.hide_viewport = True
            c_hid.hide_render = True
            for o in c_hid.objects:
                o.hide_viewport = True
                o.hide_render = True

    # 1. Phase 6: Upgrade NG_Maladevi_MultiEra_Sandstone with asynchronous per-stone phase offset & keyframe f1..3600
    ng_sandstone = bpy.data.node_groups.get(NG_SANDSTONE_NAME)
    async_ok = _add_async_phase_offset_to_sandstone_group(ng_sandstone)
    weath_stats = _keyframe_sandstone_weathering_curves(ng_sandstone)
    print(f"[MOD04] Phase 6 weathering curves keyframed (async_offset={async_ok}): {weath_stats['keyframes_per_channel']}", flush=True)

    # 2. Phase 7A: Lightweight GPU Monsoon Rainfall, Wet Puddles & Subtle Sun/Sky Mood
    rain_stats = _build_monsoon_rainfall_and_puddles(col_rain)
    print(f"[MOD04] Phase 7A monsoon rain built: {rain_stats['rain_total_tris']:,} tris, {rain_stats['puddles_count']} puddles.", flush=True)

    # 3. Split damage core by wave zone & animate Phase 7B asynchronous jungle + crevice vegetation
    damage_zones = _split_damage_core_by_wave_zone(col_damage)
    veg_stats = _animate_jungle_and_crevice_vegetation(col_jungle, damage_zones["crevice_flora"])
    print(f"[MOD04] Phase 7B asynchronous jungle animated: {veg_stats['vegetation_objects_animated']} botanicals.", flush=True)

    # 4. Phase 8A: 3-Wave Pre-Baked Newtonian Falling-Stone Deterioration & Breach Core Exposure
    deter_stats = _animate_complete_only_and_physics_waves(
        col_complete, col_falling, damage_zones, veg_stats["rubble_objects"]
    )
    print(
        f"[MOD04] Phase 8A collapse physics baked: {deter_stats['falling_blocks_created']} falling blocks, "
        f"waves={deter_stats['complete_only_waves']}",
        flush=True,
    )

    # 5. Phase 8B + Phase 9: Chronological 1934–2026 Conservation Fixtures & Present-Day Hold (f3481–3600)
    cons_stats = _animate_present_2026_conservation_install(col_present)
    print(f"[MOD04] Phase 8B/9 2026 conservation install animated: {cons_stats['installed_count']} fixtures.", flush=True)

    # Park scene cleanly at frame 1 & refresh view layer
    scene.frame_set(FRAME_START)
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass

    result = {
        "prior_s4_cleaned": prior_cleaned,
        "frame_range": [FRAME_START, FRAME_END],
        "fps": FPS,
        "async_weathering_offset_injected": async_ok,
        "weathering": weath_stats,
        "rainfall": rain_stats,
        "vegetation_animated_count": veg_stats["vegetation_objects_animated"],
        "deterioration_physics": deter_stats,
        "conservation_2026": cons_stats,
        "damage_zone_counts": {k: len(v) for k, v in damage_zones.items()},
        "elapsed_sec": round(time.perf_counter() - t_all, 2),
    }
    stats_out["mod_04"] = result
    print(f"[MOD04] Completed in {result['elapsed_sec']}s.", flush=True)
    return result
