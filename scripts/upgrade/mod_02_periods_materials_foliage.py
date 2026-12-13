"""Stage 1+3 Upgrade Module 02: Historical Periods, Solid-Backed Collapse Partitioning,
Vindhyan Botanicals, 2026 Conservation Fixtures & Unified Multi-Era PBR Sandstone Shaders.

Strict Ownership: `scripts/upgrade/mod_02_periods_materials_foliage.py`
Target Runtime: Blender 5.2.1 LTS (`bpy`, `bmesh`, `mathutils`, `numpy`, Eevee GPU `BLENDER_EEVEE`)

Public Interface (called by `scripts/upgrade/run_upgrade_and_render_1080p.py`):
  1. `build_historical_periods_and_materials(stats_out: dict)`
  2. `set_historical_period(period_name: str)`
       period_name in {"complete", "jungle_destroyed", "current_2026"}

Coordinate Conventions:
  - Blender canonical master (`v57`): +X East (entrance), +Y North (living rock), +Z Up (meters)
  - `timeline-v2` (.mxr.gz / .mxri.gz) Three.js Y-up: +X East, +Y Up, +Z South
  - Exact orthogonal conversion (det = +1, preserves CCW winding):
      Blender(x_b, y_b, z_b) = (x_t, -z_t, y_t)
      Three.js(x_t, y_t, z_t) = (x_b, z_b, -y_b)
      M_blender = C @ M_three @ C.T
"""
from __future__ import annotations

import gzip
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
except ImportError:  # Allows pure-Python syntax & math unit testing outside Blender
    bpy = None  # type: ignore[assignment]
    bmesh = None  # type: ignore[assignment]
    Euler = Matrix = Vector = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Workspace Paths & Shared Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
TIMELINE_V2_ROOT = REPO_ROOT / "sites" / "maladevi-research-xr" / "public" / "assets" / "timeline-v2"
ARCH_COMP_DIR = TIMELINE_V2_ROOT / "architecture" / "components"
ARCH_TEX_DIR = TIMELINE_V2_ROOT / "architecture" / "textures"
ENV_VEG_DIR = TIMELINE_V2_ROOT / "environment" / "veg"
ENV_TEX_DIR = TIMELINE_V2_ROOT / "environment" / "textures"
SURVEY_SPEC_PATH = REPO_ROOT / "output" / "timeline-evolution" / "survey-audit" / "present-day-structural-spec.json"

# Exact coordinated era collections (must match run_upgrade_and_render_1080p.py & mod_01)
COL_COMPLETE_ONLY = "10_ERA_COMPLETE_ONLY"
COL_JUNGLE_DESTROYED = "11_ERA_JUNGLE_DESTROYED"
COL_DAMAGE_CORE = "11_12_DAMAGE_CORE_EXPOSED"
COL_PRESENT_2026 = "12_ERA_PRESENT_2026"
COL_ENV_SHARED = "13_ENV_SHARED_SITE"
COL_MIRRORED_NORTH = "09_OPTIONAL_MIRRORED_NORTH"

ERA_COLLECTIONS = (
    COL_COMPLETE_ONLY,
    COL_JUNGLE_DESTROYED,
    COL_DAMAGE_CORE,
    COL_PRESENT_2026,
    COL_ENV_SHARED,
)

# Shared Multi-Era PBR Sandstone Node Group & Value Node Names
NG_SANDSTONE_NAME = "NG_Maladevi_MultiEra_Sandstone"
VAL_WEATHERING = "MALADEVI_U_WEATHERING"
VAL_MOSS = "MALADEVI_U_MOSS"
VAL_LICHEN = "MALADEVI_U_LICHEN"
VAL_WETNESS = "MALADEVI_U_WETNESS"

PERIOD_SHADER_PRESETS: dict[str, dict[str, float]] = {
    "complete": {
        VAL_WEATHERING: 0.00,
        VAL_MOSS: 0.00,
        VAL_LICHEN: 0.00,
        VAL_WETNESS: 0.00,
    },
    "jungle_destroyed": {
        VAL_WEATHERING: 0.92,
        VAL_MOSS: 0.90,
        VAL_LICHEN: 0.82,
        VAL_WETNESS: 0.25,
    },
    "current_2026": {
        VAL_WEATHERING: 0.82,
        VAL_MOSS: 0.58,
        VAL_LICHEN: 0.84,
        VAL_WETNESS: 0.15,
    },
}

PERIOD_COLLECTION_VISIBILITY: dict[str, dict[str, bool]] = {
    "complete": {
        COL_COMPLETE_ONLY: True,
        COL_JUNGLE_DESTROYED: False,
        COL_DAMAGE_CORE: False,
        COL_PRESENT_2026: False,
        COL_ENV_SHARED: True,
    },
    "jungle_destroyed": {
        COL_COMPLETE_ONLY: False,
        COL_JUNGLE_DESTROYED: True,
        COL_DAMAGE_CORE: True,
        COL_PRESENT_2026: False,
        COL_ENV_SHARED: True,
    },
    "current_2026": {
        COL_COMPLETE_ONLY: False,
        COL_JUNGLE_DESTROYED: False,
        COL_DAMAGE_CORE: True,
        COL_PRESENT_2026: True,
        COL_ENV_SHARED: True,
    },
}

# Exact 1080p Camera Sightlines from run_upgrade_and_render_1080p.py (Blender coords)
CAMERA_SIGHTLINES: list[tuple[tuple[float, float, float], tuple[float, float, float]]] = [
    ((34.0, -7.0, 9.5), (2.0, 0.0, 6.2)),      # 01_east_front
    ((0.0, -34.0, 9.5), (-0.5, 0.0, 6.2)),     # 02_south
    ((-24.5, -13.5, 16.0), (-5.0, -0.2, 6.2)), # 03_west_rear (updated clear SW sightline)
    ((-15.5, 25.5, 27.5), (-1.0, 0.0, 5.5)),   # 04_north_nw
    ((36.0, -38.0, 24.0), (1.5, -0.5, 4.5)),   # 05_se_overview
    ((1.5, -1.5, 32.0), (1.5, 0.0, 6.0)),      # 06_nadir_roof
]

# Orthogonal Three.js -> Blender basis matrix (det = +1)
C_THREE_TO_BLENDER = np.array(
    [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, -1.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ],
    dtype=np.float64,
)


# ---------------------------------------------------------------------------
# Pure-Python / NumPy Binary Loaders (MXRW & MXRI) and Coordinate Math
# ---------------------------------------------------------------------------

def three_to_blender_pts(pts: np.ndarray) -> np.ndarray:
    """Convert Nx3 array from Three.js (+X East, +Y Up, +Z South) to Blender (+X East, +Y North, +Z Up)."""
    out = np.empty_like(pts, dtype=np.float32)
    out[:, 0] = pts[:, 0]
    out[:, 1] = -pts[:, 2]
    out[:, 2] = pts[:, 1]
    return out


def three_to_blender_xyz(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Convert single Three.js (x, y, z) point to Blender (x, -z, y)."""
    return (float(x), float(-z), float(y))


def three_mat4_to_blender_mat4(raw16: np.ndarray) -> np.ndarray:
    """Convert Three.js column-major 16-float matrix to Blender 4x4 row-major matrix."""
    m_three = raw16.astype(np.float64).reshape(4, 4).T
    return C_THREE_TO_BLENDER @ m_three @ C_THREE_TO_BLENDER.T


def load_mxr_gz(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Parse MXRW gzipped binary mesh -> (pos_blender[nv,3], nor_blender[nv,3], idx[nt,3])."""
    raw = gzip.decompress(path.read_bytes())
    if raw[:4] != b"MXRW":
        raise ValueError(f"Expected MXRW magic in {path}, got {raw[:4]!r}")
    nv, ni = struct.unpack_from("<II", raw, 4)
    off = 12
    pos_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(nv, 3)
    off += nv * 12
    nor_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(nv, 3)
    off += nv * 12
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=off).reshape(-1, 3).copy()
    return three_to_blender_pts(pos_t), three_to_blender_pts(nor_t), idx


