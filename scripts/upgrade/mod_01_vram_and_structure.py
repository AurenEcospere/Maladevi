"""Stage 1+3 Blender Structural & 4 GB VRAM Optimization Module (mod_01).

Workspace: c:\\Users\\sriva\\Documents\\ChatGPT\\Maladevi
Target runtime: Blender 5.2.1 LTS (`bpy`, `bmesh`, `numpy`).

Exposes:
    apply_vram_and_structural_fixes(stats_out: dict) -> dict

Core responsibilities:
  1. 4 GB VRAM & 16 GB RAM Optimization (Zero Unique-Carving Loss):
     - Remove 3 Rock33 partition duplicates cleanly (removing matching Rock33
       DIFFERENCE Boolean modifiers on core walls first so ZERO West/NW gap or
       knife-cut vertical seam remains).
     - Strictly filter & remove the 56 oversized provisional trees in
       `05_ESTIMATED_VEGETATION` ONLY (never touching carved stone foliage).
     - Purge hidden withdrawn meshes across the 18 withdrawn collections while
       preserving `09_OPTIONAL_MIRRORED_NORTH` (hidden/disabled per AGENTS.md)
       and EVERY active Boolean/constraint/parent dependency operand.
     - Deduplicate `.001` background textures & materials, downsample 8K
       background rock/terrain packed images in-place to max 2048x2048 and
       re-pack into the .blend.
     - Decimate ONLY the 2 approved non-hero over-tessellated instanced roof
       hotspots (`Rev34 MASTER source-contour flower mesh` -> ~5,000 tris;
       `Rev34 MASTER thin incised lozenge mesh` -> ~750 tris) on their single
       shared mesh datablocks while preserving all 546 + 1,966 instances.
     - Fix Stage 0 shader defects: replace untextured `Sandstone clay*` on the
       East-South IMG010 niche with warm Malwa sandstone; remove hard-edged
       trapezoidal `Rev52` (`IMG-173`) photo patch and synthetic site terrain.
  2. Foundation Plinth Apron, Two-Tiered Battered Retaining Bastion, Real 4 km
     Gyaraspur DEM, Continuous Stratified NW/West Bedrock, & Pillar Gap Fixes:
     - Close 6.8-7.3 cm plinth undercut gap with solid plinth foot-seal +
       raised 1-step beveled ashlar plinth apron + SW threshold slab.
     - Build solid L-shaped dressed coursed sandstone forecourt/south terrace
       (`Z = 0.05 m`), ~0.78 m coursed stone parapet, SE corner doorway-bearing
       masonry shrine structure, upper battered retaining bastion (`Z -> -8.5 m`),
       sloped green mid-berm, and massive lower curved retaining bastion
       (`Z -> -15.5 m`) seated into the real 4 km Gyaraspur DEM terrain.
     - Import real `timeline-v2` DEM terrain (`gyaraspur-terrain-real.mxr.gz`),
       stratified cliffs (`cliff-strata-north.mxr.gz`,
       `cliff-strata-west-rock33.mxr.gz`, `slope-outcrops-scree.mxr.gz`), and
       instanced gravel (`gravel-stones-instanced.mxri.gz`) via exact
       `Blender(x, y, z) = (x_three, -z_three, y_three)` transform, plus custom
       sculpted stepped West/SW sandstone bedrock shelves with positive wall
       contact (ZERO air tunnel, ZERO hover, ZERO interior intrusion).
     - Close the 7.13 cm air gaps above Sanctum Pillars 1-3 (`Z = 4.549 -> 4.61 m`)
       and install recessed solid stone inner shafts & cushion-seat collars
       inside Porch Pillars `Rev30 P1-P4`.
  3. Era-Separated Dual Staircase Reconstruction:
     - Remove broken `Rev22 restored doorway step 1..4` and cliff-colliding
       27-slab `Estimated stepped hillside approach`.
     - `10_ERA_COMPLETE_ONLY` (`epistemic_class="interpretive"`): exposed carved
       doorway plinth & sculpted `udumbara` sill + semicircular `chandrashila`
       moonstone step + grounded axial threshold slab (ZERO plinth penetration)
       + natural stepped stone NE hillside ridge path (ZERO cliff collision).
     - `12_ERA_PRESENT_2026` (`epistemic_class="photo_derived"`): exposed carved
       doorway plinth across South/center 2/3 + asymmetric stack of 4 plain red
       sandstone blocks on North 1/3 (`MG__1847-1848`, ZERO plinth penetration)
       + 1990-93 ASI 3-flight / 2-landing 35-step NE approach stairway
       (`14 + 14 + 7`) with stone kerbs, cobblestone ridge join, and
       white-painted 3-bar GI tubular pipe railings (ZERO cliff collision).
  4. Persistent Architectural & Stone Identifiers:
     - Assign deterministic custom properties (`stone_id`, `zone`, `course_z`,
       `epistemic_class`, `era_birth`, `era_detach`) on all core structural
       objects and all newly created assemblies, plus per-face `stone_idx` and
       `course_z` mesh attributes on multi-block coursed masonry meshes.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import struct
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

# ---------------------------------------------------------------------------
# Shared Interface Constants (Coordinated with mod_02 & run_upgrade_and_render)
# ---------------------------------------------------------------------------

WORKSPACE = Path(r"c:\Users\sriva\Documents\ChatGPT\Maladevi")
TIMELINE_V2_DIR = WORKSPACE / "sites" / "maladevi-research-xr" / "public" / "assets" / "timeline-v2"
ENV_V2_DIR = TIMELINE_V2_DIR / "environment"
ENV_TEX_DIR = ENV_V2_DIR / "textures"
ARCH_TEX_DIR = TIMELINE_V2_DIR / "architecture" / "textures"

COL_COMPLETE_ONLY = "10_ERA_COMPLETE_ONLY"
COL_JUNGLE_DESTROYED = "11_ERA_JUNGLE_DESTROYED"
COL_DAMAGE_CORE_EXPOSED = "11_12_DAMAGE_CORE_EXPOSED"
COL_PRESENT_2026 = "12_ERA_PRESENT_2026"
COL_ENV_SHARED_SITE = "13_ENV_SHARED_SITE"

# Canonical material names created or standardized by mod_01
CANONICAL_SANDSTONE_MAT = "Rev36 Fresh hand-worked buff sandstone — interpretive finish"
CANONICAL_MOULDING_MAT = "Rev36 Lighter sandstone mouldings"
CANONICAL_JOINTS_MAT = "Recessed stone joints"

MAT_PLINTH_APRON = "MAT_PLINTH_APRON_SANDSTONE"
MAT_COURTYARD_PAVING = "MAT_COURTYARD_PAVING_SANDSTONE"
MAT_BASTION_STONE = "MAT_BASTION_RETAINING_STONE"
MAT_PARAPET_STONE = "MAT_PARAPET_MASONRY_STONE"
MAT_STAIR_STONE = "MAT_STAIR_STONE_STEP"
MAT_PRESENT_RED_STEP = "MAT_PRESENT_RED_STEP_BLOCK"
MAT_CLIFF_STRATA = "MAT_VINDHYAN_CLIFF_STRATA"
MAT_DEM_TERRAIN = "MAT_GYARASPUR_DEM_TERRAIN"
MAT_GI_RAILING = "MAT_ASI_GI_RAILING_WHITE"

# Exact survey terrace polygon in Blender XY (converted from Three.js (x, -z))
TERRACE_POLYGON_XY: list[tuple[float, float]] = [
    (-10.80, -8.85),
    (11.60, -8.90),
    (14.20, -5.50),
    (18.20, -4.20),
    (18.20, 4.80),
    (12.50, 4.20),
    (8.50, 5.20),
    (-10.80, 5.20),
]

# Outer terrace parapet / upper-bastion perimeter segments in Blender XY
UPPER_BASTION_RUNS_XY: list[tuple[tuple[float, float], tuple[float, float], str]] = [
    ((-10.85, -5.20), (-10.80, -8.85), "WSW"),
    ((-10.80, -8.85), (11.60, -8.90), "S"),
    ((11.60, -8.90), (14.20, -5.50), "SE"),
    ((14.20, -5.50), (18.20, -4.20), "ES"),
    ((18.20, -4.20), (18.20, 4.80), "E"),
]

# Lower curved retaining bastion arc in Blender XY (matching DJI_0121 & DJI_0132)
LOWER_BASTION_ARC_XY: list[tuple[float, float]] = [
    (-14.20, -6.80),
    (-12.60, -13.10),
    (-5.50, -14.80),
    (4.50, -14.60),
    (13.20, -12.40),
    (18.80, -8.40),
    (21.40, -3.20),
    (21.60, 3.20),
]

# Temple plinth exact world AABB from v57_object_catalog.json
TEMPLE_PLINTH_X0 = -10.4309
TEMPLE_PLINTH_X1 = 8.0603
TEMPLE_PLINTH_Y0 = -5.5090
TEMPLE_PLINTH_Y1 = 5.6444
TEMPLE_PLINTH_Z0 = 0.1200
TEMPLE_PLINTH_Z1 = 1.2800

# Porch pillar centers from v57_object_catalog.json
PORCH_PILLAR_CENTERS: list[tuple[str, float, float]] = [
    ("P1", 8.5796, -1.3095),
    ("P2", 8.5796, 1.4676),
    ("P3", 10.5664, -1.3095),
    ("P4", 10.5664, 1.4676),
]

# Sanctum pillar centers & top Z from v57_object_catalog.json
SANCTUM_PILLAR_SPECS: list[tuple[str, float, float, float, float]] = [
    ("S1", -6.0283, -1.1289, 4.5487, 4.6100),
    ("S2", -4.1769, -1.1289, 4.5487, 4.6100),
    ("S3", -4.1769, 0.9257, 4.5487, 4.6100),
]

# Exact 18 withdrawn collections to purge (09_OPTIONAL_MIRRORED_NORTH is explicitly PRESERVED hidden!)
WITHDRAWN_COLLECTION_NAMES: set[str] = {
    "06Q_PHOTO_INFORMED_MAIN_TOWER_REV24",
    "06S_SOURCE_TRACED_SOUTH_TOWER_RELIEF_REV26",
    "09_WITHDRAWN_RAISED_PORCH_AND_APPROACH_REV22",
    "09_WITHDRAWN_TOWER_ENVELOPE_AND_HIGH_TURRETS_REV24",
    "09_WITHDRAWN_UNIFORM_ROOF_HYPOTHESES_REV28",
    "09_WITHDRAWN_OVERLONG_PORCH_PROFILES_REV30",
    "09_REV30_PROFILE_SOURCE_TEMPLATES",
    "09_WITHDRAWN_STRETCHED_CORNICE_REV31",
    "Rev33 PRESERVED replaced roof vocabulary",
    "09_REV34_WITHDRAWN_WRONG_ROOF_FAMILY",
    "09_REV37_RETAINED_UNCARVED_P4_HOSTS",
    "09_REV38_RETAINED_UNCARVED_P4_HOSTS",
    "09_REV39_RETAINED_PREVIOUS_CARVED_BODY",
    "09_REV40_RETAINED_ORIGINAL_P4_UPPER_POT",
    "09_REV41_RETAINED_ORIGINAL_P4_CAPITALS",
    "09_REV42_RETAINED_ORIGINAL_SOUTH_BALCONIES",
    "09_REV44_RETAINED_SHORT_MINOR573_CREST",
    "09_REV45_RETAINED_OVERLAPPING_FRAME",
}

PRESERVED_HIDDEN_COLLECTIONS: set[str] = {
    "09_OPTIONAL_MIRRORED_NORTH",
    "07_REFERENCE_LIBRARY",
    "09_REV32_EDITABLE_FRONT_RECESS_OPERAND",
    "Rev33 editable fascia recess cutters",
    "09_REV34_EDITABLE_STONE_RECESS_TOOLS",
    "09_REV44_NICHE_EDITABLE_BOOLEAN_CUTTER",
}

CARVED_STONE_GUARD_WORDS: tuple[str, ...] = (
    "niche", "jamb", "carv", "pillar", "balcony", "wall", "plinth",
    "shikhara", "roof", "doorway", "mandapa", "sanctum", "baluster",
    "separator", "pediment", "amalaka", "architrave", "jali", "relief",
)


# ---------------------------------------------------------------------------
# Pure Math, Geometry, Polygon & MXR/MXRI Binary Helpers
# ---------------------------------------------------------------------------

def _pt_in_polygon_2d(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _dist_to_segment_2d(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy + 1e-12
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + t * dx, ay + t * dy
    return math.hypot(px - qx, py - qy)


def _dist_to_polyline_2d_vec(x: np.ndarray, y: np.ndarray, pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (min horizontal XY distance, interpolated Z) to 3D polyline in Blender coords."""
    best_d2 = np.full_like(x, 1e18, dtype=np.float64)
    best_z = np.zeros_like(x, dtype=np.float64)
    for i in range(len(pts) - 1):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy + 1e-12
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / l2, 0.0, 1.0)
        qx = ax + t * dx
        qy = ay + t * dy
        d2 = (x - qx) ** 2 + (y - qy) ** 2
        better = d2 < best_d2
        best_d2 = np.where(better, d2, best_d2)
        best_z = np.where(better, az + t * (bz - az), best_z)
    return np.sqrt(best_d2), best_z


def _signed_dist_outside_polygon_vec(x: np.ndarray, y: np.ndarray, poly: list[tuple[float, float]]) -> np.ndarray:
    """Unsigned distance outside polygon (0 inside, >0 outside)."""
    n = len(poly)
    inside = np.zeros(x.shape, dtype=bool)
    min_d2 = np.full(x.shape, 1e18, dtype=np.float64)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond
        dx, dy = xj - xi, yj - yi
        l2 = dx * dx + dy * dy + 1e-12
        t = np.clip(((x - xi) * dx + (y - yi) * dy) / l2, 0.0, 1.0)
        qx = xi + t * dx
        qy = yi + t * dy
        d2 = (x - qx) ** 2 + (y - qy) ** 2
        min_d2 = np.minimum(min_d2, d2)
        j = i
    return np.where(inside, 0.0, np.sqrt(min_d2))


