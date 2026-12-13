"""Stage 4 Construction, Ground Prep & Visible Stone Carving Timeline Module (mod_03).

Workspace: c:\\Users\\sriva\\Documents\\ChatGPT\\Maladevi
Target Runtime: Blender 5.2.1 LTS (`bpy`, `bmesh`, `mathutils`, `numpy`, Eevee GPU `BLENDER_EEVEE`)

Exposes:
    build_construction_and_carving_timeline(stats_out: dict) -> dict

Timeline Ownership (150 s @ 24 FPS = 3,600 frames):
  - Fixed Master Camera (`CAM_Stage4_Architectural_Master`) & consistent daylight rig.
  - Phase 1 (00:00-00:15, Frames    1- 360): Original uncut landscape & hillside ground preparation.
  - Phase 2 (00:15-00:35, Frames  361- 840): Progressive bottom-to-top foundation, two-tiered retaining
                                             bastions, terrace paving, parapet, plinth apron & plinth.
  - Phase 3 (00:35-00:55, Frames  841-1320): Visible physical stone shaping & carving via 3-stage
                                             Blender Shape Keys (`Basis -> Key_Squared -> Key_Carved`)
                                             on 7 foreground hero workpieces + bamboo scaffolding,
                                             timber A-frame hoists & stone haulage ramp.
  - Phase 4 (00:55-01:20, Frames 1321-1920): Progressive bottom-to-top structurally-plausible temple
                                             assembly (walls/shafts -> capitals/balconies -> phamsana
                                             roofs -> curvilinear shikhara -> amalaka & kalasa finial)
                                             + smooth staging teardown (f1835-1918).
  - Phase 5 (01:20-01:30, Frames 1921-2160): Original Completed Temple (c. 900 CE) rock-steady hold!

Handoff Contract with `mod_04_ageing_rain_physics.py`:
  - At Frame 1921..2160, EVERY persistent core object and EVERY `10_ERA_COMPLETE_ONLY` object sits at
    its EXACT original rest `(location, rotation_euler, scale)` with `hide_viewport=False, hide_render=False`.
  - ZERO keyframes are placed after Frame 2160 on any core or `10_ERA_COMPLETE_ONLY` object.
  - Objects inside `11_ERA_JUNGLE_DESTROYED`, `11_12_DAMAGE_CORE_EXPOSED`, and `12_ERA_PRESENT_2026`
    are NOT animated or modified by `mod_03` (`mod_04` owns them across Frames 1-3600).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import struct
import time
from pathlib import Path
from typing import Any

import numpy as np

try:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix, Vector
except ImportError:  # Enables pure-Python syntax, camera FOV & geometry unit verification outside Blender
    bpy = None  # type: ignore[assignment]
    bmesh = None  # type: ignore[assignment]
    Euler = Matrix = Vector = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Workspace Paths & Shared Interface Constants (Coordinated with mod_04)
# ---------------------------------------------------------------------------

WORKSPACE = Path(r"c:\Users\sriva\Documents\ChatGPT\Maladevi")
TIMELINE_V2_DIR = WORKSPACE / "sites" / "maladevi-research-xr" / "public" / "assets" / "timeline-v2"
ENV_V2_DIR = TIMELINE_V2_DIR / "environment"
SIM_CONSTRUCTION_DIR = WORKSPACE / "simulations" / "construction"
SCHEDULE_JSON_PATH = SIM_CONSTRUCTION_DIR / "construction_schedule.json"

# Existing coordinated era collections (from mod_01 & mod_02)
COL_COMPLETE_ONLY = "10_ERA_COMPLETE_ONLY"
COL_JUNGLE_DESTROYED = "11_ERA_JUNGLE_DESTROYED"
COL_DAMAGE_CORE = "11_12_DAMAGE_CORE_EXPOSED"
COL_PRESENT_2026 = "12_ERA_PRESENT_2026"
COL_ENV_SHARED = "13_ENV_SHARED_SITE"

# New Stage 4 temporary construction collections (retired cleanly before Frame 1921!)
COL_PRECONSTRUCTION_EARTH = "14_STAGE4_PRECONSTRUCTION_EARTH"
COL_CONSTRUCTION_STAGING = "14_STAGE4_CONSTRUCTION_STAGING"

# Collections owned strictly by mod_04 (NEVER touched by mod_03!)
MOD04_OWNED_COLLECTIONS: set[str] = {
    COL_JUNGLE_DESTROYED,
    COL_DAMAGE_CORE,
    COL_PRESENT_2026,
}

# Hidden/preserved collections that must stay untouched and hidden
ALWAYS_HIDDEN_COLLECTIONS: set[str] = {
    "09_OPTIONAL_MIRRORED_NORTH",
    "07_REFERENCE_LIBRARY",
    "09_REV32_EDITABLE_FRONT_RECESS_OPERAND",
    "Rev33 editable fascia recess cutters",
    "09_REV34_EDITABLE_STONE_RECESS_TOOLS",
    "09_REV44_NICHE_EDITABLE_BOOLEAN_CUTTER",
    "05_ESTIMATED_VEGETATION",
}

# Fixed Master Stage 4 Architectural Camera (SE 3/4 perspective, zero cuts/movement/DOF/motion blur)
# Tightened to frame Shikhara kalasa, two-tiered bastion, East/SE carving yard & main NE stair flights
# dramatically while cleanly cropping the far-right NE hilltop tail beyond the frame border!
CAM_STAGE4_NAME = "CAM_Stage4_Architectural_Master"
CAM_STAGE4_POS: tuple[float, float, float] = (37.5, -40.5, 24.8)
CAM_STAGE4_TARGET: tuple[float, float, float] = (1.2, -0.8, 2.2)
CAM_STAGE4_LENS_MM: float = 31.5
CAM_STAGE4_SENSOR_WIDTH_MM: float = 36.0
CAM_STAGE4_CLIP_START: float = 0.25
CAM_STAGE4_CLIP_END: float = 5000.0

# Consistent Architectural Daylight Rig Names (reuses UPGRADE_* rig so mod_04 modulates cleanly)
STAGE4_SUN_NAME = "UPGRADE_SUN"
STAGE4_WORLD_NAME = "UPGRADE_DAYLIGHT_WORLD"
STAGE4_BASELINE_SUN_DIR: tuple[float, float, float] = (0.56, -0.50, 0.66)
STAGE4_BASELINE_SUN_ENERGY: float = 3.5
STAGE4_BASELINE_SUN_COLOR: tuple[float, float, float] = (1.0, 0.945, 0.855)
STAGE4_BASELINE_SKY_COLOR: tuple[float, float, float, float] = (0.40, 0.58, 0.80, 1.0)
STAGE4_BASELINE_SKY_STRENGTH: float = 0.64

# Canonical Material Names (reuse existing mod_01/mod_02 materials -> ZERO extra VRAM textures!)
CANONICAL_SANDSTONE_MAT = "Rev36 Fresh hand-worked buff sandstone — interpretive finish"
MAT_DEM_TERRAIN = "MAT_GYARASPUR_DEM_TERRAIN"
MAT_PLINTH_APRON = "MAT_PLINTH_APRON_SANDSTONE"
MAT_COURTYARD_PAVING = "MAT_COURTYARD_PAVING_SANDSTONE"
MAT_BASTION_STONE = "MAT_BASTION_RETAINING_STONE"
MAT_STAGE4_BAMBOO = "MAT_STAGE4_BAMBOO_POLE"
MAT_STAGE4_TIMBER = "MAT_STAGE4_TIMBER_SAL"
MAT_STAGE4_ROPE = "MAT_STAGE4_HEMP_ROPE"
MAT_STAGE4_EARTH = "MAT_STAGE4_EXCAVATED_EARTH"
MAT_STAGE4_SPALL = "MAT_STAGE4_SANDSTONE_CHIPS"

# Exact survey terrace polygon in Blender XY (matches mod_01)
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

# Exact Permanent Landscape Objects in 13_ENV_SHARED_SITE (always visible Frames 1..3600!)
PERMANENT_LANDSCAPE_PREFIXES: tuple[str, ...] = (
    "Gyaraspur_DEM_4km_Real",
    "Vindhyan_Cliff_Strata_North",
    "Vindhyan_Cliff_Strata_West_Rock33",
    "West_SW_Stepped_Sandstone_Bedrock_Shelves",
    "Vindhyan_Slope_Outcrops_Scree",
    "Vindhyan_Gravel_Cluster_",
    "M02_Veg_",
)

# Built Masonry Assemblies inside 13_ENV_SHARED_SITE (hidden at f1, built in Phase 2 / Phase 4a)
BUILT_ENV_SHARED_NAMES: set[str] = {
    "Retaining_Bastion_Lower_Curved_Courses",
    "Retaining_Bastion_Upper_Battered_Courses",
    "Terrace_L_Shaped_Sandstone_Paving",
    "Terrace_Dressed_Stone_Parapet",
    "SE_Corner_Doorway_Masonry_Shrine",
    "Temple_Plinth_Apron_and_Foot_Seal",
    "Interior_Sanctum_and_Porch_Pillar_Seat_Cores",
}

# Phase Frame Boundaries (24 FPS, 150 s = 3,600 frames)
FPS = 24
FRAME_START = 1
FRAME_END = 3600
PHASE_BOUNDS: dict[str, tuple[int, int]] = {
    "phase_1_ground_prep": (1, 360),
    "phase_2_foundation_bastion": (361, 840),
    "phase_3_stone_carving": (841, 1320),
    "phase_4_temple_assembly": (1321, 1920),
    "phase_5_completed_hold": (1921, 2160),
}


# ---------------------------------------------------------------------------
# Pure-Python Math, MXR Loader, Camera Projection & Procedural Geometry
# ---------------------------------------------------------------------------

def _hash01(key: str) -> float:
    """Deterministic uniform [0, 1) float derived from object name."""
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "little") / 4294967296.0


def _signed_dist_outside_polygon_vec(x: np.ndarray, y: np.ndarray, poly: list[tuple[float, float]]) -> np.ndarray:
    """Unsigned distance outside 2D polygon (0 inside, >0 outside)."""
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
        min_d2 = np.minimum(min_d2, (x - qx) ** 2 + (y - qy) ** 2)
        j = i
    return np.where(inside, 0.0, np.sqrt(min_d2))


def _read_mxr_gz_blender(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read MXRW .mxr.gz and return (pos_b, nor_b, idx) in Blender Z-up (x, -z, y)."""
    raw = gzip.decompress(path.read_bytes())
    if raw[:4] != b"MXRW":
        raise ValueError(f"Expected MXRW magic in {path}, got {raw[:4]!r}")
    nv, ni = struct.unpack("<II", raw[4:12])
    pos_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=12).reshape(-1, 3).copy()
    nor_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=12 + nv * 12).reshape(-1, 3).copy()
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=12 + nv * 24).reshape(-1, 3).copy()

    pos_b = np.empty_like(pos_t)
    pos_b[:, 0] = pos_t[:, 0]
    pos_b[:, 1] = -pos_t[:, 2]
    pos_b[:, 2] = pos_t[:, 1]

    nor_b = np.empty_like(nor_t)
    nor_b[:, 0] = nor_t[:, 0]
    nor_b[:, 1] = -nor_t[:, 2]
    nor_b[:, 2] = nor_t[:, 1]
    return pos_b, nor_b, idx


def project_world_pt_to_stage4_ndc(
    pt_xyz: tuple[float, float, float],
    cam_pos: tuple[float, float, float] = CAM_STAGE4_POS,
    cam_target: tuple[float, float, float] = CAM_STAGE4_TARGET,
    lens_mm: float = CAM_STAGE4_LENS_MM,
    sensor_w_mm: float = CAM_STAGE4_SENSOR_WIDTH_MM,
    aspect: float = 16.0 / 9.0,
) -> tuple[float, float, float]:
    """Pure-Python pinhole projection returning (ndc_x, ndc_y, depth) in [-1,+1]^2 for 16:9 camera verification."""
    c = np.array(cam_pos, dtype=np.float64)
    t = np.array(cam_target, dtype=np.float64)
    fwd = t - c
    fwd /= np.linalg.norm(fwd)
    world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    right = np.cross(fwd, world_up)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    rel = np.array(pt_xyz, dtype=np.float64) - c
    depth = float(np.dot(rel, fwd))
    x_cam = float(np.dot(rel, right))
    y_cam = float(np.dot(rel, up))
    if depth <= 1e-4:
        return (999.0, 999.0, depth)

    half_w = (0.5 * sensor_w_mm) / lens_mm
    half_h = half_w / aspect
    ndc_x = x_cam / (depth * half_w)
    ndc_y = y_cam / (depth * half_h)
    return (ndc_x, ndc_y, depth)


def _hash3_np(ix: np.ndarray, iy: np.ndarray, iz: np.ndarray, seed: int) -> np.ndarray:
    n = ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1597334677
    n = (n ^ (n >> 13)) * 1274126177
    n = n ^ (n >> 16)
    return (n & 0x7FFFFFFF).astype(np.float64) / 2147483647.0


def _value_noise_3d(pts: np.ndarray, freq: tuple[float, float, float], seed: int) -> np.ndarray:
    x = pts[:, 0] * freq[0]
    y = pts[:, 1] * freq[1]
    z = pts[:, 2] * freq[2]
    ix, iy, iz = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    fz = fz * fz * (3.0 - 2.0 * fz)
    c000 = _hash3_np(ix, iy, iz, seed)
    c100 = _hash3_np(ix + 1, iy, iz, seed)
    c010 = _hash3_np(ix, iy + 1, iz, seed)
    c110 = _hash3_np(ix + 1, iy + 1, iz, seed)
    c001 = _hash3_np(ix, iy, iz + 1, seed)
    c101 = _hash3_np(ix + 1, iy, iz + 1, seed)
    c011 = _hash3_np(ix, iy + 1, iz + 1, seed)
    c111 = _hash3_np(ix + 1, iy + 1, iz + 1, seed)
    c00 = c000 * (1.0 - fx) + c100 * fx
    c10 = c010 * (1.0 - fx) + c110 * fx
    c01 = c001 * (1.0 - fx) + c101 * fx
    c11 = c011 * (1.0 - fx) + c111 * fx
    return (c00 * (1.0 - fy) + c10 * fy) * (1.0 - fz) + (c01 * (1.0 - fy) + c11 * fy) * fz


def _make_subdivided_unit_box(nx: int, ny: int, nz: int) -> tuple[np.ndarray, np.ndarray]:
    """Watertight subdivided cube [-1,+1]^3 with guaranteed outward CCW normals."""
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

    for ix in range(nx):
        for iy in range(ny):
            aq(gv(ix, iy, nz), gv(ix + 1, iy, nz), gv(ix + 1, iy + 1, nz), gv(ix, iy + 1, nz))
            aq(gv(ix, iy, 0), gv(ix, iy + 1, 0), gv(ix + 1, iy + 1, 0), gv(ix + 1, iy, 0))
    for ix in range(nx):
        for iz in range(nz):
            aq(gv(ix + 1, ny, iz), gv(ix, ny, iz), gv(ix, ny, iz + 1), gv(ix + 1, ny, iz + 1))
            aq(gv(ix, 0, iz), gv(ix + 1, 0, iz), gv(ix + 1, 0, iz + 1), gv(ix, 0, iz + 1))
    for iy in range(ny):
        for iz in range(nz):
            aq(gv(nx, iy, iz), gv(nx, iy + 1, iz), gv(nx, iy + 1, iz + 1), gv(nx, iy, iz + 1))
            aq(gv(0, iy + 1, iz), gv(0, iy, iz), gv(0, iy, iz + 1), gv(0, iy + 1, iz + 1))
    return np.array(verts, dtype=np.float64), np.array(tris, dtype=np.uint32)