def load_mxri_gz(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Parse MXRI gzipped instanced mesh -> (pos_b[nv,3], nor_b[nv,3], idx[nt,3], mats_b[n_inst,4,4])."""
    raw = gzip.decompress(path.read_bytes())
    if raw[:4] != b"MXRI":
        raise ValueError(f"Expected MXRI magic in {path}, got {raw[:4]!r}")
    nv, ni, n_pos, n_neg = struct.unpack_from("<IIII", raw, 4)
    off = 20
    pos_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(nv, 3)
    off += nv * 12
    nor_t = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=off).reshape(nv, 3)
    off += nv * 12
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=off).reshape(-1, 3).copy()
    off += ni * 4
    n_tot = n_pos + n_neg
    raw_mats = np.frombuffer(raw, dtype="<f4", count=n_tot * 16, offset=off).reshape(n_tot, 16)
    mats_b = np.empty((n_tot, 4, 4), dtype=np.float64)
    for i in range(n_tot):
        mats_b[i] = three_mat4_to_blender_mat4(raw_mats[i])
    return three_to_blender_pts(pos_t), three_to_blender_pts(nor_t), idx, mats_b


def compute_quad4_uvs(nv: int, idx: np.ndarray) -> np.ndarray:
    """Compute per-loop (nt*3, 2) UVs for foliage quad4 meshes (v_idx % 4 -> (0,0),(1,0),(1,1),(0,1))."""
    lut = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]], dtype=np.float32)
    flat_vi = idx.ravel()
    return lut[flat_vi % 4]


def instance_blocks_camera(
    pos_b: tuple[float, float, float],
    is_tall_tree: bool,
    base_stem: str = "",
    idx_i: int = 0,
) -> bool:
    """Return True if an instanced botanical sits in a camera lens/cone or blocks hero SW/East sightlines."""
    px, py, pz = pos_b
    p = np.array([px, py, pz], dtype=np.float64)

    # 1. Dedicated 03_west_rear SW sightline clearance (segment [-24.5,-13.5,16.0] -> [-7.0,-1.0,6.0], r=5.8m + SW box)
    if is_tall_tree or base_stem in ("hill-scrub", "ruins-jungle-saplings"):
        if is_tall_tree and (-27.0 <= px <= -10.5) and (-18.5 <= py <= -3.5):
            return True
        if base_stem == "hill-scrub" and (-25.5 <= px <= -11.0) and (-16.0 <= py <= -3.8):
            return True
        c_sw = np.array([-24.5, -13.5, 16.0], dtype=np.float64)
        t_sw = np.array([-7.0, -1.0, 6.0], dtype=np.float64)
        ray_sw = t_sw - c_sw
        rlen_sw = float(np.linalg.norm(ray_sw))
        u_sw = ray_sw / max(1e-6, rlen_sw)
        for h_off in (2.5, 6.5):
            pc = np.array([px, py, pz + h_off], dtype=np.float64)
            proj = float(np.dot(pc - c_sw, u_sw))
            if -1.0 <= proj <= rlen_sw + 1.0:
                perp = float(np.linalg.norm((pc - c_sw) - max(0.0, min(rlen_sw, proj)) * u_sw))
                if perp < (5.8 if is_tall_tree else 4.2):
                    return True

    # 2. Front East courtyard jungle readability (keep 4-pillar East porch + doorway readable in jungle_01!)
    if base_stem == "ruins-jungle-saplings" and (10.5 <= px <= 20.5) and (-4.6 <= py <= 3.2):
        return True
    if base_stem == "ruins-jungle-scrub" and (11.0 <= px <= 19.5) and (-4.6 <= py <= 3.2) and (idx_i % 2 == 0):
        return True

    # 3. General 6-camera proximity & cone guard
    for cam_pos, cam_tgt in CAMERA_SIGHTLINES:
        c = np.array(cam_pos, dtype=np.float64)
        t = np.array(cam_tgt, dtype=np.float64)
        dist_cam = float(np.linalg.norm(p - c))
        if dist_cam < (6.5 if is_tall_tree else 3.8):
            return True
        if is_tall_tree:
            ray = t - c
            ray_len = float(np.linalg.norm(ray))
            if ray_len > 1e-6:
                u = ray / ray_len
                for h_off in (3.0, 6.2):
                    p_canopy = np.array([px, py, pz + h_off], dtype=np.float64)
                    proj = float(np.dot(p_canopy - c, u))
                    if 0.04 * ray_len < proj < 0.74 * ray_len:
                        perp = float(np.linalg.norm((p_canopy - c) - proj * u))
                        if perp < 4.2:
                            return True
    return False


# ---------------------------------------------------------------------------
# Survey Collapse Volume Predicates (Evaluated in Three.js Datum Space)
# ---------------------------------------------------------------------------

def _load_survey_spec() -> dict[str, Any]:
    if SURVEY_SPEC_PATH.exists():
        return json.loads(SURVEY_SPEC_PATH.read_text(encoding="utf-8"))
    return {}


class CollapseVolumeEvaluator:
    """Exact survey-calibrated collapse masks converted seamlessly from Blender world coords."""

    def __init__(self, spec: dict[str, Any] | None = None) -> None:
        spec = spec if spec is not None else _load_survey_spec()
        zones = spec.get("zones", {})
        sh_b = {b["id"]: b["bounds"] for b in zones.get("shikhara_and_breaches", {}).get("breaches", [])}
        self.west_breach = [float(v) for v in sh_b.get("shikhara_breach_west_rear", [-9.15, 7.35, -0.95, -7.25, 14.35, 1.15])]
        self.east_breach = [float(v) for v in sh_b.get("shikhara_breach_east_sukanasa", [-2.35, 7.85, -1.15, -0.55, 12.65, 1.25])]
        self.south_breach = [float(v) for v in sh_b.get("shikhara_breach_south_lower_bhadra", [-6.15, 6.30, 3.35, -3.75, 9.15, 5.20])]

        holes = {h["id"]: h for h in zones.get("mandapa_and_porch_collapsed_roof", {}).get("open_roof_collapse_holes", [])}
        h1 = holes.get("roof_hole_1_central_dome", {})
        self.h1_upper = [float(v) for v in h1.get("upper_shaft_bounds", [2.10, 6.15, -1.55, 4.95, 8.35, 1.55])]
        self.h1_center = [float(v) for v in h1.get("lower_aperture_center", [3.52, 6.05, 0.0])]
        self.h1_rad = float(h1.get("lower_aperture_radius_m", 1.18))
        self.h2_bounds = [float(v) for v in holes.get("roof_hole_2_west_antarala", {}).get("bounds", [-0.55, 5.65, -1.45, 1.15, 8.55, 1.45])]

        rim_pts = zones.get("mandapa_and_porch_collapsed_roof", {}).get("missing_upper_phamsana_cut_plane", {}).get(
            "surviving_rim_y_profile_by_x",
            [
                {"x_m": -0.6, "max_y_m": 8.75},
                {"x_m": 1.5, "max_y_m": 8.45},
                {"x_m": 3.5, "max_y_m": 8.35},
                {"x_m": 6.0, "max_y_m": 8.05},
                {"x_m": 7.8, "max_y_m": 7.65},
                {"x_m": 9.5, "max_y_m": 5.55},
                {"x_m": 11.1, "max_y_m": 4.65},
            ],
        )
        self.rim_xs = np.array([float(p["x_m"]) for p in rim_pts], dtype=np.float32)
        self.rim_ys = np.array([float(p["max_y_m"]) for p in rim_pts], dtype=np.float32)

        # Porch lotus ceiling jagged hole (IMG-199, Blender X[8.57,10.57], Y[-1.20,1.33], Z[3.76,4.16])
        self.porch_hole_xy_b = (9.45, -0.15)
        self.porch_hole_rad = 0.56

        # South-central v704 missing outer basement veneer (DJI_0094 / MG__1953)
        # Blender: X[0.45, 2.02], Y[-6.12, -5.36], Z[0.16, 2.08]
        self.v704_bounds_b = (0.45, 2.02, -6.12, -5.36, 0.16, 2.08)

    def broken_mandapa_y_three(self, x_t: np.ndarray, z_t: np.ndarray) -> np.ndarray:
        """Return surviving mandapa roof max height (Three.js Y == Blender Z) at (x_t, z_t)."""
        az = np.abs(z_t)
        base_y = np.interp(x_t, self.rim_xs, self.rim_ys).astype(np.float32)
        edge_drop = np.where(x_t > 8.10, np.maximum(0.0, az - 1.10) * 0.30, np.maximum(0.0, az - 1.65) * 0.56)
        qx = np.floor(x_t * 1.45)
        qz = np.floor(z_t * 1.45)
        jag = 0.22 * np.sin(qx * 2.13 + qz * 1.71) + 0.14 * np.cos(qx * 3.7 - qz * 2.9)
        y_lim = base_y - edge_drop + jag
        y_lim = np.where(x_t > 8.12, 4.36, y_lim)
        floor_lim = np.where(x_t > 8.12, 4.32, 5.72)
        return np.maximum(y_lim, floor_lim).astype(np.float32)

    def evaluate_blender_points(
        self,
        pts_b: np.ndarray,
        include_porch_ceiling_hole: bool = False,
        include_v704_veneer: bool = False,
    ) -> np.ndarray:
        """Return boolean mask[N] of Blender world points inside documented collapse volumes."""
        x_t = pts_b[:, 0]
        y_t = pts_b[:, 2]   # Blender Z -> Three.js Y (up)
        z_t = -pts_b[:, 1]  # Blender Y (north) -> Three.js -Z (south)

        # 1. Porch roof above cornice (X > 8.12, Z_b > 4.38)
        m_porch_roof = (x_t > 8.12) & (y_t > 4.38)

        # 2. Mandapa Hole #1 central dome skylight + upper rectangular shaft (X in [2.00, 5.20], Y in [-1.70, 1.70], Z in [5.60, 8.80])
        m_h1 = (
            ((np.hypot(x_t - self.h1_center[0], z_t - self.h1_center[2]) < self.h1_rad + 0.08) & (y_t >= 5.38))
            | (
                (x_t >= 2.00)
                & (x_t <= 5.20)
                & (z_t >= -1.70)
                & (z_t <= 1.70)
                & (y_t >= 5.60)
                & (y_t <= 8.90)
            )
        )

        # 3. Mandapa Hole #2 west antarala roof void (X in [-0.55, 1.90], Y in [-1.50, 1.50], Z in [5.60, 8.80],
        #    preserving fractured transverse architrave beam X[0.24, 0.89] below Z=5.85)
        in_h2_xz = (
            (x_t >= -0.55)
            & (x_t <= 1.90)
            & (z_t >= -1.50)
            & (z_t <= 1.50)
        )
        m_h2 = in_h2_xz & (
            ((y_t >= 5.85) & (y_t <= 8.90))
            | ((x_t <= 0.24) & (y_t >= 5.42) & (y_t <= 8.90))
            | ((x_t >= 0.89) & (y_t >= 5.42) & (y_t <= 8.90))
        )

        # 4. Collapsed upper stepped phamsana mandapa roof above broken survey rim (strictly X >= -0.80)
        m_upper_roof = (x_t >= -0.80) & (y_t > self.broken_mandapa_y_three(x_t, z_t) + 0.04)

        # 5. West bhadra shikhara delamination slot (DJI_0005/0010, IMG-188)
        wb = self.west_breach
        wb_y0, wb_y1 = wb[1], wb[4]
        z_mid_w = 0.5 * (wb[2] + wb[5])
        tw = np.clip((y_t - wb_y0) / max(0.5, wb_y1 - wb_y0), 0.0, 1.0)
        zh_w = 0.5 * (2.10 * (1.0 - tw) + 1.10 * tw)
        ej_w = 0.09 * np.sin(np.floor(y_t * 3.0) * 2.5)
        m_west = (
            (x_t >= wb[0] - 0.10)
            & (x_t <= wb[3] + 1.35 * tw)
            & (y_t >= wb_y0)
            & (y_t <= wb_y1)
            & (np.abs(z_t - z_mid_w) <= zh_w + ej_w)
        )

        # 6. East sukanasa / upper roof chamber breach (DJI_0268, MG__1905)
        eb = self.east_breach
        eb_y0, eb_y1 = eb[1], eb[4]
        z_mid_e = 0.5 * (eb[2] + eb[5])
        te = np.clip((y_t - eb_y0) / max(0.5, eb_y1 - eb_y0), 0.0, 1.0)
        zh_e = 1.20 * (1.0 - 0.55 * te)
        m_east = (
            (x_t >= eb[0] - 0.85 * te)
            & (x_t <= eb[3] + 0.08)
            & (y_t >= eb_y0)
            & (y_t <= eb_y1)
            & (np.abs(z_t - z_mid_e) <= zh_e)
        )

        # 7. South lower bhadra stepped triangular void above v430 (DJI_0055-0068, IMG-117)
        sb = self.south_breach
        sb_y0, sb_y1 = sb[1], sb[4]
        x_mid_s = 0.5 * (sb[0] + sb[3])
        ts = np.clip((y_t - sb_y0) / max(0.5, sb_y1 - sb_y0), 0.0, 1.0)
        xh_s = 1.20 * (1.0 - 0.62 * ts)
        m_south = (
            (np.abs(x_t - x_mid_s) <= xh_s)
            & (y_t >= sb_y0)
            & (y_t <= sb_y1)
            & (z_t >= sb[2])
            & (z_t <= sb[5])
        )

        mask = m_porch_roof | m_h1 | m_h2 | m_upper_roof | m_west | m_east | m_south

        # 8. Porch lotus ceiling jagged hole (IMG-199)
        if include_porch_ceiling_hole:
            dxp = pts_b[:, 0] - self.porch_hole_xy_b[0]
            dyp = pts_b[:, 1] - self.porch_hole_xy_b[1]
            ang = np.arctan2(dyp, dxp)
            jag_r = self.porch_hole_rad + 0.11 * np.sin(3.0 * ang + 0.6) + 0.07 * np.cos(5.0 * ang - 0.4)
            m_porch_hole = (np.hypot(dxp, dyp) <= jag_r) & (pts_b[:, 2] >= 3.70) & (pts_b[:, 2] <= 4.22)
            mask = mask | m_porch_hole

        # 9. South-central v704 missing outer basement veneer (DJI_0094, MG__1953)
        if include_v704_veneer:
            x0, x1, y0, y1, z0, z1 = self.v704_bounds_b
            m_v704 = (
                (pts_b[:, 0] >= x0)
                & (pts_b[:, 0] <= x1)
                & (pts_b[:, 1] >= y0)
                & (pts_b[:, 1] <= y1)
                & (pts_b[:, 2] >= z0)
                & (pts_b[:, 2] <= z1)
            )
            mask = mask | m_v704

        return mask


# ---------------------------------------------------------------------------
# Blender Helpers (Collections, Metadata, Mesh Creation, Fast Splitting)
# ---------------------------------------------------------------------------

def _get_or_create_collection(name: str, parent: Any = None) -> Any:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    target_parent = parent if parent is not None else bpy.context.scene.collection
    if col.name not in target_parent.children:
        target_parent.children.link(col)
    return col


def _move_object_exclusively_to_collection(obj: Any, dst_col: Any) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if obj.name not in dst_col.objects:
        dst_col.objects.link(obj)


def _tag_object(
    obj: Any,
    stone_id: str,
    zone: str,
    course_z: float,
    epistemic_class: str,
    era_birth: str,
    era_detach: str = "none",
) -> None:
    obj["stone_id"] = str(stone_id)
    obj["zone"] = str(zone)
    obj["course_z"] = round(float(course_z), 3)
    obj["epistemic_class"] = str(epistemic_class)
    obj["era_birth"] = str(era_birth)
    obj["era_detach"] = str(era_detach)


def _set_collection_visibility(col: Any, visible: bool) -> None:
    """Set hide_viewport & hide_render deterministically on collection, subcollections, and objects."""
    hide = not visible
    col.hide_viewport = hide
    col.hide_render = hide
    for obj in col.objects:
        obj.hide_viewport = hide
        obj.hide_render = hide
    for child in col.children:
        _set_collection_visibility(child, visible)


def _ensure_layer_collection_included(layer_col: Any, target_names: set[str]) -> None:
    if layer_col.collection.name in target_names:
        layer_col.exclude = False
    for ch in layer_col.children:
        _ensure_layer_collection_included(ch, target_names)


def _object_world_bbox(obj: Any) -> tuple[np.ndarray, np.ndarray]:
    mat = np.array(obj.matrix_world, dtype=np.float64)
    corners = np.array([list(c) for c in obj.bound_box], dtype=np.float64)
    w = corners @ mat[:3, :3].T + mat[:3, 3]
    return w.min(axis=0), w.max(axis=0)


def _bbox_intersects_any_collapse(bmin: np.ndarray, bmax: np.ndarray) -> bool:
    """Fast AABB rejection against union of all collapse zones in Blender coordinates."""
    # Quick bounding envelope covering shikhara breaches, mandapa roof, porch, and v704 basement
    if bmax[0] < -9.40 or bmin[0] > 11.40:
        return False
    if bmax[1] < -6.25 or bmin[1] > 4.65:
        return False
    if bmax[2] < 0.12 or bmin[2] > 14.65:
        return False
    # Check specific zone boxes
    boxes = (
        (-9.35, -5.70, -1.35, 1.35, 7.20, 14.55),   # West shikhara slot
        (-3.40, -0.40, -1.45, 1.45, 7.70, 12.85),   # East sukanasa breach
        (-6.30, -3.60, -5.35, -3.20, 6.20, 9.30),   # South lower bhadra
        (-1.00, 11.35, -4.60, 4.60, 3.68, 13.80),   # Mandapa + porch roof/ceilings
        (0.35, 2.15, -6.20, -5.25, 0.14, 2.55),     # South-central v704 basement
    )
    for x0, x1, y0, y1, z0, z1 in boxes:
        if (
            bmax[0] >= x0 and bmin[0] <= x1
            and bmax[1] >= y0 and bmin[1] <= y1
            and bmax[2] >= z0 and bmin[2] <= z1
        ):
            return True
    return False


def _build_mesh_from_arrays(
    name: str,
    pos: np.ndarray,
    idx: np.ndarray,
    uv_per_loop: np.ndarray | None = None,
    smooth: bool = True,
    mat: Any = None,
) -> Any:
    """Create a validated Blender Mesh datablock rapidly from NumPy arrays."""
    me = bpy.data.meshes.new(name)
    nv = int(len(pos))
    nf = int(len(idx))
    if nv == 0 or nf == 0:
        return me

    me.vertices.add(nv)
    me.vertices.foreach_set("co", np.ascontiguousarray(pos, dtype=np.float32).ravel())

    me.loops.add(nf * 3)
    me.loops.foreach_set("vertex_index", np.ascontiguousarray(idx, dtype=np.int32).ravel())

    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(nf, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(nf, smooth, dtype=bool))

    if uv_per_loop is not None and len(uv_per_loop) == nf * 3:
        uv_layer = me.uv_layers.new(name="UVMap")
        uv_layer.data.foreach_set("uv", np.ascontiguousarray(uv_per_loop, dtype=np.float32).ravel())

    if mat is not None:
        me.materials.append(mat)

    me.update(calc_edges=True)
    me.validate(verbose=False)
    return me


def _build_filtered_uniform_mesh(
    src_me: Any,
    name: str,
    orig_co: np.ndarray,
    poly_vi: np.ndarray,
    orig_mat_idx: np.ndarray,
    orig_smooth: np.ndarray,
    uv_arrays: list[tuple[str, np.ndarray]],
    keep_mask: np.ndarray,
) -> Any:
    """Fast vectorized subset builder for pure-tri or pure-quad Blender meshes."""
    k = int(poly_vi.shape[1])
    keep_vi = poly_vi[keep_mask]
    nf = int(len(keep_vi))
    me = bpy.data.meshes.new(name)
    if nf == 0:
        return me

    used_v, inv_v = np.unique(keep_vi.ravel(), return_inverse=True)
    new_co = orig_co[used_v]

    me.vertices.add(len(used_v))
    me.vertices.foreach_set("co", np.ascontiguousarray(new_co, dtype=np.float32).ravel())

    me.loops.add(nf * k)
    me.loops.foreach_set("vertex_index", inv_v.astype(np.int32, copy=False))

    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * k, k, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(nf, k, dtype=np.int32))
    me.polygons.foreach_set("material_index", np.ascontiguousarray(orig_mat_idx[keep_mask], dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ascontiguousarray(orig_smooth[keep_mask], dtype=bool))

    for uv_name, uv_arr in uv_arrays:
        uv_layer = me.uv_layers.new(name=uv_name)
        uv_sub = uv_arr[keep_mask].ravel()
        uv_layer.data.foreach_set("uv", np.ascontiguousarray(uv_sub, dtype=np.float32))

    for m in src_me.materials:
        me.materials.append(m)

    me.update(calc_edges=True)
    me.validate(verbose=False)
    return me


def _split_mesh_bmesh(orig_me: Any, detach_mask: np.ndarray, det_name: str) -> tuple[Any, Any]:
    """Fallback bmesh split for mixed-arity polygon meshes (preserves all UVs/materials)."""
    # Build detached copy
    det_me = orig_me.copy()
    det_me.name = det_name

    # Delete detached faces from orig_me
    bm_keep = bmesh.new()
    bm_keep.from_mesh(orig_me)
    bm_keep.faces.ensure_lookup_table()
    del_keep = [bm_keep.faces[int(i)] for i in np.flatnonzero(detach_mask)]
    if del_keep:
        bmesh.ops.delete(bm_keep, geom=del_keep, context="FACES")
        loose_v = [v for v in bm_keep.verts if not v.link_faces]
        if loose_v:
            bmesh.ops.delete(bm_keep, geom=loose_v, context="VERTS")
    bm_keep.to_mesh(orig_me)
    bm_keep.free()
    orig_me.update(calc_edges=True)

    # Delete kept faces from det_me
    bm_det = bmesh.new()
    bm_det.from_mesh(det_me)
    bm_det.faces.ensure_lookup_table()
    del_det = [bm_det.faces[int(i)] for i in np.flatnonzero(~detach_mask)]
    if del_det:
        bmesh.ops.delete(bm_det, geom=del_det, context="FACES")
        loose_v = [v for v in bm_det.verts if not v.link_faces]
        if loose_v:
            bmesh.ops.delete(bm_det, geom=loose_v, context="VERTS")
    bm_det.to_mesh(det_me)
    bm_det.free()
    det_me.update(calc_edges=True)
    return orig_me, det_me


def _bmesh_add_beveled_box(
    bm: Any,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.018,
    mat_idx: int = 0,
) -> None:
    """Append a beveled rectangular sandstone block directly into a bmesh."""
    sx, sy, sz = max(0.01, size[0]), max(0.01, size[1]), max(0.01, size[2])
    mat_scale = Matrix.Diagonal((sx, sy, sz, 1.0))
    mat_rot = Euler(rot_xyz, "XYZ").to_matrix().to_4x4()
    mat_loc = Matrix.Translation(Vector(center))
    xf = mat_loc @ mat_rot @ mat_scale

    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    verts = ret["verts"]
    cube_faces = list({f for v in verts for f in v.link_faces})
    for f in cube_faces:
        f.material_index = mat_idx
        f.smooth = False
    edges = list({e for v in verts for e in v.link_edges})
    b_amt = min(bevel, min(sx, sy, sz) * 0.18)
    if b_amt > 0.002 and edges:
        b_ret = bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=b_amt,
            offset_type="OFFSET",
            segments=1,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )
        for f in b_ret.get("faces", []):
            if f.is_valid:
                f.material_index = mat_idx
                f.smooth = False
        for v in b_ret.get("verts", []):
            if v.is_valid:
                for f in v.link_faces:
                    if f.is_valid:
                        f.material_index = mat_idx
                        f.smooth = False
    for v in verts:
        if v.is_valid:
            for f in v.link_faces:
                if f.is_valid:
                    f.material_index = mat_idx
                    f.smooth = False


def _bmesh_add_tapered_tube(
    bm: Any,
    pts: list[tuple[float, float, float]],
    radii: list[float],
    segs: int = 7,
    mat_idx: int = 0,
) -> None:
    """Append a continuous organic curved woody root / vine stem along 3D polyline."""
    if len(pts) < 2:
        return
    rings: list[list[Any]] = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i, pt in enumerate(pts):
        p = Vector(pt)
        if i == 0:
            tang = Vector(pts[1]) - p
        elif i == len(pts) - 1:
            tang = p - Vector(pts[i - 1])
        else:
            tang = Vector(pts[i + 1]) - Vector(pts[i - 1])
        if tang.length < 1e-6:
            tang = Vector((0.0, 0.0, -1.0))
        else:
            tang.normalize()
        ref = prev_up if abs(tang.dot(prev_up)) < 0.92 else Vector((1.0, 0.0, 0.0))
        side_a = tang.cross(ref)
        if side_a.length < 1e-6:
            side_a = tang.cross(Vector((0.0, 1.0, 0.0)))
        side_a.normalize()
        side_b = tang.cross(side_a).normalized()
        prev_up = side_b

        r = max(0.008, float(radii[i]))
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            # Subtle organic gnarl modulation
            gnarl = 1.0 + 0.12 * math.sin(ang * 3.0 + i * 1.4)
            v_pos = p + (side_a * math.cos(ang) + side_b * math.sin(ang)) * (r * gnarl)
            ring.append(bm.verts.new(v_pos))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            try:
                f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                f.material_index = mat_idx
                f.smooth = True
            except ValueError:
                pass
    # Cap both ends
    try:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.material_index = mat_idx
    except ValueError:
        pass
    try:
        f1 = bm.faces.new(rings[-1])
        f1.material_index = mat_idx
    except ValueError:
        pass


def _bmesh_add_leaf_card(
    bm: Any,
    uv_layer: Any,
    center: tuple[float, float, float],
    width: float,
    height: float,
    rot_xyz: tuple[float, float, float],
    mat_idx: int = 0,
) -> None:
    """Append a double-curved crossed alpha-cutout vine/foliage leaf card with exact quad4 UVs."""
    mat_rot = Euler(rot_xyz, "XYZ").to_matrix().to_4x4()
    c_vec = Vector(center)
    hw, hh = width * 0.5, height * 0.5
    # Two subtly crossed cards per cluster so foliage reads richly from every viewing angle
    for cross_ang in (0.0, 1.05):
        cr = Matrix.Rotation(cross_ang, 4, "Z")
        xf = Matrix.Translation(c_vec) @ mat_rot @ cr
        corners = [
            Vector((-hw, 0.0, -hh)),
            Vector((hw, 0.0, -hh)),
            Vector((hw, 0.0, hh)),
            Vector((-hw, 0.0, hh)),
        ]
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        verts = [bm.verts.new(xf @ pt) for pt in corners]
        try:
            f = bm.faces.new(verts)
            f.material_index = mat_idx
            f.smooth = True
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv
        except ValueError:
            pass


def _bmesh_add_rock_boulder(
    bm: Any,
    center: tuple[float, float, float],
    scale_xyz: tuple[float, float, float],
    seed: int,
    mat_idx: int = 0,
) -> None:
    """Append an angular stratified sandstone boulder into a bmesh."""
    rng = np.random.default_rng(seed)
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    verts = ret["verts"]
    cx, cy, cz = center
    sx, sy, sz = scale_xyz
    # Random shear/plane directions for angular fractured look
    dirs = rng.normal(size=(5, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True) + 1e-6
    for v in verts:
        p = np.array([v.co.x, v.co.y, v.co.z], dtype=np.float64)
        disp = 1.0
        for di in range(5):
            d = float(np.dot(p, dirs[di]))
            if d > 0.35:
                disp -= 0.22 * (d - 0.35)
        # Subtle horizontal bedding ledges
        disp += 0.06 * math.sin(p[2] * 9.0 + seed * 0.3)
        v.co.x = cx + p[0] * sx * disp
        v.co.y = cy + p[1] * sy * disp
        v.co.z = cz + p[2] * sz * disp
    for v in verts:
        for f in v.link_faces:
            f.material_index = mat_idx
            f.smooth = False


def _create_bmesh_object(
    bm: Any,
    name: str,
    col: Any,
    materials: list[Any],
    stone_id: str,
    zone: str,
    epistemic_class: str,
    era_birth: str,
    era_detach: str = "none",
) -> Any:
    """Finalize a bmesh into a Blender object linked exclusively to `col`."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    me.update(calc_edges=True)
    me.validate(verbose=False)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    bmin, bmax = _object_world_bbox(obj)
    cz = 0.5 * float(bmin[2] + bmax[2])
    _tag_object(obj, stone_id, zone, cz, epistemic_class, era_birth, era_detach)
    return obj


# ---------------------------------------------------------------------------
# Section C: Packed PBR Textures & Unified Multi-Era Sandstone Node Group
# ---------------------------------------------------------------------------

def _load_packed_image(path: Path, colorspace: str = "sRGB", loaded_tracker: dict[str, Any] | None = None) -> Any:
    """Load an image texture once, set colorspace, pack into .blend so reopen has 0 missing images."""
    if not path.exists():
        raise FileNotFoundError(f"Required PBR texture missing: {path}")
    img_name = path.name
    img = bpy.data.images.get(img_name)
    if img is None:
        img = bpy.data.images.load(str(path), check_existing=True)
        img.name = img_name
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    if img.packed_file is None:
        try:
            img.pack()
        except Exception:
            pass
    if loaded_tracker is not None:
        w, h = img.size[0], img.size[1]
        loaded_tracker[img.name] = {
            "path": str(path.relative_to(REPO_ROOT)),
            "size": [int(w), int(h)],
            "rgba8_mb": round((w * h * 4) / (1024.0 * 1024.0), 2),
            "packed": img.packed_file is not None,
        }
    return img


def _mix_rgba(nt: Any, loc: tuple[float, float], blend_type: str = "MIX", clamp_factor: bool = True) -> Any:
    """Create Blender 5.2 ShaderNodeMix configured for RGBA (Factor=0, A=6, B=7, Result=2)."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = blend_type
    n.clamp_factor = clamp_factor
    n.clamp_result = True
    n.location = loc
    return n


def _mix_float(nt: Any, loc: tuple[float, float], clamp_factor: bool = True) -> Any:
    """Create Blender 5.2 ShaderNodeMix configured for FLOAT (Factor=0, A=2, B=3, Result=0)."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "FLOAT"
    n.clamp_factor = clamp_factor
    n.clamp_result = True
    n.location = loc
    return n


def _math(nt: Any, op: str, loc: tuple[float, float], clamp: bool = False) -> Any:
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    n.location = loc
    return n


def _map_range(
    nt: Any,
    loc: tuple[float, float],
    fmin: float,
    fmax: float,
    tmin: float,
    tmax: float,
    clamp: bool = True,
) -> Any:
    n = nt.nodes.new("ShaderNodeMapRange")
    n.clamp = clamp
    n.inputs[1].default_value = fmin
    n.inputs[2].default_value = fmax
    n.inputs[3].default_value = tmin
    n.inputs[4].default_value = tmax
    n.location = loc
    return n


def _vec_math(nt: Any, op: str, loc: tuple[float, float]) -> Any:
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation = op
    n.location = loc
    return n


def _build_or_rebuild_sandstone_node_group(tex_tracker: dict[str, Any]) -> Any:
    """Create the unified GPU-efficient Blender 5.2 Multi-Era PBR Sandstone Node Group.

    Driven atomically by 4 internal Value nodes (`MALADEVI_U_WEATHERING`, `MALADEVI_U_MOSS`,
    `MALADEVI_U_LICHEN`, `MALADEVI_U_WETNESS`) so `set_historical_period()` updates ALL
    sandstone materials across the entire temple in O(1) without rebuilding shaders.
    """
    existing = bpy.data.node_groups.get(NG_SANDSTONE_NAME)
    if existing is not None:
        bpy.data.node_groups.remove(existing, do_unlink=True)

    ng = bpy.data.node_groups.new(NG_SANDSTONE_NAME, "ShaderNodeTree")

    # Group Interface Sockets (Blender 4.0+/5.2 interface API)
    s_tint = ng.interface.new_socket(name="Tint Color", in_out="INPUT", socket_type="NodeSocketColor")
    s_tint.default_value = (1.0, 1.0, 1.0, 1.0)
    s_wb = ng.interface.new_socket(name="Weathering Boost", in_out="INPUT", socket_type="NodeSocketFloat")
    s_wb.default_value = 1.0
    s_mb = ng.interface.new_socket(name="Moss Boost", in_out="INPUT", socket_type="NodeSocketFloat")
    s_mb.default_value = 1.0
    s_ro = ng.interface.new_socket(name="Roughness Offset", in_out="INPUT", socket_type="NodeSocketFloat")
    s_ro.default_value = 0.0

    ng.interface.new_socket(name="Base Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    ng.interface.new_socket(name="Roughness", in_out="OUTPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket(name="Normal", in_out="OUTPUT", socket_type="NodeSocketVector")
    ng.interface.new_socket(name="Coat Weight", in_out="OUTPUT", socket_type="NodeSocketFloat")

    nodes = ng.nodes
    links = ng.links

    g_in = nodes.new("NodeGroupInput")
    g_in.location = (-1600, 0)
    g_out = nodes.new("NodeGroupOutput")
    g_out.location = (1350, 0)

    # 4 Shared Era Control Value Nodes (updated atomically by set_historical_period!)
    val_w = nodes.new("ShaderNodeValue")
    val_w.name = VAL_WEATHERING
    val_w.label = VAL_WEATHERING
    val_w.outputs[0].default_value = 0.0
    val_w.location = (-1600, 380)

    val_m = nodes.new("ShaderNodeValue")
    val_m.name = VAL_MOSS
    val_m.label = VAL_MOSS
    val_m.outputs[0].default_value = 0.0
    val_m.location = (-1600, 260)

    val_l = nodes.new("ShaderNodeValue")
    val_l.name = VAL_LICHEN
    val_l.label = VAL_LICHEN
    val_l.outputs[0].default_value = 0.0
    val_l.location = (-1600, 140)

    val_wet = nodes.new("ShaderNodeValue")
    val_wet.name = VAL_WETNESS
    val_wet.label = VAL_WETNESS
    val_wet.outputs[0].default_value = 0.0
    val_wet.location = (-1600, -180)

    # Load packed survey PBR textures
    img_fresh = _load_packed_image(ARCH_TEX_DIR / "fresh_sandstone_diff.jpg", "sRGB", tex_tracker)
    img_weath = _load_packed_image(ARCH_TEX_DIR / "weathered_sandstone_diff.jpg", "sRGB", tex_tracker)
    img_rough = _load_packed_image(ARCH_TEX_DIR / "weathered_sandstone_rough.jpg", "Non-Color", tex_tracker)
    img_moss = _load_packed_image(ARCH_TEX_DIR / "moss_lichen_patina.jpg", "sRGB", tex_tracker)

    # World Geometry + Object Info Random for per-stone block variation
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-1580, -450)
    obj_info = nodes.new("ShaderNodeObjectInfo")
    obj_info.location = (-1580, -720)

    sep_pos = nodes.new("ShaderNodeSeparateXYZ")
    sep_pos.location = (-1320, -340)
    links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])

    sep_nor = nodes.new("ShaderNodeSeparateXYZ")
    sep_nor.location = (-1320, -520)
    links.new(geom.outputs["Normal"], sep_nor.inputs["Vector"])

    # Per-object subtle position jitter (avoids uniform tiling across repeated blocks)
    rand_vec = nodes.new("ShaderNodeCombineXYZ")
    rand_vec.location = (-1320, -720)
    rand_scale = _math(ng, "MULTIPLY", (-1440, -720))
    rand_scale.inputs[1].default_value = 1.73
    links.new(obj_info.outputs["Random"], rand_scale.inputs[0])
    links.new(rand_scale.outputs[0], rand_vec.inputs["X"])
    links.new(rand_scale.outputs[0], rand_vec.inputs["Y"])
    rand_vec.inputs["Z"].default_value = 0.0

    pos_jit = _vec_math(ng, "ADD", (-1120, -380))
    links.new(geom.outputs["Position"], pos_jit.inputs[0])
    links.new(rand_vec.outputs["Vector"], pos_jit.inputs[1])

    # Triplanar coordinate scales
    coord_stone = _vec_math(ng, "SCALE", (-920, 420))
    coord_stone.inputs["Scale"].default_value = 0.36
    links.new(pos_jit.outputs["Vector"], coord_stone.inputs[0])

    coord_moss = _vec_math(ng, "SCALE", (-920, -140))
    coord_moss.inputs["Scale"].default_value = 0.52
    links.new(pos_jit.outputs["Vector"], coord_moss.inputs[0])

    # Survey Image Textures (World-space Box Triplanar Projection)
    tex_fresh = nodes.new("ShaderNodeTexImage")
    tex_fresh.image = img_fresh
    tex_fresh.projection = "BOX"
    tex_fresh.projection_blend = 0.25
    tex_fresh.location = (-680, 620)
    links.new(coord_stone.outputs["Vector"], tex_fresh.inputs["Vector"])

    tex_weath = nodes.new("ShaderNodeTexImage")
    tex_weath.image = img_weath
    tex_weath.projection = "BOX"
    tex_weath.projection_blend = 0.25
    tex_weath.location = (-680, 320)
    links.new(coord_stone.outputs["Vector"], tex_weath.inputs["Vector"])

    tex_rough = nodes.new("ShaderNodeTexImage")
    tex_rough.image = img_rough
    tex_rough.projection = "BOX"
    tex_rough.projection_blend = 0.25
    tex_rough.location = (-680, -820)
    links.new(coord_stone.outputs["Vector"], tex_rough.inputs["Vector"])

    tex_moss = nodes.new("ShaderNodeTexImage")
    tex_moss.image = img_moss
    tex_moss.projection = "BOX"
    tex_moss.projection_blend = 0.25
    tex_moss.location = (-680, -120)
    links.new(coord_moss.outputs["Vector"], tex_moss.inputs["Vector"])

    # ---- 1. Fresh Sandstone Albedo with Subtle Sedimentary Bedding & Per-Block Variation ----
    # Horizontal sandstone strata bands (stretched along Z)
    strata_map = nodes.new("ShaderNodeMapping")
    strata_map.inputs["Scale"].default_value = (0.55, 0.55, 5.2)
    strata_map.location = (-920, 740)
    links.new(pos_jit.outputs["Vector"], strata_map.inputs["Vector"])

    n_strata = nodes.new("ShaderNodeTexNoise")
    n_strata.inputs["Scale"].default_value = 1.6
    n_strata.inputs["Detail"].default_value = 5.0
    n_strata.inputs["Roughness"].default_value = 0.60
    n_strata.location = (-680, 860)
    links.new(strata_map.outputs["Vector"], n_strata.inputs["Vector"])

    strata_val = _map_range(ng, (-440, 860), 0.28, 0.72, 0.89, 1.07)
    links.new(n_strata.outputs["Fac"], strata_val.inputs["Value"])

    # Per-object Value/Hue variation driven by Object Info -> Random
    obj_val_rng = _map_range(ng, (-440, 680), 0.0, 1.0, 0.92, 1.08)
    links.new(obj_info.outputs["Random"], obj_val_rng.inputs["Value"])
    obj_hue_rng = _map_range(ng, (-440, 520), 0.0, 1.0, 0.493, 0.507)
    links.new(obj_info.outputs["Random"], obj_hue_rng.inputs["Value"])

    hsv_fresh = nodes.new("ShaderNodeHueSaturation")
    hsv_fresh.inputs["Saturation"].default_value = 1.06
    hsv_fresh.location = (-200, 660)
    links.new(obj_hue_rng.outputs["Result"], hsv_fresh.inputs["Hue"])
    links.new(obj_val_rng.outputs["Result"], hsv_fresh.inputs["Value"])
    links.new(tex_fresh.outputs["Color"], hsv_fresh.inputs["Color"])

    fresh_strata_mul = _mix_rgba(ng, (0, 700), blend_type="MULTIPLY")
    fresh_strata_mul.inputs[0].default_value = 0.55
    links.new(hsv_fresh.outputs["Color"], fresh_strata_mul.inputs[6])
    links.new(strata_val.outputs["Result"], fresh_strata_mul.inputs[7])

    fresh_tinted = _mix_rgba(ng, (200, 700), blend_type="MULTIPLY")
    fresh_tinted.inputs[0].default_value = 1.0
    links.new(fresh_strata_mul.outputs[2], fresh_tinted.inputs[6])
    links.new(g_in.outputs["Tint Color"], fresh_tinted.inputs[7])

    # ---- 2. Weathered Sandstone + Vertical Charcoal-Brown Monsoon Rain Streaks ----
    rain_map = nodes.new("ShaderNodeMapping")
    rain_map.inputs["Scale"].default_value = (1.85, 1.85, 0.16)
    rain_map.location = (-920, 140)
    links.new(geom.outputs["Position"], rain_map.inputs["Vector"])

    n_rain = nodes.new("ShaderNodeTexNoise")
    n_rain.inputs["Scale"].default_value = 1.25
    n_rain.inputs["Detail"].default_value = 6.0
    n_rain.inputs["Roughness"].default_value = 0.65
    n_rain.location = (-680, 120)
    links.new(rain_map.outputs["Vector"], n_rain.inputs["Vector"])

    rain_raw = _map_range(ng, (-440, 160), 0.44, 0.72, 0.0, 1.0)
    links.new(n_rain.outputs["Fac"], rain_raw.inputs["Value"])

    # Height modulation (lower plinth Z < 2.2m stays warmer buff; upper walls & shikhara heavier charcoal streaks)
    z_rain_grad = _map_range(ng, (-440, 0), 1.4, 8.2, 0.28, 1.0)
    links.new(sep_pos.outputs["Z"], z_rain_grad.inputs["Value"])

    rain_mask = _math(ng, "MULTIPLY", (-220, 100), clamp=True)
    links.new(rain_raw.outputs["Result"], rain_mask.inputs[0])
    links.new(z_rain_grad.outputs["Result"], rain_mask.inputs[1])

    weath_tinted = _mix_rgba(ng, (-220, 320), blend_type="MULTIPLY")
    weath_tinted.inputs[0].default_value = 0.85
    links.new(tex_weath.outputs["Color"], weath_tinted.inputs[6])
    links.new(g_in.outputs["Tint Color"], weath_tinted.inputs[7])

    # Dark charcoal-brown cyanobacteria streaks on weathered sandstone
    weath_streaked = _mix_rgba(ng, (0, 280), blend_type="MIX")
    weath_streaked.inputs[7].default_value = (0.095, 0.082, 0.076, 1.0)
    rain_str_w = _math(ng, "MULTIPLY", (-60, 100), clamp=True)
    rain_str_w.inputs[1].default_value = 0.72
    links.new(rain_mask.outputs[0], rain_str_w.inputs[0])
    links.new(rain_str_w.outputs[0], weath_streaked.inputs[0])
    links.new(weath_tinted.outputs[2], weath_streaked.inputs[6])

    # Effective weathering factor = clamp(u_weathering * Weathering Boost, 0, 1)
    eff_weath = _math(ng, "MULTIPLY", (200, 440), clamp=True)
    links.new(val_w.outputs[0], eff_weath.inputs[0])
    links.new(g_in.outputs["Weathering Boost"], eff_weath.inputs[1])

    col_base_weath = _mix_rgba(ng, (400, 520), blend_type="MIX")
    links.new(eff_weath.outputs[0], col_base_weath.inputs[0])
    links.new(fresh_tinted.outputs[2], col_base_weath.inputs[6])
    links.new(weath_streaked.outputs[2], col_base_weath.inputs[7])

    # ---- 3. Pale Sage-Grey + Localized Yellow-Orange Crustose Lichen Patches ----
    n_lich = nodes.new("ShaderNodeTexNoise")
    n_lich.inputs["Scale"].default_value = 2.6
    n_lich.inputs["Detail"].default_value = 7.0
    n_lich.inputs["Roughness"].default_value = 0.68
    n_lich.inputs["Distortion"].default_value = 0.35
    n_lich.location = (-440, -240)
    links.new(pos_jit.outputs["Vector"], n_lich.inputs["Vector"])

    lich_sage_raw = _map_range(ng, (-220, -180), 0.54, 0.72, 0.0, 1.0)
    links.new(n_lich.outputs["Fac"], lich_sage_raw.inputs["Value"])

    # Sky/upper exposure bias for lichen
    lich_exp = _map_range(ng, (-220, -340), -0.15, 0.70, 0.25, 1.0)
    links.new(sep_nor.outputs["Z"], lich_exp.inputs["Value"])

    lich_mask = _math(ng, "MULTIPLY", (0, -180), clamp=True)
    links.new(lich_sage_raw.outputs["Result"], lich_mask.inputs[0])
    links.new(lich_exp.outputs["Result"], lich_mask.inputs[1])

    lich_fac = _math(ng, "MULTIPLY", (200, -180), clamp=True)
    links.new(lich_mask.outputs[0], lich_fac.inputs[0])
    lich_u_scale = _math(ng, "MULTIPLY", (20, -340), clamp=True)
    lich_u_scale.inputs[1].default_value = 0.56
    links.new(val_l.outputs[0], lich_u_scale.inputs[0])
    links.new(lich_u_scale.outputs[0], lich_fac.inputs[1])

    # Localized yellow-orange crustose lichen accent spots
    n_lich_gold = nodes.new("ShaderNodeTexNoise")
    n_lich_gold.inputs["Scale"].default_value = 4.4
    n_lich_gold.inputs["Detail"].default_value = 5.0
    n_lich_gold.location = (-440, -440)
    links.new(pos_jit.outputs["Vector"], n_lich_gold.inputs["Vector"])

    gold_spot = _map_range(ng, (-220, -480), 0.64, 0.78, 0.0, 0.65)
    links.new(n_lich_gold.outputs["Fac"], gold_spot.inputs["Value"])

    lich_col = _mix_rgba(ng, (200, -360), blend_type="MIX")
    lich_col.inputs[6].default_value = (0.44, 0.47, 0.37, 1.0)  # Pale jade-sage crustose lichen
    lich_col.inputs[7].default_value = (0.56, 0.41, 0.16, 1.0)  # Localized yellow-orange crustose lichen
    links.new(gold_spot.outputs["Result"], lich_col.inputs[0])

    col_with_lichen = _mix_rgba(ng, (600, 380), blend_type="MIX")
    links.new(lich_fac.outputs[0], col_with_lichen.inputs[0])
    links.new(col_base_weath.outputs[2], col_with_lichen.inputs[6])
    links.new(lich_col.outputs[2], col_with_lichen.inputs[7])

    # ---- 4. Upward-Facing + North-Facing + Ground-Splash Moss Accumulation ----
    moss_up = _map_range(ng, (-920, -520), 0.30, 0.82, 0.0, 1.0)
    links.new(sep_nor.outputs["Z"], moss_up.inputs["Value"])

    moss_north = _map_range(ng, (-920, -680), 0.20, 0.90, 0.0, 0.65)
    links.new(sep_nor.outputs["Y"], moss_north.inputs["Value"])

    moss_base_splash = _map_range(ng, (-920, -840), 0.0, 1.35, 0.42, 0.0)
    links.new(sep_pos.outputs["Z"], moss_base_splash.inputs["Value"])

    moss_dir_a = _math(ng, "MAXIMUM", (-700, -560), clamp=True)
    links.new(moss_up.outputs["Result"], moss_dir_a.inputs[0])
    links.new(moss_north.outputs["Result"], moss_dir_a.inputs[1])

    moss_dir_b = _math(ng, "MAXIMUM", (-520, -620), clamp=True)
    links.new(moss_dir_a.outputs[0], moss_dir_b.inputs[0])
    links.new(moss_base_splash.outputs["Result"], moss_dir_b.inputs[1])

    # Irregular organic moss colony noise
    n_moss = nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.35
    n_moss.inputs["Detail"].default_value = 6.0
    n_moss.inputs["Roughness"].default_value = 0.68
    n_moss.location = (-700, -340)
    links.new(pos_jit.outputs["Vector"], n_moss.inputs["Vector"])

    moss_patch = _map_range(ng, (-500, -340), 0.36, 0.68, 0.15, 1.0)
    links.new(n_moss.outputs["Fac"], moss_patch.inputs["Value"])

    moss_raw_mask = _math(ng, "MULTIPLY", (-300, -580), clamp=True)
    links.new(moss_dir_b.outputs[0], moss_raw_mask.inputs[0])
    links.new(moss_patch.outputs["Result"], moss_raw_mask.inputs[1])

    moss_u_boost = _math(ng, "MULTIPLY", (-100, -620), clamp=True)
    links.new(val_m.outputs[0], moss_u_boost.inputs[0])
    links.new(g_in.outputs["Moss Boost"], moss_u_boost.inputs[1])

    moss_fac = _math(ng, "MULTIPLY", (120, -580), clamp=True)
    links.new(moss_raw_mask.outputs[0], moss_fac.inputs[0])
    links.new(moss_u_boost.outputs[0], moss_fac.inputs[1])

    # Deep natural Vindhyan monsoon olive-moss color modulated by moss_lichen_patina.jpg
    moss_col_dark = _mix_rgba(ng, (380, -140), blend_type="MULTIPLY")
    moss_col_dark.inputs[0].default_value = 0.85
    moss_col_dark.inputs[7].default_value = (0.22, 0.30, 0.12, 1.0)
    links.new(tex_moss.outputs["Color"], moss_col_dark.inputs[6])

    col_with_moss = _mix_rgba(ng, (820, 260), blend_type="MIX")
    links.new(moss_fac.outputs[0], col_with_moss.inputs[0])
    links.new(col_with_lichen.outputs[2], col_with_moss.inputs[6])
    links.new(moss_col_dark.outputs[2], col_with_moss.inputs[7])

    # ---- 5. Cavity Ambient Occlusion Shadow Accent (deepens carved relief recesses cleanly in Eevee) ----
    ao_node = nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = 4
    ao_node.inputs["Distance"].default_value = 0.42
    ao_node.location = (600, 620)

    ao_rem = _map_range(ng, (820, 620), 0.0, 1.0, 0.62, 1.0)
    links.new(ao_node.outputs["AO"], ao_rem.inputs["Value"])

    # Slightly darker grime in crevices when weathered
    ao_fac = _map_range(ng, (820, 440), 0.0, 1.0, 0.45, 0.85)
    links.new(eff_weath.outputs[0], ao_fac.inputs["Value"])

    col_final = _mix_rgba(ng, (1060, 320), blend_type="MULTIPLY")
    links.new(ao_fac.outputs["Result"], col_final.inputs[0])
    links.new(col_with_moss.outputs[2], col_final.inputs[6])
    links.new(ao_rem.outputs["Result"], col_final.inputs[7])

    links.new(col_final.outputs[2], g_out.inputs["Base Color"])

    # ---- 6. Roughness & Monsoon Wetness Coat ----
    rough_rem = _map_range(ng, (-380, -860), 0.0, 1.0, 0.62, 0.94)
    links.new(tex_rough.outputs["Color"], rough_rem.inputs["Value"])

    rough_plus = _math(ng, "ADD", (-140, -860), clamp=True)
    links.new(rough_rem.outputs["Result"], rough_plus.inputs[0])
    links.new(g_in.outputs["Roughness Offset"], rough_plus.inputs[1])

    # Wetness reduces roughness slightly on damp rain streaks
    wet_fac = _math(ng, "MULTIPLY", (120, -860), clamp=True)
    links.new(val_wet.outputs[0], wet_fac.inputs[0])
    links.new(rain_mask.outputs[0], wet_fac.inputs[1])

    rough_wet = _mix_float(ng, (420, -820))
    rough_wet.inputs[3].default_value = 0.38
    links.new(wet_fac.outputs[0], rough_wet.inputs[0])
    links.new(rough_plus.outputs[0], rough_wet.inputs[2])
    links.new(rough_wet.outputs[0], g_out.inputs["Roughness"])

    coat_out = _math(ng, "MULTIPLY", (680, -820), clamp=True)
    coat_out.inputs[1].default_value = 0.30
    links.new(wet_fac.outputs[0], coat_out.inputs[0])
    links.new(coat_out.outputs[0], g_out.inputs["Coat Weight"])

    # ---- 7. Multi-Scale Chisel / Sandstone Grain / Weathered Pit Bump ----
    n_grain = nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = 42.0
    n_grain.inputs["Detail"].default_value = 8.0
    n_grain.inputs["Roughness"].default_value = 0.72
    n_grain.location = (220, -1080)
    links.new(geom.outputs["Position"], n_grain.inputs["Vector"])

    n_pits = nodes.new("ShaderNodeTexNoise")
    n_pits.inputs["Scale"].default_value = 8.5
    n_pits.inputs["Detail"].default_value = 5.0
    n_pits.inputs["Roughness"].default_value = 0.65
    n_pits.location = (220, -1280)
    links.new(pos_jit.outputs["Vector"], n_pits.inputs["Vector"])

    pit_w = _map_range(ng, (460, -1240), 0.0, 1.0, 0.25, 0.68)
    links.new(eff_weath.outputs[0], pit_w.inputs["Value"])

    bump_h = _mix_float(ng, (680, -1120))
    links.new(pit_w.outputs["Result"], bump_h.inputs[0])
    links.new(n_grain.outputs["Fac"], bump_h.inputs[2])
    links.new(n_pits.outputs["Fac"], bump_h.inputs[3])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.012
    bump.location = (960, -1080)
    links.new(bump_h.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], g_out.inputs["Normal"])

    return ng