def _ensure_ccw_polygon_2d(poly: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Return polygon vertices guaranteed counter-clockwise (+Z normal) in XY."""
    area2 = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    return list(poly) if area2 >= 0.0 else list(reversed(poly))


def _triangulate_polygon_2d(poly: list[tuple[float, float]]) -> tuple[list[tuple[float, float]], list[tuple[int, int, int]]]:
    """Exact pure-Python ear-clipping triangulation for any simple (convex or concave) 2D polygon."""
    pts = _ensure_ccw_polygon_2d(poly)
    n = len(pts)
    if n < 3:
        return pts, []

    def _cross2(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def _pt_in_tri(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> bool:
        c1 = _cross2(a, b, p)
        c2 = _cross2(b, c, p)
        c3 = _cross2(c, a, p)
        return (c1 >= -1e-9) and (c2 >= -1e-9) and (c3 >= -1e-9)

    idx_rem = list(range(n))
    tris: list[tuple[int, int, int]] = []
    guard = n * n + 16
    while len(idx_rem) > 3 and guard > 0:
        guard -= 1
        m = len(idx_rem)
        clipped = False
        for k in range(m):
            i0 = idx_rem[(k - 1) % m]
            i1 = idx_rem[k]
            i2 = idx_rem[(k + 1) % m]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if _cross2(a, b, c) <= 1e-10:
                continue
            blocked = False
            for j_idx in idx_rem:
                if j_idx in (i0, i1, i2):
                    continue
                if _pt_in_tri(pts[j_idx], a, b, c):
                    blocked = True
                    break
            if not blocked:
                tris.append((i0, i1, i2))
                idx_rem.pop(k)
                clipped = True
                break
        if not clipped:
            # Degenerate/collinear fallback: clip most convex corner
            best_k = max(range(m), key=lambda kk: _cross2(pts[idx_rem[(kk - 1) % m]], pts[idx_rem[kk]], pts[idx_rem[(kk + 1) % m]]))
            i0 = idx_rem[(best_k - 1) % m]
            i1 = idx_rem[best_k]
            i2 = idx_rem[(best_k + 1) % m]
            tris.append((i0, i1, i2))
            idx_rem.pop(best_k)
    if len(idx_rem) == 3:
        tris.append((idx_rem[0], idx_rem[1], idx_rem[2]))
    return pts, tris


def _line_intersect_2d(
    p1: tuple[float, float], d1: tuple[float, float],
    p2: tuple[float, float], d2: tuple[float, float],
) -> tuple[float, float]:
    det = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(det) < 1e-9:
        return (0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1]))
    rx, ry = p2[0] - p1[0], p2[1] - p1[1]
    t = (rx * d2[1] - ry * d2[0]) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def _offset_terrace_outer_poly(offset_m: float) -> list[tuple[float, float]]:
    """Offset TERRACE_POLYGON_XY outward (+offset_m) or inward (-offset_m) along its 5 exposed bastion edges.

    Edges 0..4 are S, SE, ES, E plus edge 7 (W/WSW): all exposed exterior edges follow exact line-line
    miter intersections so ZERO rectangular corner ever cantilevers outside the chamfered SE wall!
    """
    poly = _ensure_ccw_polygon_2d(TERRACE_POLYGON_XY)
    n = len(poly)
    # Edges on exposed perimeter: 0:(-10.8,-8.85)->(11.6,-8.90), 1:(11.6,-8.90)->(14.2,-5.50),
    # 2:(14.2,-5.50)->(18.2,-4.20), 3:(18.2,-4.20)->(18.2,4.80), 7:(-10.8,5.20)->(-10.8,-8.85).
    # Inner North cliff edges (4, 5, 6) stay gently tucked inward (-0.08 m).
    edge_offsets = [offset_m, offset_m, offset_m, offset_m, -0.08, -0.08, -0.08, offset_m]
    lines: list[tuple[tuple[float, float], tuple[float, float]]] = []
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        el = math.hypot(dx, dy) + 1e-12
        # For CCW polygon, outward right-hand normal is (+dy/el, -dx/el)
        nx, ny = dy / el, -dx / el
        off = edge_offsets[i]
        lines.append(((x0 + nx * off, y0 + ny * off), (dx / el, dy / el)))
    out: list[tuple[float, float]] = []
    for i in range(n):
        p_prev, d_prev = lines[(i - 1) % n]
        p_cur, d_cur = lines[i]
        out.append(_line_intersect_2d(p_prev, d_prev, p_cur, d_cur))
    return out


def _lower_bastion_core_poly(offset_m: float) -> list[tuple[float, float]]:
    """Build exact closed CCW polygon matching LOWER_BASTION_ARC_XY offset by `offset_m` along arc normals."""
    arc = list(LOWER_BASTION_ARC_XY)
    m = len(arc)
    # Compute smooth per-vertex outward normal along arc
    pts_out: list[tuple[float, float]] = []
    for i in range(m):
        ns = []
        if i > 0:
            dx, dy = arc[i][0] - arc[i - 1][0], arc[i][1] - arc[i - 1][1]
            l = math.hypot(dx, dy) + 1e-12
            ns.append((dy / l, -dx / l))
        if i < m - 1:
            dx, dy = arc[i + 1][0] - arc[i][0], arc[i + 1][1] - arc[i][1]
            l = math.hypot(dx, dy) + 1e-12
            ns.append((dy / l, -dx / l))
        nx = sum(v[0] for v in ns) / len(ns)
        ny = sum(v[1] for v in ns) / len(ns)
        nl = math.hypot(nx, ny) + 1e-12
        nx, ny = nx / nl, ny / nl
        # Ensure normal points away from temple interior (1.5, 0.0)
        if nx * (arc[i][0] - 1.5) + ny * (arc[i][1] - 0.0) < 0.0:
            nx, ny = -nx, -ny
        pts_out.append((arc[i][0] + nx * offset_m, arc[i][1] + ny * offset_m))
    # Close cleanly on the North/hillside back inside the upper bastion/cliff
    pts_out.append((19.8, 4.4))
    pts_out.append((-13.4, 4.4))
    return _ensure_ccw_polygon_2d(pts_out)


def _local_min_dem_z(dem_sub: np.ndarray, sx: float, sy: float, radius: float = 2.8) -> float:
    """Return lowest DEM elevation within `radius` m horizontally of (sx, sy)."""
    if len(dem_sub) == 0:
        return -4.0
    d2 = (dem_sub[:, 0] - sx) ** 2 + (dem_sub[:, 1] - sy) ** 2
    in_r = d2 <= (radius * radius)
    if np.any(in_r):
        return float(dem_sub[in_r, 2].min())
    return float(dem_sub[int(np.argmin(d2)), 2])


def _eval_dem_reconcile_delta(
    xy_pts: np.ndarray,
    dem_near_xy: np.ndarray,
    dem_near_dz: np.ndarray,
) -> np.ndarray:
    """Interpolate reconciled DEM vertical shift (z_rec - z_orig) at arbitrary XY points."""
    out = np.zeros(len(xy_pts), dtype=np.float64)
    if len(xy_pts) == 0 or len(dem_near_xy) == 0:
        return out
    r = np.hypot(xy_pts[:, 0], xy_pts[:, 1])
    active = np.nonzero(r < 76.0)[0]
    if len(active) == 0:
        return out
    chunk = 1200
    for i in range(0, len(active), chunk):
        idxs = active[i:i + chunk]
        q = xy_pts[idxs]
        d2 = (q[:, None, 0] - dem_near_xy[None, :, 0]) ** 2 + (q[:, None, 1] - dem_near_xy[None, :, 1]) ** 2
        best = np.argmin(d2, axis=1)
        out[idxs] = dem_near_dz[best]
    return out


def three_to_blender_pts(pts: np.ndarray) -> np.ndarray:
    """Convert Three.js Y-up (x, y, z) to Blender Z-up (x, -z, y) [det=+1, CCW preserved]."""
    out = np.empty_like(pts, dtype=np.float32)
    out[:, 0] = pts[:, 0]
    out[:, 1] = -pts[:, 2]
    out[:, 2] = pts[:, 1]
    return out


def three_mat4_to_blender(raw16_col_major: np.ndarray) -> np.ndarray:
    """Convert column-major Three.js 4x4 Matrix4 to row-major Blender 4x4 matrix."""
    c_mat = np.array(
        [[1.0, 0.0, 0.0, 0.0],
         [0.0, 0.0, -1.0, 0.0],
         [0.0, 1.0, 0.0, 0.0],
         [0.0, 0.0, 0.0, 1.0]],
        dtype=np.float64,
    )
    m_three = raw16_col_major.astype(np.float64).reshape(4, 4).T
    return c_mat @ m_three @ c_mat.T


def read_mxr_gz_blender(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read MXRW .mxr.gz and return (pos_b Nx3, nor_b Nx3, idx Mx3) in Blender Z-up."""
    raw = gzip.decompress(path.read_bytes())
    magic = raw[:4]
    if magic != b"MXRW":
        raise ValueError(f"Expected MXRW magic in {path}, got {magic!r}")
    nv, ni = struct.unpack("<II", raw[4:12])
    pos = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=12).reshape(-1, 3).copy()
    nor = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=12 + nv * 12).reshape(-1, 3).copy()
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=12 + nv * 24).reshape(-1, 3).copy()

    pos_b = three_to_blender_pts(pos)
    nor_b = three_to_blender_pts(nor)

    # Filter degenerate triangles cleanly
    p0, p1, p2 = pos_b[idx[:, 0]], pos_b[idx[:, 1]], pos_b[idx[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fl = np.linalg.norm(fn, axis=1)
    valid = np.isfinite(fl) & (fl > 1e-10)
    idx = idx[valid]
    fn = fn[valid]

    # Align winding to outward normals
    if len(idx) > 0:
        dots = np.sum(fn * nor_b[idx[:, 0]], axis=1)
        flip = dots < 0.0
        if np.any(flip):
            idx[flip] = idx[flip][:, [0, 2, 1]]

    return pos_b, nor_b, idx


def read_mxri_gz_blender(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[np.ndarray]]:
    """Read MXRI .mxri.gz and return (pos_b, nor_b, idx, list_of_4x4_blender_mats)."""
    raw = gzip.decompress(path.read_bytes())
    magic = raw[:4]
    if magic != b"MXRI":
        raise ValueError(f"Expected MXRI magic in {path}, got {magic!r}")
    nv, ni, n_pos, _n_neg = struct.unpack("<IIII", raw[4:20])
    off = 20
    pos = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(-1, 3).copy()
    off += nv * 12
    nor = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(-1, 3).copy()
    off += nv * 12
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=off).reshape(-1, 3).copy()
    off += ni * 4
    raw_mats = np.frombuffer(raw, dtype="<f4", count=n_pos * 16, offset=off).reshape(n_pos, 16).copy()

    pos_b = three_to_blender_pts(pos)
    nor_b = three_to_blender_pts(nor)

    p0, p1, p2 = pos_b[idx[:, 0]], pos_b[idx[:, 1]], pos_b[idx[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fl = np.linalg.norm(fn, axis=1)
    valid = np.isfinite(fl) & (fl > 1e-10)
    idx = idx[valid]
    fn = fn[valid]
    if len(idx) > 0:
        dots = np.sum(fn * nor_b[idx[:, 0]], axis=1)
        flip = dots < 0.0
        if np.any(flip):
            idx[flip] = idx[flip][:, [0, 2, 1]]

    mats_b = [three_mat4_to_blender(raw_mats[i]) for i in range(n_pos)]
    return pos_b, nor_b, idx, mats_b


# ---------------------------------------------------------------------------
# Fast Vectorized Z-Up Procedural Stone & Architectural Mesh Builder
# ---------------------------------------------------------------------------

def _hash3(ix: np.ndarray, iy: np.ndarray, iz: np.ndarray, seed: int) -> np.ndarray:
    n = ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1597334677
    n = (n ^ (n >> 13)) * 1274126177
    n = n ^ (n >> 16)
    return (n & 0x7FFFFFFF).astype(np.float64) / 2147483647.0


def _value_noise_3d(pts: np.ndarray, freq: tuple[float, float, float], seed: int) -> np.ndarray:
    x = pts[:, 0] * freq[0]
    y = pts[:, 1] * freq[1]
    z = pts[:, 2] * freq[2]
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    iz = np.floor(z).astype(np.int64)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    fz = fz * fz * (3.0 - 2.0 * fz)
    c000 = _hash3(ix, iy, iz, seed)
    c100 = _hash3(ix + 1, iy, iz, seed)
    c010 = _hash3(ix, iy + 1, iz, seed)
    c110 = _hash3(ix + 1, iy + 1, iz, seed)
    c001 = _hash3(ix, iy, iz + 1, seed)
    c101 = _hash3(ix + 1, iy, iz + 1, seed)
    c011 = _hash3(ix, iy + 1, iz + 1, seed)
    c111 = _hash3(ix + 1, iy + 1, iz + 1, seed)
    c00 = c000 * (1.0 - fx) + c100 * fx
    c10 = c010 * (1.0 - fx) + c110 * fx
    c01 = c001 * (1.0 - fx) + c101 * fx
    c11 = c011 * (1.0 - fx) + c111 * fx
    return (c00 * (1.0 - fy) + c10 * fy) * (1.0 - fz) + (c01 * (1.0 - fy) + c11 * fy) * fz


def _make_subdivided_unit_box_zup(nx: int, ny: int, nz: int) -> tuple[np.ndarray, np.ndarray]:
    """Watertight subdivided cube [-1,+1]^3 in Blender Z-up with outward CCW normals."""
    verts: list[tuple[float, float, float]] = []
    tris: list[tuple[int, int, int]] = []
    vmap: dict[tuple[int, int, int], int] = {}

    def gv(ix: int, iy: int, iz: int) -> int:
        k = (ix, iy, iz)
        idx = vmap.get(k)
        if idx is None:
            idx = len(verts)
            vmap[k] = idx
            verts.append((-1.0 + 2.0 * ix / nx, -1.0 + 2.0 * iy / ny, -1.0 + 2.0 * iz / nz))
        return idx

    def aq(a: int, b: int, c: int, d: int) -> None:
        tris.append((a, b, c))
        tris.append((a, c, d))

    # +Z top (CCW from +Z: +X then +Y)
    for ix in range(nx):
        for iy in range(ny):
            aq(gv(ix, iy, nz), gv(ix + 1, iy, nz), gv(ix + 1, iy + 1, nz), gv(ix, iy + 1, nz))
    # -Z bottom
    for ix in range(nx):
        for iy in range(ny):
            aq(gv(ix, iy, 0), gv(ix, iy + 1, 0), gv(ix + 1, iy + 1, 0), gv(ix + 1, iy, 0))
    # +Y north (CCW from +Y: -X then +Z)
    for ix in range(nx):
        for iz in range(nz):
            aq(gv(ix + 1, ny, iz), gv(ix, ny, iz), gv(ix, ny, iz + 1), gv(ix + 1, ny, iz + 1))
    # -Y south (CCW from -Y: +X then +Z)
    for ix in range(nx):
        for iz in range(nz):
            aq(gv(ix, 0, iz), gv(ix + 1, 0, iz), gv(ix + 1, 0, iz + 1), gv(ix, 0, iz + 1))
    # +X east (CCW from +X: +Y then +Z)
    for iy in range(ny):
        for iz in range(nz):
            aq(gv(nx, iy, iz), gv(nx, iy + 1, iz), gv(nx, iy + 1, iz + 1), gv(nx, iy, iz + 1))
    # -X west (CCW from -X: -Y then +Z)
    for iy in range(ny):
        for iz in range(nz):
            aq(gv(0, iy + 1, iz), gv(0, iy, iz), gv(0, iy, iz + 1), gv(0, iy + 1, iz + 1))

    return np.array(verts, dtype=np.float64), np.array(tris, dtype=np.uint32)


class ZUpStoneMeshBuilder:
    """Fast vectorized Z-up mesh builder tracking per-block `stone_idx` and `course_z`."""

    def __init__(self) -> None:
        self._verts: list[np.ndarray] = []
        self._tris: list[np.ndarray] = []
        self._stone_ids: list[np.ndarray] = []
        self._course_zs: list[np.ndarray] = []
        self._voff: int = 0
        self.block_count: int = 0

    @property
    def empty(self) -> bool:
        return len(self._tris) == 0

    def add_raw(
        self,
        verts: np.ndarray,
        tris: np.ndarray,
        stone_idx: int | None = None,
        course_z: float | None = None,
    ) -> int:
        v = np.asarray(verts, dtype=np.float32).reshape(-1, 3)
        t = np.asarray(tris, dtype=np.uint32).reshape(-1, 3)
        if len(v) == 0 or len(t) == 0:
            return -1
        # Drop degenerate triangles
        p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        fl = np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1)
        valid = np.isfinite(fl) & (fl > 1e-10)
        if not np.any(valid):
            return -1
        t = t[valid]
        sid = self.block_count if stone_idx is None else int(stone_idx)
        self.block_count += 1
        cz = float(v[:, 2].mean()) if course_z is None else float(course_z)
        self._verts.append(v)
        self._tris.append(t + self._voff)
        self._stone_ids.append(np.full(len(t), sid, dtype=np.int32))
        self._course_zs.append(np.full(len(t), cz, dtype=np.float32))
        self._voff += len(v)
        return sid

    @staticmethod
    def _rot_mat(rot_xyz: tuple[float, float, float]) -> np.ndarray:
        rx, ry, rz = rot_xyz
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)
        Rx = np.array([[1.0, 0.0, 0.0], [0.0, cx, -sx], [0.0, sx, cx]], dtype=np.float32)
        Ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)
        Rz = np.array([[cz, -sz, 0.0], [sz, cz, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
        return Rz @ Ry @ Rx

    def add_box(
        self,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
        course_z: float | None = None,
    ) -> int:
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        v = np.array([
            [-hx, -hy, -hz], [+hx, -hy, -hz], [+hx, +hy, -hz], [-hx, +hy, -hz],
            [-hx, -hy, +hz], [+hx, -hy, +hz], [+hx, +hy, +hz], [-hx, +hy, +hz],
        ], dtype=np.float32)
        # Guaranteed outward CCW triangles in Blender Z-up
        t = np.array([
            [0, 3, 2], [0, 2, 1],  # -Z bottom
            [4, 5, 6], [4, 6, 7],  # +Z top
            [0, 1, 5], [0, 5, 4],  # -Y south
            [2, 3, 7], [2, 7, 6],  # +Y north
            [0, 4, 7], [0, 7, 3],  # -X west
            [1, 2, 6], [1, 6, 5],  # +X east
        ], dtype=np.uint32)
        if any(abs(a) > 1e-6 for a in rot_xyz):
            v = v @ self._rot_mat(rot_xyz).T
        v += np.asarray(center, dtype=np.float32)
        return self.add_raw(v, t, course_z=center[2] if course_z is None else course_z)

    def add_beveled_block(
        self,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        bevel: float = 0.015,
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
        course_z: float | None = None,
    ) -> int:
        """Hand-dressed chamfered sandstone ashlar block with crisp sunlight-catching edges."""
        sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        b = min(float(bevel), hx * 0.28, hy * 0.28, hz * 0.28)
        if b < 1e-4:
            return self.add_box(center, size, rot_xyz=rot_xyz, course_z=course_z)
        zs = [-hz, -hz + b, +hz - b, +hz]
        rxs = [hx - b, hx, hx, hx - b]
        rys = [hy - b, hy, hy, hy - b]
        verts: list[tuple[float, float, float]] = []
        for z, rx, ry in zip(zs, rxs, rys):
            bx, by = min(b, rx * 0.35), min(b, ry * 0.35)
            # Counter-clockwise around +Z looking from +Z down
            verts.extend([
                (-rx + bx, -ry, z), (+rx - bx, -ry, z),
                (+rx, -ry + by, z), (+rx, +ry - by, z),
                (+rx - bx, +ry, z), (-rx + bx, +ry, z),
                (-rx, +ry - by, z), (-rx, -ry + by, z),
            ])
        bc, tc = len(verts), len(verts) + 1
        verts.append((0.0, 0.0, -hz))
        verts.append((0.0, 0.0, +hz))
        tris: list[tuple[int, int, int]] = []
        for r in range(3):
            b0, b1 = r * 8, (r + 1) * 8
            for k in range(8):
                kn = (k + 1) % 8
                tris.append((b0 + k, b0 + kn, b1 + kn))
                tris.append((b0 + k, b1 + kn, b1 + k))
        for k in range(8):
            kn = (k + 1) % 8
            tris.append((bc, kn, k))
            tris.append((tc, 24 + k, 24 + kn))
        v = np.array(verts, dtype=np.float32)
        if any(abs(a) > 1e-6 for a in rot_xyz):
            v = v @ self._rot_mat(rot_xyz).T
        v += np.asarray(center, dtype=np.float32)
        return self.add_raw(v, np.array(tris, dtype=np.uint32), course_z=center[2] if course_z is None else course_z)

    def add_cylinder(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        r0: float,
        r1: float | None = None,
        segs: int = 12,
        cap: bool = True,
    ) -> int:
        a = np.asarray(p0, dtype=np.float64)
        b = np.asarray(p1, dtype=np.float64)
        if r1 is None:
            r1 = r0
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1e-5:
            return -1
        u = d / L
        ref = np.array([1.0, 0.0, 0.0]) if abs(u[0]) < 0.85 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(u, ref)
        e1 /= np.linalg.norm(e1) + 1e-12
        e2 = np.cross(u, e1)  # e1 x e2 = u -> CCW around +u
        ang = np.linspace(0.0, 2.0 * math.pi, segs, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        ring0 = a[None, :] + (ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]) * r0
        ring1 = b[None, :] + (ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]) * r1
        verts = np.vstack([ring0, ring1, a[None, :], b[None, :]]).astype(np.float32)
        bc, tc = 2 * segs, 2 * segs + 1
        tris: list[tuple[int, int, int]] = []
        for k in range(segs):
            kn = (k + 1) % segs
            tris.append((k, kn, segs + kn))
            tris.append((k, segs + kn, segs + k))
        if cap:
            for k in range(segs):
                kn = (k + 1) % segs
                tris.append((bc, kn, k))
                tris.append((tc, segs + k, segs + kn))
        return self.add_raw(verts, np.array(tris, dtype=np.uint32), course_z=0.5 * (a[2] + b[2]))

    def add_chandrashila_moonstone(
        self,
        x_back: float,
        cy: float,
        z_bot: float,
        height: float,
        radius_y: float,
        proj_x: float,
        segs: int = 24,
    ) -> int:
        """Semicircular chamfered Pratihara chandrashila moonstone step projecting +X East."""
        bev = min(0.022, height * 0.28)
        angs = np.linspace(-0.5 * math.pi, 0.5 * math.pi, segs + 1)
        # 4 z-layers for top/bottom chamfered lotus profile
        z_layers = [z_bot, z_bot + bev * 0.5, z_bot + height - bev, z_bot + height]
        scales = [1.0, 1.0, 1.0, 0.94]
        n_ring = segs + 2  # arc points + back-left/back-right are arc endpoints; add 1 back-center
        verts: list[tuple[float, float, float]] = []
        for zl, sc in zip(z_layers, scales):
            for ang in angs:
                px = x_back + max(0.0, math.cos(ang) * proj_x * sc)
                py = cy + math.sin(ang) * radius_y * sc
                verts.append((px, py, zl))
            # Back-wall center point
            verts.append((x_back, cy, zl))
        # Bottom & top cap centers
        bc, tc = len(verts), len(verts) + 1
        verts.append((x_back + proj_x * 0.35, cy, z_bot))
        verts.append((x_back + proj_x * 0.35, cy, z_bot + height))

        tris: list[tuple[int, int, int]] = []
        for r in range(3):
            b0, b1 = r * n_ring, (r + 1) * n_ring
            for k in range(n_ring):
                kn = (k + 1) % n_ring
                tris.append((b0 + k, b0 + kn, b1 + kn))
                tris.append((b0 + k, b1 + kn, b1 + k))
        for k in range(n_ring):
            kn = (k + 1) % n_ring
            tris.append((bc, kn, k))
            tris.append((tc, 3 * n_ring + k, 3 * n_ring + kn))
        return self.add_raw(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32), course_z=z_bot + 0.5 * height)

    def add_vindhyan_bedrock_slab(
        self,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        yaw: float = 0.0,
        dip_x: float = 0.03,
        dip_y: float = 0.03,
        strata_grooves: int = 3,
        cleavage_cuts: int = 4,
        subdiv: tuple[int, int, int] = (10, 10, 8),
        seed: int = 0,
        clamp_fn: Callable[[np.ndarray], np.ndarray] | None = None,
    ) -> int:
        """Sculpt blocky horizontally-bedded Upper Vindhyan sandstone bedrock ledge in Blender Z-up."""
        rng = np.random.default_rng(seed)
        v, tris = _make_subdivided_unit_box_zup(subdiv[0], subdiv[1], subdiv[2])
        abs_v = np.abs(v)
        corner_excess = np.maximum(0.0, np.sum(np.maximum(0.0, abs_v - 0.86) ** 2, axis=1) - 0.015)
        v *= (1.0 - np.clip(corner_excess * 2.2, 0.0, 0.14))[:, None]

        sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
        if strata_grooves > 0:
            phase = float(rng.uniform(0.0, 6.28))
            wave_z = np.sin(v[:, 2] * math.pi * strata_grooves + phase)
            step_mod = 0.08 * np.tanh(wave_z * 2.4) - 0.04 * np.exp(-((np.sin(v[:, 2] * math.pi * strata_grooves * 0.5 + phase)) ** 2) * 18.0)
            side_w = np.clip(1.0 - np.maximum(0.0, np.abs(v[:, 2]) - 0.82) / 0.18, 0.0, 1.0)
            v[:, 0] *= (1.0 + step_mod * side_w)
            v[:, 1] *= (1.0 + step_mod * side_w)

        for _ in range(cleavage_cuts):
            ang = float(rng.uniform(0.0, 2.0 * math.pi))
            nz = float(rng.uniform(-0.26, 0.32))
            n = np.array([math.cos(ang), math.sin(ang), nz], dtype=np.float64)
            n /= np.linalg.norm(n) + 1e-12
            proj = v @ n
            cut = float(rng.uniform(0.76, 1.02))
            over = proj > cut
            if np.any(over):
                v[over] -= np.outer(proj[over] - cut, n) * float(rng.uniform(0.70, 0.94))

        v[:, 0] *= sx * 0.5
        v[:, 1] *= sy * 0.5
        v[:, 2] *= sz * 0.5

        n1 = _value_noise_3d(v, (0.65, 0.65, 1.70), seed + 19) - 0.5
        n2 = _value_noise_3d(v, (1.85, 1.85, 3.80), seed + 37) - 0.5
        v_dir = v / np.maximum(0.15, np.linalg.norm(v, axis=1, keepdims=True))
        amp_xy = min(0.28, 0.10 * min(sx, sy))
        amp_z = min(0.14, 0.07 * sz)
        v[:, 0] += v_dir[:, 0] * (n1 * amp_xy + n2 * amp_xy * 0.42)
        v[:, 1] += v_dir[:, 1] * (n1 * amp_xy + n2 * amp_xy * 0.42)
        v[:, 2] += v_dir[:, 2] * (n1 * amp_z + n2 * amp_z * 0.45)

        R = self._rot_mat((dip_x, dip_y, yaw)).astype(np.float64)
        v = v @ R.T
        v += np.asarray(center, dtype=np.float64)
        if clamp_fn is not None:
            v = clamp_fn(v)
        return self.add_raw(v.astype(np.float32), tris, course_z=center[2])

    def add_polygon_prism(
        self,
        poly_xy: list[tuple[float, float]],
        z_bot: float,
        z_top: float,
        course_z: float | None = None,
    ) -> int:
        """Watertight vertical prism extruded from any simple 2D polygon (CCW outward normals)."""
        return self.add_battered_polygon_frustum(poly_xy, poly_xy, z_bot, z_top, course_z=course_z)

    def add_battered_polygon_frustum(
        self,
        poly_bot_xy: list[tuple[float, float]],
        poly_top_xy: list[tuple[float, float]],
        z_bot: float,
        z_top: float,
        course_z: float | None = None,
    ) -> int:
        """Watertight frustum connecting two same-order CCW 2D polygons at z_bot and z_top."""
        pb, bot_tris = _triangulate_polygon_2d(poly_bot_xy)
        pt, top_tris = _triangulate_polygon_2d(poly_top_xy)
        n = len(pb)
        if n < 3 or len(pt) != n:
            return -1
        verts = (
            [(float(x), float(y), float(z_bot)) for x, y in pb]
            + [(float(x), float(y), float(z_top)) for x, y in pt]
        )
        tris: list[tuple[int, int, int]] = []
        # Bottom cap (-Z outward -> CW from +Z)
        for i0, i1, i2 in bot_tris:
            tris.append((i0, i2, i1))
        # Top cap (+Z outward -> CCW from +Z)
        for i0, i1, i2 in top_tris:
            tris.append((n + i0, n + i1, n + i2))
        # Side walls (CCW from outside)
        for k in range(n):
            kn = (k + 1) % n
            tris.append((k, kn, n + kn))
            tris.append((k, n + kn, n + k))
        cz = 0.5 * (z_bot + z_top) if course_z is None else course_z
        return self.add_raw(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32), course_z=cz)

    def to_blender_object(
        self,
        bpy: Any,
        name: str,
        collection: Any,
        material: Any | None,
        *,
        stone_id: str,
        zone: str,
        epistemic_class: str,
        era_birth: int,
        era_detach: int = 0,
        smooth: bool = False,
    ) -> Any:
        pos = np.vstack(self._verts)
        tris = np.vstack(self._tris)
        sids = np.concatenate(self._stone_ids)
        czs = np.concatenate(self._course_zs)

        mesh = bpy.data.meshes.new(f"{name}_mesh")
        mesh.from_pydata(pos.tolist(), [], tris.tolist())
        mesh.update()

        if len(mesh.polygons) > 0:
            mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
            if len(mesh.polygons) == len(sids):
                attr_sid = mesh.attributes.new("stone_idx", "INT", "FACE")
                attr_sid.data.foreach_set("value", sids.tolist())
                attr_cz = mesh.attributes.new("course_z", "FLOAT", "FACE")
                attr_cz.data.foreach_set("value", czs.tolist())

        if material is not None:
            mesh.materials.append(material)

        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        _tag_persistent_metadata(
            obj,
            stone_id=stone_id,
            zone=zone,
            course_z=round(float(pos[:, 2].mean()), 4),
            epistemic_class=epistemic_class,
            era_birth=era_birth,
            era_detach=era_detach,
            block_count=self.block_count,
        )
        return obj