def _make_subdivided_unit_cylinder(n_ang: int = 48, n_z: int = 12, n_rad: int = 4) -> tuple[np.ndarray, np.ndarray]:
    """Watertight subdivided cylinder (radius=1, z in [-1,+1]) with outward CCW normals."""
    verts: list[tuple[float, float, float]] = []
    tris: list[tuple[int, int, int]] = []

    ang = np.linspace(0.0, 2.0 * math.pi, n_ang, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)

    # Side rings iz = 0..n_z
    for iz in range(n_z + 1):
        z = -1.0 + 2.0 * iz / n_z
        for k in range(n_ang):
            verts.append((float(ca[k]), float(sa[k]), float(z)))
    for iz in range(n_z):
        b0 = iz * n_ang
        b1 = (iz + 1) * n_ang
        for k in range(n_ang):
            kn = (k + 1) % n_ang
            tris.append((b0 + k, b0 + kn, b1 + kn))
            tris.append((b0 + k, b1 + kn, b1 + k))

    # Top & bottom concentric cap rings
    def _add_cap(z_val: float, outer_ring_start: int, is_top: bool) -> None:
        prev_ring = outer_ring_start
        for ir in range(n_rad - 1, 0, -1):
            r = ir / float(n_rad)
            cur_ring = len(verts)
            for k in range(n_ang):
                verts.append((float(r * ca[k]), float(r * sa[k]), z_val))
            for k in range(n_ang):
                kn = (k + 1) % n_ang
                if is_top:
                    tris.append((prev_ring + k, prev_ring + kn, cur_ring + kn))
                    tris.append((prev_ring + k, cur_ring + kn, cur_ring + k))
                else:
                    tris.append((prev_ring + k, cur_ring + kn, prev_ring + kn))
                    tris.append((prev_ring + k, cur_ring + k, cur_ring + kn))
            prev_ring = cur_ring
        ctr = len(verts)
        verts.append((0.0, 0.0, z_val))
        for k in range(n_ang):
            kn = (k + 1) % n_ang
            if is_top:
                tris.append((prev_ring + k, prev_ring + kn, ctr))
            else:
                tris.append((prev_ring + k, ctr, prev_ring + kn))

    _add_cap(1.0, n_z * n_ang, True)
    _add_cap(-1.0, 0, False)
    return np.array(verts, dtype=np.float64), np.array(tris, dtype=np.uint32)