def _wire_material_to_sandstone_group(
    mat: Any,
    ng: Any,
    tint: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    weathering_boost: float = 1.0,
    moss_boost: float = 1.0,
    roughness_offset: float = 0.0,
) -> Any:
    """Replace `mat`'s shader tree with a clean Principled BSDF driven by NG_Maladevi_MultiEra_Sandstone."""
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.36
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.36

    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree = ng
    grp.location = (-200, 0)
    grp.inputs["Tint Color"].default_value = tint
    grp.inputs["Weathering Boost"].default_value = weathering_boost
    grp.inputs["Moss Boost"].default_value = moss_boost
    grp.inputs["Roughness Offset"].default_value = roughness_offset

    nt.links.new(grp.outputs["Base Color"], bsdf.inputs["Base Color"])
    nt.links.new(grp.outputs["Roughness"], bsdf.inputs["Roughness"])
    nt.links.new(grp.outputs["Normal"], bsdf.inputs["Normal"])
    if "Coat Weight" in bsdf.inputs:
        nt.links.new(grp.outputs["Coat Weight"], bsdf.inputs["Coat Weight"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _get_or_create_material(name: str) -> Any:
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat


def _build_auxiliary_materials(ng_sandstone: Any, tex_tracker: dict[str, Any]) -> dict[str, Any]:
    """Create all auxiliary materials (breach core, v704 infill, cavity, 1935 ashlar, iron, GI, bark, foliage)."""
    mats: dict[str, Any] = {}

    # 1. Core rubble & breach tie-slabs (uses unified multi-era sandstone node group!)
    mats["core_rubble"] = _wire_material_to_sandstone_group(
        _get_or_create_material("MAT_Maladevi_Core_Rubble"),
        ng_sandstone,
        tint=(0.86, 0.78, 0.70, 1.0),
        weathering_boost=1.15,
        moss_boost=1.30,
        roughness_offset=0.05,
    )

    # 2. v704 south-central reddish sandstone infill blocks (DJI_0094 / MG__1953)
    mats["v704_infill"] = _wire_material_to_sandstone_group(
        _get_or_create_material("MAT_Maladevi_V704_Infill"),
        ng_sandstone,
        tint=(0.94, 0.68, 0.56, 1.0),
        weathering_boost=1.05,
        moss_boost=0.85,
        roughness_offset=0.04,
    )

    # 3. Deep recessed shadowed weathered sandstone interior backing (warm dark sandstone #332922, NOT pure black!)
    m_cav = _get_or_create_material("MAT_Maladevi_Dark_Cavity")
    nt = m_cav.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (200, 0)
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-560, 0)
    n_cav = nt.nodes.new("ShaderNodeTexNoise")
    n_cav.inputs["Scale"].default_value = 4.2
    n_cav.inputs["Detail"].default_value = 6.0
    n_cav.inputs["Roughness"].default_value = 0.70
    n_cav.location = (-320, 40)
    nt.links.new(geom.outputs["Position"], n_cav.inputs["Vector"])
    mix_cav = _mix_rgba(nt, (-60, 80), blend_type="MIX")
    mix_cav.inputs[6].default_value = (0.024, 0.017, 0.013, 1.0)  # Deep shaded dry-stone crevice
    mix_cav.inputs[7].default_value = (0.048, 0.034, 0.025, 1.0)  # Warm shadowed sandstone #332922
    nt.links.new(n_cav.outputs["Fac"], mix_cav.inputs[0])
    nt.links.new(mix_cav.outputs[2], bsdf.inputs["Base Color"])
    bump_cav = nt.nodes.new("ShaderNodeBump")
    bump_cav.inputs["Strength"].default_value = 0.28
    bump_cav.inputs["Distance"].default_value = 0.02
    bump_cav.location = (-60, -140)
    nt.links.new(n_cav.outputs["Fac"], bump_cav.inputs["Height"])
    nt.links.new(bump_cav.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["dark_cavity"] = m_cav

    # 4. 1934-36 Gwalior State Ashlar Conservation Piers (packed ashlar_repair_1935.jpg)
    img_1935 = _load_packed_image(ARCH_TEX_DIR / "ashlar_repair_1935.jpg", "sRGB", tex_tracker)
    m_1935 = _get_or_create_material("MAT_Maladevi_Ashlar_1935")
    nt = m_1935.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (480, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    bsdf.inputs["Roughness"].default_value = 0.78
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.30
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-560, 0)
    sc = _vec_math(nt, "SCALE", (-360, 0))
    sc.inputs["Scale"].default_value = 0.55
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img_1935
    tex.projection = "BOX"
    tex.projection_blend = 0.20
    tex.location = (-140, 100)
    nt.links.new(geom.outputs["Position"], sc.inputs[0])
    nt.links.new(sc.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["ashlar_1935"] = m_1935

    # 5. Weathered Iron / Dark Wire Mesh / Solar Pole Steel
    m_iron = _get_or_create_material("MAT_Maladevi_Iron_Steel")
    nt = m_iron.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.085, 0.088, 0.092, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.52
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["iron_steel"] = m_iron

    # 6. Off-White Painted Steel Grille & ASI Guard Booth Walls
    m_gi = _get_or_create_material("MAT_Maladevi_GI_OffWhite")
    nt = m_gi.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.77, 0.74, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.46
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["gi_offwhite"] = m_gi

    # 7. ASI Royal-Blue Enamel Plaque & Guard Kiosk Roof Trim
    m_blue = _get_or_create_material("MAT_Maladevi_ASI_Blue_Plaque")
    nt = m_blue.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.145, 0.42, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.36
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["asi_blue"] = m_blue

    # 8. Vindhyan Bark & Ficus Roots (packed bark-vindhyan-albedo-1k.jpg BOX triplanar + albedo-derived bark bump)
    img_bark_col = _load_packed_image(ENV_TEX_DIR / "bark-vindhyan-albedo-1k.jpg", "sRGB", tex_tracker)
    m_bark = _get_or_create_material("MAT_Maladevi_Bark_Vindhyan")
    nt = m_bark.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (560, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (240, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-680, 0)
    sc = _vec_math(nt, "SCALE", (-480, 0))
    sc.inputs["Scale"].default_value = 0.90
    nt.links.new(geom.outputs["Position"], sc.inputs[0])

    t_bc = nt.nodes.new("ShaderNodeTexImage")
    t_bc.image = img_bark_col
    t_bc.projection = "BOX"
    t_bc.projection_blend = 0.25
    t_bc.location = (-240, 180)
    nt.links.new(sc.outputs["Vector"], t_bc.inputs["Vector"])

    # Per-tree subtle bark darkness variation
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    oi.location = (-480, 340)
    mr_bv = _map_range(nt, (-240, 340), 0.0, 1.0, 0.72, 1.06)
    nt.links.new(oi.outputs["Random"], mr_bv.inputs["Value"])
    hsv_b = nt.nodes.new("ShaderNodeHueSaturation")
    hsv_b.location = (20, 200)
    nt.links.new(mr_bv.outputs["Result"], hsv_b.inputs["Value"])
    nt.links.new(t_bc.outputs["Color"], hsv_b.inputs["Color"])
    nt.links.new(hsv_b.outputs["Color"], bsdf.inputs["Base Color"])

    bump_b = nt.nodes.new("ShaderNodeBump")
    bump_b.inputs["Strength"].default_value = 0.34
    bump_b.inputs["Distance"].default_value = 0.015
    bump_b.location = (20, -140)
    nt.links.new(t_bc.outputs["Color"], bump_b.inputs["Height"])
    nt.links.new(bump_b.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["bark"] = m_bark

    # 9. Species-Specific RGBA Alpha-Cutout Foliage Materials (Eevee 5.2 Clean Clip Cutout)
    foliage_specs = {
        "neem_banyan": ("foliage-neem-banyan-albedo.png", (0.76, 0.84, 0.68, 1.0), 0.36),
        "palash_dhak": ("foliage-palash-dhak-albedo.png", (0.82, 0.86, 0.68, 1.0), 0.36),
        "teak_acacia": ("foliage-teak-acacia-albedo.png", (0.80, 0.84, 0.66, 1.0), 0.36),
        "scrub": ("foliage-scrub-albedo.png", (0.74, 0.82, 0.64, 1.0), 0.35),
        "grass": ("foliage-grass-tuft-albedo.png", (0.76, 0.85, 0.62, 1.0), 0.34),
        "vine": ("foliage-vine-creeper-albedo.png", (0.70, 0.82, 0.58, 1.0), 0.34),
    }
    for sp_key, (fname, tint_rgba, cutoff) in foliage_specs.items():
        img_f = _load_packed_image(ENV_TEX_DIR / fname, "sRGB", tex_tracker)
        m_f = _get_or_create_material(f"MAT_Maladevi_Foliage_{sp_key}")
        if hasattr(m_f, "surface_render_method"):
            m_f.surface_render_method = "DITHERED"
        m_f.use_backface_culling = False

        nt = m_f.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (640, 0)

        uv = nt.nodes.new("ShaderNodeTexCoord")
        uv.location = (-720, 0)

        t_f = nt.nodes.new("ShaderNodeTexImage")
        t_f.image = img_f
        t_f.extension = "CLIP"
        t_f.location = (-460, 80)
        nt.links.new(uv.outputs["UV"], t_f.inputs["Vector"])

        # Per-instance subtle botanical color variation
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        oi.location = (-460, 320)
        h_rng = _map_range(nt, (-220, 380), 0.0, 1.0, 0.475, 0.525)
        v_rng = _map_range(nt, (-220, 220), 0.0, 1.0, 0.74, 1.12)
        nt.links.new(oi.outputs["Random"], h_rng.inputs["Value"])
        nt.links.new(oi.outputs["Random"], v_rng.inputs["Value"])

        tint_mul = _mix_rgba(nt, (-180, 40), blend_type="MULTIPLY")
        tint_mul.inputs[0].default_value = 1.0
        tint_mul.inputs[7].default_value = tint_rgba
        nt.links.new(t_f.outputs["Color"], tint_mul.inputs[6])

        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.94
        hsv.location = (20, 140)
        nt.links.new(h_rng.outputs["Result"], hsv.inputs["Hue"])
        nt.links.new(v_rng.outputs["Result"], hsv.inputs["Value"])
        nt.links.new(tint_mul.outputs[2], hsv.inputs["Color"])

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (220, 140)
        bsdf.inputs["Roughness"].default_value = 0.56
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.16
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        transp.location = (220, -140)

        gt = _math(nt, "GREATER_THAN", (20, -160))
        gt.inputs[1].default_value = cutoff
        nt.links.new(t_f.outputs["Alpha"], gt.inputs[0])

        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        mix_sh.location = (460, 0)
        nt.links.new(gt.outputs[0], mix_sh.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
        nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
        nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
        mats[f"foliage_{sp_key}"] = m_f

    # 10. Solid 3D Leaf-Spray Material (for non-UV diamond leaf geometry in deter-jungle-overgrowth-foliage.mxr.gz)
    m_spray = _get_or_create_material("MAT_Maladevi_Solid_Leaf_Spray")
    nt = m_spray.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (480, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    bsdf.inputs["Roughness"].default_value = 0.55
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.18
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-520, 0)
    n_sp = nt.nodes.new("ShaderNodeTexNoise")
    n_sp.inputs["Scale"].default_value = 3.2
    n_sp.inputs["Detail"].default_value = 5.0
    n_sp.location = (-300, 0)
    nt.links.new(geom.outputs["Position"], n_sp.inputs["Vector"])
    mix_sp = _mix_rgba(nt, (-60, 40), blend_type="MIX")
    mix_sp.inputs[6].default_value = (0.065, 0.145, 0.042, 1.0)
    mix_sp.inputs[7].default_value = (0.155, 0.255, 0.072, 1.0)
    nt.links.new(n_sp.outputs["Fac"], mix_sp.inputs[0])
    nt.links.new(mix_sp.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["solid_leaf_spray"] = m_spray

    return mats


def _upgrade_temple_sandstone_materials(ng_sandstone: Any) -> list[str]:
    """Upgrade all temple sandstone, moulding, plinth, bastion, parapet & joint materials to NG_Maladevi_MultiEra_Sandstone."""
    upgraded: list[str] = []
    exclude_tokens = (
        "1935", "1934", "ashlar_repair", "gi_", "iron", "steel", "grille",
        "booth", "kiosk", "plaque", "blue", "rock", "cliff", "bedrock",
        "soil", "gravel", "terrain", "bark", "leaf", "woodland", "foliage",
        "cavity", "metal", "pipe", "rail", "mat_maladevi_",
    )
    include_tokens = (
        "sandstone", "moulding", "recessed stone joints", "plinth", "bastion",
        "parapet", "courtyard", "terrace", "paving", "stair", "step", "ashlar",
        "stone", "img173", "carving", "temple",
    )

    for mat in bpy.data.materials:
        lname = mat.name.lower()
        if any(tok in lname for tok in exclude_tokens):
            continue
        if not any(tok in lname for tok in include_tokens):
            continue

        # Subtle per-material tint/boost tuning while sharing the exact 4 global era Value nodes
        if "recessed stone joints" in lname:
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(0.46, 0.41, 0.37, 1.0),
                weathering_boost=1.15,
                moss_boost=1.35,
                roughness_offset=0.08,
            )
        elif "lighter sandstone" in lname or "moulding" in lname:
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(1.06, 1.03, 0.99, 1.0),
                weathering_boost=0.92,
                moss_boost=0.88,
                roughness_offset=-0.02,
            )
        elif "bastion" in lname or "retaining" in lname or "parapet" in lname:
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(0.90, 0.85, 0.79, 1.0),
                weathering_boost=1.10,
                moss_boost=1.22,
                roughness_offset=0.04,
            )
        elif "paving" in lname or "courtyard" in lname or "terrace" in lname or "img173" in lname:
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(0.93, 0.87, 0.80, 1.0),
                weathering_boost=1.02,
                moss_boost=1.12,
                roughness_offset=0.03,
            )
        elif "step" in lname or "stair" in lname:
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(0.95, 0.86, 0.77, 1.0),
                weathering_boost=0.96,
                moss_boost=1.05,
                roughness_offset=0.02,
            )
        else:
            # Primary temple sandstone (Rev36 Fresh hand-worked buff sandstone & clay variants)
            _wire_material_to_sandstone_group(
                mat, ng_sandstone,
                tint=(1.0, 0.97, 0.93, 1.0),
                weathering_boost=1.0,
                moss_boost=1.0,
                roughness_offset=0.0,
            )
        upgraded.append(mat.name)

    return upgraded


# ---------------------------------------------------------------------------
# Section A: Documented Structural Collapse Partitioning & Solid Breach Cores
# ---------------------------------------------------------------------------

def _partition_documented_collapse_volumes(
    col_complete: Any,
    evaluator: CollapseVolumeEvaluator,
) -> dict[str, Any]:
    """Partition v57 temple meshes intersecting the 5 documented collapse volumes.

    - Intact portions wholly inside collapse volumes move directly to `10_ERA_COMPLETE_ONLY`.
    - Spanning meshes are split cleanly (vectorized NumPy for uniform tri/quad meshes, bmesh for mixed)
      preserving vertices/UVs/materials outside the collapse mask; detached parts move to `10_ERA_COMPLETE_ONLY`
      while surviving core geometry stays permanently in its original collection.
    """
    t0 = time.perf_counter()
    skip_collections = set(ERA_COLLECTIONS) | {
        COL_MIRRORED_NORTH,
        "04_ESTIMATED_ROCK_AND_SITE",
        "05_ESTIMATED_VEGETATION",
        "06_ROCK33_PROVISIONAL_PLAN_PARTITION",
        "06_REV51_PROVISIONAL_PHOTO_COURTYARD",
    }

    # Explicit whole-object moves to 10_ERA_COMPLETE_ONLY (restored roof sculptures, upper porch tiers,
    # soffit plugs above open holes, and south-central v704 outer carved basement veneer)
    whole_move_exact_or_prefix = (
        "Rev28 Hall restored ridge cap",
        "Rev28 Antarala restored ridge cap",
        "Rev28 Porch tier 01 recessed diamond backing",
        "Rev28 Porch tier 01 upper fillet",
        "Rev28 Porch tier 01 diamond relief",
        "Rev28 Porch tier 02",
        "Rev28 Porch tier 03",
        "Rev28 Porch restored ridge cap",
        "Rev28 hall image projection",
        "Rev32 Upper cap completion",
        "Roof Chakreshvari group",
        "Roof seated Jina",
        "Roof Ambika study",
        "Ambika child",
        "Roof trinity niche architectural surround",
        "Central hall soffit backing",
        "Basement niche v704 -1",
        "Basement niche pediment — south central three tiers",
        "Rev34 Hall tier 04",
        "Rev34 Hall tier 05",
        "Rev34 Hall tier 06",
        "Rev34 Antarala tier 04",
        "Rev34 Antarala tier 05",
        "Rev34 Antarala tier 06",
        "Rev34 Hall 05",
        "Rev34 Hall 06",
        "Rev34 Antarala 05",
        "Rev34 Antarala 06",
    )

    moved_whole_count = 0
    moved_whole_tris = 0
    split_count = 0
    split_detached_polys = 0
    split_surviving_polys = 0
    split_names: list[str] = []

    candidates = [
        o for o in list(bpy.data.objects)
        if o.type == "MESH"
        and not o.hide_viewport
        and not o.hide_render
        and not any(c.name in skip_collections for c in o.users_collection)
    ]

    for obj in candidates:
        name = obj.name
        # 1. Explicit whole-object detach list (works cleanly even on objects with BOOLEAN/BEVEL modifiers!)
        if any(name == p or name.startswith(p) for p in whole_move_exact_or_prefix):
            n_polys = len(obj.data.polygons)
            _move_object_exclusively_to_collection(obj, col_complete)
            bmin, bmax = _object_world_bbox(obj)
            _tag_object(
                obj,
                stone_id=f"detach_{name[:36]}",
                zone="complete_only_intact_element",
                course_z=0.5 * float(bmin[2] + bmax[2]),
                epistemic_class="reconstructed",
                era_birth="c900",
                era_detach="pre_1871",
            )
            moved_whole_count += 1
            moved_whole_tris += n_polys
            continue

        # 2. Fast world AABB rejection
        bmin, bmax = _object_world_bbox(obj)
        if not _bbox_intersects_any_collapse(bmin, bmax):
            continue

        # 3. Fast object-level centroid move for small instanced Rev34 roof flowers/lozenges
        #    (IMPORTANT: exclude spanning `Rev34 * tier *` slabs so they get baked, plane-bisected & split around Holes #1 & #2!)
        is_rev34_tier_slab = name.startswith("Rev34 ") and (" tier " in name.lower())
        if name.startswith("Rev34 ") and not is_rev34_tier_slab:
            cent_b = np.array([[0.5 * (bmin[0] + bmax[0]), 0.5 * (bmin[1] + bmax[1]), 0.5 * (bmin[2] + bmax[2])]], dtype=np.float32)
            # Also check top Z of the small flower/lozenge so nothing hangs above the broken rim
            top_b = np.array([[cent_b[0, 0], cent_b[0, 1], float(bmax[2])]], dtype=np.float32)
            if bool(evaluator.evaluate_blender_points(cent_b)[0]) or bool(evaluator.evaluate_blender_points(top_b)[0]):
                _move_object_exclusively_to_collection(obj, col_complete)
                _tag_object(
                    obj,
                    stone_id=f"detach_{name[:36]}",
                    zone="mandapa_upper_phamsana",
                    course_z=float(cent_b[0, 2]),
                    epistemic_class="reconstructed",
                    era_birth="c900",
                    era_detach="pre_1871",
                )
                moved_whole_count += 1
                moved_whole_tris += len(obj.data.polygons)
            continue

        # 4. Determine whether this spanning mesh is in our surgical split scope
        is_porch_ceiling = name in (
            "Restored porch quatrefoil lotus ceiling",
            "Restored porch quatrefoil lotus ceiling stone soffit backing",
        )
        is_v704_base = name in (
            "UNCERTAIN opening face clipped base",
            "Temple plinth and original footprint",
            "Rev44 niche-cut Perimeter wall — traced projections and recesses",
            "Rev44 niche-cut Jointed exterior sandstone courses",
        )
        is_roof_or_tower = (
            name.startswith("Rev25 ")
            or name.startswith("Rev27 ")
            or is_rev34_tier_slab
            or name in (
                "Hall central octagonal circular lotus ceiling",
                "Rear flat coffered ceiling — figures unresolved",
                "Restored front hall quatrefoil ceiling",
            )
            or is_porch_ceiling
            or is_v704_base
        )
        if not is_roof_or_tower:
            continue

        # Bake active modifiers (e.g. BOOLEAN recess cutters on Rev34 Hall/Antarala tier 01..03) cleanly via depsgraph
        # before plane-bisection & face splitting so surviving/detached pieces preserve exact carved profiles!
        if len(obj.modifiers) > 0:
            depsgraph = bpy.context.evaluated_depsgraph_get()
            ev_obj = obj.evaluated_get(depsgraph)
            baked_me = bpy.data.meshes.new_from_object(ev_obj, preserve_all_data_layers=True, depsgraph=depsgraph)
            baked_me.name = f"{obj.name}_Baked"
            old_me = obj.data
            obj.modifiers.clear()
            obj.data = baked_me
            if old_me.users == 0:
                bpy.data.meshes.remove(old_me)

        me = obj.data
        n_polys = len(me.polygons)
        if n_polys == 0:
            continue

        # Knife-bisect horizontal roof/soffit slabs (including Boolean N-gons on Rev34 Hall/Antarala tier 01-03!)
        # along exact Hole #1, Hole #2, and porch ceiling opening planes so openings cut cleanly with ZERO capping faces!
        if name == "Restored porch quatrefoil lotus ceiling stone soffit backing" or is_rev34_tier_slab:
            if me.users > 1:
                me = me.copy()
                obj.data = me
            bm_cut = bmesh.new()
            bm_cut.from_mesh(me)
            mat_w_m = obj.matrix_world.copy()
            mat_inv_m = mat_w_m.inverted()
            # Transform into world space temporarily for exact axis-aligned plane bisection
            bmesh.ops.transform(bm_cut, matrix=mat_w_m, verts=bm_cut.verts)
            if is_rev34_tier_slab:
                cut_xs = (-2.20, -1.40, -0.55, 0.00, 0.24, 0.89, 1.40, 1.90, 2.00, 2.80, 3.60, 4.40, 5.20, 6.20)
                cut_ys = (-3.20, -2.40, -1.70, -1.50, -0.75, 0.00, 0.75, 1.50, 1.70, 2.40, 3.20)
            else:
                cut_xs = tuple(round(8.60 + i * 0.22, 3) for i in range(10))
                cut_ys = tuple(round(-1.20 + i * 0.24, 3) for i in range(11))
            for cx in cut_xs:
                geom_all = list(bm_cut.verts) + list(bm_cut.edges) + list(bm_cut.faces)
                bmesh.ops.bisect_plane(
                    bm_cut, geom=geom_all, plane_co=(cx, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0),
                    clear_inner=False, clear_outer=False,
                )
            for cy in cut_ys:
                geom_all = list(bm_cut.verts) + list(bm_cut.edges) + list(bm_cut.faces)
                bmesh.ops.bisect_plane(
                    bm_cut, geom=geom_all, plane_co=(0.0, cy, 0.0), plane_no=(0.0, 1.0, 0.0),
                    clear_inner=False, clear_outer=False,
                )
            bmesh.ops.triangulate(bm_cut, faces=list(bm_cut.faces))
            bmesh.ops.transform(bm_cut, matrix=mat_inv_m, verts=bm_cut.verts)
            bm_cut.to_mesh(me)
            bm_cut.free()
            me.update(calc_edges=True)
            me.validate(verbose=False)
            n_polys = len(me.polygons)

        # Evaluate world-space polygon centers in vectorized NumPy
        centers_local = np.empty(n_polys * 3, dtype=np.float32)
        me.polygons.foreach_get("center", centers_local)
        centers_local = centers_local.reshape(n_polys, 3)

        mat_w = np.array(obj.matrix_world, dtype=np.float64)
        rot_t = mat_w[:3, :3].T.astype(np.float32)
        trans = mat_w[:3, 3].astype(np.float32)
        centers_world = centers_local @ rot_t + trans

        detach_mask = evaluator.evaluate_blender_points(
            centers_world,
            include_porch_ceiling_hole=is_porch_ceiling,
            include_v704_veneer=is_v704_base,
        )
        n_det = int(np.count_nonzero(detach_mask))
        if n_det == 0:
            continue

        if n_det == n_polys:
            _move_object_exclusively_to_collection(obj, col_complete)
            _tag_object(
                obj,
                stone_id=f"detach_{name[:36]}",
                zone="complete_only_intact_element",
                course_z=0.5 * float(bmin[2] + bmax[2]),
                epistemic_class="reconstructed",
                era_birth="c900",
                era_detach="pre_1871",
            )
            moved_whole_count += 1
            moved_whole_tris += n_polys
            continue

        # Partial surgical split: preserve single-user datablock
        if me.users > 1:
            me = me.copy()
            obj.data = me

        keep_mask = ~detach_mask
        loop_totals = np.empty(n_polys, dtype=np.int32)
        me.polygons.foreach_get("loop_total", loop_totals)
        k0 = int(loop_totals[0])
        is_uniform = bool(np.all(loop_totals == k0)) and k0 in (3, 4)

        det_name = f"M02_Detach_{name}"
        if is_uniform:
            nv = len(me.vertices)
            orig_co = np.empty(nv * 3, dtype=np.float32)
            me.vertices.foreach_get("co", orig_co)
            orig_co = orig_co.reshape(nv, 3)

            loop_vi = np.empty(n_polys * k0, dtype=np.int32)
            me.loops.foreach_get("vertex_index", loop_vi)
            poly_vi = loop_vi.reshape(n_polys, k0)

            orig_mat_idx = np.empty(n_polys, dtype=np.int32)
            me.polygons.foreach_get("material_index", orig_mat_idx)
            orig_smooth = np.empty(n_polys, dtype=bool)
            me.polygons.foreach_get("use_smooth", orig_smooth)

            uv_arrays: list[tuple[str, np.ndarray]] = []
            for uvl in me.uv_layers:
                u = np.empty(n_polys * k0 * 2, dtype=np.float32)
                uvl.data.foreach_get("uv", u)
                uv_arrays.append((uvl.name, u.reshape(n_polys, k0 * 2)))

            kept_me = _build_filtered_uniform_mesh(
                me, f"{me.name}_Surv", orig_co, poly_vi, orig_mat_idx, orig_smooth, uv_arrays, keep_mask
            )
            det_me = _build_filtered_uniform_mesh(
                me, f"{det_name}_Mesh", orig_co, poly_vi, orig_mat_idx, orig_smooth, uv_arrays, detach_mask
            )
            old_me = me
            obj.data = kept_me
            if old_me.users == 0:
                bpy.data.meshes.remove(old_me)
        else:
            _, det_me = _split_mesh_bmesh(me, detach_mask, f"{det_name}_Mesh")

        det_obj = bpy.data.objects.new(det_name, det_me)
        det_obj.matrix_world = obj.matrix_world.copy()
        col_complete.objects.link(det_obj)
        _tag_object(
            det_obj,
            stone_id=f"detach_{name[:34]}",
            zone="complete_only_detached_shell",
            course_z=float(centers_world[detach_mask, 2].mean()),
            epistemic_class="reconstructed",
            era_birth="c900",
            era_detach="pre_1871",
        )
        split_count += 1
        split_detached_polys += n_det
        split_surviving_polys += (n_polys - n_det)
        split_names.append(f"{name} (-{n_det:,}/+{n_polys - n_det:,})")

    return {
        "moved_whole_objects": moved_whole_count,
        "moved_whole_polys": moved_whole_tris,
        "split_objects": split_count,
        "split_detached_polys": split_detached_polys,
        "split_surviving_polys": split_surviving_polys,
        "split_details": split_names,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }


def _import_mxr_component(
    path: Path,
    obj_name: str,
    col: Any,
    mat: Any,
    stone_id: str,
    zone: str,
    epistemic_class: str,
    era_birth: str,
    era_detach: str = "none",
    smooth: bool = False,
) -> tuple[Any, int]:
    """Import a timeline-v2 .mxr.gz component converted to Blender coordinates."""
    pos, _, idx = load_mxr_gz(path)
    me = _build_mesh_from_arrays(f"{obj_name}_Mesh", pos, idx, uv_per_loop=None, smooth=smooth, mat=mat)
    obj = bpy.data.objects.new(obj_name, me)
    col.objects.link(obj)
    cz = float(pos[:, 2].mean()) if len(pos) > 0 else 0.0
    _tag_object(obj, stone_id, zone, cz, epistemic_class, era_birth, era_detach)
    return obj, int(len(idx))


def _build_solid_damage_cores(
    col_damage: Any,
    mats: dict[str, Any],
    evaluator: CollapseVolumeEvaluator,
) -> dict[str, Any]:
    """Build solid dry-laid inner masonry tie-slabs, v704 reddish infill, and tilted collapsed roof cores.

    Placed in `11_12_DAMAGE_CORE_EXPOSED` (visible in BOTH `jungle_destroyed` and `current_2026`, hidden in `complete`).
    Guarantees ZERO hollow single-sided gaps or sky slits across every exposed breach pocket.
    """
    rng = np.random.default_rng(20260829)
    objs_created = 0
    total_tris = 0

    # 1. Import survey-calibrated tumbled lintels, slumped vestibule slabs & ragged porch courses
    #    (Skip flat surface `deter-shikhara-breach-cavities.mxr.gz` box; replaced below with recessed warm shadowed stone + stepped dry-stone tie-slabs!)
    for fname, oname, mkey, zone in [
        ("deter-slumped-lintels-breaches.mxr.gz", "M02_Core_Tumbled_Lintels_Porch_Rubble", "core_rubble", "mandapa_porch_breaches"),
    ]:
        fpath = ARCH_COMP_DIR / fname
        if fpath.exists():
            _, nt = _import_mxr_component(
                fpath, oname, col_damage, mats[mkey],
                stone_id=oname.lower(), zone=zone,
                epistemic_class="photo_derived", era_birth="pre_1871",
            )
            objs_created += 1
            total_tris += nt

    # 2. Solid West, East & South Shikhara Breach Dry-Laid Inner Sandstone Core Tie-Slabs + Recessed Shadowed Sandstone Backing
    bm_core = bmesh.new()
    bm_cav = bmesh.new()

    # 2A. WEST BHADRA VERTICAL SLOT (DJI_0005/0010, IMG-188):
    # Three.js west_breach = [-9.15, 7.35, -0.95, -7.25, 14.35, 1.15] -> Blender Y_mid = -0.10
    wb_z0, wb_z1 = evaluator.west_breach[1], evaluator.west_breach[4]
    y_mid_w = -0.5 * (evaluator.west_breach[2] + evaluator.west_breach[5])
    # Solid recessed shadowed-sandstone backing deep behind the dry-laid core courses (zero sky bleed!)
    for k in range(14):
        t0 = k / 14.0
        zk = wb_z0 + (t0 + 0.5 / 14.0) * (wb_z1 - wb_z0)
        x_outer = -8.85 + t0 * 2.55
        w_y = (2.10 * (1.0 - t0) + 1.10 * t0) * 0.94
        _bmesh_add_beveled_box(
            bm_cav,
            (x_outer + 1.32, y_mid_w, zk),
            (0.45, w_y, (wb_z1 - wb_z0) / 13.0),
            bevel=0.0,
        )

    # 26 horizontal courses of rough-hewn staggered dry-laid inner sandstone tie-slabs
    n_wb = 26
    dz_wb = (wb_z1 - wb_z0) / n_wb
    for c_idx in range(n_wb):
        t = (c_idx + 0.5) / n_wb
        zc = wb_z0 + (c_idx + 0.5) * dz_wb
        x_outer = -8.82 + t * 2.52
        y_span = 2.04 * (1.0 - t) + 1.04 * t
        n_blk = 3 if y_span > 1.45 else 2
        for b_idx in range(n_blk):
            by0 = y_mid_w - y_span * 0.5 + (b_idx / n_blk) * y_span
            bw = y_span / n_blk
            by = by0 + bw * 0.5 + float(rng.uniform(-0.03, 0.03))
            recess = float(rng.uniform(0.32, 0.72))
            bx = x_outer + recess + 0.34
            bh = dz_wb * float(rng.uniform(0.84, 0.98))
            _bmesh_add_beveled_box(
                bm_core,
                (bx, by, zc),
                (float(rng.uniform(0.65, 0.95)), bw * float(rng.uniform(0.88, 0.99)), bh),
                rot_xyz=(
                    float(rng.uniform(-0.04, 0.04)),
                    float(rng.uniform(-0.05, 0.05)),
                    float(rng.uniform(-0.06, 0.06)),
                ),
                bevel=0.020,
            )

    # 2B. EAST SUKANASA CHAMBER BREACH: RECESSED SHADOWED STONE BACK + STEPPED HORIZONTAL CORE TIE-SLABS (DJI_0268, MG__1905)
    eb_z0, eb_z1 = evaluator.east_breach[1], evaluator.east_breach[4]
    y_mid_e = -0.5 * (evaluator.east_breach[2] + evaluator.east_breach[5])
    n_eb = 12
    dz_eb = (eb_z1 - eb_z0) / n_eb
    for k in range(n_eb):
        t = (k + 0.5) / n_eb
        zk = eb_z0 + t * (eb_z1 - eb_z0)
        x_east = -1.00 - t * 1.48
        w_y = 2.25 * (1.0 - 0.50 * t)
        # Deeply recessed warm-shadowed sandstone rear chamber wall (~0.55m deeper inward so no flat black square!)
        _bmesh_add_beveled_box(
            bm_cav,
            (x_east - 1.88, y_mid_e, zk),
            (0.65, w_y * 0.92, dz_eb * 1.08),
            bevel=0.0,
        )
        # Solid corbelled dry-stone cheek courses on North & South rims of breach
        for sgn in (-1.0, 1.0):
            _bmesh_add_beveled_box(
                bm_core,
                (x_east - 0.30, y_mid_e + sgn * (w_y * 0.48), zk),
                (0.88, 0.64, dz_eb * 0.92),
                rot_xyz=(0.0, float(rng.uniform(-0.04, 0.04)), float(rng.uniform(-0.05, 0.05))),
                bevel=0.022,
            )
        # Stepped rough-hewn horizontal core tie-slabs recessed inside the chamber throat (reads as authentic dry-laid stone!)
        n_tie = 2 if w_y > 1.35 else 1
        for bi in range(n_tie):
            ty_off = (bi - 0.5 * (n_tie - 1)) * (w_y * 0.42) + float(rng.uniform(-0.05, 0.05))
            # Leave authentic irregular recessed step depth (0.72..1.25m behind outer face)
            recess_e = float(rng.uniform(0.72, 1.28))
            _bmesh_add_beveled_box(
                bm_core,
                (x_east - recess_e, y_mid_e + ty_off, zk),
                (float(rng.uniform(0.55, 0.85)), (w_y * 0.72) / n_tie, dz_eb * float(rng.uniform(0.74, 0.90))),
                rot_xyz=(float(rng.uniform(-0.03, 0.03)), float(rng.uniform(-0.05, 0.05)), float(rng.uniform(-0.04, 0.04))),
                bevel=0.020,
            )

    # 2C. SOUTH LOWER BHADRA STEPPED TRIANGULAR CORE ABOVE v430 (DJI_0055-0068, IMG-117)
    x_mid_s = 0.5 * (evaluator.south_breach[0] + evaluator.south_breach[3])
    # Recessed warm-shadowed stone backing pushed deeper inward (Y=-3.18) behind stepped core courses
    _bmesh_add_beveled_box(bm_cav, (x_mid_s, -3.18, 7.55), (2.15, 0.55, 2.55), bevel=0.0)
    for lv_z, span_x, y_out in [
        (6.42, 2.30, -4.76),
        (7.12, 1.90, -4.54),
        (7.82, 1.46, -4.32),
        (8.48, 1.00, -4.10),
    ]:
        _bmesh_add_beveled_box(bm_core, (x_mid_s, y_out, lv_z), (span_x, 0.74, 0.26), bevel=0.020)
        # Rough-hewn stepped inner core backing blocks sitting recessed behind each lintel shelf
        for bi in (-1, 0, 1):
            bx_s = x_mid_s + bi * (span_x * 0.28)
            if abs(bx_s - x_mid_s) < span_x * 0.44:
                _bmesh_add_beveled_box(
                    bm_core,
                    (bx_s, y_out + 0.58 + float(rng.uniform(-0.08, 0.14)), lv_z + 0.34),
                    (span_x * 0.30, 0.62, 0.42),
                    rot_xyz=(float(rng.uniform(-0.03, 0.03)), float(rng.uniform(-0.04, 0.04)), float(rng.uniform(-0.04, 0.04))),
                    bevel=0.018,
                )
        for sgn in (-1.0, 1.0):
            _bmesh_add_beveled_box(
                bm_core,
                (x_mid_s + sgn * (span_x * 0.45), y_out + 0.08, lv_z + 0.34),
                (0.48, 0.68, 0.44),
                bevel=0.018,
            )
    _bmesh_add_beveled_box(
        bm_core, (x_mid_s + 0.04, -3.96, 8.88), (0.68, 0.58, 0.46), rot_xyz=(0.12, 0.42, 0.16), bevel=0.022
    )

    # 2D. COLLAPSED MANDAPA ROOF RIM & CHAOTIC TILTED SLABS AROUND HOLE #1 & HOLE #2 (DJI_0209, DJI_0142)
    h1_cx, h1_cy = evaluator.h1_center[0], -evaluator.h1_center[2]
    h1_r = evaluator.h1_rad
    # 18 heavy mossy corbel ring slabs framing Hole #1 (strictly outside X[2.0..5.2], Y[-1.7..1.7] so pit stays 100% open!)
    for k in range(18):
        ang = 2.0 * math.pi * k / 18.0
        r_slab = h1_r + 0.85 + float(rng.uniform(0.0, 0.24))
        sx = h1_cx + math.cos(ang) * r_slab
        sy = h1_cy + math.sin(ang) * r_slab
        if (1.95 <= sx <= 5.25 and abs(sy) <= 1.75) or (-0.60 <= sx <= 1.95 and abs(sy) <= 1.55):
            continue
        sz = 6.32 + float(rng.uniform(-0.08, 0.36))
        _bmesh_add_beveled_box(
            bm_core,
            (sx, sy, sz),
            (float(rng.uniform(0.64, 0.90)), float(rng.uniform(0.56, 0.80)), float(rng.uniform(0.24, 0.36))),
            rot_xyz=(float(rng.uniform(-0.08, 0.08)), float(rng.uniform(-0.08, 0.08)), ang + float(rng.uniform(-0.15, 0.15))),
            bevel=0.022,
        )

    # Jagged stepped dry-stone rim & chaotic tilted collapsed slabs across Mandapa roof (strictly outside Holes #1 & #2!)
    for z_lv, x0_lv, x1_lv, y_hw in [
        (5.90, 6.1, 8.0, 3.55),
        (6.48, 5.1, 7.7, 3.25),
        (7.08, 0.0, 7.3, 2.85),
        (7.60, -0.4, 6.8, 2.35),
        (8.10, -0.6, 5.9, 1.95),
    ]:
        n_steps = max(4, int((x1_lv - x0_lv) * 1.35))
        for ix in range(n_steps):
            bx = x0_lv + (ix + 0.5) * (x1_lv - x0_lv) / n_steps
            for sgn in (-1.0, 1.0):
                by = sgn * (y_hw + float(rng.uniform(-0.14, 0.14)))
                if math.hypot(bx - h1_cx, by - h1_cy) < h1_r + 0.78:
                    continue
                if 1.90 <= bx <= 5.30 and abs(by) < 1.85:
                    continue
                if -0.65 <= bx <= 1.98 and abs(by) < 1.68:
                    continue
                if rng.random() < 0.18:
                    continue
                # Chaotic slight tilt matching DJI_0209 nadir roof view
                _bmesh_add_beveled_box(
                    bm_core,
                    (bx, by, z_lv + float(rng.uniform(-0.06, 0.07))),
                    (float(rng.uniform(0.64, 1.00)), float(rng.uniform(0.56, 0.86)), float(rng.uniform(0.28, 0.42))),
                    rot_xyz=(float(rng.uniform(-0.12, 0.12)), float(rng.uniform(-0.12, 0.12)), float(rng.uniform(-0.10, 0.10))),
                    bevel=0.022,
                )

    # 2E. PORCH LOTUS CEILING JAGGED FRACTURE RIM STONES (IMG-199, gives solid stone thickness around hole)
    px_h, py_h = evaluator.porch_hole_xy_b
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        r_j = evaluator.porch_hole_rad + 0.11 * math.sin(3.0 * ang + 0.6) + 0.07 * math.cos(5.0 * ang - 0.4) + 0.16
        rx = px_h + math.cos(ang) * r_j
        ry = py_h + math.sin(ang) * r_j
        if 8.50 <= rx <= 10.65 and -1.28 <= ry <= 1.40:
            _bmesh_add_beveled_box(
                bm_core,
                (rx, ry, 3.96 + float(rng.uniform(-0.03, 0.04))),
                (0.32, 0.28, 0.24),
                rot_xyz=(float(rng.uniform(-0.08, 0.08)), float(rng.uniform(-0.08, 0.08)), ang),
                bevel=0.015,
            )

    obj_core = _create_bmesh_object(
        bm_core, "M02_Core_Shikhara_Mandapa_DryStone", col_damage, [mats["core_rubble"]],
        stone_id="m02_core_shikhara_mandapa", zone="exposed_breach_core",
        epistemic_class="photo_derived", era_birth="pre_1871",
    )
    obj_cav = _create_bmesh_object(
        bm_cav, "M02_Core_Breach_Inner_Backings", col_damage, [mats["dark_cavity"]],
        stone_id="m02_core_breach_backings", zone="exposed_breach_backing",
        epistemic_class="photo_derived", era_birth="pre_1871",
    )
    objs_created += 2
    total_tris += len(obj_core.data.polygons) + len(obj_cav.data.polygons)

    # 3. SOUTH-CENTRAL v704 BASEMENT STACKED REDDISH INFILL BLOCKS (DJI_0094 / MG__1953)
    bm_v704 = bmesh.new()
    vx0, vx1, vy0, vy1, vz0, vz1 = evaluator.v704_bounds_b
    n_v_courses = 6
    dz_v = (vz1 - vz0) / n_v_courses
    for ci in range(n_v_courses):
        zc = vz0 + (ci + 0.5) * dz_v
        n_b = 3 if ci % 2 == 0 else 4
        dx_b = (vx1 - vx0) / n_b
        for bi in range(n_b):
            xc = vx0 + (bi + 0.5) * dx_b + float(rng.uniform(-0.015, 0.015))
            # Slightly recessed behind carved veneer line (Y ~ -5.58..-5.42) so infill sits solidly in pocket
            yc = -5.54 + float(rng.uniform(-0.03, 0.04))
            _bmesh_add_beveled_box(
                bm_v704,
                (xc, yc, zc),
                (dx_b * 0.96, 0.44, dz_v * 0.93),
                rot_xyz=(float(rng.uniform(-0.02, 0.02)), float(rng.uniform(-0.02, 0.02)), float(rng.uniform(-0.03, 0.03))),
                bevel=0.018,
            )
    # Solid inner wall seal behind v704 infill pocket
    _bmesh_add_beveled_box(bm_v704, (0.5 * (vx0 + vx1), -5.24, 0.5 * (vz0 + vz1)), (vx1 - vx0 + 0.16, 0.36, vz1 - vz0 + 0.08), bevel=0.01)
    obj_v704 = _create_bmesh_object(
        bm_v704, "M02_Core_V704_Stacked_Reddish_Infill", col_damage, [mats["v704_infill"]],
        stone_id="m02_v704_stacked_infill", zone="south_v704_basement",
        epistemic_class="photo_derived", era_birth="pre_1871",
    )
    objs_created += 1
    total_tris += len(obj_v704.data.polygons)

    return {
        "objects": objs_created,
        "polys": total_tris,
    }


# ---------------------------------------------------------------------------
# Section B: Botanicals (.mxri.gz Instanced), Jungle Roots/Vines & 2026 Fixtures
# ---------------------------------------------------------------------------

def _import_mxri_species_pair(
    base_stem: str,
    foliage_mat_key: str,
    mats: dict[str, Any],
    col_primary: Any,
    col_extra: Any | None,
    extra_modulo: int | None,
    is_tall_tree: bool,
    zone: str,
    epistemic_class: str,
    era_birth: str,
) -> dict[str, int]:
    """Import paired bark + foliage .mxri.gz using shared Blender Mesh datablocks (minimal VRAM!).

    Splits identically by instance index between `col_primary` and `col_extra` so every trunk
    and its canopy stay 100% matched across eras.
    """
    bark_path = ENV_VEG_DIR / f"{base_stem}-bark.mxri.gz"
    fol_path = ENV_VEG_DIR / f"{base_stem}-foliage.mxri.gz"

    counts = {"primary": 0, "extra": 0, "culled_camera": 0, "mesh_datablocks": 0}
    parts: list[tuple[str, Path, Any, bool]] = []
    if bark_path.exists():
        parts.append(("bark", bark_path, mats["bark"], False))
    if fol_path.exists():
        parts.append(("foliage", fol_path, mats[f"foliage_{foliage_mat_key}"], True))
    if not parts:
        return counts

    # Pre-check camera sightline culling on the first part's instance transforms so bark+foliage stay synced
    _, _, _, ref_mats = load_mxri_gz(parts[0][1])
    keep_indices: list[tuple[int, bool]] = []
    for idx_i in range(len(ref_mats)):
        pos_b = (float(ref_mats[idx_i, 0, 3]), float(ref_mats[idx_i, 1, 3]), float(ref_mats[idx_i, 2, 3]))
        if instance_blocks_camera(pos_b, is_tall_tree=is_tall_tree, base_stem=base_stem, idx_i=idx_i):
            counts["culled_camera"] += 1
            continue
        is_extra = (col_extra is not None) and (extra_modulo is not None) and (idx_i % extra_modulo == 0)
        keep_indices.append((idx_i, is_extra))

    for part_tag, fpath, mat, is_fol in parts:
        pos, _, idx, mats_b = load_mxri_gz(fpath)
        uv_loop = compute_quad4_uvs(len(pos), idx) if is_fol else None
        shared_me = _build_mesh_from_arrays(
            f"M02_VegMesh_{base_stem}_{part_tag}",
            pos,
            idx,
            uv_per_loop=uv_loop,
            smooth=True,
            mat=mat,
        )
        counts["mesh_datablocks"] += 1

        for idx_i, is_extra in keep_indices:
            if idx_i >= len(mats_b):
                continue
            dst_col = col_extra if (is_extra and col_extra is not None) else col_primary
            oname = f"M02_Veg_{base_stem}_{part_tag}_{idx_i:03d}"
            obj = bpy.data.objects.new(oname, shared_me)
            m_inst = mats_b[idx_i].copy()
            # Keep foreground East courtyard scrub low so 4 carved East porch columns stay readable in jungle_01
            if base_stem == "ruins-jungle-scrub" and (10.5 <= m_inst[0, 3] <= 19.5) and (-4.8 <= m_inst[1, 3] <= 3.4):
                m_inst[:3, 0] *= 0.72
                m_inst[:3, 1] *= 0.72
                m_inst[:3, 2] *= 0.48
            obj.matrix_world = Matrix(m_inst.tolist())
            dst_col.objects.link(obj)
            _tag_object(
                obj,
                stone_id=f"veg_{base_stem}_{idx_i:03d}",
                zone=zone,
                course_z=float(mats_b[idx_i, 2, 3]),
                epistemic_class=epistemic_class,
                era_birth="pre_1871" if is_extra else era_birth,
                era_detach="1932_clearance" if (is_extra or dst_col == col_extra) else "none",
            )
            if part_tag == parts[0][0]:
                if is_extra:
                    counts["extra"] += 1
                else:
                    counts["primary"] += 1

    return counts


def _build_jungle_overgrowth_and_rubble(
    col_jungle: Any,
    mats: dict[str, Any],
) -> dict[str, Any]:
    """Populate `11_ERA_JUNGLE_DESTROYED` (c. 1871-1880 Beglar/Cunningham peak ruin state).

    Combines imported timeline-v2 peak-ruin debris/vines with custom sculpted 3D creeping
    ficus/banyan roots, cascading leafy vine curtains, and displaced rubble mounds visible
    unmistakably from ALL 4 cardinal sides without hiding the iconic shikhara/porch silhouette.
    """
    rng = np.random.default_rng(187801)
    imported_objs = 0
    imported_tris = 0

    # 1. Import timeline-v2 peak-ruin debris & pre-1932 vegetation meshes
    for fname, oname, mkey, zone in [
        ("deter-rubble-hall-01.mxr.gz", "M02_Jungle_Rubble_Hall", "core_rubble", "hall_floor_rubble"),
        ("deter-rubble-terrace-01.mxr.gz", "M02_Jungle_Rubble_Terrace", "core_rubble", "forecourt_south_rubble"),
        ("deter-rubble-west-rear.mxr.gz", "M02_Jungle_Rubble_WestRear", "core_rubble", "west_rear_rubble"),
        ("deter-creeping-vines-roots.mxr.gz", "M02_Jungle_Vines_TimelineV2", "bark", "jungle_roots"),
        ("deter-jungle-overgrowth-foliage.mxr.gz", "M02_Jungle_Scrub_Sprays", "solid_leaf_spray", "jungle_scrub"),
    ]:
        fpath = ARCH_COMP_DIR / fname
        if fpath.exists():
            _, nt = _import_mxr_component(
                fpath, oname, col_jungle, mats[mkey],
                stone_id=oname.lower(), zone=zone,
                epistemic_class="illustrative", era_birth="pre_1871", era_detach="1932_clearance",
                smooth=(mkey in ("bark", "solid_leaf_spray")),
            )
            imported_objs += 1
            imported_tris += nt

    # 2. Custom Sculpted Hero 3D Creeping Ficus/Banyan Roots & Hanging Leafy Vine Curtains
    # Carefully sited across ALL 4 cardinal facades + bastion + roof rim while preserving shikhara/porch silhouette!
    bm_roots = bmesh.new()
    bm_leaves = bmesh.new()
    uv_leaves = bm_leaves.loops.layers.uv.new("UVMap")

    # Root/vine trajectories in Blender coords (+X East, +Y North, +Z Up)
    root_paths: list[tuple[list[tuple[float, float, float]], float, float, bool]] = [
        # --- WEST / SW SHIKHARA BREACH & REAR LEDGE (visible in 03_west_rear & 02_south) ---
        ([(-8.4, -0.9, 11.4), (-8.7, -1.2, 9.8), (-9.0, -1.6, 7.8), (-9.4, -2.1, 5.6), (-10.1, -3.2, 2.8), (-10.6, -4.6, 0.2)], 0.11, 0.045, True),
        ([(-8.6, 0.6, 10.6), (-9.0, 1.1, 8.8), (-9.3, 1.8, 6.6), (-9.8, 2.6, 4.0), (-10.4, 3.6, 1.4), (-11.0, 4.4, 0.1)], 0.095, 0.040, True),
        ([(-7.8, -3.4, 7.6), (-8.4, -4.2, 5.8), (-9.0, -5.0, 3.6), (-9.6, -5.6, 1.4), (-10.2, -6.2, -0.8), (-10.8, -7.8, -3.4)], 0.125, 0.055, True),
        ([(-5.2, -4.2, 8.8), (-5.0, -4.9, 6.8), (-4.7, -5.6, 4.6), (-4.5, -5.8, 2.2), (-4.6, -6.4, 0.1)], 0.085, 0.035, True),

        # --- SOUTH FACADE, BALCONIES & RETAINING BASTION (visible in 02_south & 05_se_overview) ---
        ([(-2.2, -4.4, 7.9), (-2.0, -5.1, 6.0), (-1.8, -5.4, 3.8), (-1.9, -5.7, 1.5), (-2.1, -6.3, 0.05)], 0.090, 0.040, True),
        ([(1.2, -4.6, 7.8), (1.3, -5.5, 5.6), (1.5, -5.9, 3.4), (1.4, -5.8, 1.2), (1.6, -6.4, 0.05)], 0.095, 0.040, True),
        ([(4.8, -4.4, 7.4), (5.0, -5.3, 5.4), (5.2, -5.7, 3.2), (5.4, -5.6, 1.2), (5.6, -6.2, 0.05)], 0.090, 0.038, True),
        # Bastion & parapet creeping banyan roots cascading down South retaining revetment
        ([(-6.4, -8.5, 0.9), (-6.6, -9.2, -1.2), (-7.0, -10.1, -3.6), (-7.6, -11.2, -6.4)], 0.130, 0.055, True),
        ([(0.8, -8.7, 0.9), (1.0, -9.4, -1.4), (1.3, -10.3, -4.0), (1.6, -11.4, -6.8)], 0.135, 0.060, True),
        ([(8.4, -8.7, 0.9), (8.6, -9.3, -1.2), (9.0, -10.2, -3.8), (9.4, -11.2, -6.5)], 0.125, 0.050, True),
        ([(12.4, -7.8, 1.1), (13.2, -7.2, -1.2), (14.0, -6.8, -3.8), (14.8, -6.5, -6.2)], 0.120, 0.050, True),

        # --- EAST PORCH, COLLAPSED MANDAPA GABLE & FORECOURT (visible in 01_east_front & 05_se_overview) ---
        ([(7.5, -2.8, 7.5), (7.8, -3.3, 5.6), (8.2, -3.8, 3.4), (8.5, -4.2, 1.2), (8.8, -4.6, 0.05)], 0.095, 0.040, True),
        ([(7.6, 2.7, 7.4), (8.0, 3.2, 5.5), (8.3, 3.8, 3.4), (8.6, 4.1, 1.2), (8.9, 4.4, 0.05)], 0.090, 0.038, True),
        ([(10.6, -1.5, 4.7), (10.9, -1.7, 3.6), (11.1, -1.8, 2.3), (11.2, -1.9, 0.9)], 0.068, 0.024, True),
        ([(10.7, 1.4, 4.6), (11.0, 1.6, 3.4), (11.2, 1.7, 2.0), (11.3, 1.8, 0.7)], 0.065, 0.022, True),
        ([(17.6, -2.4, 0.8), (18.4, -2.6, -1.4), (19.2, -2.8, -4.0), (19.8, -3.0, -6.2)], 0.115, 0.045, True),

        # --- NORTH / NW CLIFF-TO-ROOF BRIDGING LIANAS & OVERGROWTH (visible in 04_north_nw) ---
        ([(-6.5, 6.2, 8.8), (-6.2, 4.6, 7.6), (-5.8, 3.6, 6.6), (-5.4, 3.2, 5.4)], 0.105, 0.042, True),
        ([(-1.2, 6.8, 9.2), (-0.8, 4.8, 7.9), (-0.4, 3.6, 7.2), (0.2, 2.8, 6.8)], 0.110, 0.045, True),
        ([(3.4, 6.6, 8.6), (3.6, 4.6, 7.5), (3.8, 3.4, 6.9), (4.2, 2.8, 6.4)], 0.100, 0.040, True),
        ([(6.6, 6.2, 7.6), (6.8, 4.4, 6.5), (7.0, 3.4, 5.8), (7.2, 2.6, 5.2)], 0.095, 0.038, True),
        ([(-3.6, 3.8, 9.4), (-3.8, 4.3, 7.2), (-4.0, 4.9, 4.6), (-4.2, 5.2, 2.0)], 0.085, 0.035, True),
    ]

    for pts, r_start, r_end, add_fol in root_paths:
        n_p = len(pts)
        # Subdivide path slightly with organic wobble
        dense_pts: list[tuple[float, float, float]] = []
        dense_rad: list[float] = []
        for i in range(n_p - 1):
            p0 = np.array(pts[i], dtype=np.float64)
            p1 = np.array(pts[i + 1], dtype=np.float64)
            for s in range(3):
                u = (i + s / 3.0) / (n_p - 1)
                pm = p0 + (s / 3.0) * (p1 - p0)
                if s > 0:
                    pm += rng.uniform(-0.14, 0.14, size=3)
                dense_pts.append((float(pm[0]), float(pm[1]), float(pm[2])))
                dense_rad.append(r_start * (1.0 - u) + r_end * u)
        dense_pts.append(pts[-1])
        dense_rad.append(r_end)
        _bmesh_add_tapered_tube(bm_roots, dense_pts, dense_rad, segs=7)

        # Branching side rootlets + hanging leafy vine clusters
        for k in range(1, len(dense_pts) - 1, 2):
            bp = dense_pts[k]
            br = dense_rad[k]
            off_end = (
                bp[0] + float(rng.uniform(-0.75, 0.75)),
                bp[1] + float(rng.uniform(-0.75, 0.75)),
                bp[2] - float(rng.uniform(0.35, 1.05)),
            )
            _bmesh_add_tapered_tube(bm_roots, [bp, off_end], [br * 0.65, br * 0.22], segs=5)
            if add_fol:
                for _ in range(4):
                    lc = (
                        bp[0] + float(rng.uniform(-0.55, 0.55)),
                        bp[1] + float(rng.uniform(-0.55, 0.55)),
                        bp[2] + float(rng.uniform(-0.55, 0.35)),
                    )
                    w_l = float(rng.uniform(0.55, 1.05))
                    h_l = float(rng.uniform(0.65, 1.25))
                    rot_l = (
                        float(rng.uniform(-0.45, 0.45)),
                        float(rng.uniform(-0.45, 0.45)),
                        float(rng.uniform(0.0, 2.0 * math.pi)),
                    )
                    _bmesh_add_leaf_card(bm_leaves, uv_leaves, lc, w_l, h_l, rot_l)

    # Extra lush leafy bush/creeper clusters along roof rims, parapet & forecourt (avoiding Hole #1!)
    lush_spots = [
        # Mandapa collapsed roof rim clusters
        (6.8, -3.1, 7.3, 1.15), (6.6, 3.0, 7.3, 1.10), (3.8, -3.2, 7.8, 1.05),
        (3.6, 3.1, 7.8, 1.05), (0.6, -2.9, 8.1, 1.00), (0.5, 2.9, 8.1, 1.05),
        (-3.2, -3.4, 8.2, 0.95), (-5.8, -3.8, 8.0, 0.95), (-8.3, 0.2, 8.8, 0.90),
        (-8.1, -0.5, 10.4, 0.85), (-1.4, 0.4, 8.9, 0.90),
        # Porch cornice & East forecourt jungle clumps
        (9.6, -1.6, 4.8, 0.90), (9.5, 1.6, 4.8, 0.90),
        (12.2, -3.6, 0.55, 1.35), (14.6, -4.5, 0.60, 1.45), (15.4, 2.8, 0.60, 1.40),
        (13.0, 3.6, 0.55, 1.25), (16.8, -0.8, 0.65, 1.30),
        # South parapet & bastion crest overgrowth
        (9.8, -7.8, 0.70, 1.45), (5.2, -8.0, 0.75, 1.50), (0.4, -8.1, 0.75, 1.45),
        (-4.8, -8.0, 0.70, 1.50), (-9.2, -7.4, 0.65, 1.40),
        # NW rear ledge & SW bastion shelf lush foliage
        (-10.8, 2.8, 1.6, 1.35), (-11.4, -1.2, 1.2, 1.30),
        (-9.6, -9.8, -4.6, 1.65), (-2.2, -10.4, -4.8, 1.65), (6.5, -10.5, -4.8, 1.60),
    ]
    for sx, sy, sz, rad in lush_spots:
        for _ in range(7):
            lc = (
                sx + float(rng.uniform(-rad * 0.65, rad * 0.65)),
                sy + float(rng.uniform(-rad * 0.65, rad * 0.65)),
                sz + float(rng.uniform(-rad * 0.25, rad * 0.55)),
            )
            _bmesh_add_leaf_card(
                bm_leaves, uv_leaves, lc,
                float(rng.uniform(0.65, 1.25)) * (rad * 0.75),
                float(rng.uniform(0.70, 1.30)) * (rad * 0.75),
                (float(rng.uniform(-0.4, 0.4)), float(rng.uniform(-0.4, 0.4)), float(rng.uniform(0.0, 6.28))),
            )

    obj_roots = _create_bmesh_object(
        bm_roots, "M02_Jungle_Hero_Ficus_Roots", col_jungle, [mats["bark"]],
        stone_id="m02_jungle_hero_roots", zone="jungle_creeping_roots",
        epistemic_class="illustrative", era_birth="pre_1871", era_detach="1932_clearance",
    )
    obj_leaves = _create_bmesh_object(
        bm_leaves, "M02_Jungle_Hero_Vine_Curtains", col_jungle, [mats["foliage_vine"]],
        stone_id="m02_jungle_hero_vines", zone="jungle_hanging_vines",
        epistemic_class="illustrative", era_birth="pre_1871", era_detach="1932_clearance",
    )

    # 3. Additional Displaced Sandstone Debris Mounds (Forecourt, NW Rear Ledge, SW Bastion Talus)
    bm_deb = bmesh.new()
    debris_mounds = [
        (13.2, -1.4, 0.05, 2.2, 1.8, 0.95, 28),    # East forecourt fallen cornice blocks
        (14.8, 1.6, 0.05, 1.9, 1.6, 0.85, 24),     # NE forecourt debris mound
        (-11.2, 2.8, 0.40, 1.8, 2.1, 1.05, 26),    # NW rear rock ledge fallen shikhara blocks
        (-8.6, -10.2, -5.2, 2.8, 1.8, 1.35, 32),   # SW bastion talus debris
        (2.4, -7.2, 0.05, 2.1, 1.2, 0.80, 22),     # South courtyard fallen balustrade/eave stones
    ]
    for mi, (cx, cy, cz, rx, ry, mh, nb) in enumerate(debris_mounds):
        _bmesh_add_rock_boulder(bm_deb, (cx, cy, cz + mh * 0.22), (rx * 0.85, ry * 0.85, mh * 0.42), seed=8100 + mi)
        for _ in range(nb):
            ang = float(rng.uniform(0.0, 2.0 * math.pi))
            rr = float(rng.uniform(0.0, 1.0)) ** 0.65
            bx = cx + math.cos(ang) * rx * rr
            by = cy + math.sin(ang) * ry * rr
            bz = cz + mh * (1.0 - rr * 0.72) * float(rng.uniform(0.20, 0.85))
            _bmesh_add_beveled_box(
                bm_deb,
                (bx, by, bz + 0.15),
                (float(rng.uniform(0.32, 0.86)), float(rng.uniform(0.26, 0.72)), float(rng.uniform(0.18, 0.42))),
                rot_xyz=(float(rng.uniform(-0.45, 0.45)), float(rng.uniform(-0.45, 0.45)), float(rng.uniform(0.0, 3.14))),
                bevel=0.020,
            )

    obj_deb = _create_bmesh_object(
        bm_deb, "M02_Jungle_Displaced_Debris_Mounds", col_jungle, [mats["core_rubble"]],
        stone_id="m02_jungle_debris_mounds", zone="jungle_collapse_debris",
        epistemic_class="illustrative", era_birth="pre_1871", era_detach="1932_clearance",
    )

    return {
        "imported_objects": imported_objs,
        "imported_polys": imported_tris,
        "custom_objects": 3,
        "custom_polys": len(obj_roots.data.polygons) + len(obj_leaves.data.polygons) + len(obj_deb.data.polygons),
    }


def _build_present_2026_conservation_and_fixtures(
    col_present: Any,
    mats: dict[str, Any],
) -> dict[str, Any]:
    """Populate `12_ERA_PRESENT_2026` with photo-verified 2026 conservation & site fixtures.

    NOTE: Does NOT duplicate `mod_01`'s retaining bastion, asymmetric 4-block East steps,
    or 3-flight NE stairway with GI rails!
    """
    rng = np.random.default_rng(20260901)
    imported_objs = 0
    imported_tris = 0

    # 1. Import verified 1934-36 interior piers, iron rails, East doorway grille, NE chasm fence & ASI kiosk/markers
    for fname, oname, mkey, zone in [
        ("rest-1934-ashlar-pier-1.mxr.gz", "M02_2026_1934_Ashlar_Pier1_3degLean", "ashlar_1935", "hall_interior_conservation"),
        ("rest-1935-ashlar-pier-2-balcony.mxr.gz", "M02_2026_1935_Ashlar_Pier2_Balcony", "ashlar_1935", "hall_interior_conservation"),
        ("rest-1935-iron-lintel-rails.mxr.gz", "M02_2026_1935_Iron_Lintel_Rails", "iron_steel", "sanctum_doorway_conservation"),
        ("rest-2026-east-grille-frame.mxr.gz", "M02_2026_East_Grille_Frame", "gi_offwhite", "east_portal_security"),
        ("rest-2026-grille-mesh-fixtures.mxr.gz", "M02_2026_Grille_Mesh_Fence_SolarPoles", "iron_steel", "modern_site_fixtures"),
        ("rest-2026-stone-numbering-plaques.mxr.gz", "M02_2026_ASI_Booth_Signboard_Markers", "gi_offwhite", "modern_site_fixtures"),
    ]:
        fpath = ARCH_COMP_DIR / fname
        if fpath.exists():
            _, nt = _import_mxr_component(
                fpath, oname, col_present, mats[mkey],
                stone_id=oname.lower(), zone=zone,
                epistemic_class="photo_derived", era_birth="1934_2026",
            )
            imported_objs += 1
            imported_tris += nt

    # 2. Crisp Blue Enamel ASI Hindi Plaque Overlay on Grille + Guard Booth Roof Trim & Window Framing (DJI_0282, MG__1845)
    bm_asi = bmesh.new()
    # Blue ASI Hindi prohibition plaque on upper-north leaf of East grille (Blender X=7.80, Y=+0.57, Z=4.45)
    _bmesh_add_beveled_box(bm_asi, (7.805, 0.57, 4.45), (0.024, 0.88, 0.33), bevel=0.004, mat_idx=0)
    # ASI Protected Monument Notice Board blue enamel face (Three.js (15.90, 1.55, -3.55) -> Blender (15.90, +3.55, 1.55))
    _bmesh_add_beveled_box(bm_asi, (15.90, 3.51, 1.55), (0.98, 0.03, 0.70), bevel=0.004, mat_idx=0)
    # Guard booth blue corrugated roof cap + shaded door/window trim (Three.js (15.15, 2.26, -4.45) -> Blender (15.15, +4.45, 2.26))
    _bmesh_add_beveled_box(bm_asi, (15.15, 4.45, 2.34), (2.12, 1.62, 0.08), bevel=0.010, mat_idx=0)
    _bmesh_add_beveled_box(bm_asi, (15.15, 3.81, 1.02), (0.78, 0.04, 1.85), bevel=0.008, mat_idx=1)  # Door opening
    _bmesh_add_beveled_box(bm_asi, (14.27, 4.45, 1.38), (0.04, 0.62, 0.58), bevel=0.008, mat_idx=1)  # West window

    obj_asi = _create_bmesh_object(
        bm_asi, "M02_2026_ASI_Blue_Plaques_And_Kiosk_Trim", col_present, [mats["asi_blue"], mats["iron_steel"]],
        stone_id="m02_2026_asi_plaques_trim", zone="modern_site_fixtures",
        epistemic_class="photo_derived", era_birth="2026",
    )

    # 3. Persistent 2026 SW Cliff Ficus Roots (MG__1865) — subtle real surviving roots gripping SW bedrock seam
    bm_sw_roots = bmesh.new()
    sw_root_paths = [
        [(-9.6, -4.4, 3.8), (-9.9, -4.8, 2.6), (-10.2, -5.2, 1.3), (-10.5, -5.5, 0.1)],
        [(-9.2, -4.7, 3.2), (-9.5, -5.0, 2.0), (-9.7, -5.3, 0.8), (-10.0, -5.6, 0.08)],
        [(-10.1, -3.6, 2.9), (-10.4, -4.1, 1.8), (-10.6, -4.7, 0.7), (-10.8, -5.2, 0.08)],
    ]
    for pts in sw_root_paths:
        _bmesh_add_tapered_tube(bm_sw_roots, pts, [0.062, 0.048, 0.036, 0.022], segs=6)
    obj_sw_roots = _create_bmesh_object(
        bm_sw_roots, "M02_2026_Persistent_SW_Cliff_Ficus_Roots", col_present, [mats["bark"]],
        stone_id="m02_2026_sw_cliff_roots", zone="sw_bedrock_seam",
        epistemic_class="photo_derived", era_birth="2026",
    )

    # 4. Persistent 2026 NW Rear Ledge Boulders (DJI_0030), SW Bastion Talus (DJI_0132),
    #    Loose Balcony Lintel Slab (DJI_0164) & 4 Rescued Courtyard Stele Blocks (clear of mod_01 East steps!)
    bm_stones = bmesh.new()
    # NW rear ledge weathered boulders (DJI_0030)
    for bi, (bx, by, bz, sx, sy, sz) in enumerate([
        (-10.8, 1.8, 0.45, 0.65, 0.52, 0.36),
        (-11.4, 2.6, 0.65, 0.78, 0.60, 0.42),
        (-10.6, 3.4, 0.85, 0.58, 0.48, 0.32),
        (-11.8, 4.1, 1.15, 0.88, 0.68, 0.48),
        (-10.4, 4.8, 1.35, 0.62, 0.50, 0.34),
        (-11.2, 0.6, 0.38, 0.72, 0.55, 0.38),
    ]):
        _bmesh_add_rock_boulder(bm_stones, (bx, by, bz), (sx, sy, sz), seed=3030 + bi)

    # SW bastion lower rubble talus (DJI_0132)
    for bi in range(16):
        tx = float(rng.uniform(-11.4, -5.6))
        ty = float(rng.uniform(-11.4, -9.2))
        tz = float(rng.uniform(-5.6, -4.3))
        _bmesh_add_beveled_box(
            bm_stones,
            (tx, ty, tz),
            (float(rng.uniform(0.38, 0.82)), float(rng.uniform(0.30, 0.66)), float(rng.uniform(0.20, 0.40))),
            rot_xyz=(float(rng.uniform(-0.35, 0.35)), float(rng.uniform(-0.35, 0.35)), float(rng.uniform(0.0, 3.14))),
            bevel=0.020,
        )

    # Loose weathered balcony lintel slab resting on South apron (DJI_0164)
    _bmesh_add_beveled_box(
        bm_stones, (3.85, -6.55, 0.22), (1.38, 0.54, 0.28), rot_xyz=(0.02, -0.03, 0.14), bevel=0.018
    )

    # 4 rescued loose carved architectural fragments / Jina stele bases arrayed along South/SE parapet apron
    for rx, ry, rw, rh in [(11.8, -7.6, 0.82, 0.64), (9.6, -8.0, 0.74, 0.58), (1.8, -8.1, 0.86, 0.62), (-4.2, -8.0, 0.78, 0.55)]:
        _bmesh_add_beveled_box(bm_stones, (rx, ry, 0.05 + rh * 0.5), (rw, 0.54, rh), bevel=0.018)
        _bmesh_add_beveled_box(bm_stones, (rx, ry - 0.04, 0.05 + rh + 0.22), (rw * 0.64, 0.26, 0.44), bevel=0.014)

    obj_stones = _create_bmesh_object(
        bm_stones, "M02_2026_Persistent_Boulders_Talus_Lintel", col_present, [mats["core_rubble"]],
        stone_id="m02_2026_persistent_stones", zone="present_site_stones",
        epistemic_class="photo_derived", era_birth="1936_2026",
    )

    return {
        "imported_objects": imported_objs,
        "imported_polys": imported_tris,
        "custom_objects": 3,
        "custom_polys": len(obj_asi.data.polygons) + len(obj_sw_roots.data.polygons) + len(obj_stones.data.polygons),
    }


def _cleanup_previous_m02_objects() -> int:
    """Idempotency guard: remove prior M02_* objects if module is ever re-run in the same scene."""
    removed = 0
    for obj in list(bpy.data.objects):
        if obj.name.startswith("M02_"):
            bpy.data.objects.remove(obj, do_unlink=True)
            removed += 1
    return removed


# ---------------------------------------------------------------------------
# Public Entrypoint 1: Build Historical Periods, Materials & Foliage
# ---------------------------------------------------------------------------

def build_historical_periods_and_materials(stats_out: dict[str, Any]) -> None:
    """Construct all 3 historical periods, solid breach cores, botanicals, fixtures, and multi-era PBR shaders."""
    t_all = time.perf_counter()
    print("[MOD02] Starting historical period partitioning, botanicals, fixtures & multi-era PBR shaders...", flush=True)

    prior_removed = _cleanup_previous_m02_objects()

    # Ensure all 5 coordinated era collections exist and are linked to scene.collection
    col_complete = _get_or_create_collection(COL_COMPLETE_ONLY)
    col_jungle = _get_or_create_collection(COL_JUNGLE_DESTROYED)
    col_damage = _get_or_create_collection(COL_DAMAGE_CORE)
    col_present = _get_or_create_collection(COL_PRESENT_2026)
    col_env = _get_or_create_collection(COL_ENV_SHARED)

    # Defensive guard: keep optional mirrored north & any legacy provisional vegetation hidden
    for hidden_name in (COL_MIRRORED_NORTH, "05_ESTIMATED_VEGETATION"):
        c_hid = bpy.data.collections.get(hidden_name)
        if c_hid is not None:
            _set_collection_visibility(c_hid, False)

    # ---- Step C: Build Packed PBR Textures, Unified Multi-Era Sandstone Node Group & Materials ----
    tex_tracker: dict[str, Any] = {}
    ng_sandstone = _build_or_rebuild_sandstone_node_group(tex_tracker)
    mats = _build_auxiliary_materials(ng_sandstone, tex_tracker)
    upgraded_mats = _upgrade_temple_sandstone_materials(ng_sandstone)
    print(f"[MOD02] Multi-era PBR shader ready: {len(upgraded_mats)} sandstone mats upgraded, {len(tex_tracker)} packed textures loaded.", flush=True)

    # ---- Step A: Documented Structural Collapse Partitioning & Solid Breach Cores ----
    evaluator = CollapseVolumeEvaluator()
    part_stats = _partition_documented_collapse_volumes(col_complete, evaluator)
    print(
        f"[MOD02] Collapse partitioning done in {part_stats['elapsed_sec']}s: "
        f"{part_stats['moved_whole_objects']} moved wholly, {part_stats['split_objects']} surgically split.",
        flush=True,
    )

    core_stats = _build_solid_damage_cores(col_damage, mats, evaluator)
    print(f"[MOD02] Solid breach cores built in {COL_DAMAGE_CORE}: {core_stats['objects']} objs, {core_stats['polys']:,} polys.", flush=True)

    # ---- Step B1: Real Vindhyan Hillside & Ruin Botanicals (.mxri.gz Instanced Mesh Datablocks) ----
    veg_stats: dict[str, Any] = {
        "baseline_instances": 0,
        "jungle_expansion_instances": 0,
        "jungle_ruins_instances": 0,
        "crevice_flora_instances": 0,
        "culled_camera_sightline": 0,
        "shared_mesh_datablocks": 0,
        "species": {},
    }

    # Permanent hillside forest split into baseline (13_ENV_SHARED_SITE) + dense expansion (11_ERA_JUNGLE_DESTROYED)
    hillside_species = [
        ("hill-neem-banyan", "neem_banyan", 6, True),
        ("hill-palash-dhak", "palash_dhak", 6, True),
        ("hill-teak-acacia", "teak_acacia", 6, True),
        ("hill-scrub", "scrub", 4, False),
        ("hill-grass", "grass", 4, False),
        ("hill-fallen-branches", "bark", None, False),
    ]
    for stem, fkey, mod_k, is_tall in hillside_species:
        c = _import_mxri_species_pair(
            base_stem=stem,
            foliage_mat_key=fkey,
            mats=mats,
            col_primary=col_env,
            col_extra=col_jungle if mod_k is not None else None,
            extra_modulo=mod_k,
            is_tall_tree=is_tall,
            zone="vindhyan_hillside_forest",
            epistemic_class="photo_derived",
            era_birth="c900",
        )
        veg_stats["baseline_instances"] += c["primary"]
        veg_stats["jungle_expansion_instances"] += c["extra"]
        veg_stats["culled_camera_sightline"] += c["culled_camera"]
        veg_stats["shared_mesh_datablocks"] += c["mesh_datablocks"]
        veg_stats["species"][stem] = c

    # Peak abandonment ruin overgrowth (100% in 11_ERA_JUNGLE_DESTROYED)
    for stem, fkey, is_tall in [
        ("ruins-vines", "vine", False),
        ("ruins-jungle-scrub", "scrub", False),
        ("ruins-jungle-saplings", "neem_banyan", False),
    ]:
        c = _import_mxri_species_pair(
            base_stem=stem,
            foliage_mat_key=fkey,
            mats=mats,
            col_primary=col_jungle,
            col_extra=None,
            extra_modulo=None,
            is_tall_tree=is_tall,
            zone="jungle_ruins_overgrowth",
            epistemic_class="illustrative",
            era_birth="pre_1871",
        )
        veg_stats["jungle_ruins_instances"] += c["primary"]
        veg_stats["culled_camera_sightline"] += c["culled_camera"]
        veg_stats["shared_mesh_datablocks"] += c["mesh_datablocks"]
        veg_stats["species"][stem] = c

    # Crevice flora (shared across BOTH jungle_destroyed & current_2026 via 11_12_DAMAGE_CORE_EXPOSED)
    c_crev = _import_mxri_species_pair(
        base_stem="present-crevice-flora",
        foliage_mat_key="grass",
        mats=mats,
        col_primary=col_damage,
        col_extra=None,
        extra_modulo=None,
        is_tall_tree=False,
        zone="roof_breach_crevice_flora",
        epistemic_class="photo_derived",
        era_birth="pre_1871",
    )
    veg_stats["crevice_flora_instances"] += c_crev["primary"]
    veg_stats["shared_mesh_datablocks"] += c_crev["mesh_datablocks"]
    veg_stats["species"]["present-crevice-flora"] = c_crev

    print(
        f"[MOD02] Instanced botanicals loaded ({veg_stats['shared_mesh_datablocks']} shared mesh datablocks): "
        f"{veg_stats['baseline_instances']} baseline, {veg_stats['jungle_expansion_instances']}+{veg_stats['jungle_ruins_instances']} jungle, "
        f"{veg_stats['crevice_flora_instances']} crevice, {veg_stats['culled_camera_sightline']} camera-culled.",
        flush=True,
    )

    # ---- Step B2: Peak Jungle Overgrowth, Hero Ficus Roots & Displaced Debris ----
    jungle_stats = _build_jungle_overgrowth_and_rubble(col_jungle, mats)
    print(
        f"[MOD02] Jungle overgrowth & debris ready: {jungle_stats['imported_objects']}+{jungle_stats['custom_objects']} objs.",
        flush=True,
    )

    # ---- Step B3: Current Structure 2026 Conservation & Site Fixtures ----
    present_stats = _build_present_2026_conservation_and_fixtures(col_present, mats)
    print(
        f"[MOD02] 2026 conservation fixtures ready: {present_stats['imported_objects']}+{present_stats['custom_objects']} objs.",
        flush=True,
    )

    # Default initial state to "complete" (runner will also explicitly call set_historical_period)
    set_historical_period("complete")

    total_tex_mb = round(sum(v["rgba8_mb"] for v in tex_tracker.values()), 2)
    stats_out["prior_m02_cleaned"] = prior_removed
    stats_out["era_collections"] = {
        cname: len(bpy.data.collections[cname].objects) for cname in ERA_COLLECTIONS if cname in bpy.data.collections
    }
    stats_out["collapse_partitioning"] = part_stats
    stats_out["damage_core"] = core_stats
    stats_out["botanicals"] = veg_stats
    stats_out["jungle_overgrowth"] = jungle_stats
    stats_out["conservation_2026"] = present_stats
    stats_out["materials_upgraded_count"] = len(upgraded_mats)
    stats_out["materials_upgraded"] = upgraded_mats
    stats_out["auxiliary_materials"] = sorted(m.name for m in mats.values())
    stats_out["packed_textures_loaded"] = tex_tracker
    stats_out["packed_textures_total_rgba8_mb"] = total_tex_mb
    stats_out["elapsed_sec"] = round(time.perf_counter() - t_all, 2)
    print(f"[MOD02] Completed in {stats_out['elapsed_sec']}s (new packed textures: {total_tex_mb} MB RGBA8).", flush=True)


# ---------------------------------------------------------------------------
# Public Entrypoint 2: Stateless Period Switcher (Works on Fresh-Reopened .blend!)
# ---------------------------------------------------------------------------

def set_historical_period(period_name: str) -> None:
    """Deterministically switch the active historical period in Blender (100% reopen-stateless).

    Supported periods:
      - "complete"         : Intact c. 900 CE temple, fresh hand-worked buff-pink sandstone
      - "jungle_destroyed" : Peak c. 1871-1880 ruin, solid-backed breaches, dense jungle/roots/rubble
      - "current_2026"     : 2026 monsoon-patinated monument, cleared forecourt, 1934-2026 ASI fixtures
    """
    key = str(period_name).strip().lower()
    if key not in PERIOD_COLLECTION_VISIBILITY:
        raise ValueError(f"Unknown period_name={period_name!r}; expected one of {sorted(PERIOD_COLLECTION_VISIBILITY)}")

    # 1. Ensure era collections are included in the active view layer
    try:
        _ensure_layer_collection_included(bpy.context.view_layer.layer_collection, set(ERA_COLLECTIONS))
    except Exception:
        pass

    # 2. Toggle collection + object visibility deterministically
    vis_map = PERIOD_COLLECTION_VISIBILITY[key]
    for col_name, is_vis in vis_map.items():
        col = bpy.data.collections.get(col_name)
        if col is not None:
            _set_collection_visibility(col, is_vis)

    # Always keep optional mirrored north & legacy vegetation hidden
    for always_hidden in (COL_MIRRORED_NORTH, "05_ESTIMATED_VEGETATION"):
        c_hid = bpy.data.collections.get(always_hidden)
        if c_hid is not None:
            _set_collection_visibility(c_hid, False)

    # 3. Update the 4 shared Multi-Era PBR Sandstone Value controls atomically
    preset = PERIOD_SHADER_PRESETS[key]
    ng = bpy.data.node_groups.get(NG_SANDSTONE_NAME)
    if ng is not None:
        for val_name, val_num in preset.items():
            node = ng.nodes.get(val_name)
            if node is not None and hasattr(node, "outputs") and len(node.outputs) > 0:
                node.outputs[0].default_value = float(val_num)
        try:
            ng.update_tag()
        except Exception:
            pass

    # Tag sandstone material node trees so Eevee animation frame_change_pre refreshes shader uniforms immediately
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.node_tree is not None:
            for n in mat.node_tree.nodes:
                if n.type == "GROUP" and n.node_tree is not None and n.node_tree.name == NG_SANDSTONE_NAME:
                    try:
                        mat.node_tree.update_tag()
                    except Exception:
                        pass
                    break

    # 4. Record active period state on scene & trigger view-layer refresh safely
    try:
        bpy.context.scene["maladevi_active_period"] = key
    except Exception:
        pass
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