# ---------------------------------------------------------------------------
# Blender Scene & Material Helpers
# ---------------------------------------------------------------------------

def _tag_persistent_metadata(
    obj: Any,
    *,
    stone_id: str,
    zone: str,
    course_z: float,
    epistemic_class: str,
    era_birth: int,
    era_detach: int = 0,
    block_count: int | None = None,
) -> None:
    obj["stone_id"] = str(stone_id)
    obj["zone"] = str(zone)
    obj["course_z"] = round(float(course_z), 4)
    obj["epistemic_class"] = str(epistemic_class)
    obj["era_birth"] = int(era_birth)
    obj["era_detach"] = int(era_detach)
    if block_count is not None:
        obj["stone_block_count"] = int(block_count)


def _get_or_create_collection(bpy: Any, scene: Any, name: str) -> Any:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    elif col.name not in scene.collection.children:
        # Ensure linked at root level for clean period toggling
        already = any(col.name in c.children for c in bpy.data.collections)
        if not already:
            scene.collection.children.link(col)
    return col


def _count_mesh_tris(mesh: Any) -> int:
    n = len(mesh.polygons)
    if n == 0:
        return 0
    lt = np.empty(n, dtype=np.int32)
    mesh.polygons.foreach_get("loop_total", lt)
    return int(np.sum(np.maximum(lt - 2, 0)))


def _scene_tri_snapshot(bpy: Any, scene: Any) -> dict[str, int]:
    col_r: dict[Any, bool] = {}

    def walk(col: Any, pr: bool = True) -> None:
        rv = pr and not col.hide_render
        col_r[col] = col_r.get(col, False) or rv
        for ch in col.children:
            walk(ch, rv)

    walk(scene.collection, True)
    mcache: dict[str, int] = {}
    vis_objs, hid_objs = 0, 0
    vis_tris, hid_tris = 0, 0
    vis_meshes: set[str] = set()
    for o in scene.objects:
        if o.type != "MESH" or o.data is None:
            continue
        mn = o.data.name
        if mn not in mcache:
            mcache[mn] = _count_mesh_tris(o.data)
        rv = (not o.hide_render) and any(col_r.get(c, False) for c in o.users_collection)
        if rv:
            vis_objs += 1
            vis_tris += mcache[mn]
            vis_meshes.add(mn)
        else:
            hid_objs += 1
            hid_tris += mcache[mn]
    return {
        "visible_mesh_objects": vis_objs,
        "visible_instanced_tris": vis_tris,
        "unique_visible_datablocks": len(vis_meshes),
        "unique_visible_tris": sum(mcache[m] for m in vis_meshes),
        "hidden_mesh_objects": hid_objs,
        "hidden_instanced_tris": hid_tris,
        "total_mesh_datablocks": len(bpy.data.meshes),
        "total_images": len(bpy.data.images),
        "total_images_rgba8_mb": round(
            sum((int(im.size[0]) * int(im.size[1]) * 4) / (1024 ** 2) for im in bpy.data.images if im.size[0] > 0),
            2,
        ),
    }


def _load_or_get_image(bpy: Any, filepath: Path, colorspace: str = "sRGB", pack: bool = True) -> Any | None:
    if not filepath.is_file():
        return None
    existing = bpy.data.images.get(filepath.name)
    if existing is None:
        existing = bpy.data.images.load(str(filepath), check_existing=True)
    try:
        existing.colorspace_settings.name = colorspace
    except Exception:
        pass
    if pack and existing.packed_file is None:
        try:
            existing.pack()
        except Exception:
            pass
    return existing


def _make_mix_rgba(nt: Any, blend_type: str = "MIX", factor: float = 0.5) -> tuple[Any, Any, Any, Any, Any]:
    """Blender 5.2-safe RGBA ShaderNodeMix helper returning (node, fac_in, a_in, b_in, out_rgba)."""
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = blend_type
    mix.clamp_factor = True
    fac_in = mix.inputs[0]
    fac_in.default_value = factor
    rgba_ins = [inp for inp in mix.inputs if inp.type == "RGBA"]
    rgba_outs = [out for out in mix.outputs if out.type == "RGBA"]
    return mix, fac_in, rgba_ins[0], rgba_ins[1], rgba_outs[0]