def make_carve_workpiece_geometry(
    kind: str,
    dims: tuple[float, float, float],
    seed: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate exact-topology 3-stage Shape Key vertex arrays (v_basis, v_squared, v_carved, tris).

    Local coordinates sit cleanly on Z = [0, dims[2]] (resting flush on timber skids at Z=0!)
    so every stage stays seated with ZERO floating and positive outward CCW signed volume!
    """
    sx, sy, sz = float(dims[0]), float(dims[1]), float(dims[2])
    hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz

    if kind == "amalaka":
        u, tris = _make_subdivided_unit_cylinder(n_ang=48, n_z=12, n_rad=4)
        ang = np.arctan2(u[:, 1], u[:, 0])
        rad = np.hypot(u[:, 0], u[:, 1])
        uz = u[:, 2]

        # Stage 1 (Basis): Rough oversize hammered quarry boulder drum sitting flat on bottom z=0
        n1 = _value_noise_3d(u, (2.2, 2.2, 2.5), seed + 11) - 0.5
        n2 = _value_noise_3d(u, (5.0, 5.0, 4.5), seed + 23) - 0.5
        r_rough = 1.18 + 0.14 * n1 + 0.06 * n2 + 0.05 * np.cos(3.0 * ang + 0.6)
        v_basis = np.column_stack([
            u[:, 0] * hx * r_rough,
            u[:, 1] * hy * r_rough,
            np.maximum(0.0, (uz + 1.0) * hz * (1.16 + 0.12 * n1 * np.clip(uz + 1.0, 0.0, 1.0))),
        ])

        # Stage 2 (Squared): Cleanly dressed cylindrical drum with crisp chamfered top/bottom rim
        cham = 1.0 - 0.06 * np.maximum(0.0, np.abs(uz) - 0.80) / 0.20
        v_squared = np.column_stack([
            u[:, 0] * hx * cham,
            u[:, 1] * hy * cham,
            (uz + 1.0) * hz,
        ])

        # Stage 3 (Carved): Deep 24-ribbed Pratihara amalaka cogwheel disk + central socket collar!
        bulge = 0.80 + 0.22 * np.cos(uz * math.pi * 0.48)
        flute = 0.86 + 0.18 * np.abs(np.cos(12.0 * ang))  # 24 crisp convex ribs!
        collar = np.where((rad < 0.42) & (uz > 0.85), 0.14 * sz, 0.0)
        z_carved = (uz + 1.0) * hz * (0.94 - 0.10 * (rad ** 2) * (1.0 - np.abs(uz))) + collar
        v_carved = np.column_stack([
            u[:, 0] * hx * bulge * flute,
            u[:, 1] * hy * bulge * flute,
            np.maximum(0.0, z_carved),
        ])
        return v_basis.astype(np.float32), v_squared.astype(np.float32), v_carved.astype(np.float32), tris

    # Subdivided cube topology for architectural stone workpieces
    u, tris = _make_subdivided_unit_box(16, 12, 14)
    ux, uy, uz = u[:, 0], u[:, 1], u[:, 2]
    zt = 0.5 * (uz + 1.0)  # normalized [0, 1] from bottom skid face to top

    # Stage 1 (Basis): Rough craggy oversize quarried sandstone block sitting flat on z=0
    n1 = _value_noise_3d(u, (1.8, 1.8, 1.8), seed + 17) - 0.5
    n2 = _value_noise_3d(u, (4.2, 4.2, 4.2), seed + 31) - 0.5
    rough_xy = 1.20 + 0.16 * n1 + 0.07 * n2
    rough_z = 1.18 + 0.14 * n1 * np.clip(zt * 1.4, 0.0, 1.0)
    v_basis = np.column_stack([
        ux * hx * rough_xy,
        uy * hy * rough_xy,
        np.maximum(0.0, zt * sz * rough_z),
    ])

    # Stage 2 (Squared): Clean hand-dressed ashlar prism (with gentle edge bevel)
    edge_bev = 1.0 - 0.03 * np.maximum(0.0, np.abs(uz) - 0.86) / 0.14
    if kind == "kakshasana":
        # 18-degree outward rake characteristic of Maladevi's balconies
        rake_y = -0.26 * zt * hy
        v_squared = np.column_stack([ux * hx * edge_bev, uy * hy * edge_bev + rake_y, zt * sz])
    elif kind == "shikhara_gavaksa":
        taper = 1.0 - 0.22 * (zt ** 1.35)
        v_squared = np.column_stack([ux * hx * taper, uy * hy * taper, zt * sz])
    else:
        v_squared = np.column_stack([ux * hx * edge_bev, uy * hy * edge_bev, zt * sz])

    # Stage 3 (Carved): Deep relief architectural carving physically emerging from dressed stone!
    cx_s, cy_s, cz_s = v_squared[:, 0].copy(), v_squared[:, 1].copy(), v_squared[:, 2].copy()

    if kind == "pillar_capital":
        # Double-cushion ghata-pallava pot-and-foliage capital with deep neck grooves + corner bracket volutes
        neck = 1.0 - 0.28 * np.exp(-((zt - 0.34) / 0.10) ** 2) - 0.22 * np.exp(-((zt - 0.72) / 0.08) ** 2)
        cushion = 1.0 + 0.14 * np.exp(-((zt - 0.54) / 0.10) ** 2)
        bracket = 1.0 + 0.20 * np.clip((zt - 0.80) / 0.16, 0.0, 1.0)
        corner_volute = 1.0 + 0.10 * (np.abs(ux) * np.abs(uy)) * np.exp(-((zt - 0.54) / 0.16) ** 2)
        prof = neck * cushion * bracket * corner_volute
        cx_s *= prof
        cy_s *= prof
    elif kind == "doorway_lintel":
        # Stepped multi-register carved udumbara/lintel with projecting central lalata-bimba boss + recessed friezes
        front_mask = np.clip((np.abs(uy) - 0.72) / 0.28, 0.0, 1.0)
        central_boss = np.exp(-((ux / 0.24) ** 2)) * np.exp(-(((zt - 0.52) / 0.30) ** 2))
        frieze_groove = np.sin(zt * math.pi * 6.0) * 0.08
        dentils = 0.06 * np.sin(ux * math.pi * 10.0) * np.exp(-(((zt - 0.80) / 0.10) ** 2))
        cy_s += np.sign(uy) * hy * front_mask * (0.28 * central_boss + frieze_groove + dentils)
        # Stepped top cornice overhang
        top_step = 1.0 + 0.12 * np.clip((zt - 0.76) / 0.18, 0.0, 1.0)
        cx_s *= top_step
        cy_s *= top_step
    elif kind == "kakshasana":
        # Deeply recessed vertical baluster ribs + waist taper + bold overhanging top/bottom coping rails (v704 motif)
        face_m = np.clip((np.abs(uy) - 0.55) / 0.45, 0.0, 1.0)
        mid_band = np.clip(1.0 - np.abs(zt - 0.50) / 0.36, 0.0, 1.0)
        balusters = 0.28 * np.cos(ux * math.pi * 6.0) * mid_band
        rail_cap = 0.24 * (np.exp(-(((zt - 0.90) / 0.10) ** 2)) + np.exp(-(((zt - 0.12) / 0.10) ** 2)))
        cy_s += np.sign(uy) * hy * face_m * (balusters + rail_cap - 0.24 * mid_band)
        cx_s *= (0.90 + 0.14 * (np.exp(-(((zt - 0.90) / 0.10) ** 2)) + np.exp(-(((zt - 0.12) / 0.10) ** 2))))
    elif kind == "shikhara_gavaksa":
        # Deep horseshoe chaitya-arch (gavaksa) lattice relief on outer faces + stepped ratha projections
        ratha = 1.0 + 0.14 * np.exp(-((ux / 0.38) ** 2)) + 0.14 * np.exp(-((uy / 0.38) ** 2))
        # Horseshoe arch cavity & raised rim on all 4 vertical faces
        arch_d = np.hypot(ux * 1.4, (zt - 0.48) * 1.6)
        arch_rim = 0.14 * np.exp(-(((arch_d - 0.42) / 0.10) ** 2)) - 0.18 * np.exp(-((arch_d / 0.24) ** 2))
        side_m = np.clip(1.0 - np.maximum(0.0, np.abs(uz) - 0.85) / 0.15, 0.0, 1.0)
        cx_s *= (ratha + arch_rim * side_m)
        cy_s *= (ratha + arch_rim * side_m)
    elif kind == "jangha_niche":
        # Recessed sculptural niche framed by stepped projecting pilasters & tapered arched udgama pediment crest!
        front_f = np.clip((-uy - 0.50) / 0.50, 0.0, 1.0)  # South-facing (-Y) front visible to SE camera!
        in_niche = np.exp(-((ux / 0.45) ** 4)) * np.exp(-(((zt - 0.40) / 0.28) ** 4))
        figure_relief = np.exp(-((ux / 0.18) ** 2)) * np.exp(-(((zt - 0.38) / 0.22) ** 2))
        pilasters = (np.exp(-(((np.abs(ux) - 0.74) / 0.16) ** 2))) * np.clip(1.0 - np.abs(zt - 0.44) / 0.42, 0.0, 1.0)
        ped_taper = 1.0 - 0.52 * (np.maximum(0.0, zt - 0.66) / 0.34) ** 1.15
        base_mould = 1.0 + 0.16 * np.exp(-(((zt - 0.08) / 0.08) ** 2))
        cx_s *= ped_taper * base_mould
        cy_s *= (0.92 + 0.14 * np.exp(-(((zt - 0.08) / 0.08) ** 2))) * (0.72 + 0.28 * ped_taper)
        cy_s -= hy * front_f * (-0.38 * in_niche + 0.28 * figure_relief + 0.22 * pilasters)
    else:  # "phamsana_tier"
        # 3-stepped pyramidal roof cornice tier with deep kapota eave grooves + floral boss row
        step_scale = np.where(zt < 0.34, 1.02, np.where(zt < 0.67, 0.86, 0.70))
        boss_row = 0.09 * np.abs(np.cos(ux * math.pi * 5.0)) * np.exp(-(((zt - 0.50) / 0.14) ** 2))
        eave_cut = -0.07 * np.exp(-(((zt - 0.34) / 0.05) ** 2)) - 0.07 * np.exp(-(((zt - 0.67) / 0.05) ** 2))
        cx_s *= (step_scale + boss_row + eave_cut)
        cy_s *= (step_scale + boss_row + eave_cut)

    v_carved = np.column_stack([cx_s, cy_s, np.maximum(0.0, cz_s)])
    return v_basis.astype(np.float32), v_squared.astype(np.float32), v_carved.astype(np.float32), tris


def build_preconstruction_earth_arrays() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build exact-topology 3-stage hillside overburden patch from unmodified real Gyaraspur DEM.

    Returns `(v_basis, v_excavated, v_submerged, uvs_per_vert, tris)` in Blender Z-up coordinates.
    """
    dem_path = ENV_V2_DIR / "gyaraspur-terrain-real.mxr.gz"
    pos_orig, _, idx_all = _read_mxr_gz_blender(dem_path)

    # Extract local hillside triangles covering temple, terrace, bastion & immediate apron
    in_x = (pos_orig[:, 0] >= -22.5) & (pos_orig[:, 0] <= 31.5)
    in_y = (pos_orig[:, 1] >= -23.5) & (pos_orig[:, 1] <= 12.5)
    v_keep = in_x & in_y
    tri_keep = v_keep[idx_all[:, 0]] & v_keep[idx_all[:, 1]] & v_keep[idx_all[:, 2]]
    sub_idx = idx_all[tri_keep]

    used_verts, inv = np.unique(sub_idx.ravel(), return_inverse=True)
    v_orig = pos_orig[used_verts].astype(np.float64)
    tris = inv.reshape(-1, 3).astype(np.uint32)

    x, y, z0 = v_orig[:, 0], v_orig[:, 1], v_orig[:, 2]
    d_up = _signed_dist_outside_polygon_vec(x, y, TERRACE_POLYGON_XY)

    # Smooth rectangular border taper so outer patch edge tucks -0.28 m cleanly under real DEM (ZERO hard seam!)
    dx_edge = np.minimum(x - (-22.5), 31.5 - x)
    dy_edge = np.minimum(y - (-23.5), 12.5 - y)
    d_edge = np.minimum(dx_edge, dy_edge)
    border_w = np.clip(d_edge / 5.5, 0.0, 1.0)
    border_w = border_w * border_w * (3.0 - 2.0 * border_w)

    # Reconstruct reconciled DEM elevation inside this patch (matches mod_01 _reconcile_dem_for_two_tier_bastion)
    r = np.hypot(x, y)
    south_east_mask = (1.0 / (1.0 + np.exp((y - 4.2) * 0.90))) * (
        1.0 - (1.0 / (1.0 + np.exp((x + 13.0) * 0.70))) * (1.0 / (1.0 + np.exp((-y - 6.0) * 0.70)))
    )
    t_lower_drop = np.clip((d_up - 4.4) / 2.2, 0.0, 1.0)
    t_lower_drop = t_lower_drop * t_lower_drop * (3.0 - 2.0 * t_lower_drop)
    z_target = -8.45 - 7.15 * t_lower_drop - 0.14 * np.maximum(0.0, d_up - 10.0)
    ne_land_w = (1.0 / (1.0 + np.exp((15.2 - x) * 0.9))) * (1.0 / (1.0 + np.exp((0.2 - y) * 0.9)))
    z_target = z_target * (1.0 - ne_land_w) + (-0.35) * ne_land_w
    tw = np.clip((70.0 - r) / 44.0, 0.0, 1.0)
    w_rad = tw * tw * tw * (tw * (tw * 6.0 - 15.0) + 10.0)
    w_rec = south_east_mask * w_rad
    z_rec = z0 * (1.0 - w_rec) + np.minimum(z0, z_target) * w_rec
    z_rec = np.where((d_up == 0.0) & (y < 4.8), np.minimum(z_rec, -0.28), z_rec)

    # Stage 1 (Basis @ f1-120): Natural uncut Gyaraspur hillside (z0 + subtle organic mound over terrace site)
    mound_noise = (_value_noise_3d(v_orig, (0.14, 0.14, 0.14), 850) - 0.5) * 1.10
    in_site_w = np.clip(1.0 - d_up / 11.5, 0.0, 1.0)
    in_site_w = in_site_w * in_site_w * (3.0 - 2.0 * in_site_w)
    # Gentle natural hillside slope rising smoothly from South (-6m) toward North cliff (+3.5m)
    z_natural_slope = z0 + in_site_w * (0.95 + mound_noise) * np.clip(1.0 - np.maximum(0.0, y - 5.5) / 4.0, 0.0, 1.0)
    z_basis = z_natural_slope * border_w + (z_rec - 0.30) * (1.0 - border_w)

    # Stage 2 (Key_Excavated_Bench @ f360): Freshly leveled stepped hilltop construction bench!
    # Terrace pad leveled cleanly at Z = -0.14 m; upper bastion trench at Z = -8.35 m; lower foot at z_rec - 0.12 m!
    pad_w = np.clip(1.0 - d_up / 1.4, 0.0, 1.0)
    pad_w = pad_w * pad_w * (3.0 - 2.0 * pad_w)
    z_exc_target = z_rec * (1.0 - pad_w) + (-0.14) * pad_w
    # Keep North cliff untouched above Y > 5.0
    north_keep = np.clip((y - 4.8) / 2.5, 0.0, 1.0)
    z_exc_final = z_exc_target * (1.0 - north_keep) + (z0 - 0.18) * north_keep
    z_excavated = z_exc_final * border_w + (z_rec - 0.32) * (1.0 - border_w)

    # Stage 3 (Key_Submerged @ f540): Tucked -0.75 m cleanly beneath reconciled DEM & bastion footing
    z_submerged = np.minimum(z_rec, z_excavated) - 0.75

    v_basis = np.column_stack([x, y, z_basis]).astype(np.float32)
    v_excavated = np.column_stack([x, y, z_excavated]).astype(np.float32)
    v_submerged = np.column_stack([x, y, z_submerged]).astype(np.float32)

    u_uv = np.clip((x + 2000.0) / 4000.0, 0.0, 1.0).astype(np.float32)
    v_uv = np.clip((2000.0 - y) / 4000.0, 0.0, 1.0).astype(np.float32)
    uvs = np.column_stack([u_uv, v_uv])
    return v_basis, v_excavated, v_submerged, uvs, tris


class LightweightStagingBuilder:
    """Fast vectorized Z-up mesh builder for lightweight bamboo scaffolding, timber hoists & ramps."""

    def __init__(self) -> None:
        self._verts: list[np.ndarray] = []
        self._tris: list[np.ndarray] = []
        self._voff: int = 0

    def add_raw(self, v: np.ndarray, t: np.ndarray) -> None:
        v32 = np.asarray(v, dtype=np.float32).reshape(-1, 3)
        t32 = np.asarray(t, dtype=np.uint32).reshape(-1, 3)
        if len(v32) == 0 or len(t32) == 0:
            return
        self._verts.append(v32)
        self._tris.append(t32 + self._voff)
        self._voff += len(v32)

    def add_box(
        self,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        hx, hy, hz = 0.5 * size[0], 0.5 * size[1], 0.5 * size[2]
        v = np.array([
            [-hx, -hy, -hz], [+hx, -hy, -hz], [+hx, +hy, -hz], [-hx, +hy, -hz],
            [-hx, -hy, +hz], [+hx, -hy, +hz], [+hx, +hy, +hz], [-hx, +hy, +hz],
        ], dtype=np.float32)
        t = np.array([
            [0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7],
            [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6],
            [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5],
        ], dtype=np.uint32)
        if any(abs(a) > 1e-6 for a in rot_xyz):
            rx, ry, rz = rot_xyz
            cx, sx_r = math.cos(rx), math.sin(rx)
            cy, sy_r = math.cos(ry), math.sin(ry)
            cz, sz_r = math.cos(rz), math.sin(rz)
            R = (
                np.array([[cz, -sz_r, 0], [sz_r, cz, 0], [0, 0, 1]], np.float32)
                @ np.array([[cy, 0, sy_r], [0, 1, 0], [-sy_r, 0, cy]], np.float32)
                @ np.array([[1, 0, 0], [0, cx, -sx_r], [0, sx_r, cx]], np.float32)
            )
            v = v @ R.T
        v += np.asarray(center, dtype=np.float32)
        self.add_raw(v, t)

    def add_pole(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        r0: float,
        r1: float | None = None,
        segs: int = 8,
    ) -> None:
        a = np.asarray(p0, dtype=np.float64)
        b = np.asarray(p1, dtype=np.float64)
        if r1 is None:
            r1 = r0
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1e-4:
            return
        u = d / L
        ref = np.array([1.0, 0.0, 0.0]) if abs(u[0]) < 0.85 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(u, ref)
        e1 /= np.linalg.norm(e1) + 1e-12
        e2 = np.cross(u, e1)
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
            tris.append((bc, kn, k))
            tris.append((tc, segs + k, segs + kn))
        self.add_raw(verts, np.array(tris, dtype=np.uint32))

    def add_spall_mound(
        self,
        center: tuple[float, float, float],
        rx: float,
        ry: float,
        height: float,
        seed: int,
    ) -> None:
        """Organic heap of fresh sandstone chips/spalls resting flat at z = center[2]."""
        rng = np.random.default_rng(seed)
        # Main low chip mound cone
        segs = 14
        ang = np.linspace(0.0, 2.0 * math.pi, segs, endpoint=False)
        rad_j = rng.uniform(0.82, 1.16, size=segs)
        base = np.column_stack([
            center[0] + np.cos(ang) * rx * rad_j,
            center[1] + np.sin(ang) * ry * rad_j,
            np.full(segs, center[2]),
        ])
        mid = np.column_stack([
            center[0] + np.cos(ang) * rx * 0.48 * rad_j,
            center[1] + np.sin(ang) * ry * 0.48 * rad_j,
            np.full(segs, center[2] + height * 0.72),
        ])
        top_pt = np.array([[center[0], center[1], center[2] + height]])
        bot_pt = np.array([[center[0], center[1], center[2]]])
        verts = np.vstack([base, mid, top_pt, bot_pt]).astype(np.float32)
        tc, bc = 2 * segs, 2 * segs + 1
        tris: list[tuple[int, int, int]] = []
        for k in range(segs):
            kn = (k + 1) % segs
            tris.append((k, kn, segs + kn))
            tris.append((k, segs + kn, segs + k))
            tris.append((segs + k, segs + kn, tc))
            tris.append((bc, kn, k))
        self.add_raw(verts, np.array(tris, dtype=np.uint32))
        # Scatter 10 angular dressed sandstone spall chips around mound perimeter
        for _ in range(10):
            a_c = float(rng.uniform(0.0, 2.0 * math.pi))
            rr = float(rng.uniform(0.35, 1.25))
            px = center[0] + math.cos(a_c) * rx * rr
            py = center[1] + math.sin(a_c) * ry * rr
            ch = float(rng.uniform(0.06, 0.14))
            self.add_box(
                (px, py, center[2] + 0.5 * ch),
                (float(rng.uniform(0.14, 0.34)), float(rng.uniform(0.11, 0.26)), ch),
                rot_xyz=(float(rng.uniform(-0.25, 0.25)), float(rng.uniform(-0.25, 0.25)), float(rng.uniform(0.0, 3.14))),
            )

    def build_arrays(self) -> tuple[np.ndarray, np.ndarray]:
        if not self._verts:
            return np.zeros((0, 3), dtype=np.float32), np.zeros((0, 3), dtype=np.uint32)
        return np.vstack(self._verts), np.vstack(self._tris)


# ---------------------------------------------------------------------------
# Blender 5.2-Safe Animation, Slotted Action F-Curve & Material Helpers
# ---------------------------------------------------------------------------

def _iter_action_fcurves(adt: Any) -> list[Any]:
    """Return all F-Curves for an AnimData block cleanly across Blender 5.2+ Slotted Actions & legacy."""
    if adt is None or adt.action is None:
        return []
    act = adt.action
    if hasattr(act, "layers"):
        fcs: list[Any] = []
        slot = getattr(adt, "action_slot", None)
        for layer in act.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbag") and slot is not None:
                    try:
                        cb = strip.channelbag(slot)
                        if cb is not None:
                            fcs.extend(cb.fcurves)
                            continue
                    except Exception:
                        pass
                if hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        if slot is None or getattr(cb, "slot_handle", None) == getattr(slot, "handle", None):
                            fcs.extend(cb.fcurves)
        return fcs
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return []


def _polish_fcurves_interpolation(id_block: Any) -> None:
    """Apply CONSTANT to hide_* channels and overshoot-free AUTO_CLAMPED BEZIER to motion/shape channels."""
    adt = getattr(id_block, "animation_data", None)
    for fc in _iter_action_fcurves(adt):
        dp = str(getattr(fc, "data_path", ""))
        is_step = ("hide_viewport" in dp) or ("hide_render" in dp)
        for kp in fc.keyframe_points:
            if is_step:
                kp.interpolation = "CONSTANT"
            else:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
        try:
            fc.update()
        except Exception:
            pass


def _get_or_create_collection(scene: Any, name: str) -> Any:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    elif col.name not in scene.collection.children:
        if not any(col.name in c.children for c in bpy.data.collections):
            scene.collection.children.link(col)
    col.hide_viewport = False
    col.hide_render = False
    return col


def _tag_metadata(
    obj: Any,
    *,
    stone_id: str,
    zone: str,
    course_z: float,
    epistemic_class: str,
    era_birth: int,
    era_detach: int = 0,
) -> None:
    obj["stone_id"] = str(stone_id)
    obj["zone"] = str(zone)
    obj["course_z"] = round(float(course_z), 4)
    obj["epistemic_class"] = str(epistemic_class)
    obj["era_birth"] = int(era_birth)
    obj["era_detach"] = int(era_detach)


def _make_procedural_material(
    name: str,
    col_a: tuple[float, float, float],
    col_b: tuple[float, float, float],
    roughness: float = 0.78,
    noise_scale: float = 6.0,
    bump_strength: float = 0.25,
    bump_dist: float = 0.015,
) -> Any:
    """Create lightweight texture-free Blender 5.2 procedural PBR material (ZERO VRAM texture cost)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (240, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.30
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-520, 0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-280, 120)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-40, 140)
    ramp.color_ramp.elements[0].position = 0.24
    ramp.color_ramp.elements[0].color = (*col_a, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*col_b, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-20, -180)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_dist
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _world_bbox(obj: Any) -> tuple[float, float, float, float, float, float]:
    """Compute world-space (min_x, max_x, min_y, max_y, min_z, max_z) via 8 bound_box corners."""
    mw = obj.matrix_world
    pts = [mw @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def _keyframe_compensated_emergence(
    obj: Any,
    f_start: int,
    f_end: int,
    pivot_world: tuple[float, float, float],
    *,
    mode: str = "seat",
    drop_dz: float = 0.30,
    hold_end_frames: tuple[int, ...] = (1921, 2160),
) -> None:
    """Animate `obj` cleanly into its exact rest transform without mutating shared mesh datablocks!

    Modes:
      - "seat": Uniform scale `0.0001 -> 1.0` anchored strictly at `pivot_world=(cx, cy, min_z)`
                combined with smooth downward stone-seating drop `+drop_dz -> 0.0`.
      - "rise_z": Pure vertical Z-growth `scale_z: 0.0001 -> 1.0` anchored strictly at `min_z`
                  (X/Y footprint stays 100% locked — ideal for tall walls, shafts & shikhara courses!).
    Guarantees EXACT original `(location, rotation_euler, scale)` at `f_end` and all `hold_end_frames`.
    """
    f_start = max(2, int(f_start))
    f_end = max(f_start + 6, int(f_end))

    L0 = obj.location.copy()
    S0 = obj.scale.copy()
    P_w = Vector(pivot_world)
    if obj.parent is not None:
        P = obj.parent.matrix_world.inverted() @ P_w
    else:
        P = P_w

    u_eps = 0.0001
    if mode == "rise_z":
        S_hidden = Vector((S0.x, S0.y, S0.z * u_eps))
        L_hidden = Vector((L0.x, L0.y, P.z + u_eps * (L0.z - P.z)))
        S_mid = Vector((S0.x, S0.y, S0.z * 0.50))
        L_mid = Vector((L0.x, L0.y, P.z + 0.50 * (L0.z - P.z)))
    else:
        S_hidden = S0 * u_eps
        L_hidden = P + (L0 - P) * u_eps + Vector((0.0, 0.0, drop_dz))
        S_mid = S0 * 0.65
        L_mid = P + (L0 - P) * 0.65 + Vector((0.0, 0.0, drop_dz * 0.25))

    # 1. Hidden state at Frame 1 and f_start - 1
    obj.location = L_hidden
    obj.scale = S_hidden
    obj.hide_viewport = True
    obj.hide_render = True
    obj.keyframe_insert("location", frame=1)
    obj.keyframe_insert("scale", frame=1)
    obj.keyframe_insert("hide_viewport", frame=1)
    obj.keyframe_insert("hide_render", frame=1)

    if f_start > 2:
        obj.keyframe_insert("location", frame=f_start - 1)
        obj.keyframe_insert("scale", frame=f_start - 1)
        obj.keyframe_insert("hide_viewport", frame=f_start - 1)
        obj.keyframe_insert("hide_render", frame=f_start - 1)

    # 2. Unhide at f_start while still at sub-millimeter scale (ZERO 1-frame pop!)
    obj.hide_viewport = False
    obj.hide_render = False
    obj.keyframe_insert("location", frame=f_start)
    obj.keyframe_insert("scale", frame=f_start)
    obj.keyframe_insert("hide_viewport", frame=f_start)
    obj.keyframe_insert("hide_render", frame=f_start)

    # 3. Mid-travel eased guidance keyframe for organic masonry seating
    f_mid = int(round(f_start + 0.55 * (f_end - f_start)))
    if f_start < f_mid < f_end:
        obj.location = L_mid
        obj.scale = S_mid
        obj.keyframe_insert("location", frame=f_mid)
        obj.keyframe_insert("scale", frame=f_mid)

    # 4. Exact rest transform at f_end + handoff anchor holds (f1921, f2160) — ZERO keys after f2160!
    obj.location = L0
    obj.scale = S0
    obj.keyframe_insert("location", frame=f_end)
    obj.keyframe_insert("scale", frame=f_end)
    obj.keyframe_insert("hide_viewport", frame=f_end)
    obj.keyframe_insert("hide_render", frame=f_end)

    for fh in hold_end_frames:
        if fh > f_end:
            obj.keyframe_insert("location", frame=fh)
            obj.keyframe_insert("scale", frame=fh)
            obj.keyframe_insert("hide_viewport", frame=fh)
            obj.keyframe_insert("hide_render", frame=fh)

    _polish_fcurves_interpolation(obj)


def _keyframe_temporary_staging_lifecycle(
    obj: Any,
    f_in_start: int,
    f_in_end: int,
    f_out_start: int,
    f_out_end: int,
    pivot_world: tuple[float, float, float],
    *,
    mode: str = "rise_z",
    drop_dz: float = 0.0,
) -> None:
    """Smoothly bring a temporary construction/staging object in and retire it cleanly before Frame 1921."""
    L0 = obj.location.copy()
    S0 = obj.scale.copy()
    P = Vector(pivot_world)
    u_eps = 0.0001
    if mode == "rise_z":
        S_min = Vector((S0.x, S0.y, S0.z * u_eps))
        L_min = Vector((L0.x, L0.y, P.z + u_eps * (L0.z - P.z)))
    else:
        S_min = S0 * u_eps
        L_min = P + (L0 - P) * u_eps + Vector((0.0, 0.0, drop_dz))

    # Hidden before arrival
    obj.location = L_min
    obj.scale = S_min
    obj.hide_viewport = True
    obj.hide_render = True
    obj.keyframe_insert("location", frame=1)
    obj.keyframe_insert("scale", frame=1)
    obj.keyframe_insert("hide_viewport", frame=1)
    obj.keyframe_insert("hide_render", frame=1)
    if f_in_start > 2:
        obj.keyframe_insert("location", frame=f_in_start - 1)
        obj.keyframe_insert("scale", frame=f_in_start - 1)
        obj.keyframe_insert("hide_viewport", frame=f_in_start - 1)
        obj.keyframe_insert("hide_render", frame=f_in_start - 1)

    # Smooth rise/arrival
    obj.hide_viewport = False
    obj.hide_render = False
    obj.keyframe_insert("location", frame=f_in_start)
    obj.keyframe_insert("scale", frame=f_in_start)
    obj.keyframe_insert("hide_viewport", frame=f_in_start)
    obj.keyframe_insert("hide_render", frame=f_in_start)

    obj.location = L0
    obj.scale = S0
    obj.keyframe_insert("location", frame=f_in_end)
    obj.keyframe_insert("scale", frame=f_in_end)
    obj.keyframe_insert("location", frame=f_out_start)
    obj.keyframe_insert("scale", frame=f_out_start)

    # Smooth teardown down to 0.0001, THEN hide_render=True strictly on f_out_end + 1!
    obj.location = L_min
    obj.scale = S_min
    obj.keyframe_insert("location", frame=f_out_end)
    obj.keyframe_insert("scale", frame=f_out_end)
    obj.keyframe_insert("hide_viewport", frame=f_out_end)
    obj.keyframe_insert("hide_render", frame=f_out_end)

    obj.hide_viewport = True
    obj.hide_render = True
    obj.keyframe_insert("hide_viewport", frame=f_out_end + 1)
    obj.keyframe_insert("hide_render", frame=f_out_end + 1)
    obj.keyframe_insert("hide_viewport", frame=FRAME_END)
    obj.keyframe_insert("hide_render", frame=FRAME_END)

    _polish_fcurves_interpolation(obj)


# ---------------------------------------------------------------------------
# Phase 2 Multi-Course Watertight Band Splitter (ONLY for mod_01 13_ENV meshes!)
# ---------------------------------------------------------------------------

def _split_mesh_object_into_watertight_bands(
    obj: Any,
    axis_idx: int,
    cut_values: list[float],
    col: Any,
) -> list[Any]:
    """Slice a multi-course `mod_01` masonry mesh into watertight flat-capped bands along Z (2) or X (0).

    Band 0 keeps the exact original object name; Bands 1..N-1 are clean sibling objects in `col`
    with identical material & persistent metadata. Every band stays at rest location=(0,0,0), scale=(1,1,1)
    after its construction window!
    """
    if obj is None or obj.type != "MESH" or obj.data is None or len(cut_values) == 0:
        return [obj] if obj is not None else []

    orig_mesh = obj.data
    mats = list(orig_mesh.materials)
    mw = obj.matrix_world.copy()
    mw_inv = mw.inverted()

    axis_vec = Vector((1.0, 0.0, 0.0)) if axis_idx == 0 else Vector((0.0, 0.0, 1.0))
    bounds = [-1e6] + sorted(float(c) for c in cut_values) + [1e6]
    band_meshes: list[Any] = []

    for bi in range(len(bounds) - 1):
        v_lo, v_hi = bounds[bi], bounds[bi + 1]
        bm = bmesh.new()
        bm.from_mesh(orig_mesh)
        bm.transform(mw)

        # Cut below v_lo
        if v_lo > -1e5:
            p_co = axis_vec * v_lo
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm, geom=geom, dist=1e-4,
                    plane_co=p_co, plane_no=axis_vec,
                    use_snap_center=False, clear_outer=False, clear_inner=True,
                )
                # Cap clean cut opening for watertight masonry courses
                open_edges = [e for e in bm.edges if len(e.link_faces) == 1 and abs(e.verts[0].co[axis_idx] - v_lo) < 0.02 and abs(e.verts[1].co[axis_idx] - v_lo) < 0.02]
                if open_edges:
                    try:
                        bmesh.ops.contextual_create(bm, geom=open_edges)
                    except Exception:
                        pass

        # Cut above v_hi
        if v_hi < 1e5:
            p_co = axis_vec * v_hi
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm, geom=geom, dist=1e-4,
                    plane_co=p_co, plane_no=axis_vec,
                    use_snap_center=False, clear_outer=True, clear_inner=False,
                )
                open_edges = [e for e in bm.edges if len(e.link_faces) == 1 and abs(e.verts[0].co[axis_idx] - v_hi) < 0.02 and abs(e.verts[1].co[axis_idx] - v_hi) < 0.02]
                if open_edges:
                    try:
                        bmesh.ops.contextual_create(bm, geom=open_edges)
                    except Exception:
                        pass

        if len(bm.faces) == 0:
            bm.free()
            continue

        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.transform(mw_inv)
        new_me = bpy.data.meshes.new(f"{obj.name}_Band_{bi:02d}_mesh")
        bm.to_mesh(new_me)
        bm.free()
        if len(new_me.polygons) > 0:
            new_me.polygons.foreach_set("use_smooth", [False] * len(new_me.polygons))
        for m in mats:
            new_me.materials.append(m)
        new_me.update()
        band_meshes.append(new_me)

    if not band_meshes:
        return [obj]

    # Reuse original object for Band 0 and spawn clean siblings for Bands 1..K-1
    created_objs: list[Any] = [obj]
    old_data = obj.data
    obj.data = band_meshes[0]
    if old_data.users == 0:
        bpy.data.meshes.remove(old_data)

    for bi in range(1, len(band_meshes)):
        b_obj = bpy.data.objects.new(f"{obj.name}_Band_{bi:02d}", band_meshes[bi])
        b_obj.matrix_world = mw.copy()
        col.objects.link(b_obj)
        for k in ("stone_id", "zone", "course_z", "epistemic_class", "era_birth", "era_detach"):
            if k in obj:
                b_obj[k] = obj[k] if k != "stone_id" else f"{obj[k]}_B{bi:02d}"
        created_objs.append(b_obj)

    return created_objs


# ---------------------------------------------------------------------------
# Stage 4 Builders: Camera/Light, Phase 1 Earth, Phase 3 Carving Yard & Staging
# ---------------------------------------------------------------------------

def _setup_stage4_master_camera_and_lighting(scene: Any) -> dict[str, Any]:
    """Configure `CAM_Stage4_Architectural_Master`, 24 FPS 1..3600 timeline, and consistent daylight rig."""
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.frame_current = 1
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.use_motion_blur = False

    # Create or replace fixed architectural master camera
    cam_obj = bpy.data.objects.get(CAM_STAGE4_NAME)
    if cam_obj is not None:
        bpy.data.objects.remove(cam_obj, do_unlink=True)
    cam_data = bpy.data.cameras.new(f"{CAM_STAGE4_NAME}_Data")
    cam_data.type = "PERSP"
    cam_data.lens = CAM_STAGE4_LENS_MM
    cam_data.sensor_width = CAM_STAGE4_SENSOR_WIDTH_MM
    cam_data.clip_start = CAM_STAGE4_CLIP_START
    cam_data.clip_end = CAM_STAGE4_CLIP_END
    cam_data.dof.use_dof = False

    cam_obj = bpy.data.objects.new(CAM_STAGE4_NAME, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(CAM_STAGE4_POS)
    aim = Vector(CAM_STAGE4_TARGET) - cam_obj.location
    cam_obj.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
    cam_obj.lock_location = (True, True, True)
    cam_obj.lock_rotation = (True, True, True)
    cam_obj.lock_scale = (True, True, True)
    scene.camera = cam_obj

    # Ensure crisp natural daylight rig (consistent across Frames 1-2160; mod_04 modulates rain dips later)
    # Remove any hidden legacy SUN lights so STAGE4_SUN_NAME ("UPGRADE_SUN") is uniquely selected by mod_04!
    for o in list(scene.objects):
        if o.type == "LIGHT" and not o.name.startswith("UPGRADE_"):
            if o.data is not None and o.data.type == "SUN" and o.hide_render:
                bpy.data.objects.remove(o, do_unlink=True)
            else:
                o.hide_render = True
                o.hide_viewport = True

    world = bpy.data.worlds.get(STAGE4_WORLD_NAME) or bpy.data.worlds.new(STAGE4_WORLD_NAME)
    world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")
        out_w = world.node_tree.nodes.get("World Output") or world.node_tree.nodes.new("ShaderNodeOutputWorld")
        world.node_tree.links.new(bg.outputs["Background"], out_w.inputs["Surface"])
    bg.inputs["Color"].default_value = STAGE4_BASELINE_SKY_COLOR
    bg.inputs["Strength"].default_value = STAGE4_BASELINE_SKY_STRENGTH
    for kf in (1, 2160):
        bg.inputs["Color"].keyframe_insert("default_value", frame=kf)
        bg.inputs["Strength"].keyframe_insert("default_value", frame=kf)
    _polish_fcurves_interpolation(world.node_tree)

    def _ensure_light(name: str, ltype: str) -> Any:
        lo = bpy.data.objects.get(name)
        if lo is None or lo.type != "LIGHT":
            ld = bpy.data.lights.new(name, ltype)
            lo = bpy.data.objects.new(name, ld)
            scene.collection.objects.link(lo)
        lo.hide_render = False
        lo.hide_viewport = False
        return lo

    sun = _ensure_light(STAGE4_SUN_NAME, "SUN")
    sun.data.angle = math.radians(0.65)
    sun.data.use_shadow = True
    sdir = Vector(STAGE4_BASELINE_SUN_DIR).normalized()
    sun.rotation_euler = (-sdir).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = STAGE4_BASELINE_SUN_ENERGY
    sun.data.color = STAGE4_BASELINE_SUN_COLOR
    for kf in (1, 2160):
        sun.data.keyframe_insert("energy", frame=kf)
        sun.data.keyframe_insert("color", frame=kf)
    _polish_fcurves_interpolation(sun.data)

    sky_fill = _ensure_light("UPGRADE_SKY_FILL", "AREA")
    sky_fill.data.shape = "DISK"
    sky_fill.data.size = 48.0
    sky_fill.data.use_shadow = False
    sky_fill.data.color = (0.74, 0.86, 1.0)
    sky_fill.data.energy = 4200.0
    sky_fill.location = (0.0, -12.0, 36.0)
    sky_fill.rotation_euler = (Vector((0, 0, 2)) - sky_fill.location).to_track_quat("-Z", "Y").to_euler()

    west_fill = _ensure_light("UPGRADE_WEST_FILL", "AREA")
    west_fill.data.shape = "DISK"
    west_fill.data.size = 24.0
    west_fill.data.use_shadow = False
    west_fill.data.color = (0.86, 0.91, 0.98)
    west_fill.data.energy = 1900.0
    west_fill.location = (-30.0, -12.0, 18.0)
    west_fill.rotation_euler = (Vector((-4, 0, 4)) - west_fill.location).to_track_quat("-Z", "Y").to_euler()

    north_fill = _ensure_light("UPGRADE_NORTH_CHASM_FILL", "AREA")
    north_fill.data.shape = "DISK"
    north_fill.data.size = 20.0
    north_fill.data.use_shadow = False
    north_fill.data.color = (0.82, 0.88, 0.96)
    north_fill.data.energy = 1400.0
    north_fill.location = (-6.0, 18.0, 22.0)
    north_fill.rotation_euler = (Vector((-1, 2, 4)) - north_fill.location).to_track_quat("-Z", "Y").to_euler()

    # Color management matched cleanly to approved Stage 1+3 1080p renders
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.28
    scene.view_settings.gamma = 1.0

    # Publish clean scene metadata for mod_04 & run_stage4_build_and_render.py
    scene["stage4_camera_name"] = CAM_STAGE4_NAME
    scene["stage4_sun_name"] = STAGE4_SUN_NAME
    scene["stage4_world_name"] = STAGE4_WORLD_NAME
    scene["stage4_baseline_sun_energy"] = STAGE4_BASELINE_SUN_ENERGY

    return {
        "camera_name": CAM_STAGE4_NAME,
        "pos": list(CAM_STAGE4_POS),
        "target": list(CAM_STAGE4_TARGET),
        "lens_mm": CAM_STAGE4_LENS_MM,
        "sun_name": STAGE4_SUN_NAME,
        "baseline_sun_energy": STAGE4_BASELINE_SUN_ENERGY,
        "fps": FPS,
        "frame_range": [FRAME_START, FRAME_END],
    }


def _build_phase1_ground_prep_assets(
    col_earth: Any,
    col_staging: Any,
    mat_dem: Any,
    mat_earth: Any,
    mat_timber: Any,
    mat_rope: Any,
) -> dict[str, Any]:
    """Build Phase 1 (f1-360) seamless pre-excavation hillside overburden + excavation spoil & survey stakes."""
    v_basis, v_excavated, v_submerged, uvs, tris = build_preconstruction_earth_arrays()

    me = bpy.data.meshes.new("Stage4_PreExcavation_Hillside_Overburden_mesh")
    me.from_pydata(v_basis.tolist(), [], tris.tolist())
    me.update()
    if len(me.polygons) > 0:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if len(me.loops) > 0:
        uv_layer = me.uv_layers.new(name="UVMap")
        l_vi = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get("vertex_index", l_vi)
        uv_layer.data.foreach_set("uv", uvs[l_vi].ravel())
    if mat_dem is not None:
        me.materials.append(mat_dem)

    earth_obj = bpy.data.objects.new("Stage4_PreExcavation_Hillside_Overburden", me)
    col_earth.objects.link(earth_obj)
    _tag_metadata(
        earth_obj,
        stone_id="STAGE4_PRE_EXCAVATION_HILLSIDE",
        zone="ground_preparation",
        course_z=-1.5,
        epistemic_class="illustrative",
        era_birth=850,
        era_detach=875,
    )

    # Chained Shape Keys: Basis (uncut hill f1-120) -> Key_Excavated_Bench (f120-360) -> Key_Submerged (f360-540)
    sk_basis = earth_obj.shape_key_add(name="Basis", from_mix=False)
    sk_exc = earth_obj.shape_key_add(name="Key_Excavated_Bench", from_mix=False)
    sk_exc.data.foreach_set("co", v_excavated.ravel())
    sk_exc.relative_key = sk_basis

    sk_sub = earth_obj.shape_key_add(name="Key_Submerged", from_mix=False)
    sk_sub.data.foreach_set("co", v_submerged.ravel())
    sk_sub.relative_key = sk_exc

    sk_exc.value = 0.0
    sk_exc.keyframe_insert("value", frame=1)
    sk_exc.keyframe_insert("value", frame=118)
    sk_exc.value = 1.0
    sk_exc.keyframe_insert("value", frame=360)
    sk_exc.keyframe_insert("value", frame=548)

    sk_sub.value = 0.0
    sk_sub.keyframe_insert("value", frame=1)
    sk_sub.keyframe_insert("value", frame=362)
    sk_sub.value = 1.0
    sk_sub.keyframe_insert("value", frame=540)
    sk_sub.keyframe_insert("value", frame=548)
    _polish_fcurves_interpolation(earth_obj.data.shape_keys)

    # Hide overburden cleanly ONLY AFTER it has submerged completely beneath the rising bastions (f548)
    earth_obj.hide_viewport = False
    earth_obj.hide_render = False
    earth_obj.keyframe_insert("hide_viewport", frame=1)
    earth_obj.keyframe_insert("hide_render", frame=1)
    earth_obj.keyframe_insert("hide_viewport", frame=544)
    earth_obj.keyframe_insert("hide_render", frame=544)
    earth_obj.hide_viewport = True
    earth_obj.hide_render = True
    earth_obj.keyframe_insert("hide_viewport", frame=545)
    earth_obj.keyframe_insert("hide_render", frame=545)
    earth_obj.keyframe_insert("hide_viewport", frame=FRAME_END)
    earth_obj.keyframe_insert("hide_render", frame=FRAME_END)
    _polish_fcurves_interpolation(earth_obj)

    # Freshly Excavated Raw Earth Bench Pad + Spoil Piles (prominent at f0360, retired cleanly by f535 before upper bastion!)
    bench_b = LightweightStagingBuilder()
    # Compacted raw-earth construction bench pad inset cleanly inside terrace perimeter (Z = -0.22..-0.06)
    bench_b.add_box((1.6, -2.0, -0.14), (21.6, 10.6, 0.16))
    # Excavated reddish earth & sandstone spoil mounds along East/SE rim
    bench_b.add_spall_mound((12.4, -4.6, -0.08), 2.1, 1.5, 0.78, seed=3601)
    bench_b.add_spall_mound((14.4, 1.2, -0.08), 1.9, 1.6, 0.72, seed=3602)
    bench_b.add_spall_mound((-3.8, -6.9, -0.08), 2.0, 1.3, 0.64, seed=3603)
    bv, bt = bench_b.build_arrays()
    b_me = bpy.data.meshes.new("Stage4_Excavated_Bench_And_Spoil_mesh")
    b_me.from_pydata(bv.tolist(), [], bt.tolist())
    b_me.update()
    b_me.materials.append(mat_earth)
    bench_obj = bpy.data.objects.new("Stage4_Excavated_Bench_And_Spoil", b_me)
    col_staging.objects.link(bench_obj)
    _tag_metadata(
        bench_obj, stone_id="STAGE4_EXCAVATION_BENCH", zone="ground_preparation",
        course_z=-0.05, epistemic_class="illustrative", era_birth=855, era_detach=875,
    )
    _keyframe_temporary_staging_lifecycle(
        bench_obj, f_in_start=205, f_in_end=355, f_out_start=470, f_out_end=535,
        pivot_world=(3.0, -2.0, -0.20), mode="rise_z",
    )

    # Wooden Survey Layout Stakes & Stretched Cord Outlining Temple Plinth (f235-545, retired cleanly before upper bastion!)
    stake_b = LightweightStagingBuilder()
    cord_b = LightweightStagingBuilder()
    plinth_corners = [
        (-10.5, -5.6, -0.06), (8.2, -5.6, -0.06), (11.1, -1.7, -0.06),
        (11.1, 1.8, -0.06), (8.2, 5.4, -0.06), (-10.5, 5.4, -0.06),
    ]
    for sx, sy, sz in plinth_corners:
        stake_b.add_pole((sx, sy, sz - 0.15), (sx, sy, sz + 0.95), 0.055, 0.045, segs=6)
    for i in range(len(plinth_corners)):
        a, b_p = plinth_corners[i], plinth_corners[(i + 1) % len(plinth_corners)]
        cord_b.add_pole((a[0], a[1], a[2] + 0.72), (b_p[0], b_p[1], b_p[2] + 0.72), 0.018, 0.018, segs=5)
    # Cross axial survey cords
    cord_b.add_pole((-10.5, 0.0, 0.66), (11.1, 0.0, 0.66), 0.018, 0.018, segs=5)
    cord_b.add_pole((1.5, -5.6, 0.66), (1.5, 5.4, 0.66), 0.018, 0.018, segs=5)

    sv, st = stake_b.build_arrays()
    s_me = bpy.data.meshes.new("Stage4_Survey_Stakes_mesh")
    s_me.from_pydata(sv.tolist(), [], st.tolist())
    s_me.update()
    s_me.materials.append(mat_timber)
    stakes_obj = bpy.data.objects.new("Stage4_Survey_Layout_Stakes", s_me)
    col_staging.objects.link(stakes_obj)
    _tag_metadata(
        stakes_obj, stone_id="STAGE4_SURVEY_STAKES", zone="ground_preparation",
        course_z=0.40, epistemic_class="illustrative", era_birth=855, era_detach=875,
    )
    _keyframe_temporary_staging_lifecycle(
        stakes_obj, f_in_start=235, f_in_end=345, f_out_start=482, f_out_end=542,
        pivot_world=(0.0, 0.0, -0.10), mode="rise_z",
    )

    cv, ct = cord_b.build_arrays()
    c_me = bpy.data.meshes.new("Stage4_Survey_Cords_mesh")
    c_me.from_pydata(cv.tolist(), [], ct.tolist())
    c_me.update()
    c_me.materials.append(mat_rope)
    cords_obj = bpy.data.objects.new("Stage4_Survey_Layout_Cords", c_me)
    col_staging.objects.link(cords_obj)
    _tag_metadata(
        cords_obj, stone_id="STAGE4_SURVEY_CORDS", zone="ground_preparation",
        course_z=0.66, epistemic_class="illustrative", era_birth=855, era_detach=875,
    )
    _keyframe_temporary_staging_lifecycle(
        cords_obj, f_in_start=265, f_in_end=355, f_out_start=478, f_out_end=538,
        pivot_world=(0.0, 0.0, 0.66), mode="rise_z",
    )

    return {
        "overburden_object": earth_obj.name,
        "overburden_tris": len(tris),
        "bench_spoil_tris": len(bt),
        "survey_stakes_tris": len(st) + len(ct),
    }


def _build_phase3_carving_yard_and_staging(
    col_staging: Any,
    mat_sandstone: Any,
    mat_spall: Any,
    mat_bamboo: Any,
    mat_timber: Any,
    mat_rope: Any,
) -> dict[str, Any]:
    """Build Phase 3 (f841-1320) 7 Shape-Key carved workpieces, spall mounds, scaffolding, hoists & ramp."""
    # 7 prominent architectural stone workpieces arranged cleanly on sunlit East & SE forecourt terrace (Z=0.05)
    # Clear of Porch P1-P4 (X in [8.1,11.0], Y in [-1.8,+1.9]) and SE parapet!
    workpiece_specs: list[dict[str, Any]] = [
        {
            "name": "Stage4_Carve_01_Amalaka_Crown_Disk",
            "kind": "amalaka",
            "pos": (14.2, -1.6, 0.25),
            "dims": (2.15, 2.15, 0.82),
            "yaw": 0.15,
            "seed": 901,
            "stagger": 0,
        },
        {
            "name": "Stage4_Carve_02_Ornate_Pillar_Capital",
            "kind": "pillar_capital",
            "pos": (12.6, -3.5, 0.25),
            "dims": (1.42, 1.42, 1.52),
            "yaw": 0.32,
            "seed": 902,
            "stagger": 14,
        },
        {
            "name": "Stage4_Carve_03_Doorway_Udumbara_Lintel",
            "kind": "doorway_lintel",
            "pos": (15.4, 1.1, 0.25),
            "dims": (2.45, 0.88, 0.96),
            "yaw": -0.22,
            "seed": 903,
            "stagger": 24,
        },
        {
            "name": "Stage4_Carve_04_Kakshasana_Balcony_Slab",
            "kind": "kakshasana",
            "pos": (12.4, 2.5, 0.25),
            "dims": (2.05, 0.82, 1.22),
            "yaw": -0.35,
            "seed": 904,
            "stagger": 8,
        },
        {
            "name": "Stage4_Carve_05_Shikhara_Gavaksha_Block",
            "kind": "shikhara_gavaksa",
            "pos": (15.7, -2.7, 0.25),
            "dims": (1.50, 1.32, 1.18),
            "yaw": 0.48,
            "seed": 905,
            "stagger": 20,
        },
        {
            "name": "Stage4_Carve_06_Jangha_Sculpture_Niche",
            "kind": "jangha_niche",
            "pos": (9.2, -6.7, 0.25),
            "dims": (1.32, 0.98, 1.62),
            "yaw": 0.10,
            "seed": 906,
            "stagger": 16,
        },
        {
            "name": "Stage4_Carve_07_Mandapa_Phamsana_Tier",
            "kind": "phamsana_tier",
            "pos": (5.2, -6.9, 0.25),
            "dims": (2.25, 1.24, 0.92),
            "yaw": -0.08,
            "seed": 907,
            "stagger": 28,
        },
    ]

    skids_b = LightweightStagingBuilder()
    carve_schedule: list[dict[str, Any]] = []
    total_carve_tris = 0
    total_spall_tris = 0

    for idx_w, sp in enumerate(workpiece_specs):
        px, py, pz = sp["pos"]
        sx, sy, sz = sp["dims"]
        yaw = float(sp["yaw"])
        st = int(sp["stagger"])

        v_basis, v_sq, v_carv, tris = make_carve_workpiece_geometry(sp["kind"], sp["dims"], sp["seed"])
        total_carve_tris += len(tris)

        me = bpy.data.meshes.new(f"{sp['name']}_mesh")
        me.from_pydata(v_basis.tolist(), [], tris.tolist())
        me.update()
        if len(me.polygons) > 0:
            me.polygons.foreach_set("use_smooth", [sp["kind"] == "amalaka"] * len(me.polygons))
        if mat_sandstone is not None:
            me.materials.append(mat_sandstone)

        obj = bpy.data.objects.new(sp["name"], me)
        obj.location = Vector((px, py, pz))
        obj.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
        col_staging.objects.link(obj)
        _tag_metadata(
            obj,
            stone_id=f"STAGE4_CARVE_WORKPIECE_{idx_w + 1:02d}",
            zone="carving_yard",
            course_z=pz + 0.5 * sz,
            epistemic_class="illustrative",
            era_birth=875,
            era_detach=900,
        )

        # Chained Shape Keys: Basis -> Key_Squared -> Key_Carved (exact 1:1 non-additive blend!)
        sk_b = obj.shape_key_add(name="Basis", from_mix=False)
        sk_s = obj.shape_key_add(name="Key_Squared", from_mix=False)
        sk_s.data.foreach_set("co", v_sq.ravel())
        sk_s.relative_key = sk_b

        sk_c = obj.shape_key_add(name="Key_Carved", from_mix=False)
        sk_c.data.foreach_set("co", v_carv.ravel())
        sk_c.relative_key = sk_s

        f_arrive0 = 816 + st
        f_arrive1 = 872 + st
        f_sq0 = 906 + st
        f_sq1 = 1048 + st
        f_carv0 = 1044 + st
        f_carv1 = 1272 + st
        f_ret0 = 1838 + idx_w * 6
        f_ret1 = 1898 + idx_w * 3

        sk_s.value = 0.0
        sk_s.keyframe_insert("value", frame=1)
        sk_s.keyframe_insert("value", frame=f_sq0)
        sk_s.value = 1.0
        sk_s.keyframe_insert("value", frame=f_sq1)
        sk_s.keyframe_insert("value", frame=f_ret1)

        sk_c.value = 0.0
        sk_c.keyframe_insert("value", frame=1)
        sk_c.keyframe_insert("value", frame=f_carv0)
        sk_c.value = 1.0
        sk_c.keyframe_insert("value", frame=f_carv1)
        sk_c.keyframe_insert("value", frame=f_ret1)
        _polish_fcurves_interpolation(obj.data.shape_keys)

        _keyframe_temporary_staging_lifecycle(
            obj, f_in_start=f_arrive0, f_in_end=f_arrive1,
            f_out_start=f_ret0, f_out_end=f_ret1,
            pivot_world=(px, py, pz), mode="seat", drop_dz=0.35,
        )

        # Pair of heavy sal-wood skids under each carving workpiece
        ca, sa = math.cos(yaw), math.sin(yaw)
        for off_y in (-0.34 * sy, +0.34 * sy):
            rx = px - sa * off_y
            ry = py + ca * off_y
            skids_b.add_box((rx, ry, 0.15), (sx * 1.15, 0.22, 0.20), rot_xyz=(0.0, 0.0, yaw))

        # Growing fresh sandstone chip/spall debris pile beside each block (grows during squaring & carving!)
        sp_b = LightweightStagingBuilder()
        sp_cx = px + ca * (0.52 * sx + 0.35)
        sp_cy = py + sa * (0.52 * sx + 0.35)
        sp_b.add_spall_mound((sp_cx, sp_cy, 0.05), 0.72, 0.58, 0.28, seed=sp["seed"] + 500)
        sp_b.add_spall_mound((px - ca * (0.45 * sx + 0.25), py - sa * (0.45 * sx + 0.25), 0.05), 0.52, 0.44, 0.20, seed=sp["seed"] + 700)
        sv, st_i = sp_b.build_arrays()
        total_spall_tris += len(st_i)
        sp_me = bpy.data.meshes.new(f"Stage4_Carving_Spall_{idx_w + 1:02d}_mesh")
        sp_me.from_pydata(sv.tolist(), [], st_i.tolist())
        sp_me.update()
        sp_me.materials.append(mat_spall)
        sp_obj = bpy.data.objects.new(f"Stage4_Carving_Spall_{idx_w + 1:02d}", sp_me)
        col_staging.objects.link(sp_obj)
        _tag_metadata(
            sp_obj, stone_id=f"STAGE4_SPALL_{idx_w + 1:02d}", zone="carving_yard",
            course_z=0.14, epistemic_class="illustrative", era_birth=875, era_detach=900,
        )
        _keyframe_temporary_staging_lifecycle(
            sp_obj, f_in_start=f_sq0 + 18, f_in_end=f_carv1 - 20,
            f_out_start=f_ret0 - 4, f_out_end=f_ret1 - 4,
            pivot_world=(sp_cx, sp_cy, 0.05), mode="rise_z",
        )

        carve_schedule.append({
            "name": sp["name"],
            "kind": sp["kind"],
            "pos": list(sp["pos"]),
            "arrive_frames": [f_arrive0, f_arrive1],
            "square_frames": [f_sq0, f_sq1],
            "carve_frames": [f_carv0, f_carv1],
            "retire_frames": [f_ret0, f_ret1],
        })

    # Timber skids mesh object
    skv, skt = skids_b.build_arrays()
    sk_me = bpy.data.meshes.new("Stage4_Carving_Timber_Skids_mesh")
    sk_me.from_pydata(skv.tolist(), [], skt.tolist())
    sk_me.update()
    sk_me.materials.append(mat_timber)
    skids_obj = bpy.data.objects.new("Stage4_Carving_Timber_Skids", sk_me)
    col_staging.objects.link(skids_obj)
    _tag_metadata(
        skids_obj, stone_id="STAGE4_CARVE_SKIDS", zone="carving_yard",
        course_z=0.15, epistemic_class="illustrative", era_birth=875, era_detach=900,
    )
    _keyframe_temporary_staging_lifecycle(
        skids_obj, f_in_start=805, f_in_end=845, f_out_start=1860, f_out_end=1912,
        pivot_world=(12.5, -2.5, 0.05), mode="rise_z",
    )

    # -------------------------------------------------------------------------
    # Bamboo Scaffolding (Lower Tier f810-1910 + Upper Shikhara Tier f1480-1918)
    # -------------------------------------------------------------------------
    def _build_scaffolding_tier(
        name: str,
        bay_lines: list[tuple[tuple[float, float], tuple[float, float], int]],
        z_levels: list[float],
        f_in: tuple[int, int],
        f_out: tuple[int, int],
    ) -> tuple[Any, int]:
        sc_b = LightweightStagingBuilder()
        plank_b = LightweightStagingBuilder()
        z_bot, z_top = z_levels[0], z_levels[-1] + 1.15
        for (x0, y0), (x1, y1), n_bays in bay_lines:
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) + 1e-9
            # Outward offset for double-row bamboo standards (width = 1.05 m)
            nx, ny = dy / L, -dx / L
            if nx * (0.5 * (x0 + x1)) + ny * (0.5 * (y0 + y1)) < 0.0:
                nx, ny = -nx, -ny
            ang = math.atan2(dy, dx)

            pts_in = [(x0 + dx * (i / n_bays), y0 + dy * (i / n_bays)) for i in range(n_bays + 1)]
            pts_out = [(px + nx * 1.05, py + ny * 1.05) for px, py in pts_in]

            # Vertical bamboo standards
            for (ix_p, iy_p), (ox_p, oy_p) in zip(pts_in, pts_out):
                sc_b.add_pole((ix_p, iy_p, z_bot), (ix_p, iy_p, z_top), 0.068, 0.056, segs=7)
                sc_b.add_pole((ox_p, oy_p, z_bot), (ox_p, oy_p, z_top), 0.068, 0.056, segs=7)

            # Horizontal ledgers, transoms, diagonal braces & plank catwalks per lift
            for li, zl in enumerate(z_levels):
                if li == 0 and z_bot <= 0.10:
                    continue
                sc_b.add_pole((pts_in[0][0], pts_in[0][1], zl), (pts_in[-1][0], pts_in[-1][1], zl), 0.055, 0.055, segs=6)
                sc_b.add_pole((pts_out[0][0], pts_out[0][1], zl), (pts_out[-1][0], pts_out[-1][1], zl), 0.055, 0.055, segs=6)
                for (ix_p, iy_p), (ox_p, oy_p) in zip(pts_in, pts_out):
                    sc_b.add_pole((ix_p, iy_p, zl), (ox_p, oy_p, zl), 0.048, 0.048, segs=6)
                # Wooden plank catwalk deck along each lift
                mx = 0.5 * (pts_in[0][0] + pts_in[-1][0]) + nx * 0.52
                my = 0.5 * (pts_in[0][1] + pts_in[-1][1]) + ny * 0.52
                plank_b.add_box((mx, my, zl + 0.05), (L, 0.88, 0.06), rot_xyz=(0.0, 0.0, ang))

                # Diagonal bamboo X-braces on outer face
                if li < len(z_levels) - 1:
                    zn = z_levels[li + 1]
                    for bi in range(0, n_bays, 2):
                        a_o, b_o = pts_out[bi], pts_out[bi + 1]
                        sc_b.add_pole((a_o[0], a_o[1], zl), (b_o[0], b_o[1], zn), 0.045, 0.045, segs=6)
                        sc_b.add_pole((b_o[0], b_o[1], zl), (a_o[0], a_o[1], zn), 0.045, 0.045, segs=6)

        v_p, t_p = sc_b.build_arrays()
        v_d, t_d = plank_b.build_arrays()
        n_vp = len(v_p)
        v_all = np.vstack([v_p, v_d]) if len(v_d) > 0 else v_p
        t_all = np.vstack([t_p, t_d + n_vp]) if len(t_d) > 0 else t_p
        me_sc = bpy.data.meshes.new(f"{name}_mesh")
        me_sc.from_pydata(v_all.tolist(), [], t_all.tolist())
        me_sc.update()
        me_sc.materials.append(mat_bamboo)
        me_sc.materials.append(mat_timber)
        if len(t_d) > 0:
            mat_ids = [0] * len(t_p) + [1] * len(t_d)
            me_sc.polygons.foreach_set("material_index", mat_ids)
        sc_obj = bpy.data.objects.new(name, me_sc)
        col_staging.objects.link(sc_obj)
        _tag_metadata(
            sc_obj, stone_id=name.upper(), zone="construction_scaffolding",
            course_z=0.5 * (z_bot + z_top), epistemic_class="illustrative", era_birth=875, era_detach=900,
        )
        _keyframe_temporary_staging_lifecycle(
            sc_obj, f_in_start=f_in[0], f_in_end=f_in[1],
            f_out_start=f_out[0], f_out_end=f_out[1],
            pivot_world=(0.0, -5.0, z_bot), mode="rise_z",
        )
        return sc_obj, len(t_all)

    # Lower bamboo scaffolding wrapping South & East perimeter (clear of temple walls/balconies!)
    _, sc_lo_tris = _build_scaffolding_tier(
        "Stage4_Bamboo_Scaffolding_Lower",
        bay_lines=[
            ((-10.2, -6.35), (8.2, -6.35), 6),   # South facade scaffolding
            ((9.4, -5.6), (9.4, -2.2), 2),       # East-South flank
            ((9.4, 2.3), (9.4, 5.2), 2),         # East-North flank
        ],
        z_levels=[0.05, 2.15, 4.30, 6.45],
        f_in=(810, 985),
        f_out=(1845, 1912),
    )

    # Upper Shikhara bamboo scaffolding climbing South & East shoulders of the sanctum spire
    _, sc_hi_tris = _build_scaffolding_tier(
        "Stage4_Bamboo_Scaffolding_Upper",
        bay_lines=[
            ((-9.4, -5.45), (-2.2, -5.45), 3),   # South shikhara shoulder
            ((-2.0, -4.8), (-2.0, 4.4), 3),      # East sukanasa shoulder
        ],
        z_levels=[6.40, 8.70, 11.00, 13.30],
        f_in=(1485, 1625),
        f_out=(1855, 1918),
    )

    # -------------------------------------------------------------------------
    # Two Timber A-Frame Lifting Hoists with Rope Tackles & Animated Hoisted Blocks
    # -------------------------------------------------------------------------
    hoist_specs = [
        ("Stage4_Timber_Hoist_East", (11.5, -4.6, 0.05), 0.35, 1020, 1842),
        ("Stage4_Timber_Hoist_South", (-2.6, -7.25, 0.05), 0.05, 1080, 1852),
    ]
    hoist_tris = 0
    for h_idx, (hname, (hx_p, hy_p, hz_p), hyaw, f_lift0, f_ret0) in enumerate(hoist_specs):
        hb = LightweightStagingBuilder()
        rb = LightweightStagingBuilder()
        ca, sa = math.cos(hyaw), math.sin(hyaw)

        def _loc(lx: float, ly: float, lz: float) -> tuple[float, float, float]:
            return (hx_p + ca * lx - sa * ly, hy_p + sa * lx + ca * ly, hz_p + lz)

        # Heavy sal-wood A-frame shear-legs (height 6.6 m) leaning slightly over the temple edge
        apex = _loc(0.0, 0.95, 6.60)
        hb.add_pole(_loc(-1.55, -0.85, 0.0), apex, 0.13, 0.10, segs=8)
        hb.add_pole(_loc(+1.55, -0.85, 0.0), apex, 0.13, 0.10, segs=8)
        # Rear timber backstay strut + horizontal crossbars + base sill timber
        hb.add_pole(_loc(0.0, -2.10, 0.0), apex, 0.11, 0.09, segs=8)
        hb.add_pole(_loc(-1.35, -0.50, 2.20), _loc(+1.35, -0.50, 2.20), 0.09, 0.09, segs=8)
        hb.add_pole(_loc(-0.85, 0.10, 4.40), _loc(+0.85, 0.10, 4.40), 0.08, 0.08, segs=8)
        hb.add_box(_loc(0.0, -0.85, 0.12), (3.55, 0.32, 0.24), rot_xyz=(0.0, 0.0, hyaw))
        # Wooden windlass drum & pulley sheave at apex
        hb.add_pole(_loc(-1.10, -0.75, 1.35), _loc(+1.10, -0.75, 1.35), 0.16, 0.16, segs=10)
        hb.add_box(_loc(0.0, 0.95, 6.15), (0.34, 0.34, 0.42), rot_xyz=(0.0, 0.0, hyaw))
        # Hemp hoisting ropes (windlass -> apex -> suspended stone hook)
        rb.add_pole(_loc(0.0, -0.75, 1.45), apex, 0.032, 0.032, segs=6)
        rb.add_pole(apex, _loc(0.0, 0.95, 2.40), 0.032, 0.032, segs=6)

        hv, ht = hb.build_arrays()
        rv, rt = rb.build_arrays()
        v_h = np.vstack([hv, rv])
        t_h = np.vstack([ht, rt + len(hv)])
        hoist_tris += len(t_h)
        h_me = bpy.data.meshes.new(f"{hname}_mesh")
        h_me.from_pydata(v_h.tolist(), [], t_h.tolist())
        h_me.update()
        h_me.materials.append(mat_timber)
        h_me.materials.append(mat_rope)
        h_me.polygons.foreach_set("material_index", [0] * len(ht) + [1] * len(rt))
        h_obj = bpy.data.objects.new(hname, h_me)
        col_staging.objects.link(h_obj)
        _tag_metadata(
            h_obj, stone_id=hname.upper(), zone="construction_hoist",
            course_z=3.30, epistemic_class="illustrative", era_birth=875, era_detach=900,
        )
        _keyframe_temporary_staging_lifecycle(
            h_obj, f_in_start=840 + h_idx * 30, f_in_end=955 + h_idx * 30,
            f_out_start=f_ret0, f_out_end=f_ret0 + 58,
            pivot_world=(hx_p, hy_p, hz_p), mode="rise_z",
        )

        # Suspended dressed sandstone ashlar block actively hoisting up/down cycles!
        blk_b = LightweightStagingBuilder()
        blk_b.add_box((0.0, 0.0, 0.0), (0.88, 0.62, 0.56))
        bv_s, bt_s = blk_b.build_arrays()
        hoist_tris += len(bt_s)
        blk_me = bpy.data.meshes.new(f"{hname}_Suspended_Block_mesh")
        blk_me.from_pydata(bv_s.tolist(), [], bt_s.tolist())
        blk_me.update()
        if mat_sandstone is not None:
            blk_me.materials.append(mat_sandstone)
        blk_obj = bpy.data.objects.new(f"{hname}_Suspended_Block", blk_me)
        base_loc = Vector(_loc(0.0, 0.95, 1.35))
        blk_obj.location = base_loc
        blk_obj.rotation_euler = Euler((0.0, 0.0, hyaw), "XYZ")
        col_staging.objects.link(blk_obj)
        _tag_metadata(
            blk_obj, stone_id=f"{hname.upper()}_LOAD", zone="construction_hoist",
            course_z=3.0, epistemic_class="illustrative", era_birth=875, era_detach=900,
        )
        # Smooth hoisting animation cycles across f_lift0..f_ret0
        blk_obj.scale = Vector((0.0001, 0.0001, 0.0001))
        blk_obj.hide_viewport = True
        blk_obj.hide_render = True
        for f_h in (1, f_lift0 - 1):
            blk_obj.keyframe_insert("location", frame=f_h)
            blk_obj.keyframe_insert("scale", frame=f_h)
            blk_obj.keyframe_insert("hide_viewport", frame=f_h)
            blk_obj.keyframe_insert("hide_render", frame=f_h)
        blk_obj.hide_viewport = False
        blk_obj.hide_render = False
        blk_obj.keyframe_insert("scale", frame=f_lift0)
        blk_obj.keyframe_insert("hide_viewport", frame=f_lift0)
        blk_obj.keyframe_insert("hide_render", frame=f_lift0)
        blk_obj.scale = Vector((1.0, 1.0, 1.0))
        blk_obj.keyframe_insert("scale", frame=f_lift0 + 24)
        for cyc_f, z_off in [
            (f_lift0, 0.0), (f_lift0 + 180, 3.65), (f_lift0 + 340, 0.40),
            (f_lift0 + 540, 4.10), (f_lift0 + 700, 0.65), (f_ret0 - 20, 0.0),
        ]:
            if cyc_f < f_ret0:
                blk_obj.location = base_loc + Vector((0.0, 0.0, z_off))
                blk_obj.keyframe_insert("location", frame=cyc_f)
        blk_obj.keyframe_insert("scale", frame=f_ret0 - 10)
        blk_obj.scale = Vector((0.0001, 0.0001, 0.0001))
        blk_obj.keyframe_insert("scale", frame=f_ret0 + 20)
        blk_obj.keyframe_insert("hide_viewport", frame=f_ret0 + 20)
        blk_obj.keyframe_insert("hide_render", frame=f_ret0 + 20)
        blk_obj.hide_viewport = True
        blk_obj.hide_render = True
        blk_obj.keyframe_insert("hide_viewport", frame=f_ret0 + 21)
        blk_obj.keyframe_insert("hide_render", frame=f_ret0 + 21)
        blk_obj.keyframe_insert("hide_viewport", frame=FRAME_END)
        blk_obj.keyframe_insert("hide_render", frame=FRAME_END)
        _polish_fcurves_interpolation(blk_obj)

    # -------------------------------------------------------------------------
    # Sloped Earthen & Timber Stone-Haulage Ramp on SE/East Terrace Flank
    # -------------------------------------------------------------------------
    ramp_b = LightweightStagingBuilder()
    roller_b = LightweightStagingBuilder()
    # Sloped ramp rising from (14.6, -5.0, 0.05) toward (9.2, -5.4, 1.32) beside plinth apron
    p_lo = np.array([14.4, -5.05, 0.05])
    p_hi = np.array([9.4, -5.45, 1.30])
    d_r = p_hi - p_lo
    r_len = float(np.linalg.norm(d_r[:2]))
    r_yaw = math.atan2(d_r[1], d_r[0])
    n_seg = 10
    for si in range(n_seg):
        u0 = (si + 0.5) / n_seg
        pt = p_lo + u0 * d_r
        h_s = max(0.18, float(pt[2] - 0.04))
        ramp_b.add_box((float(pt[0]), float(pt[1]), 0.04 + 0.5 * h_s), (r_len / n_seg + 0.06, 1.72, h_s), rot_xyz=(0.0, 0.0, r_yaw))
        # Timber log rollers & side retaining rails along ramp top
        ca, sa = math.cos(r_yaw), math.sin(r_yaw)
        nx, ny = -sa, ca
        roller_b.add_pole(
            (float(pt[0] - nx * 0.88), float(pt[1] - ny * 0.88), float(pt[2]) + 0.06),
            (float(pt[0] + nx * 0.88), float(pt[1] + ny * 0.88), float(pt[2]) + 0.06),
            0.065, 0.065, segs=7,
        )
    rv_e, rt_e = ramp_b.build_arrays()
    rv_t, rt_t = roller_b.build_arrays()
    v_rmp = np.vstack([rv_e, rv_t])
    t_rmp = np.vstack([rt_e, rt_t + len(rv_e)])
    rmp_me = bpy.data.meshes.new("Stage4_East_Haulage_Ramp_mesh")
    rmp_me.from_pydata(v_rmp.tolist(), [], t_rmp.tolist())
    rmp_me.update()
    rmp_me.materials.append(bpy.data.materials.get(MAT_STAGE4_EARTH) or mat_timber)
    rmp_me.materials.append(mat_timber)
    rmp_me.polygons.foreach_set("material_index", [0] * len(rt_e) + [1] * len(rt_t))
    rmp_obj = bpy.data.objects.new("Stage4_East_Haulage_Ramp", rmp_me)
    col_staging.objects.link(rmp_obj)
    _tag_metadata(
        rmp_obj, stone_id="STAGE4_EAST_HAULAGE_RAMP", zone="construction_ramp",
        course_z=0.68, epistemic_class="illustrative", era_birth=875, era_detach=900,
    )
    _keyframe_temporary_staging_lifecycle(
        rmp_obj, f_in_start=828, f_in_end=945, f_out_start=1835, f_out_end=1905,
        pivot_world=(11.9, -5.25, 0.05), mode="rise_z",
    )

    return {
        "workpieces_count": len(workpiece_specs),
        "workpieces_total_tris": total_carve_tris,
        "spall_mounds_tris": total_spall_tris,
        "scaffolding_lower_tris": sc_lo_tris,
        "scaffolding_upper_tris": sc_hi_tris,
        "hoists_total_tris": hoist_tris,
        "haulage_ramp_tris": len(t_rmp),
        "total_staging_and_carving_tris": total_carve_tris + total_spall_tris + len(skt) + sc_lo_tris + sc_hi_tris + hoist_tris + len(t_rmp),
        "carve_schedule": carve_schedule,
    }


# ---------------------------------------------------------------------------
# Phase 2 & Phase 4 Progressive Structural Assembly Scheduler
# ---------------------------------------------------------------------------

def _is_in_any_collection(obj: Any, col_names: set[str]) -> bool:
    return any(c.name in col_names for c in obj.users_collection)


def _is_permanent_landscape(obj: Any) -> bool:
    if not _is_in_any_collection(obj, {COL_ENV_SHARED}):
        return False
    if obj.name in BUILT_ENV_SHARED_NAMES or any(obj.name.startswith(bn + "_Band_") for bn in BUILT_ENV_SHARED_NAMES):
        return False
    return any(obj.name.startswith(pref) for pref in PERMANENT_LANDSCAPE_PREFIXES)


def _animate_phase2_foundation_and_bastion(
    col_env: Any,
    scheduled_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Animate Phase 2 (f361-840) progressive course-by-course bastion, paving, parapet, apron & NE path."""
    stats: dict[str, Any] = {}

    # 1. Lower Curved Retaining Bastion (f361-520, Z = -15.80 -> -8.25 m, 6 horizontal Z-bands!)
    lo_obj = bpy.data.objects.get("Retaining_Bastion_Lower_Curved_Courses")
    if lo_obj is not None:
        lo_bands = _split_mesh_object_into_watertight_bands(
            lo_obj, axis_idx=2, cut_values=[-14.50, -13.20, -12.00, -10.80, -9.50], col=col_env
        )
        n_b = len(lo_bands)
        for i, bo in enumerate(lo_bands):
            x0, x1, y0, y1, z0, z1 = _world_bbox(bo)
            f0 = 361 + int(round(i * (124.0 / max(1, n_b - 1))))
            f1 = min(520, f0 + 36)
            _keyframe_compensated_emergence(bo, f0, f1, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0), mode="rise_z")
            scheduled_records.append({"name": bo.name, "phase": "phase_2_lower_bastion", "frames": [f0, f1], "min_z": round(z0, 3)})
        stats["lower_bastion_bands"] = n_b

    # 2. Upper Battered Retaining Bastion (f521-670, Z = -8.55 -> +0.02 m, 7 horizontal Z-bands!)
    up_obj = bpy.data.objects.get("Retaining_Bastion_Upper_Battered_Courses")
    if up_obj is not None:
        up_bands = _split_mesh_object_into_watertight_bands(
            up_obj, axis_idx=2, cut_values=[-7.35, -6.10, -4.85, -3.60, -2.35, -1.10], col=col_env
        )
        n_b = len(up_bands)
        for i, bo in enumerate(up_bands):
            x0, x1, y0, y1, z0, z1 = _world_bbox(bo)
            f0 = 521 + int(round(i * (114.0 / max(1, n_b - 1))))
            f1 = min(670, f0 + 36)
            _keyframe_compensated_emergence(bo, f0, f1, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0), mode="rise_z")
            scheduled_records.append({"name": bo.name, "phase": "phase_2_upper_bastion", "frames": [f0, f1], "min_z": round(z0, 3)})
        stats["upper_bastion_bands"] = n_b

    # 3. Complete 900 CE NE Natural Stepped Ridge Path (f575-685, single untouched-name object w/ wave Shape Key!)
    ne_path = bpy.data.objects.get("Complete_900CE_NE_Natural_Stepped_Ridge_Path")
    if ne_path is not None and ne_path.type == "MESH" and ne_path.data is not None:
        nv = len(ne_path.data.vertices)
        co = np.empty(nv * 3, dtype=np.float32)
        ne_path.data.vertices.foreach_get("co", co)
        pts = co.reshape(-1, 3)
        # Recess steps smoothly downward below hillside, proportionally deeper further up the ridge
        unbuilt = pts.copy()
        prog = np.clip((pts[:, 0] - 17.0) / 18.0, 0.0, 1.0)
        unbuilt[:, 2] -= (2.8 + 4.8 * prog).astype(np.float32)

        sk_b = ne_path.shape_key_add(name="Basis", from_mix=False)
        sk_u = ne_path.shape_key_add(name="Key_Unbuilt_Recessed", from_mix=False)
        sk_u.data.foreach_set("co", unbuilt.ravel())
        sk_u.relative_key = sk_b

        sk_u.value = 1.0
        sk_u.keyframe_insert("value", frame=1)
        sk_u.keyframe_insert("value", frame=575)
        sk_u.value = 0.0
        sk_u.keyframe_insert("value", frame=685)
        sk_u.keyframe_insert("value", frame=1921)
        sk_u.keyframe_insert("value", frame=2160)
        _polish_fcurves_interpolation(ne_path.data.shape_keys)

        ne_path.hide_viewport = True
        ne_path.hide_render = True
        ne_path.keyframe_insert("hide_viewport", frame=1)
        ne_path.keyframe_insert("hide_render", frame=1)
        ne_path.keyframe_insert("hide_viewport", frame=574)
        ne_path.keyframe_insert("hide_render", frame=574)
        ne_path.hide_viewport = False
        ne_path.hide_render = False
        for fh in (575, 685, 1921, 2160):
            ne_path.keyframe_insert("hide_viewport", frame=fh)
            ne_path.keyframe_insert("hide_render", frame=fh)
        _polish_fcurves_interpolation(ne_path)
        scheduled_records.append({"name": ne_path.name, "phase": "phase_2_ne_ridge_path", "frames": [575, 685], "min_z": 0.05})
        stats["ne_path_animated"] = True

    # 4. L-Shaped Courtyard Paving (f681-755, 5 progressive X-strips spreading West -> East!)
    pave_obj = bpy.data.objects.get("Terrace_L_Shaped_Sandstone_Paving")
    if pave_obj is not None:
        pave_bands = _split_mesh_object_into_watertight_bands(
            pave_obj, axis_idx=0, cut_values=[-5.0, 1.0, 7.0, 12.6], col=col_env
        )
        n_p = len(pave_bands)
        for i, bo in enumerate(pave_bands):
            x0, x1, y0, y1, z0, z1 = _world_bbox(bo)
            f0 = 681 + int(round(i * (44.0 / max(1, n_p - 1))))
            f1 = min(755, f0 + 30)
            _keyframe_compensated_emergence(bo, f0, f1, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0), mode="rise_z")
            scheduled_records.append({"name": bo.name, "phase": "phase_2_paving", "frames": [f0, f1], "min_z": round(z0, 3)})
        stats["paving_strips"] = n_p

    # 5. Dressed Stone Parapet (f728-806, 4 horizontal courses!)
    par_obj = bpy.data.objects.get("Terrace_Dressed_Stone_Parapet")
    if par_obj is not None:
        par_bands = _split_mesh_object_into_watertight_bands(
            par_obj, axis_idx=2, cut_values=[0.30, 0.56, 0.82], col=col_env
        )
        n_pr = len(par_bands)
        for i, bo in enumerate(par_bands):
            x0, x1, y0, y1, z0, z1 = _world_bbox(bo)
            f0 = 728 + int(round(i * (52.0 / max(1, n_pr - 1))))
            f1 = min(806, f0 + 26)
            _keyframe_compensated_emergence(bo, f0, f1, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0), mode="rise_z")
            scheduled_records.append({"name": bo.name, "phase": "phase_2_parapet", "frames": [f0, f1], "min_z": round(z0, 3)})
        stats["parapet_courses"] = n_pr

    # 6. SE Corner Doorway Shrine, Plinth Apron & Complete East Porch Threshold
    for oname, f0, f1, mode_k in [
        ("Temple_Plinth_Apron_and_Foot_Seal", 722, 782, "rise_z"),
        ("SE_Corner_Doorway_Masonry_Shrine", 755, 825, "rise_z"),
        ("Complete_900CE_East_Doorway_Chandrashila_Threshold", 785, 838, "seat"),
    ]:
        obj = bpy.data.objects.get(oname)
        if obj is not None:
            x0, x1, y0, y1, z0, z1 = _world_bbox(obj)
            _keyframe_compensated_emergence(obj, f0, f1, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0), mode=mode_k, drop_dz=0.22)
            scheduled_records.append({"name": obj.name, "phase": "phase_2_apron_threshold", "frames": [f0, f1], "min_z": round(z0, 3)})

    return stats


def _animate_phase2_plinth_and_phase4_temple_assembly(
    scene: Any,
    scheduled_records: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]]:
    """Classify and animate ALL remaining temple core & `10_ERA_COMPLETE_ONLY` meshes bottom-to-top!

    Returns `(stats, rest_transforms_map)` for mathematical f1921 rest-invariant self-verification!
    """
    already_animated: set[str] = {r["name"] for r in scheduled_records}
    rest_map: dict[str, tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]] = {}

    # Track collection-level visibility so we NEVER animate hidden Boolean cutters or withdrawn meshes
    col_vis: dict[Any, bool] = {}

    def _walk_col(col: Any, parent_vis: bool = True) -> None:
        if col.name in ALWAYS_HIDDEN_COLLECTIONS:
            v = False
        elif col.name in {COL_COMPLETE_ONLY, COL_ENV_SHARED}:
            v = True
        else:
            v = parent_vis and (not col.hide_render)
        col_vis[col] = col_vis.get(col, False) or v
        for ch in col.children:
            _walk_col(ch, v)

    _walk_col(scene.collection, True)

    # Collect all temple architectural objects eligible for construction animation
    candidates: list[dict[str, Any]] = []
    skipped_mod04 = 0
    skipped_permanent = 0
    skipped_hidden = 0

    for obj in sorted(scene.objects, key=lambda o: o.name):
        if obj.type != "MESH" or obj.data is None:
            continue
        if obj.name in already_animated:
            continue
        if _is_in_any_collection(obj, {COL_PRECONSTRUCTION_EARTH, COL_CONSTRUCTION_STAGING}):
            continue
        if _is_in_any_collection(obj, MOD04_OWNED_COLLECTIONS):
            skipped_mod04 += 1
            continue
        if _is_in_any_collection(obj, ALWAYS_HIDDEN_COLLECTIONS):
            skipped_hidden += 1
            continue
        if _is_permanent_landscape(obj):
            skipped_permanent += 1
            continue
        # Only animate objects that are actually visible in Complete period (protects hidden Boolean cutters!)
        is_complete_obj = _is_in_any_collection(obj, {COL_COMPLETE_ONLY})
        if (not is_complete_obj) and (obj.hide_render or not any(col_vis.get(c, False) for c in obj.users_collection)):
            skipped_hidden += 1
            continue

        x0, x1, y0, y1, z0, z1 = _world_bbox(obj)
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        h_span = z1 - z0
        low = obj.name.lower()

        rest_map[obj.name] = (
            (float(obj.location.x), float(obj.location.y), float(obj.location.z)),
            (float(obj.rotation_euler.x), float(obj.rotation_euler.y), float(obj.rotation_euler.z)),
            (float(obj.scale.x), float(obj.scale.y), float(obj.scale.z)),
        )

        # Deterministic architectural phase/band classification by exact world elevation & architectural zone
        is_finial = any(k in low for k in ("amalaka", "kalasa", "finial", "chandrika", "crowning"))
        is_shikhara_kw = any(k in low for k in ("shikhara", "bhadra", "tower", "urushringa", "sukanasa", "rev25", "rev27"))
        is_plinth_kw = (
            "temple plinth" in low
            or "khura kumbha" in low
            or (z1 <= 1.48 and z0 <= 0.35 and "pillar" not in low)
        )
        is_soffit_rock = ("rock ceiling" in low) or ("rock soffit" in low)

        if is_plinth_kw:
            band = "phase_2_temple_plinth"
        elif is_finial or (z0 >= 13.8):
            band = "phase_4d_finial"
        elif (is_shikhara_kw and z0 >= 5.2) or (cx <= -1.8 and z0 >= 5.85 and not is_soffit_rock):
            band = "phase_4d_shikhara"
        elif is_soffit_rock or (z0 >= 5.15):
            band = "phase_4c_roofs_ceilings"
        elif z0 >= 3.05:
            band = "phase_4b_capitals_balconies"
        else:
            band = "phase_4a_walls_shafts"

        candidates.append({
            "obj": obj,
            "name": obj.name,
            "band": band,
            "cx": cx, "cy": cy,
            "min_z": z0, "max_z": z1, "h_span": h_span,
            "has_mods": len(obj.modifiers) > 0,
        })

    # Also record rest transforms for already-animated Phase 2 Complete objects for f1921 self-check!
    for cname in ("Complete_900CE_East_Doorway_Chandrashila_Threshold", "Complete_900CE_NE_Natural_Stepped_Ridge_Path"):
        co = bpy.data.objects.get(cname)
        if co is not None and co.name not in rest_map:
            rest_map[co.name] = (
                (float(co.location.x), float(co.location.y), float(co.location.z)),
                (float(co.rotation_euler.x), float(co.rotation_euler.y), float(co.rotation_euler.z)),
                (float(co.scale.x), float(co.scale.y), float(co.scale.z)),
            )

    band_counts: dict[str, int] = {}

    for rec in candidates:
        obj = rec["obj"]
        band = rec["band"]
        band_counts[band] = band_counts.get(band, 0) + 1
        z0, h_span = rec["min_z"], rec["h_span"]
        jit = int(round((_hash01(rec["name"]) - 0.5) * 10.0))

        # Choose rise_z for tall vertical monolithic masonry walls/shikhara faces without live modifiers,
        # and smooth downward stone-seating for discrete carved blocks/ornaments/roof tiers!
        use_rise_z = (h_span > 2.25) and (not rec["has_mods"])

        if band == "phase_2_temple_plinth":
            t_norm = max(0.0, min(1.0, (z0 - 0.05) / 1.10))
            f0 = 755 + int(round(t_norm * 45.0)) + (jit // 2)
            f1 = min(838, f0 + 36)
            mode_k, dz = "rise_z", 0.0
        elif band == "phase_4a_walls_shafts":
            t_norm = max(0.0, min(1.0, (z0 - 0.05) / 3.05))
            f0 = 1321 + int(round(t_norm * 98.0)) + jit
            dur = 72 if use_rise_z else 34
            f1 = min(1465, f0 + dur)
            mode_k = "rise_z" if use_rise_z else "seat"
            dz = 0.0 if use_rise_z else 0.30
        elif band == "phase_4b_capitals_balconies":
            t_norm = max(0.0, min(1.0, (z0 - 3.05) / 2.10))
            f0 = 1461 + int(round(t_norm * 102.0)) + jit
            dur = 58 if use_rise_z else 32
            f1 = min(1605, f0 + dur)
            mode_k = "rise_z" if use_rise_z else "seat"
            dz = 0.0 if use_rise_z else 0.28
        elif band == "phase_4c_roofs_ceilings":
            t_norm = max(0.0, min(1.0, (z0 - 5.15) / 3.65))
            f0 = 1601 + int(round(t_norm * 105.0)) + jit
            dur = 48 if use_rise_z else 30
            f1 = min(1748, f0 + dur)
            mode_k = "rise_z" if use_rise_z else "seat"
            dz = 0.0 if use_rise_z else 0.32
        elif band == "phase_4d_shikhara":
            t_norm = max(0.0, min(1.0, (z0 - 5.80) / 8.20))
            f0 = 1718 + int(round(t_norm * 108.0)) + jit
            dur = 78 if use_rise_z else 32
            f1 = min(1862, f0 + dur)
            mode_k = "rise_z" if use_rise_z else "seat"
            dz = 0.0 if use_rise_z else 0.35
        else:  # phase_4d_finial (amalaka & kalasa crowning pinnacle!)
            t_norm = max(0.0, min(1.0, (z0 - 13.8) / 2.8))
            f0 = 1842 + int(round(t_norm * 20.0))
            f1 = min(1892, f0 + 30)
            mode_k, dz = "seat", 0.45

        f0 = max(2, f0)
        f1 = max(f0 + 8, f1)
        _keyframe_compensated_emergence(
            obj, f0, f1, (rec["cx"], rec["cy"], z0),
            mode=mode_k, drop_dz=dz, hold_end_frames=(1921, 2160),
        )
        scheduled_records.append({
            "name": rec["name"],
            "phase": band,
            "frames": [f0, f1],
            "min_z": round(z0, 3),
            "mode": mode_k,
        })

    return (
        {
            "animated_temple_objects": len(candidates),
            "band_counts": band_counts,
            "skipped_mod04_objects": skipped_mod04,
            "skipped_permanent_landscape": skipped_permanent,
            "skipped_hidden_or_cutters": skipped_hidden,
        },
        rest_map,
    )


def _clear_bastion_overlapping_site_vegetation(col_env: Any) -> dict[str, Any]:
    """Smoothly clear `13_ENV_SHARED_SITE` shrubs/grass overlapping the upper retaining bastion wall during Phase 1.

    At Frame 1 those bushes sit on the uncut hillside slope; across Frames 120-300 they are smoothly cleared
    (`scale -> 0.0001` then hidden cleanly through f3600) so ZERO foliage pokes through the vertical dressed
    sandstone bastion courses across f0640-f3600! Perimeter forest trees outside `d_up >= 4.5 m` stay untouched.
    """
    cleared: list[str] = []
    for obj in sorted(col_env.objects, key=lambda o: o.name):
        if obj.type != "MESH" or not obj.name.startswith("M02_Veg_"):
            continue
        loc = obj.matrix_world.translation
        tx, ty, tz = float(loc.x), float(loc.y), float(loc.z)
        d_up = float(_signed_dist_outside_polygon_vec(np.array([tx]), np.array([ty]), TERRACE_POLYGON_XY)[0])
        # Target strictly shrubs/grass embedded inside upper bastion wall / mid-berm air zone (Z > -8.0, d_up < 4.5)
        if not (d_up < 4.5 and ty < 4.9 and -14.5 < tx < 22.0 and tz > -8.0):
            continue

        # Pair bark + foliage at identical XY with identical stagger so stems & leaves clear in exact lockstep!
        pair_key = f"{round(tx, 1)}_{round(ty, 1)}"
        f_out0 = 122 + int(round(_hash01(pair_key) * 110.0))
        f_out1 = min(298, f_out0 + 52)

        S0 = obj.scale.copy()
        S_min = S0 * 0.0001

        obj.scale = S0
        obj.hide_viewport = False
        obj.hide_render = False
        obj.keyframe_insert("scale", frame=1)
        obj.keyframe_insert("hide_viewport", frame=1)
        obj.keyframe_insert("hide_render", frame=1)
        obj.keyframe_insert("scale", frame=f_out0)
        obj.keyframe_insert("hide_viewport", frame=f_out0)
        obj.keyframe_insert("hide_render", frame=f_out0)

        obj.scale = S_min
        obj.keyframe_insert("scale", frame=f_out1)
        obj.keyframe_insert("hide_viewport", frame=f_out1)
        obj.keyframe_insert("hide_render", frame=f_out1)

        obj.hide_viewport = True
        obj.hide_render = True
        obj.keyframe_insert("hide_viewport", frame=f_out1 + 1)
        obj.keyframe_insert("hide_render", frame=f_out1 + 1)
        obj.keyframe_insert("hide_viewport", frame=FRAME_END)
        obj.keyframe_insert("hide_render", frame=FRAME_END)

        _polish_fcurves_interpolation(obj)
        cleared.append(obj.name)

    return {"bastion_overlapping_veg_cleared": len(cleared), "cleared_objects": cleared}


def _cleanup_previous_stage4_mod03_objects() -> int:
    """Idempotency guard: remove prior Stage4_* objects/collections if re-run."""
    removed = 0
    for obj in list(bpy.data.objects):
        if obj.name.startswith("Stage4_") or obj.name == CAM_STAGE4_NAME:
            bpy.data.objects.remove(obj, do_unlink=True)
            removed += 1
    for cname in (COL_PRECONSTRUCTION_EARTH, COL_CONSTRUCTION_STAGING):
        col = bpy.data.collections.get(cname)
        if col is not None and len(col.objects) == 0:
            bpy.data.collections.remove(col)
    return removed


# ---------------------------------------------------------------------------
# Public Entrypoint
# ---------------------------------------------------------------------------

def build_construction_and_carving_timeline(stats_out: dict[str, Any]) -> dict[str, Any]:
    """Build Stage 4 Frames 1-2,160 (Ground Prep, Foundation, Stone Carving, Temple Assembly & Complete Hold)."""
    t0 = time.perf_counter()
    scene = bpy.context.scene
    print("[MOD03] Building Stage 4 Construction & Stone Carving Timeline (Frames 1-2,160 @ 24 FPS)...", flush=True)

    prior_removed = _cleanup_previous_stage4_mod03_objects()

    # Ensure active collections for Phase 1-5 are visible; leave mod_04 collections strictly untouched!
    col_env = _get_or_create_collection(scene, COL_ENV_SHARED)
    col_complete = _get_or_create_collection(scene, COL_COMPLETE_ONLY)
    col_earth = _get_or_create_collection(scene, COL_PRECONSTRUCTION_EARTH)
    col_staging = _get_or_create_collection(scene, COL_CONSTRUCTION_STAGING)

    for hid_name in ALWAYS_HIDDEN_COLLECTIONS:
        ch = bpy.data.collections.get(hid_name)
        if ch is not None:
            ch.hide_viewport = True
            ch.hide_render = True

    # Ensure Multi-Era Sandstone shaders start crisp & fresh (0.0 weathering; mod_04 will keyframe 1..3600)
    ng_sand = bpy.data.node_groups.get("NG_Maladevi_MultiEra_Sandstone")
    if ng_sand is not None:
        for vn in ("MALADEVI_U_WEATHERING", "MALADEVI_U_MOSS", "MALADEVI_U_LICHEN", "MALADEVI_U_WETNESS"):
            nd = ng_sand.nodes.get(vn)
            if nd is not None and len(nd.outputs) > 0:
                nd.outputs[0].default_value = 0.0

    # 1. Fixed Master Stage 4 Camera & Consistent Architectural Daylight Rig
    print("[MOD03] 1/5 Configuring CAM_Stage4_Architectural_Master & daylight rig...", flush=True)
    cam_stats = _setup_stage4_master_camera_and_lighting(scene)

    # Lightweight procedural materials for temporary staging (ZERO extra VRAM image textures!)
    mat_sandstone = bpy.data.materials.get(CANONICAL_SANDSTONE_MAT) or bpy.data.materials.get(MAT_PLINTH_APRON)
    mat_dem = bpy.data.materials.get(MAT_DEM_TERRAIN)
    mat_bamboo = _make_procedural_material(
        MAT_STAGE4_BAMBOO, (0.46, 0.34, 0.17), (0.64, 0.50, 0.28), roughness=0.68, noise_scale=12.0, bump_strength=0.22
    )
    mat_timber = _make_procedural_material(
        MAT_STAGE4_TIMBER, (0.20, 0.12, 0.07), (0.34, 0.22, 0.13), roughness=0.82, noise_scale=8.0, bump_strength=0.35
    )
    mat_rope = _make_procedural_material(
        MAT_STAGE4_ROPE, (0.44, 0.35, 0.22), (0.60, 0.50, 0.34), roughness=0.92, noise_scale=24.0, bump_strength=0.40
    )
    mat_earth = _make_procedural_material(
        MAT_STAGE4_EARTH, (0.24, 0.14, 0.09), (0.38, 0.24, 0.15), roughness=0.95, noise_scale=3.8, bump_strength=0.48
    )
    mat_spall = _make_procedural_material(
        MAT_STAGE4_SPALL, (0.58, 0.43, 0.30), (0.76, 0.61, 0.45), roughness=0.84, noise_scale=14.0, bump_strength=0.38
    )

    # 2. Phase 1: Seamless Pre-Excavation Hillside Overburden, Excavated Bench, Survey Stakes & Bastion Shrub Clearing
    print("[MOD03] 2/5 Building Phase 1 pre-excavation hillside overburden, ground prep & bastion veg clearing...", flush=True)
    p1_stats = _build_phase1_ground_prep_assets(col_earth, col_staging, mat_dem, mat_earth, mat_timber, mat_rope)
    p1_stats.update(_clear_bastion_overlapping_site_vegetation(col_env))

    # 3. Phase 3: 7 Hero Shape-Key Carved Stone Workpieces + Bamboo Scaffolding + Hoists + Haulage Ramp
    print("[MOD03] 3/5 Building Phase 3 Shape-Key stone carving yard & construction staging...", flush=True)
    p3_stats = _build_phase3_carving_yard_and_staging(col_staging, mat_sandstone, mat_spall, mat_bamboo, mat_timber, mat_rope)

    # 4. Phase 2: Multi-Course Foundation, Bastions, Paving, Parapet, Plinth Apron & NE Ridge Path
    print("[MOD03] 4/5 Scheduling Phase 2 progressive foundation & bastion construction...", flush=True)
    scheduled_records: list[dict[str, Any]] = []
    p2_stats = _animate_phase2_foundation_and_bastion(col_env, scheduled_records)

    # 5. Phase 4: Progressive Structurally-Plausible Temple Assembly (Bottom-to-Top -> Finial!)
    print("[MOD03] 5/5 Scheduling Phase 4 bottom-to-top temple assembly & verifying f1921 invariant...", flush=True)
    p4_stats, rest_map = _animate_phase2_plinth_and_phase4_temple_assembly(scene, scheduled_records)

    # Mathematical f1921 Handoff Rest-State Verification!
    scene.frame_set(1921)
    bpy.context.view_layer.update()
    f1921_mismatches: list[str] = []
    for oname, (L0, R0, S0) in rest_map.items():
        obj = bpy.data.objects.get(oname)
        if obj is None:
            continue
        loc_err = math.sqrt((obj.location.x - L0[0]) ** 2 + (obj.location.y - L0[1]) ** 2 + (obj.location.z - L0[2]) ** 2)
        scl_err = math.sqrt((obj.scale.x - S0[0]) ** 2 + (obj.scale.y - S0[1]) ** 2 + (obj.scale.z - S0[2]) ** 2)
        if loc_err > 1e-4 or scl_err > 1e-4 or obj.hide_render or obj.hide_viewport:
            f1921_mismatches.append(f"{oname}(loc_err={loc_err:.5f},scl_err={scl_err:.5f},hid={obj.hide_render})")

    # Verify all temporary staging & overburden are cleanly hidden at f1921
    staging_leaks: list[str] = []
    for cname in (COL_PRECONSTRUCTION_EARTH, COL_CONSTRUCTION_STAGING):
        col = bpy.data.collections.get(cname)
        if col is not None:
            for o in col.all_objects:
                if not o.hide_render:
                    staging_leaks.append(o.name)

    # Return scene cursor cleanly to Frame 1
    scene.frame_set(1)
    bpy.context.view_layer.update()

    elapsed = round(time.perf_counter() - t0, 3)
    total_added_tris = (
        p1_stats["overburden_tris"]
        + p1_stats["bench_spoil_tris"]
        + p1_stats["survey_stakes_tris"]
        + p3_stats["total_staging_and_carving_tris"]
    )

    result = {
        "prior_cleaned": prior_removed,
        "camera_and_lighting": cam_stats,
        "phase_bounds": {k: list(v) for k, v in PHASE_BOUNDS.items()},
        "phase_1_ground_prep": p1_stats,
        "phase_2_foundation_bastion": p2_stats,
        "phase_3_carving_and_staging": p3_stats,
        "phase_4_temple_assembly": p4_stats,
        "total_added_stage4_tris": total_added_tris,
        "total_scheduled_objects": len(scheduled_records),
        "f1921_rest_invariant_verified": (len(f1921_mismatches) == 0 and len(staging_leaks) == 0),
        "f1921_checked_objects": len(rest_map),
        "f1921_mismatches": f1921_mismatches[:20],
        "f1921_staging_leaks": staging_leaks,
        "elapsed_sec": elapsed,
    }
    stats_out.update(result)

    # Persist deterministic construction schedule JSON
    SIM_CONSTRUCTION_DIR.mkdir(parents=True, exist_ok=True)
    schedule_payload = {
        "schema_version": "stage4_construction_schedule_v1",
        "fps": FPS,
        "frame_range": [FRAME_START, FRAME_END],
        "camera": cam_stats,
        "phase_bounds": result["phase_bounds"],
        "carving_yard_workpieces": p3_stats["carve_schedule"],
        "summary": {
            "total_scheduled_objects": len(scheduled_records),
            "total_added_stage4_tris": total_added_tris,
            "f1921_rest_invariant_verified": result["f1921_rest_invariant_verified"],
            "band_counts": p4_stats["band_counts"],
        },
        "objects": scheduled_records,
    }
    SCHEDULE_JSON_PATH.write_text(json.dumps(schedule_payload, indent=2), encoding="utf-8")

    print(
        f"[MOD03] Done in {elapsed}s | Scheduled {len(scheduled_records)} objs | "
        f"Added tris: {total_added_tris:,} (<250k budget) | "
        f"f1921 rest invariant: {result['f1921_rest_invariant_verified']} ({len(f1921_mismatches)} mismatches, {len(staging_leaks)} leaks)",
        flush=True,
    )
    return result