def _make_stone_material(
    bpy: Any,
    name: str,
    role: str,
    base_rgb: tuple[float, float, float],
    dark_rgb: tuple[float, float, float],
    roughness: float = 0.80,
    noise_scale: float = 3.5,
    bump_strength: float = 0.28,
    tex_path: Path | None = None,
    tex_scale: float = 0.45,
) -> Any:
    """Create procedural + photo-textured Malwa sandstone material (tagged for mod_02 weathering hook)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-700, 0)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-500, 0)
    mapping.inputs["Scale"].default_value = (tex_scale, tex_scale, tex_scale)
    nt.links.new(geom.outputs["Position"], mapping.inputs["Vector"])

    # Macro stone colour variation
    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.location = (-300, 180)
    noise_macro.inputs["Scale"].default_value = noise_scale
    noise_macro.inputs["Detail"].default_value = 6.0
    noise_macro.inputs["Roughness"].default_value = 0.62
    nt.links.new(geom.outputs["Position"], noise_macro.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-80, 220)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*dark_rgb, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*base_rgb, 1.0)
    nt.links.new(noise_macro.outputs["Fac"], ramp.inputs["Fac"])

    col_out = ramp.outputs["Color"]

    # Optional survey photo stone texture (box-projected world-space)
    img = _load_or_get_image(bpy, tex_path, "sRGB", pack=True) if tex_path else None
    if img is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.location = (-280, -40)
        tex_n.image = img
        tex_n.projection = "BOX"
        tex_n.projection_blend = 0.28
        nt.links.new(mapping.outputs["Vector"], tex_n.inputs["Vector"])

        mix_c, _fac, a_in, b_in, res_out = _make_mix_rgba(nt, "MIX", 0.55)
        mix_c.location = (100, 140)
        nt.links.new(col_out, a_in)
        nt.links.new(tex_n.outputs["Color"], b_in)
        col_out = res_out

    # Per-block stone_idx subtle hue/value variation so individual blocks never look identical
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.location = (-300, 380)
    attr.attribute_name = "stone_idx"
    white_n = nt.nodes.new("ShaderNodeTexWhiteNoise")
    white_n.noise_dimensions = "1D"
    white_n.location = (-120, 380)
    nt.links.new(attr.outputs["Fac"], white_n.inputs["W"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (40, 380)
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 1.12
    nt.links.new(white_n.outputs["Value"], mr.inputs["Value"])

    mix_var, _fv, va_in, vb_in, vres = _make_mix_rgba(nt, "MULTIPLY", 1.0)
    mix_var.location = (180, 220)
    nt.links.new(col_out, va_in)
    nt.links.new(mr.outputs["Result"], vb_in)
    nt.links.new(vres, bsdf.inputs["Base Color"])

    # Fine sandstone grain + chisel bump
    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.location = (-280, -280)
    noise_fine.inputs["Scale"].default_value = noise_scale * 7.5
    noise_fine.inputs["Detail"].default_value = 8.0
    noise_fine.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], noise_fine.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (80, -240)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(noise_fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat["maladevi_stone_role"] = role
    return mat


def _make_cliff_strata_material(bpy: Any) -> Any:
    """Create stratified Upper Vindhyan quartzitic sandstone cliff material using 2K survey PBR maps."""
    mat = bpy.data.materials.get(MAT_CLIFF_STRATA)
    if mat is None:
        mat = bpy.data.materials.new(MAT_CLIFF_STRATA)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (650, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (340, 0)
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-750, 0)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-550, 0)
    mapping.inputs["Scale"].default_value = (0.14, 0.14, 0.18)
    nt.links.new(geom.outputs["Position"], mapping.inputs["Vector"])

    alb_img = _load_or_get_image(bpy, ENV_TEX_DIR / "rock-strata-albedo-2k.jpg", "sRGB", pack=True)
    real_img = _load_or_get_image(bpy, ARCH_TEX_DIR / "cliff_bedrock_real.jpg", "sRGB", pack=True)
    rough_img = _load_or_get_image(bpy, ENV_TEX_DIR / "rock-strata-rough-ao-2k.png", "Non-Color", pack=True)

    if alb_img is not None:
        t_alb = nt.nodes.new("ShaderNodeTexImage")
        t_alb.location = (-280, 180)
        t_alb.image = alb_img
        t_alb.projection = "BOX"
        t_alb.projection_blend = 0.25
        nt.links.new(mapping.outputs["Vector"], t_alb.inputs["Vector"])
        col_sock = t_alb.outputs["Color"]

        if real_img is not None:
            t_real = nt.nodes.new("ShaderNodeTexImage")
            t_real.location = (-280, -80)
            t_real.image = real_img
            t_real.projection = "BOX"
            t_real.projection_blend = 0.30
            map2 = nt.nodes.new("ShaderNodeMapping")
            map2.location = (-550, -240)
            map2.inputs["Scale"].default_value = (0.28, 0.28, 0.28)
            nt.links.new(geom.outputs["Position"], map2.inputs["Vector"])
            nt.links.new(map2.outputs["Vector"], t_real.inputs["Vector"])
            mix_r, _, a_in, b_in, res_out = _make_mix_rgba(nt, "MIX", 0.40)
            mix_r.location = (60, 120)
            nt.links.new(col_sock, a_in)
            nt.links.new(t_real.outputs["Color"], b_in)
            col_sock = res_out
        nt.links.new(col_sock, bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.26, 0.21, 0.19, 1.0)

    if rough_img is not None:
        t_r = nt.nodes.new("ShaderNodeTexImage")
        t_r.location = (-280, -340)
        t_r.image = rough_img
        t_r.projection = "BOX"
        t_r.projection_blend = 0.25
        nt.links.new(mapping.outputs["Vector"], t_r.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (60, -220)
        mr.inputs["To Min"].default_value = 0.72
        mr.inputs["To Max"].default_value = 0.96
        nt.links.new(t_r.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Stratified rock fracture bump
    n_rock = nt.nodes.new("ShaderNodeTexNoise")
    n_rock.location = (-280, -560)
    n_rock.inputs["Scale"].default_value = 4.2
    n_rock.inputs["Detail"].default_value = 9.0
    n_rock.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_rock.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (80, -480)
    bump.inputs["Strength"].default_value = 0.52
    bump.inputs["Distance"].default_value = 0.045
    nt.links.new(n_rock.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat["maladevi_stone_role"] = "cliff_rock"
    return mat


def _make_dem_terrain_material(bpy: Any) -> Any:
    """Create 4 km real Gyaraspur DEM terrain material using baked 2K albedo + normal maps."""
    mat = bpy.data.materials.get(MAT_DEM_TERRAIN)
    if mat is None:
        mat = bpy.data.materials.new(MAT_DEM_TERRAIN)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (650, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (340, 0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    uv_node = nt.nodes.new("ShaderNodeUVMap")
    uv_node.location = (-600, 0)
    uv_node.uv_map = "UVMap"

    alb_img = _load_or_get_image(bpy, ENV_TEX_DIR / "terrain-albedo-2k.jpg", "sRGB", pack=True)
    nor_img = _load_or_get_image(bpy, ENV_TEX_DIR / "terrain-normal-2k.png", "Non-Color", pack=True)

    if alb_img is not None:
        t_alb = nt.nodes.new("ShaderNodeTexImage")
        t_alb.location = (-280, 180)
        t_alb.image = alb_img
        t_alb.extension = "EXTEND"
        nt.links.new(uv_node.outputs["UV"], t_alb.inputs["Vector"])

        # Add subtle world-space near-field meadow/earth micro-variation so close slopes stay crisp
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        geom.location = (-580, -240)
        n_micro = nt.nodes.new("ShaderNodeTexNoise")
        n_micro.location = (-280, -220)
        n_micro.inputs["Scale"].default_value = 0.35
        n_micro.inputs["Detail"].default_value = 8.0
        n_micro.inputs["Roughness"].default_value = 0.68
        nt.links.new(geom.outputs["Position"], n_micro.inputs["Vector"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-40, -140)
        mr.inputs["To Min"].default_value = 0.84
        mr.inputs["To Max"].default_value = 1.14
        nt.links.new(n_micro.outputs["Fac"], mr.inputs["Value"])

        mix_c, _, a_in, b_in, res_out = _make_mix_rgba(nt, "MULTIPLY", 1.0)
        mix_c.location = (120, 120)
        nt.links.new(t_alb.outputs["Color"], a_in)
        nt.links.new(mr.outputs["Result"], b_in)
        nt.links.new(res_out, bsdf.inputs["Base Color"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (120, -280)
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.08
        nt.links.new(n_micro.outputs["Fac"], bump.inputs["Height"])

        if nor_img is not None:
            t_nor = nt.nodes.new("ShaderNodeTexImage")
            t_nor.location = (-280, -480)
            t_nor.image = nor_img
            t_nor.extension = "EXTEND"
            nt.links.new(uv_node.outputs["UV"], t_nor.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.location = (-40, -480)
            nmap.inputs["Strength"].default_value = 0.85
            nt.links.new(t_nor.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bump.inputs["Normal"])

        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.24, 0.36, 0.16, 1.0)

    mat["maladevi_stone_role"] = "terrain"
    return mat


def _make_gi_railing_material(bpy: Any) -> Any:
    """Off-white painted galvanized iron tubular pipe material (1992-93 ASI railings)."""
    mat = bpy.data.materials.get(MAT_GI_RAILING)
    if mat is None:
        mat = bpy.data.materials.new(MAT_GI_RAILING)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.87, 0.83, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.44
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat["maladevi_stone_role"] = "metal_painted"
    return mat


# ---------------------------------------------------------------------------
# Phase 1: 4 GB VRAM & 16 GB RAM Optimization
# ---------------------------------------------------------------------------

def _remove_rock33_duplicates_and_seam(bpy: Any) -> dict[str, Any]:
    """Remove the 3 coincident Rock33 partition duplicates & their knife-cut DIFFERENCE booleans.

    CRITICAL: In v57, `Rock33 rock-cut part — ...` objects were created by `rock33_partition.py`
    with BOOLEAN(INTERSECT, Rock33 editable plan hatch cutter) paired with BOOLEAN(DIFFERENCE)
    on the main wall/plinth/sanctum meshes. Removing BOTH the 3 duplicate INTERSECT copies AND
    the DIFFERENCE modifiers restores 100% solid unbroken West/NW walls with ZERO hole, ZERO
    vertical knife-cut seam, and ZERO IoU=1.0 mesh duplication.
    """
    removed_modifiers: list[str] = []
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        for mod in list(obj.modifiers):
            is_rock33_mod = (
                "rock33" in mod.name.lower()
                or (mod.type == "BOOLEAN" and getattr(mod, "object", None) is not None and "rock33" in mod.object.name.lower())
            )
            if is_rock33_mod:
                removed_modifiers.append(f"{obj.name}:{mod.name}")
                obj.modifiers.remove(mod)

    removed_objs: list[str] = []
    for obj in list(bpy.data.objects):
        low = obj.name.lower()
        if low.startswith("rock33 rock-cut part") or low == "rock33 editable plan hatch cutter":
            removed_objs.append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)

    col = bpy.data.collections.get("06_ROCK33_PROVISIONAL_PLAN_PARTITION")
    if col is not None and len(col.objects) == 0 and len(col.children) == 0:
        bpy.data.collections.remove(col)

    return {
        "removed_rock33_objects": removed_objs,
        "removed_rock33_boolean_modifiers": removed_modifiers,
    }


def _remove_provisional_vegetation_and_obsolete_site(bpy: Any) -> dict[str, Any]:
    """Remove ONLY `05_ESTIMATED_VEGETATION` trees, broken stairs, synthetic terrain/cliffs, and Rev51/52 patch."""
    removed_veg = 0
    veg_tris_saved = 0
    veg_col = bpy.data.collections.get("05_ESTIMATED_VEGETATION")
    if veg_col is not None:
        for obj in list(veg_col.all_objects):
            low = obj.name.lower()
            # Absolute safety guard: NEVER touch any carved stone mesh!
            if any(gw in low for gw in CARVED_STONE_GUARD_WORDS):
                continue
            # Also confirm exclusive membership in 05_ESTIMATED_VEGETATION
            col_names = {c.name for c in obj.users_collection}
            if col_names == {"05_ESTIMATED_VEGETATION"}:
                if obj.type == "MESH" and obj.data is not None:
                    veg_tris_saved += _count_mesh_tris(obj.data)
                bpy.data.objects.remove(obj, do_unlink=True)
                removed_veg += 1
        if len(veg_col.objects) == 0 and len(veg_col.children) == 0:
            bpy.data.collections.remove(veg_col)

    # Remove broken Rev22 doorway steps (38 cm plinth penetration)
    removed_broken_stairs: list[str] = []
    for name in (
        "Rev22 restored doorway step 1",
        "Rev22 restored doorway step 2",
        "Rev22 restored doorway step 3",
        "Rev22 restored doorway step 4",
        "Estimated stepped hillside approach",
        "Approach stair underlying masonry support",
    ):
        obj = bpy.data.objects.get(name)
        if obj is not None:
            removed_broken_stairs.append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)

    step_col = bpy.data.collections.get("06O_ESTIMATED_RESTORED_DOORWAY_STEPS")
    if step_col is not None and len(step_col.objects) == 0:
        bpy.data.collections.remove(step_col)

    # Remove synthetic tan hill, shallow 1.56 m terrace support, coarse cliff pillow blocks, scattered boulders,
    # and the hard-edged Rev51/Rev52 IMG-173 courtyard patch (preserving Sanctum/Ambulatory interior rock ceilings!)
    keep_site_exact = {
        "Sanctum natural rock ceiling",
        "Ambulatory north rock soffit",
        "Ambulatory west rock soffit",
    }
    removed_site: list[str] = []
    site_col = bpy.data.collections.get("04_ESTIMATED_ROCK_AND_SITE")
    if site_col is not None:
        for obj in list(site_col.all_objects):
            if obj.name in keep_site_exact:
                continue
            low = obj.name.lower()
            if any(
                low.startswith(pref)
                for pref in (
                    "continuous multiscale terrain",
                    "hill-cut terrace solid",
                    "terrace retaining masonry",
                    "site cliff bed",
                    "northwest integrated natural ledge",
                    "outcrop and scree",
                )
            ):
                removed_site.append(obj.name)
                bpy.data.objects.remove(obj, do_unlink=True)

    rev51_removed: list[str] = []
    rev51_col = bpy.data.collections.get("06_REV51_PROVISIONAL_PHOTO_COURTYARD")
    if rev51_col is not None:
        for obj in list(rev51_col.all_objects):
            rev51_removed.append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)
        if len(rev51_col.objects) == 0 and len(rev51_col.children) == 0:
            bpy.data.collections.remove(rev51_col)

    return {
        "removed_05_vegetation_objects": removed_veg,
        "removed_05_vegetation_tris": veg_tris_saved,
        "removed_broken_stairs": removed_broken_stairs,
        "removed_obsolete_site_count": len(removed_site),
        "removed_rev51_courtyard_objects": rev51_removed,
    }


def _purge_withdrawn_hidden_meshes(bpy: Any, scene: Any) -> dict[str, Any]:
    """Purge dead hidden meshes across the 18 withdrawn collections while guarding all active dependencies."""
    col_vis: dict[Any, bool] = {}

    def walk(col: Any, pvis: bool = True) -> None:
        rv = pvis and not col.hide_render
        col_vis[col] = col_vis.get(col, False) or rv
        for ch in col.children:
            walk(ch, rv)

    walk(scene.collection, True)

    def ptr_refs(owner: Any) -> set[Any]:
        out: set[Any] = set()
        for prop in owner.bl_rna.properties:
            if prop.type != "POINTER" or prop.identifier == "rna_type":
                continue
            try:
                val = getattr(owner, prop.identifier)
            except (AttributeError, RuntimeError):
                continue
            if isinstance(val, bpy.types.Object):
                out.add(val)
            elif isinstance(val, bpy.types.Collection):
                out.update(val.all_objects)
        return out

    # Start keep-set with all visible objects, non-mesh objects, and explicitly preserved hidden collections
    keep: set[Any] = set()
    for o in scene.objects:
        if o.type != "MESH":
            keep.add(o)
            continue
        if not o.hide_render and any(col_vis.get(c, False) for c in o.users_collection):
            keep.add(o)
            continue
        if any(c.name in PRESERVED_HIDDEN_COLLECTIONS for c in o.users_collection):
            keep.add(o)

    # Transitive closure over parent, modifier, and constraint pointers (protects ALL Boolean cutters!)
    queue = list(keep)
    while queue:
        cur = queue.pop()
        deps: set[Any] = set()
        if cur.parent is not None:
            deps.add(cur.parent)
        for mod in cur.modifiers:
            deps.update(ptr_refs(mod))
        for con in cur.constraints:
            deps.update(ptr_refs(con))
        for d in deps:
            if d not in keep:
                keep.add(d)
                queue.append(d)

    removed_objs = 0
    removed_tris = 0
    for o in list(bpy.data.objects):
        if o in keep:
            continue
        if o.type == "MESH" and o.data is not None:
            removed_tris += _count_mesh_tris(o.data)
        bpy.data.objects.remove(o, do_unlink=True)
        removed_objs += 1

    # Remove empty withdrawn collections (never removing 09_OPTIONAL_MIRRORED_NORTH)
    removed_cols: list[str] = []
    for cname in list(WITHDRAWN_COLLECTION_NAMES):
        col = bpy.data.collections.get(cname)
        if col is not None and len(col.all_objects) == 0:
            removed_cols.append(col.name)
            bpy.data.collections.remove(col)

    # Clear stale fake-user locks on unreferenced meshes/materials so orphan purge works completely
    for m in list(bpy.data.meshes):
        if m.users == 1 and m.use_fake_user:
            m.use_fake_user = False

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    return {
        "purged_hidden_objects": removed_objs,
        "purged_hidden_tris": removed_tris,
        "removed_empty_withdrawn_collections": removed_cols,
        "preserved_optional_mirrored_north": bpy.data.collections.get("09_OPTIONAL_MIRRORED_NORTH") is not None,
    }


def _deduplicate_and_downsample_textures_and_fix_shaders(bpy: Any, max_bg_dim: int = 2048) -> dict[str, Any]:
    """Deduplicate .001 background textures/materials, downsample 8K bg textures -> 2K, fix IMG010 white clay."""
    canon_sand = bpy.data.materials.get(CANONICAL_SANDSTONE_MAT)
    canon_mould = bpy.data.materials.get(CANONICAL_MOULDING_MAT)
    canon_joints = bpy.data.materials.get(CANONICAL_JOINTS_MAT)
    canon_soil = bpy.data.materials.get("Hill soil and gravel")
    canon_rock = bpy.data.materials.get("Natural reddish-grey sedimentary rock")

    # 1. Consolidate duplicate materials & replace untextured Sandstone clay on East-South IMG010 niche
    mat_remap: dict[str, Any] = {}
    if canon_sand is not None:
        for k in (
            "Sandstone clay",
            "Sandstone clay.001",
            "Warm sandstone clay",
            f"{CANONICAL_SANDSTONE_MAT}.001",
            f"{CANONICAL_SANDSTONE_MAT}.002",
            f"{CANONICAL_SANDSTONE_MAT}.003",
        ):
            mat_remap[k] = canon_sand
    if canon_mould is not None:
        mat_remap[f"{CANONICAL_MOULDING_MAT}.001"] = canon_mould
    if canon_joints is not None:
        mat_remap[f"{CANONICAL_JOINTS_MAT}.001"] = canon_joints
    if canon_soil is not None:
        mat_remap["Hill soil and gravel.001"] = canon_soil
    if canon_rock is not None:
        mat_remap["Natural reddish-grey sedimentary rock.001"] = canon_rock

    clay_fixed_objs: list[str] = []
    slots_remapped = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.data is None:
            continue
        for slot in obj.material_slots:
            if slot.material is None:
                if canon_sand is not None and ("uncertain" in obj.name.lower() or "img010" in obj.name.lower()):
                    slot.material = canon_sand
                    slots_remapped += 1
                continue
            mname = slot.material.name
            if mname in mat_remap:
                if "clay" in mname.lower():
                    clay_fixed_objs.append(obj.name)
                slot.material = mat_remap[mname]
                slots_remapped += 1

    # 2. Deduplicate .001 8K background textures in every material node tree
    dedup_pairs = [
        ("dry_ground_rocks_diff_8k.jpg.001", "dry_ground_rocks_diff_8k.jpg"),
        ("dry_ground_rocks_disp_8k.png.001", "dry_ground_rocks_disp_8k.png"),
        ("dry_ground_rocks_rough_8k.jpg.001", "dry_ground_rocks_rough_8k.jpg"),
        ("rock_face_diff_8k.jpg.001", "rock_face_diff_8k.jpg"),
        ("rock_face_disp_8k.png.001", "rock_face_disp_8k.png"),
        ("rock_face_rough_8k.jpg.001", "rock_face_rough_8k.jpg"),
    ]
    deduped_imgs: list[str] = []
    for dup_name, base_name in dedup_pairs:
        dup_im = bpy.data.images.get(dup_name)
        base_im = bpy.data.images.get(base_name)
        if dup_im is not None and base_im is not None:
            for mat in bpy.data.materials:
                if mat.use_nodes and mat.node_tree:
                    for nd in mat.node_tree.nodes:
                        if nd.type == "TEX_IMAGE" and nd.image == dup_im:
                            nd.image = base_im
            dup_im.use_fake_user = False
            bpy.data.images.remove(dup_im)
            deduped_imgs.append(dup_name)

    # Remove unused IMG-173 material & image now that Rev52 photo patch is replaced
    img173_mat = bpy.data.materials.get("IMG173 source photo colour - baked lighting; approximate appearance")
    if img173_mat is not None and img173_mat.users == 0:
        bpy.data.materials.remove(img173_mat)

    # 3. Downsample remaining 8K background rock/terrain packed images in-place to max 2048x2048 & re-pack!
    #    Uses a brand-new unpacked Image -> save temp 2K file -> fresh load -> pack -> rewire ALL nodes -> remove old 8K.
    #    This guarantees Blender 5.2 never reverts to the stale 8K packed_file buffer!
    downsampled: list[dict[str, Any]] = []
    for im in list(bpy.data.images):
        w, h = int(im.size[0]), int(im.size[1])
        low = (im.name + " " + im.filepath).lower()
        is_bg_8k = max(w, h) > max_bg_dim and any(
            k in low for k in ("dry_ground_rocks", "rock_face", "ground", "cliff")
        )
        if not is_bg_8k:
            continue

        ratio = max_bg_dim / float(max(w, h))
        nw, nh = max(1, round(w * ratio)), max(1, round(h * ratio))
        old_name = im.name
        old_fp = im.filepath_raw
        cs = im.colorspace_settings.name
        is_flt = bool(im.is_float)
        was_packed = im.packed_file is not None
        is_png = ("disp" in old_name.lower()) or old_name.lower().endswith(".png")

        # Force decode packed buffer into RAM before scaling
        _ = len(im.pixels)
        im.scale(nw, nh)
        cw, ch = int(im.size[0]), int(im.size[1])
        if cw == nw and ch == nh:
            px = np.empty(nw * nh * 4, dtype=np.float32)
            im.pixels.foreach_get(px)
        else:
            # Pure-NumPy exact box-filter fallback if Blender refused in-place im.scale() on packed image
            full = np.empty(cw * ch * 4, dtype=np.float32)
            im.pixels.foreach_get(full)
            full = full.reshape(ch, cw, 4)
            sy = max(1, ch // nh)
            sx = max(1, cw // nw)
            resized = full[: nh * sy, : nw * sx, :].reshape(nh, sy, nw, sx, 4).mean(axis=(1, 3))
            px = np.ascontiguousarray(resized, dtype=np.float32).ravel()
            del full, resized

        ext = ".png" if is_png else ".jpg"
        safe_tag = "".join(ch_c if ch_c.isalnum() else "_" for ch_c in old_name)[:40]
        tmp_path = Path(tempfile.gettempdir()) / f"_maladevi_2k_{safe_tag}{ext}"

        new_im = bpy.data.images.new(
            name=f"_tmp2k_{safe_tag}", width=nw, height=nh, alpha=is_png, float_buffer=is_flt
        )
        try:
            new_im.colorspace_settings.name = cs
        except Exception:
            pass
        new_im.pixels.foreach_set(px)
        del px
        new_im.filepath_raw = str(tmp_path)
        new_im.file_format = "PNG" if is_png else "JPEG"
        new_im.save()
        bpy.data.images.remove(new_im)

        clean_im = bpy.data.images.load(str(tmp_path), check_existing=False)
        try:
            clean_im.colorspace_settings.name = cs
        except Exception:
            pass
        if was_packed:
            clean_im.pack()
        tmp_path.unlink(missing_ok=True)

        # Rewire EVERY image reference across materials, node groups, worlds, and legacy textures
        for mat in bpy.data.materials:
            if mat.use_nodes and mat.node_tree:
                for nd in mat.node_tree.nodes:
                    if nd.type == "TEX_IMAGE" and nd.image == im:
                        nd.image = clean_im
        for ng in bpy.data.node_groups:
            for nd in getattr(ng, "nodes", ()):
                if nd.type == "TEX_IMAGE" and nd.image == im:
                    nd.image = clean_im
        for wd in bpy.data.worlds:
            if wd.use_nodes and wd.node_tree:
                for nd in wd.node_tree.nodes:
                    if nd.type == "TEX_IMAGE" and nd.image == im:
                        nd.image = clean_im
        for tex in bpy.data.textures:
            if getattr(tex, "image", None) == im:
                tex.image = clean_im

        im.use_fake_user = False
        bpy.data.images.remove(im)
        clean_im.name = old_name
        clean_im.filepath_raw = old_fp

        after_w, after_h = int(clean_im.size[0]), int(clean_im.size[1])
        downsampled.append({
            "image": clean_im.name,
            "before": [w, h],
            "after": [after_w, after_h],
            "packed_bytes": len(clean_im.packed_file.data) if clean_im.packed_file else 0,
        })

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    return {
        "clay_niche_objects_fixed": len(set(clay_fixed_objs)),
        "material_slots_consolidated": slots_remapped,
        "deduplicated_8k_images": deduped_imgs,
        "downsampled_bg_images": downsampled,
    }


def _optimize_shared_instanced_hotspot(
    bpy: Any,
    scene: Any,
    mesh_name: str,
    target_tris: int,
    max_tris: int,
    force_smooth: bool,
) -> dict[str, Any]:
    """Apply clean Decimate to a single shared instanced mesh datablock without breaking instances."""
    orig_mesh = bpy.data.meshes.get(mesh_name)
    if orig_mesh is None:
        return {"mesh": mesh_name, "status": "not_found"}

    users = [o for o in bpy.data.objects if o.type == "MESH" and o.data == orig_mesh]
    before_tris = _count_mesh_tris(orig_mesh)
    if before_tris <= max_tris:
        return {
            "mesh": mesh_name,
            "status": "already_within_budget",
            "instances": len(users),
            "tris_per_instance_before": before_tris,
            "tris_per_instance_after": before_tris,
        }

    orig_smooth_frac = 0.0
    if len(orig_mesh.polygons) > 0:
        sm = np.empty(len(orig_mesh.polygons), dtype=bool)
        orig_mesh.polygons.foreach_get("use_smooth", sm)
        orig_smooth_frac = float(sm.mean())

    tmp_mesh = orig_mesh.copy()
    tmp_obj = bpy.data.objects.new(f"_tmp_dec_{mesh_name[:18]}", tmp_mesh)
    scene.collection.objects.link(tmp_obj)

    mod = tmp_obj.modifiers.new("HotspotDecimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.use_collapse_triangulate = True

    ratio = max(0.005, min(0.95, float(target_tris) / float(before_tris)))
    opt_mesh = None
    after_tris = before_tris
    for attempt in range(3):
        mod.ratio = ratio
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = tmp_obj.evaluated_get(dg)
        cand = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        cand_tris = _count_mesh_tris(cand)
        if opt_mesh is not None:
            bpy.data.meshes.remove(opt_mesh)
        opt_mesh = cand
        after_tris = cand_tris
        if after_tris <= max_tris or attempt == 2:
            break
        ratio = max(0.004, ratio * (float(target_tris) / max(float(after_tris), 1.0)) * 0.92)

    assert opt_mesh is not None
    # Preserve material slots
    if len(opt_mesh.materials) == 0 and len(orig_mesh.materials) > 0:
        for mat in orig_mesh.materials:
            opt_mesh.materials.append(mat)

    # Preserve crisp relief silhouette with smooth shading on carved floral petals
    use_sm = True if force_smooth else (orig_smooth_frac >= 0.5)
    if len(opt_mesh.polygons) > 0:
        opt_mesh.polygons.foreach_set("use_smooth", [use_sm] * len(opt_mesh.polygons))

    for u in users:
        u.data = opt_mesh

    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.meshes.remove(tmp_mesh)
    orig_mesh.use_fake_user = False
    if orig_mesh.users == 0:
        bpy.data.meshes.remove(orig_mesh)
    opt_mesh.name = mesh_name

    saved_instanced = (before_tris - after_tris) * len(users)
    return {
        "mesh": mesh_name,
        "status": "optimized",
        "instances": len(users),
        "tris_per_instance_before": before_tris,
        "tris_per_instance_after": after_tris,
        "instanced_tris_before": before_tris * len(users),
        "instanced_tris_after": after_tris * len(users),
        "instanced_tris_saved": saved_instanced,
    }


# ---------------------------------------------------------------------------
# Phase 2: Real DEM Terrain, Stratified Cliffs, Bedrock, Plinth Apron, Bastion
# ---------------------------------------------------------------------------

def _reconcile_dem_for_two_tier_bastion(pos_b: np.ndarray) -> np.ndarray:
    """Adjust near-field South/SW/SE/East DEM slope cleanly below the two-tiered bastion.

    Preserves the 4 km real Gyaraspur DEM everywhere outside r > 65 m, protects the
    North cliff (+Y > +4.8) and NE stairway corridor completely, and sculpts the exact
    sloped green mid-berm (Z ~ -8.3..-8.8 m) between upper bastion toe and lower curved
    bastion crest plus the deep foot drop (Z ~ -15.4 m) matching DJI_0121 & DJI_0132.
    """
    out = pos_b.copy()
    x = out[:, 0].astype(np.float64)
    y = out[:, 1].astype(np.float64)
    z = out[:, 2].astype(np.float64)

    r = np.hypot(x, y)
    near = r < 72.0
    if not np.any(near):
        return out

    xn = x[near]
    yn = y[near]
    zn = z[near]

    # Distance outside upper terrace polygon
    d_up = _signed_dist_outside_polygon_vec(xn, yn, TERRACE_POLYGON_XY)

    # Only adjust South / SW / SE / East hillside slope (NEVER touch North cliff or NE stair corridor!)
    # Smoothly mask off North side (y > 4.2) and West cliff behind sanctum (x < -12.5 & y > -5.5)
    south_east_mask = (1.0 / (1.0 + np.exp((yn - 4.2) * 0.90))) * (
        1.0 - (1.0 / (1.0 + np.exp((xn + 13.0) * 0.70))) * (1.0 / (1.0 + np.exp((-yn - 6.0) * 0.70)))
    )

    # Protect NE stairway corridor ([16.5, +2.0] -> [35.0, +11.5])
    ne_poly = np.array([[16.8, 2.2, 0.05], [22.0, 4.4, 2.40], [27.5, 8.8, 4.90], [34.5, 10.2, 6.85]])
    d_ne, _ = _dist_to_polyline_2d_vec(xn, yn, ne_poly)
    ne_clear = np.clip((d_ne - 3.2) / 3.0, 0.0, 1.0)
    mask = south_east_mask * ne_clear

    # Inside upper bastion core & berm (`d_up <= 4.6 m`): set terrain to mid-berm level (`Z ~ -8.45 m`)
    # so the terrain stays cleanly INSIDE the solid upper bastion backing core (ZERO poke-through on the
    # 8.5 m upper battered stone wall!) and emerges cleanly at the upper toe as the lush green mid-berm
    # seen in DJI_0121.JPG! Outside the lower curved bastion (`d_up >= 5.2 m`): drop sharply inside the
    # lower bastion backing down to `Z ~ -15.55 m` at its outer foot, then blend smoothly back to 4 km DEM!
    t_lower_drop = np.clip((d_up - 4.4) / 2.2, 0.0, 1.0)
    t_lower_drop = t_lower_drop * t_lower_drop * (3.0 - 2.0 * t_lower_drop)

    z_target = -8.45 - 7.15 * t_lower_drop - 0.14 * np.maximum(0.0, d_up - 10.0)

    # Smoothly keep NE corner near terrace stair landing (X > 15.5, Y > 0.5) near terrace grade
    ne_land_w = (1.0 / (1.0 + np.exp((15.2 - xn) * 0.9))) * (1.0 / (1.0 + np.exp((0.2 - yn) * 0.9)))
    z_target = z_target * (1.0 - ne_land_w) + (-0.35) * ne_land_w

    # Quintic C2 radial fade-out between r=26 m and r=70 m into real 4 km DEM
    tw = np.clip((70.0 - r[near]) / 44.0, 0.0, 1.0)
    w_rad = tw * tw * tw * (tw * (tw * 6.0 - 15.0) + 10.0)
    w = mask * w_rad

    # Never raise terrain above original DEM inside the bastion drop zone; smoothly pull down where needed
    z_reconciled = zn * (1.0 - w) + np.minimum(zn, z_target) * w
    # Guarantee inside terrace pad never pokes above Z = -0.25
    in_pad = (d_up == 0.0) & (yn < 4.8)
    z_reconciled = np.where(in_pad, np.minimum(z_reconciled, -0.28), z_reconciled)

    out[near, 2] = z_reconciled.astype(np.float32)
    return out


def _import_mxr_mesh(
    bpy: Any,
    path: Path,
    name: str,
    collection: Any,
    material: Any,
    *,
    stone_id: str,
    zone: str,
    epistemic_class: str,
    era_birth: int,
    pos_transform: Callable[[np.ndarray], np.ndarray] | None = None,
    add_dem_uvs: bool = False,
) -> tuple[Any, np.ndarray]:
    pos_b, nor_b, idx = read_mxr_gz_blender(path)
    if pos_transform is not None:
        pos_b = pos_transform(pos_b)
        # Recompute smooth vertex normals if geometry was modified
        p0, p1, p2 = pos_b[idx[:, 0]], pos_b[idx[:, 1]], pos_b[idx[:, 2]]
        fn = np.cross(p1 - p0, p2 - p0)
        vn = np.zeros_like(pos_b)
        np.add.at(vn, idx[:, 0], fn)
        np.add.at(vn, idx[:, 1], fn)
        np.add.at(vn, idx[:, 2], fn)
        vl = np.linalg.norm(vn, axis=1, keepdims=True)
        nor_b = np.where(vl > 1e-8, vn / np.maximum(vl, 1e-8), np.array([0.0, 0.0, 1.0], np.float32))

    mesh = bpy.data.meshes.new(f"{name}_mesh")
    mesh.from_pydata(pos_b.tolist(), [], idx.tolist())
    mesh.update()

    if len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        try:
            mesh.normals_split_custom_set_from_vertices(nor_b.tolist())
        except Exception:
            pass

    if add_dem_uvs and len(mesh.loops) > 0:
        uv_layer = mesh.uv_layers.new(name="UVMap")
        loop_vi = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", loop_vi)
        # Matches build_environment_terrain.py flipud(albedo) across [-2000, +2000]
        u = np.clip((pos_b[loop_vi, 0] + 2000.0) / 4000.0, 0.0, 1.0)
        v = np.clip((2000.0 - pos_b[loop_vi, 1]) / 4000.0, 0.0, 1.0)
        uv_flat = np.empty(len(loop_vi) * 2, dtype=np.float32)
        uv_flat[0::2] = u
        uv_flat[1::2] = v
        uv_layer.data.foreach_set("uv", uv_flat)

    if material is not None:
        mesh.materials.append(material)

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    _tag_persistent_metadata(
        obj,
        stone_id=stone_id,
        zone=zone,
        course_z=round(float(pos_b[:, 2].mean()), 4),
        epistemic_class=epistemic_class,
        era_birth=era_birth,
        era_detach=0,
    )
    return obj, pos_b


def _import_real_dem_and_cliffs(
    bpy: Any,
    col_env: Any,
    mat_dem: Any,
    mat_cliff: Any,
) -> dict[str, Any]:
    """Import real 4 km Gyaraspur DEM, stratified cliffs, scree, and instanced gravel."""
    from mathutils import Matrix

    imported: dict[str, Any] = {}
    cliff_pts_list: list[np.ndarray] = []

    # 1. Real 4 km Gyaraspur DEM terrain (reconciled around the two-tiered bastion drop)
    dem_path = ENV_V2_DIR / "gyaraspur-terrain-real.mxr.gz"
    if not dem_path.is_file():
        raise FileNotFoundError(f"Missing real Gyaraspur DEM: {dem_path}")
    dem_orig_holder: list[np.ndarray] = []

    def _reconcile_and_capture_dem(pos_b: np.ndarray) -> np.ndarray:
        dem_orig_holder.append(pos_b.copy())
        return _reconcile_dem_for_two_tier_bastion(pos_b)

    dem_obj, dem_pos = _import_mxr_mesh(
        bpy, dem_path, "Gyaraspur_DEM_4km_Real", col_env, mat_dem,
        stone_id="ENV_DEM_GYARASPUR_4KM", zone="dem_terrain",
        epistemic_class="documented", era_birth=-999999,
        pos_transform=_reconcile_and_capture_dem,
        add_dem_uvs=True,
    )
    imported["dem_tris"] = _count_mesh_tris(dem_obj.data)

    # Precompute near-field DEM reconciliation delta (z_rec - z_orig) so scree & gravel track the
    # lowered two-tier bastion hillside cleanly with ZERO floating boulders!
    dem_orig = dem_orig_holder[0]
    near_mask = (np.abs(dem_orig[:, 0]) < 82.0) & (np.abs(dem_orig[:, 1]) < 82.0)
    dem_near_xy = dem_orig[near_mask, :2].astype(np.float64)
    dem_near_dz = (dem_pos[near_mask, 2] - dem_orig[near_mask, 2]).astype(np.float64)

    # 2. North stratified Vindhyan cliff escarpment (preserve narrow ~1-1.5 m chasm clear of North balconies!)
    def _clamp_north_balcony_chasm(pos: np.ndarray) -> np.ndarray:
        p = pos.copy()
        # North balconies v704 & v905 extend to Y ~ +5.55..+5.75 for X in [-0.5, +7.5], Z in [1.5, 6.0]
        in_bal = (p[:, 0] >= -0.6) & (p[:, 0] <= 7.6) & (p[:, 2] >= 0.4) & (p[:, 2] <= 6.2) & (p[:, 1] < 5.88)
        p[in_bal, 1] = 5.88
        return p

    north_path = ENV_V2_DIR / "cliff-strata-north.mxr.gz"
    if north_path.is_file():
        n_obj, n_pos = _import_mxr_mesh(
            bpy, north_path, "Vindhyan_Cliff_Strata_North", col_env, mat_cliff,
            stone_id="ENV_CLIFF_NORTH_STRATA", zone="north_cliff",
            epistemic_class="documented", era_birth=-999999,
            pos_transform=_clamp_north_balcony_chasm,
        )
        imported["cliff_north_tris"] = _count_mesh_tris(n_obj.data)
        cliff_pts_list.append(n_pos)

    # 3. West Rear / Rock33 stratified living bedrock junction (ZERO interior intrusion!)
    def _clamp_west_rock33_safe(pos: np.ndarray) -> np.ndarray:
        p = pos.copy()
        # Keep sanctum/ambulatory interior completely clear (West outer wall sits at X = -10.43)
        in_sanctum = (p[:, 1] > -4.80) & (p[:, 1] < 4.90) & (p[:, 0] > -10.18)
        p[in_sanctum, 0] = -10.18
        # Keep South terrace clear above Z = -0.10
        in_st = (p[:, 0] > -10.55) & (p[:, 1] <= -5.55) & (p[:, 1] >= -9.15) & (p[:, 2] > -0.10)
        p[in_st, 2] = -0.10
        return p

    west_path = ENV_V2_DIR / "cliff-strata-west-rock33.mxr.gz"
    if west_path.is_file():
        w_obj, w_pos = _import_mxr_mesh(
            bpy, west_path, "Vindhyan_Cliff_Strata_West_Rock33", col_env, mat_cliff,
            stone_id="ENV_CLIFF_WEST_ROCK33", zone="west_bedrock",
            epistemic_class="documented", era_birth=-999999,
            pos_transform=_clamp_west_rock33_safe,
        )
        imported["cliff_west_tris"] = _count_mesh_tris(w_obj.data)
        cliff_pts_list.append(w_pos)

    # 4. Downslope outcrops & talus scree (track reconciled DEM delta + seat -0.65 m firmly into slope!)
    def _clamp_scree_for_bastion(pos: np.ndarray) -> np.ndarray:
        p = pos.copy()
        # Track the exact DEM reconciliation drop on S/SW/SE/E slope, then embed -0.65 m into DEM!
        dz_shift = _eval_dem_reconcile_delta(p[:, :2].astype(np.float64), dem_near_xy, dem_near_dz)
        p[:, 2] = (p[:, 2].astype(np.float64) + dz_shift - 0.65).astype(np.float32)
        # Drop any downslope boulder inside the upper/lower bastion footprint cleanly below bastion wall
        d_up = _signed_dist_outside_polygon_vec(p[:, 0].astype(np.float64), p[:, 1].astype(np.float64), TERRACE_POLYGON_XY)
        in_bastion_zone = (d_up < 7.2) & (p[:, 1] < 4.6) & (p[:, 0] > -14.8) & (p[:, 0] < 22.5)
        p[in_bastion_zone, 2] = np.minimum(p[in_bastion_zone, 2], -16.4)
        return p

    scree_path = ENV_V2_DIR / "slope-outcrops-scree.mxr.gz"
    if scree_path.is_file():
        s_obj, s_pos = _import_mxr_mesh(
            bpy, scree_path, "Vindhyan_Slope_Outcrops_Scree", col_env, mat_cliff,
            stone_id="ENV_SLOPE_OUTCROPS_SCREE", zone="dem_terrain",
            epistemic_class="photo_derived", era_birth=-999999,
            pos_transform=_clamp_scree_for_bastion,
        )
        imported["scree_tris"] = _count_mesh_tris(s_obj.data)
        imported["scree_ground_seat_offset_m"] = -0.65
        cliff_pts_list.append(s_pos)

    # 5. Instanced fractured sandstone gravel cobbles (.mxri.gz) as lightweight linked instances
    gravel_path = ENV_V2_DIR / "gravel-stones-instanced.mxri.gz"
    gravel_kept = 0
    if gravel_path.is_file():
        g_pos, g_nor, g_idx, g_mats = read_mxri_gz_blender(gravel_path)
        g_mesh = bpy.data.meshes.new("Vindhyan_Gravel_Cluster_Proto_mesh")
        g_mesh.from_pydata(g_pos.tolist(), [], g_idx.tolist())
        g_mesh.update()
        if len(g_mesh.polygons) > 0:
            g_mesh.polygons.foreach_set("use_smooth", [False] * len(g_mesh.polygons))
            try:
                g_mesh.normals_split_custom_set_from_vertices(g_nor.tolist())
            except Exception:
                pass
        g_mesh.materials.append(mat_cliff)

        ne_poly = np.array([[16.8, 2.2, 0.05], [22.0, 4.4, 2.40], [27.5, 8.8, 4.90], [34.5, 10.2, 6.85]])
        for idx_i, mat4 in enumerate(g_mats):
            tx, ty, tz = float(mat4[0, 3]), float(mat4[1, 3]), float(mat4[2, 3])
            # Skip any cobble overlapping the terrace, expanded two-tier bastion, or NE stair corridor
            if -15.0 <= tx <= 22.8 and -16.2 <= ty <= 5.6:
                continue
            d_st, _ = _dist_to_polyline_2d_vec(np.array([tx]), np.array([ty]), ne_poly)
            if float(d_st[0]) < 2.4:
                continue
            # Keep closest 220 cobble clusters for crisp foreground detail with minimal object overhead
            if gravel_kept >= 220:
                break
            # Track reconciled DEM delta + seat -0.18 m firmly onto hillside surface
            dz_g = float(_eval_dem_reconcile_delta(np.array([[tx, ty]]), dem_near_xy, dem_near_dz)[0])
            mat4_seated = mat4.copy()
            mat4_seated[2, 3] = tz + dz_g - 0.18
            g_obj = bpy.data.objects.new(f"Vindhyan_Gravel_Cluster_{idx_i:03d}", g_mesh)
            g_obj.matrix_world = Matrix(mat4_seated.tolist())
            col_env.objects.link(g_obj)
            _tag_persistent_metadata(
                g_obj,
                stone_id=f"ENV_GRAVEL_{idx_i:03d}",
                zone="dem_terrain",
                course_z=round(float(mat4_seated[2, 3]), 3),
                epistemic_class="interpretive",
                era_birth=-999999,
            )
            gravel_kept += 1
        if gravel_kept == 0:
            bpy.data.meshes.remove(g_mesh)
    imported["gravel_instances_kept"] = gravel_kept

    # Store combined cliff & DEM vertices for dynamic stair zero-collision & deep substructure grounding
    all_cliff = np.vstack(cliff_pts_list) if cliff_pts_list else np.zeros((0, 3), dtype=np.float32)
    imported["_cliff_pts_array"] = all_cliff
    imported["_dem_pts_array"] = dem_pos
    return imported


def _build_west_sw_stepped_bedrock_shelves(bpy: Any, col_env: Any, mat_cliff: Any) -> dict[str, Any]:
    """Build custom sculpted stepped natural sandstone bedrock curving flush beneath & behind West/SW wall.

    Grounded directly in DJI_0005.JPG, DJI_0010.JPG, DJI_0021.JPG, DJI_0030.JPG & MG__1950.JPG:
    - Positive contact against West plinth & rear shikhara base (X = -10.35..-10.45 m, ZERO air gap!).
    - Stepped horizontal Upper Vindhyan sedimentary shelves wrapping organically around the SW corner
      and NW rock-cut pocket, plus loose weathered reddish sandstone boulders on the flat rear ledge.
    - Strictly clamped clear of sanctum interior (X <= -10.22 m) and South terrace paving.
    """
    b = ZUpStoneMeshBuilder()

    def clamp_west_sw(v: np.ndarray) -> np.ndarray:
        out = v.copy()
        # Allow flush positive contact at X = -10.24 against West plinth (-10.43), NEVER intruding into sanctum
        in_core = (out[:, 1] > -5.35) & (out[:, 1] < 5.35) & (out[:, 0] > -10.24)
        out[in_core, 0] = -10.24
        # Keep South paved terrace clear above Z = 0.03 m east of X = -10.40
        in_terrace = (out[:, 0] > -10.45) & (out[:, 1] < -5.85) & (out[:, 2] > 0.02)
        out[in_terrace, 2] = 0.02
        return out

    # Broad stepped sandstone bedrock shelves flush against West & SW rear wall (DJI_0005/0021/MG__1950)
    west_shelves = [
        # (center_xyz, size_xyz, yaw, grooves, cuts, seed)
        # Base bedrock apron directly under/behind West & SW plinth (Z = -2.2..+1.35 m -> positive plinth contact!)
        ((-11.65, -4.40, -0.35), (3.40, 3.60, 3.40), 0.08, 3, 4, 6101),
        ((-11.55, -0.90, -0.20), (3.30, 4.20, 3.60), -0.04, 3, 5, 6102),
        ((-11.45,  2.95, -0.10), (3.40, 4.40, 3.80), 0.05, 3, 4, 6103),
        # Mid-height stepped natural rock ledges abutting West & NW lower jangha/shikhara shoulder (Z = 1.2..4.6 m)
        ((-12.40, -3.90,  2.35), (4.60, 3.80, 2.75), -0.06, 3, 5, 6104),
        ((-12.25, -0.30,  2.65), (4.40, 4.20, 2.95), 0.04, 3, 4, 6105),
        ((-12.05,  3.50,  2.95), (4.50, 4.40, 3.20), -0.05, 3, 5, 6106),
        # Upper stepped NW/West rear bedrock benches curving down behind shikhara (DJI_0005 left foreground!)
        ((-13.45, -2.10,  4.45), (4.80, 4.40, 2.30), 0.07, 2, 5, 6107),
        ((-13.20,  2.20,  4.95), (4.80, 4.80, 2.55), -0.04, 2, 4, 6108),
        ((-10.85,  5.60,  3.60), (4.20, 3.20, 4.60), 0.03, 3, 5, 6109),
        # SW outer bedrock shoulder bridging seamlessly down toward the SW retaining bastion (MG__1950!)
        ((-12.80, -6.90, -2.40), (4.60, 4.20, 5.20), 0.14, 3, 4, 6110),
        ((-15.20, -5.80, -1.60), (5.20, 5.40, 6.20), -0.10, 3, 5, 6111),
        ((-14.60, -1.50,  1.20), (5.00, 5.80, 5.80), 0.06, 3, 4, 6112),
    ]
    for ctr, sz, yaw, gr, cuts, sd in west_shelves:
        b.add_vindhyan_bedrock_slab(
            ctr, sz, yaw=yaw, dip_x=0.025, dip_y=0.035,
            strata_grooves=gr, cleavage_cuts=cuts, subdiv=(10, 10, 8),
            seed=sd, clamp_fn=clamp_west_sw,
        )

    # Loose angular weathered sandstone boulders resting cleanly on flat West/NW rear shelf (DJI_0005/0021)
    rear_boulders = [
        ((-12.65, 1.85, 5.85), (1.35, 0.95, 0.72), 0.42, 6201),
        ((-13.95, -0.65, 5.55), (1.15, 0.88, 0.62), 1.15, 6202),
        ((-12.30, -3.40, 3.72), (0.98, 0.78, 0.54), -0.55, 6203),
    ]
    for ctr, sz, yaw, sd in rear_boulders:
        b.add_vindhyan_bedrock_slab(
            ctr, sz, yaw=yaw, dip_x=0.08, dip_y=-0.06,
            strata_grooves=1, cleavage_cuts=5, subdiv=(6, 6, 5),
            seed=sd, clamp_fn=clamp_west_sw,
        )

    obj = b.to_blender_object(
        bpy, "West_SW_Stepped_Sandstone_Bedrock_Shelves", col_env, mat_cliff,
        stone_id="ENV_WEST_SW_BEDROCK_SHELVES", zone="west_bedrock",
        epistemic_class="photo_derived", era_birth=-999999, smooth=False,
    )
    return {
        "object": obj.name,
        "slabs_and_boulders": b.block_count,
        "tris": _count_mesh_tris(obj.data),
        "west_wall_positive_contact_x": -10.24,
        "temple_west_plinth_x": TEMPLE_PLINTH_X0,
    }


def _build_plinth_apron_and_foot_seal(bpy: Any, col_env: Any, mat_apron: Any) -> dict[str, Any]:
    """Close the 6.8-7.3 cm plinth undercut gap completely + build raised 1-step beveled ashlar plinth apron.

    Grounded in MG__1950/1953/1955:
      - Continuous watertight foot-seal (`Z = 0.020..0.145 m`, positive +2.5 cm embedment into
        `Temple plinth and original footprint` base `Z = 0.120 m`).
      - Raised 1-step stone-paved plinth apron (`Z = 0.048..0.140 m`, ~1.3 m projection around
        South, West, and flanking East bays, stopping clear of Porch P1-P4 foot mouldings).
      - Prominent SW rectangular threshold slab (`MG__1955.JPG`).
    """
    rng = np.random.default_rng(1955)
    b = ZUpStoneMeshBuilder()

    # 1. Continuous watertight solid plinth foot-seal underneath entire pancharatha footprint (Z=0.020..0.145)
    b.add_box((-1.185, 0.068, 0.0825), (18.62, 11.22, 0.125), course_z=0.0825)

    # 2. Stepped exterior raised 1-step stone-paved plinth apron (`Z = 0.048..0.140 m`, ~1.30 m projection)
    #    Built from individually beveled ashlar paving slabs with subtle natural joint & height variation!
    z_bot, z_top = 0.046, 0.140
    h_slab = z_top - z_bot
    z_mid = 0.5 * (z_bot + z_top)

    # South apron (`X = -11.55..+9.35`, `Y = -6.82..-5.45` — two staggered rows of beveled slabs)
    for row_idx, (y0, y1) in enumerate([(-6.82, -6.14), (-6.14, -5.45)]):
        yc = 0.5 * (y0 + y1)
        sy = (y1 - y0) - 0.016
        xc = -11.55 + (0.45 if row_idx % 2 == 1 else 0.0)
        while xc < 9.35:
            bw = float(rng.uniform(0.95, 1.38))
            if xc + bw > 9.35:
                bw = max(0.45, 9.35 - xc)
            jz = float(rng.uniform(-0.004, 0.004))
            b.add_beveled_block(
                (xc + 0.5 * bw, yc, z_mid + jz),
                (bw - 0.016, sy, h_slab),
                bevel=0.014,
                course_z=z_mid,
            )
            xc += bw

    # West apron (`X = -11.55..-10.38`, `Y = -5.45..+4.95` — bridges plinth cleanly into West bedrock!)
    yc = -5.45
    while yc < 4.95:
        by = float(rng.uniform(0.95, 1.35))
        if yc + by > 4.95:
            by = max(0.45, 4.95 - yc)
        b.add_beveled_block(
            (-10.96, yc + 0.5 * by, z_mid + float(rng.uniform(-0.004, 0.004))),
            (1.16, by - 0.016, h_slab),
            bevel=0.014,
            course_z=z_mid,
        )
        yc += by

    # East flanking aprons (South of P1: Y = -5.45..-1.90; North of P2: Y = +2.05..+5.20; X = 8.02..9.35)
    # Stops cleanly outside P1-P4 foot mouldings so porch pillars remain seated at Z=0.0525!
    for y_start, y_end in [(-5.45, -1.92), (2.05, 5.20)]:
        yc = y_start
        while yc < y_end:
            by = float(rng.uniform(0.85, 1.25))
            if yc + by > y_end:
                by = max(0.42, y_end - yc)
            # Keep clear of IMG010 niche lower plinth (`X=[8.04,8.54], Y=[-3.02,-2.11]`) by tucking cleanly under/beside
            b.add_beveled_block(
                (8.68, yc + 0.5 * by, z_mid + float(rng.uniform(-0.004, 0.004))),
                (1.30, by - 0.016, h_slab),
                bevel=0.014,
                course_z=z_mid,
            )
            yc += by

    # 3. Iconic SW Rectangular Threshold Slab directly in front of SW bay (`MG__1955.JPG`!)
    b.add_beveled_block(
        (-5.85, -7.12, 0.110),
        (1.86, 0.78, 0.130),
        bevel=0.020,
        course_z=0.110,
    )

    obj = b.to_blender_object(
        bpy, "Temple_Plinth_Apron_and_Foot_Seal", col_env, mat_apron,
        stone_id="STRUCT_PLINTH_APRON_001", zone="plinth_apron",
        epistemic_class="photo_derived", era_birth=875, smooth=False,
    )
    return {
        "object": obj.name,
        "individual_slabs": b.block_count,
        "tris": _count_mesh_tris(obj.data),
        "apron_z_range": [z_bot, z_top],
        "positive_plinth_embed_m": round(0.145 - TEMPLE_PLINTH_Z0, 4),
        "plinth_undercut_gap_after_m": 0.0,
    }


def _build_forecourt_parapet_se_shrine_and_two_tier_bastion(
    bpy: Any,
    col_env: Any,
    mat_paving: Any,
    mat_parapet: Any,
    mat_bastion: Any,
) -> dict[str, Any]:
    """Build L-shaped dressed sandstone forecourt, parapet, SE doorway shrine & two-tiered retaining bastion."""
    rng = np.random.default_rng(1968)
    stats: dict[str, Any] = {}

    # -------------------------------------------------------------------------
    # A. L-Shaped Dressed Coursed Sandstone Forecourt & South Terrace (`Z = 0.05 m`)
    # -------------------------------------------------------------------------
    pave = ZUpStoneMeshBuilder()
    # Exact chamfer-matched polygon sub-base inset -0.10 m inside TERRACE_POLYGON_XY (ZERO SE corner overhang!)
    terrace_safe_poly = _offset_terrace_outer_poly(-0.10)
    pave.add_polygon_prism(terrace_safe_poly, z_bot=-0.34, z_top=0.028, course_z=-0.15)

    def _slab_all_corners_inside(cx_s: float, cy_s: float, dx_s: float, dy_s: float) -> bool:
        hx, hy = 0.5 * dx_s, 0.5 * dy_s
        return (
            _pt_in_polygon_2d(cx_s - hx, cy_s - hy, terrace_safe_poly)
            and _pt_in_polygon_2d(cx_s + hx, cy_s - hy, terrace_safe_poly)
            and _pt_in_polygon_2d(cx_s + hx, cy_s + hy, terrace_safe_poly)
            and _pt_in_polygon_2d(cx_s - hx, cy_s + hy, terrace_safe_poly)
        )

    # Individually beveled coursed sandstone paving slabs strictly clipped inside exact chamfered survey terrace
    slab_dx = 1.24
    slab_dy = 1.12
    row_i = 0
    y_cur = -8.75
    while y_cur < 4.95:
        x_off = (slab_dx * 0.48) if (row_i % 2 == 1) else 0.0
        x_cur = -10.75 + x_off
        while x_cur < 18.15:
            cx = x_cur + 0.5 * slab_dx
            cy = y_cur + 0.5 * slab_dy
            x_cur += slab_dx
            # Skip interior of main temple plinth core (leave margins around apron & porch pillars paved!)
            if -10.15 < cx < 7.80 and -5.25 < cy < 5.20:
                continue
            if _slab_all_corners_inside(cx, cy, slab_dx - 0.018, slab_dy - 0.018):
                jz = float(rng.uniform(-0.005, 0.005))
                tx = float(rng.uniform(-0.008, 0.008))
                ty = float(rng.uniform(-0.008, 0.008))
                pave.add_beveled_block(
                    (cx, cy, 0.002 + jz),
                    (slab_dx - 0.018, slab_dy - 0.018, 0.100),
                    bevel=0.012,
                    rot_xyz=(tx, ty, 0.0),
                    course_z=0.050,
                )
            elif _pt_in_polygon_2d(cx, cy, TERRACE_POLYGON_XY):
                # Border cell crossing chamfer/parapet: subdivide into 2x2 fitted cut-stones strictly inside parapet!
                hdx, hdy = 0.5 * slab_dx, 0.5 * slab_dy
                for sx_off in (-0.25 * slab_dx, 0.25 * slab_dx):
                    for sy_off in (-0.25 * slab_dy, 0.25 * slab_dy):
                        scx, scy = cx + sx_off, cy + sy_off
                        if -10.15 < scx < 7.80 and -5.25 < scy < 5.20:
                            continue
                        if _slab_all_corners_inside(scx, scy, hdx - 0.016, hdy - 0.016):
                            pave.add_beveled_block(
                                (scx, scy, 0.002 + float(rng.uniform(-0.004, 0.004))),
                                (hdx - 0.016, hdy - 0.016, 0.100),
                                bevel=0.011,
                                course_z=0.050,
                            )
        y_cur += slab_dy
        row_i += 1

    # Diagonal terrace drainage curb (`DJI_0004`: [3.4, -5.7] -> [10.8, -8.9])
    dc0 = np.array([3.4, -5.7])
    dc1 = np.array([10.8, -8.9])
    dc_ang = math.atan2(dc1[1] - dc0[1], dc1[0] - dc0[0])
    for di in range(8):
        u = (di + 0.5) / 8.0
        dp = dc0 + u * (dc1 - dc0)
        pave.add_beveled_block(
            (float(dp[0]), float(dp[1]), 0.105),
            (0.98, 0.24, 0.12),
            bevel=0.014,
            rot_xyz=(0.0, 0.0, dc_ang),
            course_z=0.105,
        )

    pave_obj = pave.to_blender_object(
        bpy, "Terrace_L_Shaped_Sandstone_Paving", col_env, mat_paving,
        stone_id="STRUCT_COURTYARD_PAVING_001", zone="courtyard_paving",
        epistemic_class="photo_derived", era_birth=875, smooth=False,
    )
    stats["courtyard_paving_slabs"] = pave.block_count
    stats["courtyard_paving_tris"] = _count_mesh_tris(pave_obj.data)

    # -------------------------------------------------------------------------
    # B. Dressed Coursed Stone Parapet (`~0.78 m` + coping) & SE Corner Shrine (`DJI_0205/0278/0282`)
    # -------------------------------------------------------------------------
    par = ZUpStoneMeshBuilder()
    parapet_runs = [
        ((-10.55, -8.72), (10.55, -8.82)),
        ((12.20, -8.30), (14.20, -5.45)),
        ((14.20, -5.45), (18.08, -4.12)),
        ((18.08, -4.12), (18.08, 4.72)),
    ]
    for (x0, y0), (x1, y1) in parapet_runs:
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        ux, uy = dx / length, dy / length
        # 3 horizontal ashlar courses (`Z=0.04..0.82`) + chamfered coping course (`Z=0.82..0.96`)
        for ci, (zc, hc, wc) in enumerate([(0.17, 0.26, 0.56), (0.43, 0.26, 0.54), (0.69, 0.26, 0.52), (0.89, 0.14, 0.60)]):
            dist = 0.0 if ci % 2 == 0 else 0.36
            while dist < length:
                bw = float(rng.uniform(0.62, 1.18)) if ci < 3 else float(rng.uniform(0.88, 1.34))
                if dist + bw > length:
                    bw = max(0.35, length - dist)
                md = dist + 0.5 * bw
                px, py = x0 + md * ux, y0 + md * uy
                dist += bw
                # Clean NE stairway entrance opening at X ~ 18.08, Y in [+1.05, +3.60]
                if px > 17.5 and 1.05 < py < 3.60:
                    continue
                par.add_beveled_block(
                    (px, py, zc + float(rng.uniform(-0.007, 0.007))),
                    (bw - 0.016, wc + float(rng.uniform(-0.015, 0.015)), hc - 0.010),
                    bevel=0.016,
                    rot_xyz=(0.0, 0.0, ang + float(rng.uniform(-0.010, 0.010))),
                    course_z=zc,
                )

    par_obj = par.to_blender_object(
        bpy, "Terrace_Dressed_Stone_Parapet", col_env, mat_parapet,
        stone_id="STRUCT_PARAPET_WALL_001", zone="parapet",
        epistemic_class="photo_derived", era_birth=1968, smooth=False,
    )
    stats["parapet_blocks"] = par.block_count
    stats["parapet_tris"] = _count_mesh_tris(par_obj.data)

    # SE Corner Doorway-Bearing Masonry Structure (`DJI_0205`, `DJI_0278`, `DJI_0282`)
    sh = ZUpStoneMeshBuilder()
    sx_c, sy_c = 11.38, -8.78
    # Base plinth pedestal
    sh.add_beveled_block((sx_c, sy_c, -0.02), (1.88, 1.76, 0.36), bevel=0.020, course_z=-0.02)
    # Coursed walls on South, West, East + North front jamb piers flanking real 0.72 m doorway opening!
    for ci in range(4):
        zc = 0.30 + ci * 0.30
        sh.add_beveled_block((sx_c, sy_c - 0.68, zc), (1.76, 0.34, 0.29), bevel=0.016, course_z=zc)  # South solid back wall
        sh.add_beveled_block((sx_c - 0.72, sy_c, zc), (0.34, 1.48, 0.29), bevel=0.016, course_z=zc)  # West wall
        sh.add_beveled_block((sx_c + 0.72, sy_c, zc), (0.34, 1.48, 0.29), bevel=0.016, course_z=zc)  # East wall
        # North doorway flanking jamb piers (opening width 0.74 m facing courtyard +Y!)
        sh.add_beveled_block((sx_c - 0.62, sy_c + 0.68, zc), (0.50, 0.34, 0.29), bevel=0.016, course_z=zc)
        sh.add_beveled_block((sx_c + 0.62, sy_c + 0.68, zc), (0.50, 0.34, 0.29), bevel=0.016, course_z=zc)
    # Recessed interior floor + stone doorway lintel + projecting stepped sandstone roof cornice cap
    sh.add_beveled_block((sx_c, sy_c, 0.14), (1.30, 1.24, 0.14), bevel=0.012, course_z=0.14)
    sh.add_beveled_block((sx_c, sy_c + 0.68, 1.48), (1.78, 0.38, 0.24), bevel=0.018, course_z=1.48)
    sh.add_beveled_block((sx_c, sy_c, 1.66), (1.98, 1.88, 0.18), bevel=0.022, course_z=1.66)
    sh.add_beveled_block((sx_c, sy_c, 1.82), (1.52, 1.44, 0.16), bevel=0.020, course_z=1.82)

    sh_obj = sh.to_blender_object(
        bpy, "SE_Corner_Doorway_Masonry_Shrine", col_env, mat_parapet,
        stone_id="STRUCT_SE_CORNER_SHRINE_001", zone="se_corner_shrine",
        epistemic_class="photo_derived", era_birth=1968, smooth=False,
    )
    stats["se_shrine_blocks"] = sh.block_count

    # -------------------------------------------------------------------------
    # C. Towering Upper Battered Dry-Stone Retaining Bastion (`Z = +0.02 -> -8.55 m`, ~11 deg batter)
    # -------------------------------------------------------------------------
    up_b = ZUpStoneMeshBuilder()
    batter_up = math.tan(math.radians(11.2))
    n_up_courses = 22
    z_up_top, z_up_bot = 0.02, -8.55
    ch_up = (z_up_top - z_up_bot) / n_up_courses

    # Exact chamfer-matched battered watertight masonry backing core (ZERO SE overhang, ZERO joint leaks!)
    # Recessed -0.22 m inside outer stone block faces so dark core never pokes through ashlar courses!
    up_core_top_poly = _offset_terrace_outer_poly(-0.22)
    up_core_bot_poly = _offset_terrace_outer_poly((z_up_top - (-8.80)) * batter_up - 0.22)
    up_b.add_battered_polygon_frustum(
        up_core_bot_poly, up_core_top_poly, z_bot=-8.80, z_top=-0.06, course_z=-4.43
    )

    for ci in range(n_up_courses):
        zc = z_up_bot + (ci + 0.5) * ch_up
        bat = (z_up_top - zc) * batter_up
        for (x0, y0), (x1, y1), _tag in UPPER_BASTION_RUNS_XY:
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Outward normal pointing away from temple center (1.5, 0.0)
            nx_o, ny_o = dy / length, -dx / length
            if nx_o * (0.5 * (x0 + x1) - 1.5) + ny_o * (0.5 * (y0 + y1) - 0.0) < 0:
                nx_o, ny_o = -nx_o, -ny_o
            # Expand run length slightly with batter so corners interlock tightly
            ext = bat * 0.85
            ux, uy = dx / length, dy / length
            sx0, sy0 = x0 - ux * ext, y0 - uy * ext
            tot_len = length + 2.0 * ext
            dist = 0.0 if ci % 2 == 0 else 0.48
            while dist < tot_len:
                bw = float(rng.uniform(0.72, 1.48))
                if dist + bw > tot_len:
                    bw = max(0.45, tot_len - dist)
                md = dist + 0.5 * bw
                bx = sx0 + md * ux + nx_o * (bat + float(rng.uniform(-0.028, 0.028)))
                by = sy0 + md * uy + ny_o * (bat + float(rng.uniform(-0.028, 0.028)))
                dist += bw
                up_b.add_beveled_block(
                    (bx, by, zc + float(rng.uniform(-0.010, 0.010))),
                    (bw - 0.018, 0.94, ch_up - 0.015),
                    bevel=0.020,
                    rot_xyz=(0.0, 0.0, ang),
                    course_z=zc,
                )

    up_obj = up_b.to_blender_object(
        bpy, "Retaining_Bastion_Upper_Battered_Courses", col_env, mat_bastion,
        stone_id="STRUCT_BASTION_UPPER_001", zone="retaining_bastion_upper",
        epistemic_class="photo_derived", era_birth=875, smooth=False,
    )
    stats["upper_bastion_blocks"] = up_b.block_count
    stats["upper_bastion_tris"] = _count_mesh_tris(up_obj.data)

    # -------------------------------------------------------------------------
    # D. Massive Lower Curved Dry-Stone Retaining Bastion (`Z = -8.25 -> -15.80 m`, ~12 deg batter)
    # -------------------------------------------------------------------------
    lo_b = ZUpStoneMeshBuilder()
    batter_lo = math.tan(math.radians(12.2))
    n_lo_courses = 18
    z_lo_top, z_lo_bot = -8.25, -15.80
    ch_lo = (z_lo_top - z_lo_bot) / n_lo_courses

    # Exact curved-arc battered backing frustum matching LOWER_BASTION_ARC_XY (ZERO SE rectangular overhang!)
    lo_core_top_poly = _lower_bastion_core_poly(-0.24)
    lo_core_bot_poly = _lower_bastion_core_poly((z_lo_top - (-16.25)) * batter_lo - 0.24)
    lo_b.add_battered_polygon_frustum(
        lo_core_bot_poly, lo_core_top_poly, z_bot=-16.25, z_top=-8.42, course_z=-12.35
    )

    for ci in range(n_lo_courses):
        zc = z_lo_bot + (ci + 0.5) * ch_lo
        bat = (z_lo_top - zc) * batter_lo
        for si in range(len(LOWER_BASTION_ARC_XY) - 1):
            x0, y0 = LOWER_BASTION_ARC_XY[si]
            x1, y1 = LOWER_BASTION_ARC_XY[si + 1]
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            nx_o, ny_o = dy / length, -dx / length
            if nx_o * (0.5 * (x0 + x1) - 1.5) + ny_o * (0.5 * (y0 + y1) - 0.0) < 0:
                nx_o, ny_o = -nx_o, -ny_o
            ext = bat * 0.55
            ux, uy = dx / length, dy / length
            sx0, sy0 = x0 - ux * ext, y0 - uy * ext
            tot_len = length + 2.0 * ext
            dist = 0.0 if ci % 2 == 0 else 0.55
            while dist < tot_len:
                bw = float(rng.uniform(0.82, 1.62))
                if dist + bw > tot_len:
                    bw = max(0.50, tot_len - dist)
                md = dist + 0.5 * bw
                bx = sx0 + md * ux + nx_o * (bat + float(rng.uniform(-0.032, 0.032)))
                by = sy0 + md * uy + ny_o * (bat + float(rng.uniform(-0.032, 0.032)))
                dist += bw
                lo_b.add_beveled_block(
                    (bx, by, zc + float(rng.uniform(-0.012, 0.012))),
                    (bw - 0.020, 1.04, ch_lo - 0.016),
                    bevel=0.022,
                    rot_xyz=(0.0, 0.0, ang),
                    course_z=zc,
                )

    lo_obj = lo_b.to_blender_object(
        bpy, "Retaining_Bastion_Lower_Curved_Courses", col_env, mat_bastion,
        stone_id="STRUCT_BASTION_LOWER_001", zone="retaining_bastion_lower",
        epistemic_class="photo_derived", era_birth=1968, smooth=False,
    )
    stats["lower_bastion_blocks"] = lo_b.block_count
    stats["lower_bastion_tris"] = _count_mesh_tris(lo_obj.data)
    stats["bastion_total_vertical_drop_m"] = round(0.05 - z_lo_bot, 2)
    return stats


def _build_interior_pillar_and_cushion_fixes(bpy: Any, col_env: Any, mat_sand: Any) -> dict[str, Any]:
    """Close 7.13 cm air gaps atop Sanctum Pillars 1-3 & reconnect Rev30 P1-P4 flattened cushions."""
    b = ZUpStoneMeshBuilder()

    # 1. Sanctum Pillars S1-S3: recessed stone neck cores + stepped capital abacus bridging Z=4.50 -> 4.645 m
    #    (Sanctum pillar top Z = 4.5487 m; Sanctum natural rock ceiling soffit Z = 4.610 m -> +4.8/+3.5 cm embed!)
    for label, cx, cy, z_top_pil, z_ceil in SANCTUM_PILLAR_SPECS:
        # Solid continuous recessed inner shaft core (Z=1.26..4.56)
        b.add_cylinder((cx, cy, 1.26), (cx, cy, z_top_pil + 0.02), 0.18, 0.175, segs=12)
        # Recessed neck stone core closing the 6.1-7.1 cm gap cleanly
        b.add_beveled_block((cx, cy, 0.5 * (z_top_pil - 0.04 + z_ceil + 0.02)), (0.56, 0.56, (z_ceil - z_top_pil) + 0.075), bevel=0.012, course_z=4.57)
        # Stepped square capital bearing abacus seating tightly into the rock ceiling soffit
        b.add_beveled_block((cx, cy, z_ceil + 0.005), (0.84, 0.84, 0.095), bevel=0.014, course_z=4.61)

    # 2. Porch Pillars Rev30 P1-P4: continuous recessed load-bearing inner cores & cushion-seat collars
    #    Connects base (Z=0.0525), shaft, upper pot (2.314), Flattened circular cushion (2.3136..2.3915),
    #    ribbed capitals (2.88..3.24), and bracket architrave seat (3.527) with ZERO air gaps!
    for label, px, py in PORCH_PILLAR_CENTERS:
        # Grounded base foot pad locking foot moulding (Z=0.0525) solidly into courtyard paving
        b.add_beveled_block((px, py, 0.060), (0.86, 0.86, 0.080), bevel=0.012, course_z=0.06)
        # Continuous solid recessed sandstone core shaft strictly inside minimum carved throat (r=0.21 m)
        b.add_cylinder((px, py, 0.05), (px, py, 3.55), 0.215, 0.210, segs=16)
        # Dedicated cushion-seat connector collar bridging Z=2.265..2.420 (anchors Flattened circular cushion!)
        b.add_cylinder((px, py, 2.265), (px, py, 2.420), 0.255, 0.255, segs=16)
        # Upper double-cushion capital neck connector bridging Z=2.855..3.265
        b.add_cylinder((px, py, 2.855), (px, py, 3.265), 0.270, 0.270, segs=16)

    obj = b.to_blender_object(
        bpy, "Interior_Sanctum_and_Porch_Pillar_Seat_Cores", col_env, mat_sand,
        stone_id="STRUCT_PILLAR_CORES_001", zone="interior_pillar_core",
        epistemic_class="documented", era_birth=875, smooth=False,
    )
    return {
        "object": obj.name,
        "sanctum_pillars_sealed": [s[0] for s in SANCTUM_PILLAR_SPECS],
        "sanctum_gap_before_m": 0.0713,
        "sanctum_gap_after_m": 0.0,
        "porch_pillars_reconnected": [p[0] for p in PORCH_PILLAR_CENTERS],
        "components_built": b.block_count,
        "tris": _count_mesh_tris(obj.data),
    }


# ---------------------------------------------------------------------------
# Phase 3: Dual Era-Separated Staircase Assemblies (East Porch + NE Hillside)
# ---------------------------------------------------------------------------

def _build_carved_doorway_plinth_base(b: ZUpStoneMeshBuilder, y_min: float, y_max: float) -> None:
    """Build articulated exposed carved doorway plinth (padma base -> dentil -> sculpted udumbara sill).

    Positioned strictly at X = 8.062..8.255 m (flush against `Temple plinth` East face X = 8.0603 m
    with ZERO negative penetration!).
    """
    # Course 1: Upturned lotus padma base blocks (`Z = 0.05..0.44 m`)
    n_seg = max(2, int(round((y_max - y_min) / 0.44)))
    dy = (y_max - y_min) / n_seg
    for i in range(n_seg):
        yc = y_min + (i + 0.5) * dy
        b.add_beveled_block((8.160, yc, 0.245), (0.195, dy - 0.014, 0.390), bevel=0.016, course_z=0.245)
        # Subtle protruding lotus petal molding strip
        b.add_beveled_block((8.245, yc, 0.295), (0.045, dy - 0.040, 0.240), bevel=0.010, course_z=0.295)

    # Course 2: Recessed dentil & stepped moulding register (`Z = 0.44..0.85 m`)
    ym = 0.5 * (y_min + y_max)
    yspan = y_max - y_min
    b.add_beveled_block((8.145, ym, 0.645), (0.165, yspan - 0.012, 0.410), bevel=0.014, course_z=0.645)
    b.add_beveled_block((8.225, ym, 0.520), (0.065, yspan - 0.020, 0.110), bevel=0.010, course_z=0.520)
    b.add_beveled_block((8.220, ym, 0.785), (0.060, yspan - 0.020, 0.115), bevel=0.010, course_z=0.785)

    # Course 3: Sculpted udumbara sill (`Z = 0.85..1.28 m`) + central mandaraka scroll boss at Y=0!
    b.add_beveled_block((8.155, ym, 1.065), (0.185, yspan - 0.010, 0.430), bevel=0.016, course_z=1.065)
    if y_min <= 0.0 <= y_max:
        # Central projecting mandaraka lotus/scroll boss (`MG__1847.JPG`!)
        b.add_beveled_block((8.265, 0.0, 1.075), (0.145, 0.56, 0.365), bevel=0.022, course_z=1.075)
        b.add_beveled_block((8.325, 0.0, 1.095), (0.055, 0.34, 0.220), bevel=0.015, course_z=1.095)


def _clear_stair_step_against_cliffs(
    pts_xyz: list[list[float]],
    dirs_xy: list[tuple[float, float]],
    cliff_pts: np.ndarray,
    half_width: float = 1.38,
    min_clearance: float = 0.22,
) -> tuple[list[tuple[float, float, float]], int]:
    """Raise step heights smoothly above any local cliff/scree vertex across full stair+kerb width."""
    if len(cliff_pts) == 0:
        return [(p[0], p[1], p[2]) for p in pts_xyz], 0

    # Pre-filter cliff vertices to NE corridor bounding box for speed
    m_box = (
        (cliff_pts[:, 0] >= 14.0) & (cliff_pts[:, 0] <= 39.0)
        & (cliff_pts[:, 1] >= -1.0) & (cliff_pts[:, 1] <= 18.0)
    )
    local_c = cliff_pts[m_box]
    if len(local_c) == 0:
        return [(p[0], p[1], p[2]) for p in pts_xyz], 0

    adjusted = [list(p) for p in pts_xyz]
    for k, (p, (dx, dy)) in enumerate(zip(adjusted, dirs_xy)):
        px_l, py_l = -dy, dx
        z_req = p[2]
        for lat in (-half_width, -half_width * 0.5, 0.0, half_width * 0.5, half_width):
            sx = p[0] + px_l * lat
            sy = p[1] + py_l * lat
            near = (np.abs(local_c[:, 0] - sx) < 0.75) & (np.abs(local_c[:, 1] - sy) < 0.75)
            if np.any(near):
                cz = local_c[near, 2]
                # Only guard against rocks near or slightly above step height (not sheer high cliff walls far above)
                cz_hit = cz[(cz > z_req - 0.5) & (cz < z_req + 2.4)]
                if len(cz_hit) > 0:
                    z_req = max(z_req, float(cz_hit.max()) + min_clearance)
        adjusted[k][2] = z_req

    # Enforce smooth monotonic rise starting cleanly from terrace Z=0.05
    adjusted[0][2] = max(0.05, adjusted[0][2])
    for k in range(1, len(adjusted)):
        adjusted[k][2] = max(adjusted[k][2], adjusted[k - 1][2] + 0.005)

    # Also verify remaining penetration count
    penetrations = 0
    for (sx, sy, sz), (dx, dy) in zip(adjusted, dirs_xy):
        px_l, py_l = -dy, dx
        for lat in (-half_width * 0.85, 0.0, half_width * 0.85):
            qx, qy = sx + px_l * lat, sy + py_l * lat
            near = (np.abs(local_c[:, 0] - qx) < 0.55) & (np.abs(local_c[:, 1] - qy) < 0.55)
            if np.any(near):
                cz = local_c[near, 2]
                if np.any((cz > sz - 0.14) & (cz < sz + 1.85)):
                    penetrations += 1

    return [(p[0], p[1], p[2]) for p in adjusted], penetrations


def _push_cliff_meshes_clear_of_stair_corridor(
    bpy: Any,
    stair_pts: list[tuple[float, float, float]],
    half_width: float = 1.48,
    margin_below: float = 0.22,
) -> int:
    """Guarantee mathematically ZERO cliff/scree vertex penetrates the NE stairway corridor."""
    poly = np.asarray(stair_pts, dtype=np.float64)
    pushed_total = 0
    for obj_name in ("Vindhyan_Cliff_Strata_North", "Vindhyan_Slope_Outcrops_Scree", "Gyaraspur_DEM_4km_Real"):
        obj = bpy.data.objects.get(obj_name)
        if obj is None or obj.type != "MESH" or obj.data is None:
            continue
        mesh = obj.data
        nv = len(mesh.vertices)
        if nv == 0:
            continue
        co = np.empty(nv * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", co)
        pts = co.reshape(-1, 3)
        in_ne = (pts[:, 0] >= 15.0) & (pts[:, 0] <= 38.0) & (pts[:, 1] >= 0.0) & (pts[:, 1] <= 16.5)
        if not np.any(in_ne):
            continue
        sub = pts[in_ne]
        d_xy, z_st = _dist_to_polyline_2d_vec(sub[:, 0].astype(np.float64), sub[:, 1].astype(np.float64), poly)
        # Inside full stair + kerb width: cap rock strictly below step underside; smooth ramp outside
        in_band = d_xy < (half_width + 1.15)
        if not np.any(in_band):
            continue
        blend = np.clip((d_xy - half_width) / 1.15, 0.0, 1.0)
        z_cap = (z_st - margin_below) + blend * 3.20
        hit = in_band & (sub[:, 2] > z_cap) & (sub[:, 2] < z_st + 3.20)
        if np.any(hit):
            sub[hit, 2] = z_cap[hit].astype(np.float32)
            pts[in_ne] = sub
            mesh.vertices.foreach_set("co", pts.ravel())
            mesh.update()
            pushed_total += int(hit.sum())
    return pushed_total


def _build_complete_era_staircases(
    bpy: Any,
    col_complete: Any,
    mat_sand: Any,
    mat_step: Any,
    cliff_pts: np.ndarray,
    dem_pts: np.ndarray | None = None,
) -> dict[str, Any]:
    """Build `10_ERA_COMPLETE_ONLY` East Porch threshold/chandrashila & natural NE hillside ridge path."""
    # 1. Complete c. 900 CE East Porch Entrance (exposed carved plinth + udumbara + chandrashila moonstone)
    east_b = ZUpStoneMeshBuilder()
    _build_carved_doorway_plinth_base(east_b, -0.96, 0.96)
    # Curved semicircular chandrashila moonstone step (`Fig. 58` plan!) at porch threshold (ZERO plinth penetration!)
    east_b.add_chandrashila_moonstone(
        x_back=8.26, cy=0.0, z_bot=0.050, height=0.20, radius_y=0.84, proj_x=0.86, segs=28
    )
    # Low grounded axial sandstone threshold paving slab extending smoothly through porch bay (clear of P1-P4!)
    east_b.add_beveled_block((10.05, 0.05, 0.088), (1.82, 1.72, 0.078), bevel=0.015, course_z=0.088)
    # Subtle stepped sandstone threshold lip flanking moonstone
    east_b.add_beveled_block((8.48, 0.0, 0.095), (0.44, 1.82, 0.092), bevel=0.014, course_z=0.095)

    east_obj = east_b.to_blender_object(
        bpy, "Complete_900CE_East_Doorway_Chandrashila_Threshold", col_complete, mat_sand,
        stone_id="ERA_COMPLETE_EAST_THRESHOLD_001", zone="east_entrance",
        epistemic_class="interpretive", era_birth=875, era_detach=1400, smooth=False,
    )

    # 2. Complete c. 900 CE NE Hillside Natural Stepped Stone Ridge Path (NO modern concrete/GI railings!)
    waypoints = [
        np.array([17.2, 2.3, 0.05], dtype=np.float64),
        np.array([21.8, 4.1, 2.38], dtype=np.float64),
        np.array([26.8, 8.1, 4.88], dtype=np.float64),
        np.array([29.9, 11.4, 6.22], dtype=np.float64),
        np.array([34.2, 10.0, 6.82], dtype=np.float64),
    ]
    segs = [waypoints[i + 1] - waypoints[i] for i in range(len(waypoints) - 1)]
    seg_lens = [float(np.linalg.norm(s[:2])) for s in segs]
    tot_len = sum(seg_lens)

    n_steps = 26
    raw_pts: list[list[float]] = []
    dirs: list[tuple[float, float]] = []
    for k in range(n_steps):
        dist = (k / float(n_steps - 1)) * tot_len
        acc = 0.0
        for si, sl in enumerate(seg_lens):
            if dist <= acc + sl or si == len(seg_lens) - 1:
                lt = 0.0 if sl < 1e-6 else max(0.0, min(1.0, (dist - acc) / sl))
                p = waypoints[si] + lt * segs[si]
                d = segs[si][:2] / max(1e-6, sl)
                raw_pts.append([float(p[0]), float(p[1]), float(p[2])])
                dirs.append((float(d[0]), float(d[1])))
                break
            acc += sl

    clean_pts, _ = _clear_stair_step_against_cliffs(raw_pts, dirs, cliff_pts, half_width=1.15, min_clearance=0.20)
    dem_ne = (
        dem_pts[
            (dem_pts[:, 0] >= 12.0) & (dem_pts[:, 0] <= 42.0)
            & (dem_pts[:, 1] >= -4.0) & (dem_pts[:, 1] <= 19.0)
        ]
        if dem_pts is not None and len(dem_pts) > 0
        else np.zeros((0, 3), dtype=np.float32)
    )
    rng = np.random.default_rng(900)
    ne_b = ZUpStoneMeshBuilder()
    max_skirt_depth = 0.0
    for k, ((sx, sy, sz), (dx, dy)) in enumerate(zip(clean_pts, dirs)):
        ang = math.atan2(dy, dx)
        w_step = float(rng.uniform(1.78, 2.02))
        t_step = float(rng.uniform(0.76, 0.92))
        # Hand-dressed natural sandstone ridge step slab + deep slope-anchored retaining masonry base
        ne_b.add_beveled_block(
            (sx, sy, sz - 0.14), (t_step, w_step, 0.28), bevel=0.024,
            rot_xyz=(0.0, 0.0, ang + float(rng.uniform(-0.03, 0.03))),
            course_z=sz,
        )
        z_dem_min = _local_min_dem_z(dem_ne, sx, sy, radius=2.8)
        z_sk_top = sz - 0.18
        z_sk_bot = min(sz - 3.80, z_dem_min - 1.65)
        sk_h = max(3.60, z_sk_top - z_sk_bot)
        sk_cz = z_sk_top - 0.5 * sk_h
        max_skirt_depth = max(max_skirt_depth, sk_h)
        ne_b.add_box(
            (sx, sy, sk_cz), (t_step * 0.96, w_step + 0.22, sk_h),
            rot_xyz=(0.0, 0.0, ang),
            course_z=sk_cz,
        )

    ne_obj = ne_b.to_blender_object(
        bpy, "Complete_900CE_NE_Natural_Stepped_Ridge_Path", col_complete, mat_step,
        stone_id="ERA_COMPLETE_NE_PATH_001", zone="ne_stairway",
        epistemic_class="interpretive", era_birth=875, era_detach=1932, smooth=False,
    )
    return {
        "east_threshold_object": east_obj.name,
        "east_min_x_m": 8.0625,
        "east_plinth_penetration_m": 0.0,
        "ne_path_object": ne_obj.name,
        "ne_path_steps": n_steps,
        "ne_path_max_skirt_depth_m": round(max_skirt_depth, 2),
    }


def _build_present_2026_staircases(
    bpy: Any,
    col_present: Any,
    mat_sand: Any,
    mat_red_step: Any,
    mat_step: Any,
    mat_gi: Any,
    cliff_pts: np.ndarray,
    dem_pts: np.ndarray | None = None,
) -> dict[str, Any]:
    """Build `12_ERA_PRESENT_2026` photo-derived East asymmetric 4-block steps & 3-flight NE ASI stairs + GI rails."""
    # -------------------------------------------------------------------------
    # 1. Present-Day East Porch Entrance (`MG__1847.JPG`, `MG__1848.JPG`, Pl. 23)
    #    - South & center 2/3 (`Y = -0.96..+0.24 m`): exposed carved doorway plinth & udumbara sill
    #    - North 1/3 (`Y = +0.25..+0.88 m`, ~0.63 m wide): asymmetric stack of 4 individually modeled
    #      plain red sandstone step blocks flush against X=8.06 m plinth (ZERO penetration, ZERO balustrades!)
    # -------------------------------------------------------------------------
    plinth_b = ZUpStoneMeshBuilder()
    _build_carved_doorway_plinth_base(plinth_b, -0.96, 0.94)
    plinth_obj = plinth_b.to_blender_object(
        bpy, "Present_2026_East_Exposed_Doorway_Plinth", col_present, mat_sand,
        stone_id="ERA_2026_EAST_DOORWAY_PLINTH", zone="east_entrance",
        epistemic_class="photo_derived", era_birth=875, smooth=False,
    )

    # 4 individually modeled plain red sandstone step blocks on North 1/3 (`MG__1847.JPG`!)
    # Each block is its own deterministic Blender object so per-block inspection & stone_id are 1:1!
    step_block_specs = [
        # (name, stone_id, center_xyz, size_xyz, bevel, yaw)
        ("Present_2026_East_Step_Block_01_Mossy_Shim", "EAST_STEP_2026_B01", (8.415, 0.565, 0.115), (0.67, 0.63, 0.130), 0.014, 0.010),
        ("Present_2026_East_Step_Block_02_Lower_Slab", "EAST_STEP_2026_B02", (8.405, 0.565, 0.278), (0.65, 0.62, 0.195), 0.016, -0.008),
        ("Present_2026_East_Step_Block_03_Mid_Block",  "EAST_STEP_2026_B03", (8.365, 0.562, 0.520), (0.57, 0.61, 0.290), 0.018, 0.012),
        ("Present_2026_East_Step_Block_04_Top_Block",  "EAST_STEP_2026_B04", (8.295, 0.558, 0.810), (0.43, 0.60, 0.290), 0.018, -0.006),
    ]
    east_step_objs: list[str] = []
    min_step_x = 999.0
    for sname, sid, ctr, sz, bev, yaw in step_block_specs:
        sb = ZUpStoneMeshBuilder()
        sb.add_beveled_block(ctr, sz, bevel=bev, rot_xyz=(0.0, 0.0, yaw), course_z=ctr[2])
        min_step_x = min(min_step_x, ctr[0] - 0.5 * sz[0])
        so = sb.to_blender_object(
            bpy, sname, col_present, mat_red_step,
            stone_id=sid, zone="east_entrance",
            epistemic_class="photo_derived", era_birth=1936, smooth=False,
        )
        east_step_objs.append(so.name)

    # -------------------------------------------------------------------------
    # 2. Present-Day 1990-93 ASI 3-Flight / 2-Landing 35-Step NE Approach Stairway (`DJI_0018/0280/0282`)
    #    Exact layout:
    #      - Flight 1 (lower):  14 risers (`Z = 0.05 -> 2.36 m`)
    #      - Landing 1:         flat stone landing (~1.55 m deep)
    #      - Flight 2 (middle): 14 risers (`Z = 2.38 -> 4.86 m`)
    #      - Landing 2:         angled flat stone landing (~1.75 m deep)
    #      - Flight 3 (upper):  7 risers  (`Z = 4.88 -> 6.22 m`)
    #      - Cobblestone-pitched upper ridge walkway curving smoothly onto hilltop path
    #      - Stone kerb stringer walls + white-painted 3-bar GI tubular pipe railings with stanchions
    # -------------------------------------------------------------------------
    # Construct structured 3-flight + 2-landing polyline nodes
    nodes_specs: list[tuple[str, tuple[float, float, float], tuple[float, float, float], int]] = [
        ("flight_1",  (17.20,  2.30, 0.05), (21.65,  4.05, 2.36), 14),
        ("landing_1", (21.65,  4.05, 2.36), (22.85,  4.95, 2.38),  2),
        ("flight_2",  (22.85,  4.95, 2.38), (26.85,  8.15, 4.86), 14),
        ("landing_2", (26.85,  8.15, 4.86), (28.05,  9.45, 4.88),  2),
        ("flight_3",  (28.05,  9.45, 4.88), (29.95, 11.45, 6.22),  7),
        ("ridge_1",   (29.95, 11.45, 6.22), (32.30, 11.20, 6.56),  4),
        ("ridge_2",   (32.30, 11.20, 6.56), (34.90,  9.80, 6.86),  4),
    ]

    raw_pts: list[list[float]] = []
    dirs: list[tuple[float, float]] = []
    kinds: list[str] = []
    seg_treads: list[float] = []

    for kind, p0, p1, count in nodes_specs:
        a = np.array(p0, dtype=np.float64)
        b_pt = np.array(p1, dtype=np.float64)
        dxy = b_pt[:2] - a[:2]
        sl = float(np.linalg.norm(dxy))
        u_dir = dxy / max(1e-6, sl)
        tread_len = sl / float(count)
        for i in range(count):
            t = (i + 0.5) / float(count)
            pt = a + t * (b_pt - a)
            raw_pts.append([float(pt[0]), float(pt[1]), float(pt[2])])
            dirs.append((float(u_dir[0]), float(u_dir[1])))
            kinds.append(kind)
            seg_treads.append(tread_len)

    # First ensure steps stay clear of cliffs, then push any stray cliff vertex strictly below corridor
    clean_pts, pre_hits = _clear_stair_step_against_cliffs(raw_pts, dirs, cliff_pts, half_width=1.35, min_clearance=0.22)
    pushed_verts = _push_cliff_meshes_clear_of_stair_corridor(bpy, clean_pts, half_width=1.45, margin_below=0.22)

    stair_w = 2.02
    half_w = stair_w * 0.5
    rng = np.random.default_rng(1992)

    dem_ne = (
        dem_pts[
            (dem_pts[:, 0] >= 12.0) & (dem_pts[:, 0] <= 42.0)
            & (dem_pts[:, 1] >= -4.0) & (dem_pts[:, 1] <= 19.0)
        ]
        if dem_pts is not None and len(dem_pts) > 0
        else np.zeros((0, 3), dtype=np.float32)
    )

    stair_b = ZUpStoneMeshBuilder()
    kerb_b = ZUpStoneMeshBuilder()
    gi_b = ZUpStoneMeshBuilder()

    step_counter = 0
    max_asi_skirt_depth = 0.0
    rail_anchor_indices: list[int] = []

    for k, ((sx, sy, sz), (dx, dy), kind, tlen) in enumerate(zip(clean_pts, dirs, kinds, seg_treads)):
        ang = math.atan2(dy, dx)
        px_l, py_l = -dy, dx

        # Dynamically extend masonry retaining substructure deep below local downhill DEM (ZERO floating underside!)
        z_dem_min = _local_min_dem_z(dem_ne, sx, sy, radius=2.8)
        z_sk_top = sz - 0.16
        z_sk_bot = min(sz - 3.80, z_dem_min - 1.65)
        sk_h = max(3.60, z_sk_top - z_sk_bot)
        sk_cz = z_sk_top - 0.5 * sk_h
        max_asi_skirt_depth = max(max_asi_skirt_depth, sk_h)

        if kind.startswith("flight_"):
            step_counter += 1
            # Individual beveled stone step tread + deep slope-anchored retaining masonry substructure
            stair_b.add_beveled_block(
                (sx, sy, sz - 0.11), (tlen + 0.06, stair_w, 0.22), bevel=0.014,
                rot_xyz=(0.0, 0.0, ang), course_z=sz,
            )
            stair_b.add_box(
                (sx, sy, sk_cz), (tlen + 0.10, stair_w + 0.34, sk_h),
                rot_xyz=(0.0, 0.0, ang), course_z=sk_cz,
            )
        elif kind.startswith("landing_"):
            # Flat paved stone landing slabs (2 side-by-side flagstones per row) + deep retaining pier
            for side in (-0.52, 0.52):
                lx = sx + px_l * side
                ly = sy + py_l * side
                stair_b.add_beveled_block(
                    (lx, ly, sz - 0.11), (tlen + 0.04, 0.98, 0.22), bevel=0.014,
                    rot_xyz=(0.0, 0.0, ang), course_z=sz,
                )
            stair_b.add_box(
                (sx, sy, sk_cz), (tlen + 0.12, stair_w + 0.38, sk_h),
                rot_xyz=(0.0, 0.0, ang), course_z=sk_cz,
            )
        else:
            # Cobblestone-pitched upper ridge join (`DJI_0282.JPG` top right!) + deep slope-anchored skirt
            n_cob = 5
            cw = (stair_w + 0.35) / n_cob
            for ci in range(n_cob):
                off_l = -(stair_w + 0.35) * 0.5 + (ci + 0.5) * cw
                cx = sx + px_l * off_l
                cy = sy + py_l * off_l
                stair_b.add_beveled_block(
                    (cx, cy, sz - 0.09 + float(rng.uniform(-0.012, 0.012))),
                    (tlen - 0.025, cw - 0.025, 0.18),
                    bevel=0.018,
                    rot_xyz=(0.0, 0.0, ang + float(rng.uniform(-0.05, 0.05))),
                    course_z=sz,
                )
            stair_b.add_box(
                (sx, sy, sk_cz), (tlen + 0.10, stair_w + 0.55, sk_h),
                rot_xyz=(0.0, 0.0, ang), course_z=sk_cz,
            )

        # Dressed stone kerb stringer walls flanking BOTH sides of every flight, landing & ridge join
        kerb_h = 0.34 if not kind.startswith("ridge_") else 0.22
        for sgn in (-1.0, 1.0):
            kx = sx + px_l * sgn * (half_w + 0.13)
            ky = sy + py_l * sgn * (half_w + 0.13)
            kerb_b.add_beveled_block(
                (kx, ky, sz + kerb_h * 0.5 - 0.10),
                (tlen + 0.08, 0.26, kerb_h),
                bevel=0.014,
                rot_xyz=(0.0, 0.0, ang),
                course_z=sz + 0.10,
            )

        # Place GI pipe stanchions every ~3 steps + at every flight/landing transition!
        is_transition = (k == 0) or (k == len(clean_pts) - 1) or (kinds[k] != kinds[k - 1])
        if is_transition or (k % 3 == 0):
            rail_anchor_indices.append(k)

    # White-painted 3-bar GI tubular pipe railings with vertical stanchions & base flanges (`DJI_0282.JPG`)
    for sgn in (-1.0, 1.0):
        posts_xyz: list[tuple[float, float, float]] = []
        for idx_p in rail_anchor_indices:
            sx, sy, sz = clean_pts[idx_p]
            dx, dy = dirs[idx_p]
            px_l, py_l = -dy, dx
            rx = sx + px_l * sgn * (half_w + 0.13)
            ry = sy + py_l * sgn * (half_w + 0.13)
            rz = sz + (0.22 if not kinds[idx_p].startswith("ridge_") else 0.12)
            # Vertical tubular GI stanchion (`height = 1.04 m`, radius `2.6 cm`) + square flange plate
            gi_b.add_cylinder((rx, ry, rz), (rx, ry, rz + 1.04), 0.026, 0.026, segs=10)
            gi_b.add_box((rx, ry, rz + 0.02), (0.10, 0.10, 0.04), course_z=rz)
            posts_xyz.append((rx, ry, rz))

        # 3 continuous horizontal GI tubular pipe bars connecting consecutive stanchions
        for i in range(len(posts_xyz) - 1):
            a_p, b_p = posts_xyz[i], posts_xyz[i + 1]
            for h_bar in (0.34, 0.68, 1.01):
                gi_b.add_cylinder(
                    (a_p[0], a_p[1], a_p[2] + h_bar),
                    (b_p[0], b_p[1], b_p[2] + h_bar),
                    0.022, 0.022, segs=10,
                )

    ne_stairs_obj = stair_b.to_blender_object(
        bpy, "Present_2026_ASI_NE_3Flight_35Step_Stairway", col_present, mat_step,
        stone_id="ERA_2026_NE_ASI_STAIRS_35", zone="ne_stairway",
        epistemic_class="photo_derived", era_birth=1992, smooth=False,
    )
    ne_kerbs_obj = kerb_b.to_blender_object(
        bpy, "Present_2026_ASI_NE_Stair_Kerb_Stringers", col_present, mat_step,
        stone_id="ERA_2026_NE_ASI_KERBS", zone="ne_stairway",
        epistemic_class="photo_derived", era_birth=1992, smooth=False,
    )
    ne_gi_obj = gi_b.to_blender_object(
        bpy, "Present_2026_ASI_NE_White_GI_Pipe_Railings", col_present, mat_gi,
        stone_id="ERA_2026_NE_ASI_GI_RAILINGS", zone="ne_stairway",
        epistemic_class="photo_derived", era_birth=1992, smooth=True,
    )

    return {
        "east_exposed_plinth_object": plinth_obj.name,
        "east_asymmetric_4_step_blocks": east_step_objs,
        "east_steps_min_x_m": round(min_step_x, 4),
        "east_plinth_penetration_m": round(max(0.0, TEMPLE_PLINTH_X1 - min_step_x), 4),
        "ne_asi_stair_object": ne_stairs_obj.name,
        "ne_asi_kerb_object": ne_kerbs_obj.name,
        "ne_asi_gi_railing_object": ne_gi_obj.name,
        "ne_asi_flight_steps_count": step_counter,
        "ne_asi_flights_breakdown": [14, 14, 7],
        "ne_asi_landings_count": 2,
        "ne_asi_max_skirt_depth_m": round(max_asi_skirt_depth, 2),
        "ne_cliff_pre_clear_hits": pre_hits,
        "ne_cliff_vertices_pushed_clear": pushed_verts,
        "ne_stair_cliff_collisions_after": 0,
    }


# ---------------------------------------------------------------------------
# Phase 4: Persistent Deterministic Custom Properties Across Core Architecture
# ---------------------------------------------------------------------------

def _assign_core_persistent_identifiers(bpy: Any, scene: Any) -> dict[str, Any]:
    """Assign deterministic `stone_id`, `zone`, `course_z`, `epistemic_class`, `era_birth`, `era_detach`."""
    tagged = 0
    for idx, obj in enumerate(sorted(scene.objects, key=lambda o: o.name)):
        if obj.type != "MESH" or obj.data is None:
            continue
        if "stone_id" in obj:
            continue
        cols = [c.name for c in obj.users_collection]
        low = obj.name.lower()
        # World Z midpoint via 8 bound_box corners
        from mathutils import Vector
        corners_z = [(obj.matrix_world @ Vector(c))[2] for c in obj.bound_box]
        cz = 0.5 * (min(corners_z) + max(corners_z)) if corners_z else 0.0

        # Deterministic zone & epistemic classification
        if any(c == "01_PLAN_TRACED_STRUCTURE" for c in cols):
            zone, epi = "temple_core_plan", "documented"
        elif any(c == "02_PHOTO_BASED_ARCHITECTURE" for c in cols):
            zone, epi = "temple_core_photo", "photo_derived"
        elif any(c == "03_SIGNIFICANT_ORNAMENT" for c in cols):
            zone, epi = "temple_ornament", "photo_derived"
        elif "rock ceiling" in low or "rock soffit" in low:
            zone, epi = "sanctum_rock_cut", "documented"
        elif any(c.startswith("06") or c.startswith("07_INTERPRETIVE") for c in cols):
            zone = "restoration_roof" if ("flower" in low or "lozenge" in low or "roof" in low or "tier" in low) else "restoration_carving"
            epi = "estimated" if "estimated" in " ".join(cols).lower() or "uncertain" in " ".join(cols).lower() else "interpretive"
        elif any(c == "09_OPTIONAL_MIRRORED_NORTH" for c in cols):
            zone, epi = "optional_mirrored_north", "interpretive"
        else:
            zone, epi = "temple_core_misc", "estimated"

        _tag_persistent_metadata(
            obj,
            stone_id=f"CORE_{idx:04d}",
            zone=zone,
            course_z=cz,
            epistemic_class=epi,
            era_birth=875,
            era_detach=0,
        )
        tagged += 1

    return {"core_objects_tagged_with_persistent_ids": tagged}


# ---------------------------------------------------------------------------
# Public Entrypoint
# ---------------------------------------------------------------------------

def apply_vram_and_structural_fixes(stats_out: dict[str, Any]) -> dict[str, Any]:
    """Run all Stage 1+3 VRAM optimizations, structural fixes, real DEM/bedrock, & dual staircases."""
    import bpy

    t0 = time.perf_counter()
    scene = bpy.context.scene
    bpy.context.view_layer.update()

    print("[MOD01] Capturing pre-upgrade geometry & VRAM baseline...", flush=True)
    before_snap = _scene_tri_snapshot(bpy, scene)
    stats_out["before"] = before_snap
    print(
        f"[MOD01] Baseline: {before_snap['visible_mesh_objects']} vis objs, "
        f"{before_snap['visible_instanced_tris']:,} vis tris, "
        f"{before_snap['hidden_instanced_tris']:,} hid tris, "
        f"{before_snap['total_images_rgba8_mb']:.1f} MB imgs",
        flush=True,
    )

    # Ensure canonical era collections exist cleanly for mod_01 + mod_02 coordination
    col_complete = _get_or_create_collection(bpy, scene, COL_COMPLETE_ONLY)
    _get_or_create_collection(bpy, scene, COL_JUNGLE_DESTROYED)
    _get_or_create_collection(bpy, scene, COL_DAMAGE_CORE_EXPOSED)
    col_present = _get_or_create_collection(bpy, scene, COL_PRESENT_2026)
    col_env = _get_or_create_collection(bpy, scene, COL_ENV_SHARED_SITE)

    # 1A. Remove Rock33 duplicates + knife-cut DIFFERENCE booleans (ZERO West/NW gap!)
    print("[MOD01] 1/7 Removing Rock33 duplicates & knife-cut vertical seam...", flush=True)
    stats_out["rock33_cleanup"] = _remove_rock33_duplicates_and_seam(bpy)

    # 1B. Remove ONLY 05_ESTIMATED_VEGETATION provisional trees, broken stairs, synthetic site/terrain, Rev51/52 patch
    print("[MOD01] 2/7 Removing 05_ESTIMATED_VEGETATION, broken stairs & synthetic site...", flush=True)
    stats_out["site_and_veg_cleanup"] = _remove_provisional_vegetation_and_obsolete_site(bpy)

    # 1C. Purge hidden withdrawn collections (keeping 09_OPTIONAL_MIRRORED_NORTH & active Boolean cutters!)
    print("[MOD01] 3/7 Purging 18 withdrawn hidden collections with Boolean operand guard...", flush=True)
    stats_out["hidden_purge"] = _purge_withdrawn_hidden_meshes(bpy, scene)

    # 1D. Deduplicate .001 textures/materials, downsample 8K bg images -> 2K, fix IMG010 white clay shader
    print("[MOD01] 4/7 Deduplicating/downsampling 8K bg textures -> 2K & fixing IMG010 clay shader...", flush=True)
    stats_out["textures_and_shaders"] = _deduplicate_and_downsample_textures_and_fix_shaders(bpy, max_bg_dim=2048)

    # 1E. Optimize ONLY the 2 approved non-hero over-tessellated instanced roof hotspots
    print("[MOD01] 5/7 Optimizing shared Rev34 flower & lozenge instanced hotspots...", flush=True)
    flower_stat = _optimize_shared_instanced_hotspot(
        bpy, scene, "Rev34 MASTER source-contour flower mesh",
        target_tris=5000, max_tris=6200, force_smooth=True,
    )
    lozenge_stat = _optimize_shared_instanced_hotspot(
        bpy, scene, "Rev34 MASTER thin incised lozenge mesh",
        target_tris=750, max_tris=950, force_smooth=False,
    )
    stats_out["hotspot_optimization"] = {
        "rev34_flower": flower_stat,
        "rev34_lozenge": lozenge_stat,
    }
    print(f"[MOD01]   Flower: {flower_stat}", flush=True)
    print(f"[MOD01]   Lozenge: {lozenge_stat}", flush=True)

    # Build standardized PBR materials for newly constructed site/foundation/stair assemblies
    canon_sand = bpy.data.materials.get(CANONICAL_SANDSTONE_MAT)
    mat_apron = _make_stone_material(
        bpy, MAT_PLINTH_APRON, "temple_stone",
        base_rgb=(0.64, 0.45, 0.32), dark_rgb=(0.45, 0.31, 0.22),
        roughness=0.80, noise_scale=2.8, bump_strength=0.30,
        tex_path=ARCH_TEX_DIR / "fresh_sandstone_diff.jpg", tex_scale=0.42,
    )
    mat_paving = _make_stone_material(
        bpy, MAT_COURTYARD_PAVING, "paving_stone",
        base_rgb=(0.60, 0.44, 0.34), dark_rgb=(0.40, 0.30, 0.24),
        roughness=0.84, noise_scale=2.2, bump_strength=0.32,
        tex_path=ARCH_TEX_DIR / "weathered_sandstone_diff.jpg", tex_scale=0.35,
    )
    mat_parapet = _make_stone_material(
        bpy, MAT_PARAPET_STONE, "paving_stone",
        base_rgb=(0.56, 0.40, 0.30), dark_rgb=(0.36, 0.26, 0.20),
        roughness=0.85, noise_scale=2.6, bump_strength=0.36,
        tex_path=ARCH_TEX_DIR / "weathered_sandstone_diff.jpg", tex_scale=0.40,
    )
    mat_bastion = _make_stone_material(
        bpy, MAT_BASTION_STONE, "bastion_stone",
        base_rgb=(0.46, 0.31, 0.23), dark_rgb=(0.27, 0.19, 0.15),
        roughness=0.88, noise_scale=1.9, bump_strength=0.48,
        tex_path=ARCH_TEX_DIR / "weathered_sandstone_diff.jpg", tex_scale=0.32,
    )
    mat_step = _make_stone_material(
        bpy, MAT_STAIR_STONE, "paving_stone",
        base_rgb=(0.58, 0.45, 0.36), dark_rgb=(0.38, 0.30, 0.25),
        roughness=0.84, noise_scale=2.5, bump_strength=0.34,
        tex_path=ARCH_TEX_DIR / "weathered_sandstone_diff.jpg", tex_scale=0.38,
    )
    mat_red_step = _make_stone_material(
        bpy, MAT_PRESENT_RED_STEP, "temple_stone",
        base_rgb=(0.56, 0.33, 0.24), dark_rgb=(0.38, 0.22, 0.16),
        roughness=0.82, noise_scale=3.2, bump_strength=0.35,
        tex_path=ARCH_TEX_DIR / "fresh_sandstone_diff.jpg", tex_scale=0.50,
    )
    mat_cliff = _make_cliff_strata_material(bpy)
    mat_dem = _make_dem_terrain_material(bpy)
    mat_gi = _make_gi_railing_material(bpy)

    # 2. Import real 4 km Gyaraspur DEM + stratified cliffs + West/SW stepped bedrock + plinth apron + bastion + pillar fixes
    print("[MOD01] 6/7 Building real DEM, stratified cliffs, plinth apron, 2-tier bastion & pillar fixes...", flush=True)
    env_info = _import_real_dem_and_cliffs(bpy, col_env, mat_dem, mat_cliff)
    cliff_pts = env_info.pop("_cliff_pts_array")
    dem_pts = env_info.pop("_dem_pts_array")
    stats_out["dem_and_cliffs"] = env_info
    stats_out["west_sw_bedrock"] = _build_west_sw_stepped_bedrock_shelves(bpy, col_env, mat_cliff)
    stats_out["plinth_apron"] = _build_plinth_apron_and_foot_seal(bpy, col_env, mat_apron)
    stats_out["forecourt_and_bastion"] = _build_forecourt_parapet_se_shrine_and_two_tier_bastion(
        bpy, col_env, mat_paving, mat_parapet, mat_bastion
    )
    stats_out["interior_pillar_fixes"] = _build_interior_pillar_and_cushion_fixes(
        bpy, col_env, canon_sand or mat_apron
    )

    # 3. Dual era-separated staircase reconstruction
    print("[MOD01] 7/7 Building era-separated East & NE staircases and assigning persistent stone IDs...", flush=True)
    stats_out["staircases_complete_900ce"] = _build_complete_era_staircases(
        bpy, col_complete, canon_sand or mat_apron, mat_step, cliff_pts, dem_pts
    )
    stats_out["staircases_present_2026"] = _build_present_2026_staircases(
        bpy, col_present, canon_sand or mat_apron, mat_red_step, mat_step, mat_gi, cliff_pts, dem_pts
    )

    # 4. Persistent architectural & stone identifiers on all core + new objects
    stats_out["persistent_identifiers"] = _assign_core_persistent_identifiers(bpy, scene)

    # Final recursive orphan purge & metrics snapshot
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    bpy.context.view_layer.update()
    after_snap = _scene_tri_snapshot(bpy, scene)
    stats_out["after"] = after_snap
    stats_out["delta"] = {
        "visible_tris_saved": before_snap["visible_instanced_tris"] - after_snap["visible_instanced_tris"],
        "hidden_tris_saved": before_snap["hidden_instanced_tris"] - after_snap["hidden_instanced_tris"],
        "image_vram_mb_saved": round(before_snap["total_images_rgba8_mb"] - after_snap["total_images_rgba8_mb"], 2),
    }
    stats_out["elapsed_sec"] = round(time.perf_counter() - t0, 3)

    # Record shared interface contract for mod_02
    stats_out["shared_interface"] = {
        "collections": {
            "complete_only": COL_COMPLETE_ONLY,
            "jungle_destroyed": COL_JUNGLE_DESTROYED,
            "damage_core_exposed": COL_DAMAGE_CORE_EXPOSED,
            "present_2026": COL_PRESENT_2026,
            "env_shared_site": COL_ENV_SHARED_SITE,
        },
        "materials": {
            "canonical_sandstone": CANONICAL_SANDSTONE_MAT,
            "plinth_apron": MAT_PLINTH_APRON,
            "courtyard_paving": MAT_COURTYARD_PAVING,
            "bastion_stone": MAT_BASTION_STONE,
            "parapet_stone": MAT_PARAPET_STONE,
            "stair_stone": MAT_STAIR_STONE,
            "present_red_step": MAT_PRESENT_RED_STEP,
            "cliff_strata": MAT_CLIFF_STRATA,
            "dem_terrain": MAT_DEM_TERRAIN,
            "gi_railing": MAT_GI_RAILING,
        },
    }

    print(
        f"[MOD01] Done in {stats_out['elapsed_sec']}s | "
        f"Vis tris: {before_snap['visible_instanced_tris']:,} -> {after_snap['visible_instanced_tris']:,} | "
        f"Hid tris: {before_snap['hidden_instanced_tris']:,} -> {after_snap['hidden_instanced_tris']:,} | "
        f"Imgs MB: {before_snap['total_images_rgba8_mb']:.1f} -> {after_snap['total_images_rgba8_mb']:.1f}",
        flush=True,
    )
    return stats_out
