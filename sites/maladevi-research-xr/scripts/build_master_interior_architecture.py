"""Build 1:1 Master Interior Architecture — Coffered Nabhi-Chhanda Lotus Ceiling,
Dual-Tier Rathika Architrave Beams, 11-Spire Sanctum Uttaranga Lintel,
Carved Udumbara Threshold & Hand-Dressed Ashlar Interior Hall Walls with Wall Niches.

Matches Target Reference Image #2 (Gudhamandapa Hall Interior looking West toward Sanctum):
  - Coffered multi-ring Nabhi-Chhanda lotus ceiling dome + corner squinch reliefs (hung cleanly at
    Z=5.55..5.86 below flat v57/LOD2 ceiling slabs so 100% of carvings are unobstructed!)
  - Longitudinal (Y=±1.31) & transverse (X=5.57, 2.18, 0.92) architrave beams clad with crisp
    dual-tier miniature rathika temple-shrine friezes (12+12 miniature spires + tiny seated figures!)
  - Enhanced dual-tier 11-spire Sanctum doorway uttaranga lintel frieze + inner sanctum lintel
  - Deeply carved lion/vyala & floral scroll Sanctum udumbara threshold step
  - Staggered hand-dressed beveled ashlar masonry courses along both South (Y=-3.54) & North (Y=+3.54)
    interior walls, engaged wall pilasters aligned to all 4 pillar bays, and deep rectangular wall
    niches — with 100% clean openings + stone reveal frames around ALL 4 perforated jali windows and
    the South wall standing Jina (SC-30).

Outputs:
  1. output/master-reconstruction/architecture/Master_Interior_Architecture_Beams_Ceilings_Walls.glb
  2. sites/maladevi-research-xr/public/assets/lod0/heroes/hyper-master-interior-architecture.mxr.gz
  3. Registers `hyper-master-interior-architecture` in hyperdetail-packs.json (interior_auto=True).

Strictly read-only against canonical v57 master (SHA256 verified before & after).
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import random
import struct
import time
from math import cos, pi, sin
from pathlib import Path

import numpy as np

START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"
OUT_ASSETS = APP_ROOT / "public/assets"
ARCH_OUT_DIR = REPO_ROOT / "output/master-reconstruction/architecture"
ARCH_OUT_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check v57 SHA256 mismatch!"


class FastMeshBuilder:
    """Pure NumPy watertight solid mesh builder (Blender coords: +X East, +Y North, +Z Up)."""

    def __init__(self):
        self.pos_chunks: list[np.ndarray] = []
        self.idx_chunks: list[np.ndarray] = []
        self.v_offset = 0

    def add_mesh(self, verts: np.ndarray, tris: np.ndarray):
        v = np.asarray(verts, dtype=np.float32)
        t = np.asarray(tris, dtype=np.uint32)
        if len(v) == 0 or len(t) == 0:
            return
        self.pos_chunks.append(v)
        self.idx_chunks.append(t + self.v_offset)
        self.v_offset += len(v)

    def add_bevel_box(self, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float, bevel: float = 0.008):
        """Chamfered 3D ashlar block with crisp edge bevels for light-catching raking shadows."""
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        b = min(bevel, hx * 0.35, hy * 0.35, hz * 0.35)
        if b < 1e-4:
            # Plain box
            v = np.array([
                [cx - hx, cy - hy, cz - hz], [cx + hx, cy - hy, cz - hz],
                [cx + hx, cy + hy, cz - hz], [cx - hx, cy + hy, cz - hz],
                [cx - hx, cy - hy, cz + hz], [cx + hx, cy - hy, cz + hz],
                [cx + hx, cy + hy, cz + hz], [cx - hx, cy + hy, cz + hz],
            ], dtype=np.float32)
            t = np.array([
                [0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7],
                [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6],
                [1, 2, 6], [1, 6, 5], [3, 0, 4], [3, 4, 7],
            ], dtype=np.uint32)
            self.add_mesh(v, t)
            return

        # 4-ring beveled prism along Z: bottom cap, lower shoulder, upper shoulder, top cap
        zs = [cz - hz, cz - hz + b, cz + hz - b, cz + hz]
        rxs = [hx - b, hx, hx, hx - b]
        rys = [hy - b, hy, hy, hy - b]
        verts = []
        for z, rx, ry in zip(zs, rxs, rys):
            # 8 chamfered corners around perimeter
            bx = min(b, rx * 0.4)
            by = min(b, ry * 0.4)
            ring = [
                (cx - rx + bx, cy - ry, z), (cx + rx - bx, cy - ry, z),
                (cx + rx, cy - ry + by, z), (cx + rx, cy + ry - by, z),
                (cx + rx - bx, cy + ry, z), (cx - rx + bx, cy + ry, z),
                (cx - rx, cy + ry - by, z), (cx - rx, cy - ry + by, z),
            ]
            verts.extend(ring)
        # Bottom & top center
        bot_c = len(verts)
        verts.append((cx, cy, cz - hz))
        top_c = len(verts)
        verts.append((cx, cy, cz + hz))

        tris = []
        for r in range(3):
            b0 = r * 8
            b1 = (r + 1) * 8
            for k in range(8):
                kn = (k + 1) % 8
                tris.append((b0 + k, b0 + kn, b1 + kn))
                tris.append((b0 + k, b1 + kn, b1 + k))
        for k in range(8):
            kn = (k + 1) % 8
            tris.append((bot_c, kn, k))
            tris.append((top_c, 24 + k, 24 + kn))
        self.add_mesh(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32))

    def add_lathe_z(self, cx: float, cy: float, cz: float, profile: list[tuple[float, float]],
                    seg: int = 32, flutes: int = 0, flute_amp: float = 0.0,
                    cap_bot: bool = True, cap_top: bool = True):
        """Revolved vertical solid around Z axis (profile = [(radius, dz), ...])."""
        nr = len(profile)
        ang = np.linspace(0, 2 * pi, seg, endpoint=False)
        ca = np.cos(ang)
        sa = np.sin(ang)
        mod = 1.0 + flute_amp * np.cos(flutes * ang) if flutes > 0 else np.ones(seg)
        verts = np.zeros((nr * seg + 2, 3), dtype=np.float32)
        for j, (r, dz) in enumerate(profile):
            rad = r * mod
            i0 = j * seg
            verts[i0:i0 + seg, 0] = cx + rad * ca
            verts[i0:i0 + seg, 1] = cy + rad * sa
            verts[i0:i0 + seg, 2] = cz + dz
        bot_c = nr * seg
        top_c = nr * seg + 1
        verts[bot_c] = (cx, cy, cz + profile[0][1])
        verts[top_c] = (cx, cy, cz + profile[-1][1])

        tris = []
        for j in range(nr - 1):
            r0 = j * seg
            r1 = (j + 1) * seg
            for k in range(seg):
                kn = (k + 1) % seg
                tris.append((r0 + k, r0 + kn, r1 + kn))
                tris.append((r0 + k, r1 + kn, r1 + k))
        if cap_bot and profile[0][0] > 1e-4:
            for k in range(seg):
                tris.append((bot_c, (k + 1) % seg, k))
        if cap_top and profile[-1][0] > 1e-4:
            r_last = (nr - 1) * seg
            for k in range(seg):
                tris.append((top_c, r_last + k, r_last + (k + 1) % seg))
        self.add_mesh(verts, np.array(tris, dtype=np.uint32))

    def add_ellipsoid(self, cx: float, cy: float, cz: float, rx: float, ry: float, rz: float, nu: int = 12, nv: int = 8):
        us = np.linspace(0, 2 * pi, nu, endpoint=False)
        vs = np.linspace(-pi * 0.5, pi * 0.5, nv + 1)
        verts = [(cx, cy, cz - rz)]
        for j in range(1, nv):
            cv, sv = cos(vs[j]), sin(vs[j])
            for u in us:
                verts.append((cx + rx * cv * cos(u), cy + ry * cv * sin(u), cz + rz * sv))
        top_i = len(verts)
        verts.append((cx, cy, cz + rz))
        tris = []
        for k in range(nu):
            kn = (k + 1) % nu
            tris.append((0, 1 + kn, 1 + k))
        for j in range(nv - 2):
            r0 = 1 + j * nu
            r1 = 1 + (j + 1) * nu
            for k in range(nu):
                kn = (k + 1) % nu
                tris.append((r0 + k, r0 + kn, r1 + kn))
                tris.append((r0 + k, r1 + kn, r1 + k))
        r_last = 1 + (nv - 2) * nu
        for k in range(nu):
            kn = (k + 1) % nu
            tris.append((top_i, r_last + k, r_last + kn))
        self.add_mesh(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32))

    def add_transformed(self, sub: "FastMeshBuilder", ox: float, oy: float, oz: float, rot_z: float):
        if not sub.pos_chunks:
            return
        v = np.concatenate(sub.pos_chunks, axis=0)
        t = np.concatenate(sub.idx_chunks, axis=0)
        c, s = cos(rot_z), sin(rot_z)
        vx = v[:, 0] * c - v[:, 1] * s + ox
        vy = v[:, 0] * s + v[:, 1] * c + oy
        vz = v[:, 2] + oz
        out = np.column_stack((vx, vy, vz)).astype(np.float32)
        self.add_mesh(out, t)

    def build_arrays(self) -> tuple[np.ndarray, np.ndarray]:
        return np.concatenate(self.pos_chunks, axis=0), np.concatenate(self.idx_chunks, axis=0)


# ==============================================================================
# 1. MINIATURE RATHIKA SHRINE UNIT (LOCAL: width along X, relief depth along +Y, height along +Z)
# ==============================================================================
def make_mini_rathika_shrine(w: float = 0.22, h: float = 0.25, depth: float = 0.068, with_figure: bool = True) -> FastMeshBuilder:
    """Single deeply sculpted Pratihara miniature temple shrine (pilasters, seated figure, stepped udgama spire & amalaka)."""
    b = FastMeshBuilder()
    # Back stone plaque & moulded plinth sill
    b.add_bevel_box(0.0, depth * 0.14, h * 0.50, w * 0.98, depth * 0.28, h * 0.98, 0.004)
    b.add_bevel_box(0.0, depth * 0.52, h * 0.06, w * 0.94, depth * 0.88, h * 0.10, 0.004)

    # Flanking carved colonnettes (stambhika) framing deep recessed niche
    px = w * 0.36
    for s in (-1, 1):
        b.add_bevel_box(s * px, depth * 0.52, h * 0.14, w * 0.16, depth * 0.72, h * 0.09, 0.003)
        b.add_lathe_z(
            s * px, depth * 0.54, h * 0.18,
            [(w * 0.062, 0.0), (w * 0.052, h * 0.26), (w * 0.072, h * 0.33), (w * 0.056, h * 0.38)],
            seg=10, flutes=8, flute_amp=0.05,
        )
        b.add_bevel_box(s * px, depth * 0.56, h * 0.58, w * 0.17, depth * 0.78, h * 0.07, 0.003)

    # Projecting lintel eave (chhadya) above niche
    b.add_bevel_box(0.0, depth * 0.62, h * 0.65, w * 0.96, depth * 0.96, h * 0.075, 0.005)

    # 3-tier miniature Nagara shikhara spire (udgama) with central gavaksha & crowning ribbed amalaka
    for tier, (tw_f, tz_f, th_f, td_f) in enumerate([
        (0.84, 0.73, 0.09, 0.88),
        (0.62, 0.82, 0.09, 0.78),
        (0.40, 0.90, 0.08, 0.68),
    ]):
        b.add_bevel_box(0.0, depth * 0.45 * td_f + depth * 0.12, h * tz_f, w * tw_f, depth * 0.75 * td_f, h * th_f, 0.004)
        # Central carved horseshoe gavaksha boss
        b.add_ellipsoid(0.0, depth * (0.72 - tier * 0.08), h * tz_f, w * tw_f * 0.24, depth * 0.24, h * th_f * 0.48, 8, 6)

    # Miniature crowning ribbed amalaka + kalasha finial
    b.add_lathe_z(
        0.0, depth * 0.48, h * 0.94,
        [(w * 0.10, 0.0), (w * 0.17, h * 0.025), (w * 0.17, h * 0.055), (w * 0.08, h * 0.075), (w * 0.09, h * 0.105), (w * 0.02, h * 0.13)],
        seg=12, flutes=12, flute_amp=0.14,
    )

    # Miniature seated anatomical figure inside niche (head + shoulders + torso + crossed legs + halo!)
    if with_figure:
        fy = depth * 0.42
        # Lotus seat & crossed legs
        b.add_ellipsoid(0.0, fy + 0.008, h * 0.20, w * 0.22, depth * 0.30, h * 0.055, 10, 6)
        # Sculpted torso & chest
        b.add_ellipsoid(0.0, fy + 0.006, h * 0.34, w * 0.115, depth * 0.24, h * 0.11, 10, 6)
        # Shoulders & bent arms resting in meditation/blessing mudra
        for s in (-1, 1):
            b.add_ellipsoid(s * w * 0.14, fy + 0.006, h * 0.36, w * 0.048, depth * 0.18, h * 0.08, 8, 5)
            b.add_ellipsoid(s * w * 0.11, fy + 0.015, h * 0.26, w * 0.068, depth * 0.18, h * 0.038, 8, 5)
        # Carved head & tiered mukuta crown
        b.add_ellipsoid(0.0, fy + 0.012, h * 0.49, w * 0.075, depth * 0.24, h * 0.065, 10, 6)
        b.add_lathe_z(0.0, fy + 0.008, h * 0.53, [(w * 0.068, 0.0), (w * 0.050, h * 0.05), (w * 0.020, h * 0.08)], seg=8)
    return b


def add_dual_tier_rathika_beam_face(
    builder: FastMeshBuilder,
    x0: float, y0: float, x1: float, y1: float,
    z_bot: float, z_top: float,
    facing_rot_z: float,
    n_units: int,
    depth: float = 0.072,
):
    """Builds a full-length dual-tier miniature rathika frieze + beaded dentil cornices along an architrave face."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux = (x1 - x0) / max(1e-6, length)
    uy = (y1 - y0) / max(1e-6, length)
    # Outward normal direction for facing_rot_z (local +Y maps to (-sin, cos))
    nx, ny = -sin(facing_rot_z), cos(facing_rot_z)
    h_tot = z_top - z_bot

    sub = FastMeshBuilder()
    # Continuous bottom lotus-petal soffit lip + beaded dentil rail
    sub.add_bevel_box(0.0, depth * 0.45, 0.025, length, depth * 0.95, 0.048, 0.006)
    n_beads = max(12, int(length / 0.085))
    for k in range(n_beads):
        bx = -length * 0.49 + (k + 0.5) * (length * 0.98 / n_beads)
        sub.add_ellipsoid(bx, depth * 0.92, 0.058, 0.024, 0.022, 0.022, 8, 5)

    # Lower tier miniature rathikas
    unit_w = (length * 0.98) / n_units
    tier1_h = h_tot * 0.42
    unit1 = make_mini_rathika_shrine(w=unit_w * 0.94, h=tier1_h, depth=depth, with_figure=True)
    for k in range(n_units):
        lx = -length * 0.49 + (k + 0.5) * unit_w
        sub.add_transformed(unit1, lx, 0.0, 0.078, 0.0)

    # Mid dividing stepped cornice (kapota)
    z_mid = 0.078 + tier1_h + 0.028
    sub.add_bevel_box(0.0, depth * 0.58, z_mid, length, depth * 1.16, 0.046, 0.006)

    # Upper tier miniature rathikas (slightly taller spire crowns!)
    tier2_h = h_tot - (z_mid + 0.022) - 0.035
    unit2 = make_mini_rathika_shrine(w=unit_w * 0.94, h=max(0.16, tier2_h), depth=depth * 0.95, with_figure=True)
    for k in range(n_units):
        lx = -length * 0.49 + (k + 0.5) * unit_w
        sub.add_transformed(unit2, lx, 0.0, z_mid + 0.024, 0.0)

    # Top crowning moulding band
    sub.add_bevel_box(0.0, depth * 0.50, h_tot - 0.018, length, depth * 1.02, 0.036, 0.005)

    # Place centered on (mid_x, mid_y, z_bot) with local +X along (ux, uy) and local +Y along (nx, ny)
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    # Verify handedness: rot_z such that local +X -> (ux, uy) AND local +Y -> (nx, ny)
    rot_x = math.atan2(uy, ux)
    # Check if (-sin(rot_x), cos(rot_x)) agrees with (nx, ny); if reversed, flip beam endpoints
    if (-sin(rot_x) * nx + cos(rot_x) * ny) < 0:
        rot_x = math.atan2(-uy, -ux)
    builder.add_transformed(sub, mx, my, z_bot, rot_x)


# ==============================================================================
# 2. COFFERED NABHI-CHHANDA MULTI-RING LOTUS CEILING DOME + SQUINCH PENDENTIVES
# ==============================================================================
def add_nabhi_chhanda_lotus_dome(builder: FastMeshBuilder, cx: float, cy: float, z_frame: float, rx: float, ry: float):
    """Deeply carved multi-tier octagonal/circular lotus ceiling dome (Image #2 top center).

    Hung cleanly at z_frame (5.84) stepping down to 5.56 with central carved lotus pendant to 5.44,
    completely covering any flat LOD2 slab above while clearing all pillar capitals (Z<=5.46)!
    """
    # 1. Recessed upper stone backing coffering slab so zero sky/orange gaps ever peek through
    builder.add_bevel_box(cx, cy, z_frame + 0.04, rx * 2.04, ry * 2.04, 0.08, 0.008)

    # 2. Outer square-to-octagon carved frame beams & 4 corner scroll/kirtimukha squinch triangles
    rim_t = 0.14
    builder.add_bevel_box(cx, cy - ry + rim_t * 0.5, z_frame - 0.05, rx * 2.02, rim_t, 0.12, 0.010)
    builder.add_bevel_box(cx, cy + ry - rim_t * 0.5, z_frame - 0.05, rx * 2.02, rim_t, 0.12, 0.010)
    builder.add_bevel_box(cx - rx + rim_t * 0.5, cy, z_frame - 0.05, rim_t, ry * 2.02, 0.12, 0.010)
    builder.add_bevel_box(cx + rx - rim_t * 0.5, cy, z_frame - 0.05, rim_t, ry * 2.02, 0.12, 0.010)

    # 4 corner diagonal triangular squinch slabs + carved rosette bosses
    r_oct = min(rx, ry) * 0.96
    for sx in (-1, 1):
        for sy in (-1, 1):
            # Diagonal squinch beam across each corner
            ang = math.atan2(-sy, -sx) + pi * 0.5
            sub_sq = FastMeshBuilder()
            sub_sq.add_bevel_box(0.0, 0.0, 0.0, r_oct * 0.92, 0.24, 0.11, 0.010)
            # Carved corner floral rosette medallion on squinch underside
            sub_sq.add_lathe_z(
                0.0, 0.0, -0.095,
                [(0.02, 0.0), (0.09, 0.02), (0.14, 0.045), (0.16, 0.06)],
                seg=18, flutes=12, flute_amp=0.14,
            )
            builder.add_transformed(sub_sq, cx + sx * (rx * 0.66), cy + sy * (ry * 0.66), z_frame - 0.07, ang)

    # 3. 5 concentric stepped lotus-petal rings (kshipta-vitana) with individual carved lotus petals & pearls!
    ring_specs = [
        (r_oct * 0.96, r_oct * 0.78, z_frame - 0.15, 32, 0.068),
        (r_oct * 0.80, r_oct * 0.62, z_frame - 0.10, 28, 0.062),
        (r_oct * 0.64, r_oct * 0.45, z_frame - 0.05, 22, 0.056),
        (r_oct * 0.47, r_oct * 0.28, z_frame - 0.01, 16, 0.050),
        (r_oct * 0.30, r_oct * 0.12, z_frame + 0.02, 12, 0.044),
    ]
    for r_out, r_in, zr, n_petals, drop in ring_specs:
        # Carved scalloped annular stone ring
        prof = [
            (r_out, 0.09), (r_out, 0.01), (r_out - 0.03, -drop * 0.55),
            (r_in + 0.03, -drop * 0.62), (r_in, 0.0), (r_in, 0.09),
        ]
        builder.add_lathe_z(cx, cy, zr, prof, seg=max(36, n_petals * 2), flutes=n_petals, flute_amp=0.045, cap_bot=False, cap_top=False)
        # Individual plump sculpted lotus petals & intervening pearl bosses around ring underside
        r_mid = (r_out + r_in) * 0.5
        petal_w = (2 * pi * r_mid / n_petals) * 0.44
        petal_len = (r_out - r_in) * 0.46
        for k in range(n_petals):
            a = 2 * pi * k / n_petals
            px = cx + r_mid * cos(a)
            py = cy + r_mid * sin(a)
            sub_p = FastMeshBuilder()
            # Sculpted concave-tipped lotus petal leaf
            sub_p.add_ellipsoid(0.0, 0.0, 0.0, petal_len, petal_w, drop * 0.42, 10, 6)
            sub_p.add_ellipsoid(-petal_len * 0.45, 0.0, -drop * 0.14, petal_len * 0.48, petal_w * 0.62, drop * 0.30, 8, 5)
            # Outer beaded pearl border dot
            sub_p.add_ellipsoid(petal_len * 0.92, 0.0, -drop * 0.08, 0.024, 0.024, 0.022, 8, 5)
            builder.add_transformed(sub_p, px, py, zr - drop * 0.45, a)

    # 4. Central multi-tier drooping Padma-sila lotus bud pendant
    builder.add_lathe_z(
        cx, cy, z_frame - 0.34,
        [
            (0.008, 0.00), (0.045, 0.035), (0.095, 0.085), (0.075, 0.135),
            (0.155, 0.195), (0.190, 0.255), (0.140, 0.310), (0.185, 0.350),
        ],
        seg=28, flutes=14, flute_amp=0.11,
    )


def add_coffered_rosette_bay(builder: FastMeshBuilder, x0: float, x1: float, y0: float, y1: float, z_ceil: float, nx: int, ny: int):
    """Deeply coffered square stone ceiling bay with sculpted lotus medallions inside each coffer."""
    w = (x1 - x0) / nx
    d = (y1 - y0) / ny
    # Upper stone backing lid
    builder.add_bevel_box((x0 + x1) * 0.5, (y0 + y1) * 0.5, z_ceil + 0.03, (x1 - x0) + 0.04, (y1 - y0) + 0.04, 0.07, 0.006)
    # Coffer cross ribs
    rib_w = 0.095
    for i in range(nx + 1):
        builder.add_bevel_box(x0 + i * w, (y0 + y1) * 0.5, z_ceil - 0.04, rib_w, y1 - y0, 0.10, 0.008)
    for j in range(ny + 1):
        builder.add_bevel_box((x0 + x1) * 0.5, y0 + j * d, z_ceil - 0.04, x1 - x0, rib_w, 0.10, 0.008)
    # Lotus rosette in each coffer
    r_ros = min(w, d) * 0.30
    for i in range(nx):
        for j in range(ny):
            rx = x0 + (i + 0.5) * w
            ry = y0 + (j + 0.5) * d
            builder.add_lathe_z(
                rx, ry, z_ceil - 0.075,
                [(0.015, 0.0), (r_ros * 0.45, 0.025), (r_ros * 0.85, 0.045), (r_ros, 0.070)],
                seg=20, flutes=12, flute_amp=0.14,
            )


# ==============================================================================
# 3. HAND-DRESSED ASHLAR INTERIOR HALL WALLS + ENGAGED PILASTERS + WALL NICHES
# ==============================================================================
def add_ashlar_interior_walls(builder: FastMeshBuilder):
    """Builds staggered 3D beveled sandstone ashlar wall blocks along both South (Y=-3.55) and North (Y=+3.55)
    interior walls of the Gudhamandapa, with engaged wall pilasters & deep recessed rectangular niches —
    while keeping ALL 4 perforated stone jali windows and Standing Jina SC-30 100% open & cleanly framed!
    """
    rng = random.Random(202602)

    # Clear openings (x_min, x_max, z_min, z_max) to leave 100% unobstructed on each wall
    south_cutouts = [
        (0.32, 2.12, 3.35, 4.73),   # Perforated stone jali 704 -1
        (4.86, 6.66, 3.70, 5.08),   # Perforated stone jali 905 -1
        (1.94, 2.86, 1.28, 3.66),   # Standing Jina SC-30 against south wall
        (0.76, 1.66, 1.92, 3.12),   # Deep recessed rectangular wall niche below jali 704 -1 (Image #2 left!)
        (5.30, 6.18, 1.92, 3.12),   # Deep recessed rectangular wall niche below jali 905 -1
    ]
    north_cutouts = [
        (0.32, 2.12, 3.70, 5.08),   # Perforated stone jali 704 1
        (4.86, 6.66, 3.70, 5.08),   # Perforated stone jali 905 1
        (0.76, 1.66, 1.92, 3.12),   # Deep recessed rectangular wall niche (Image #2 right!)
        (5.30, 6.18, 1.92, 3.12),   # Deep recessed rectangular wall niche (foreground right!)
    ]

    for side, y_wall, cutouts, jali_boxes, niche_boxes in [
        (-1, -3.535, south_cutouts, [(0.32, 2.12, 3.35, 4.73), (4.86, 6.66, 3.70, 5.08)], [(0.76, 1.66, 1.92, 3.12), (5.30, 6.18, 1.92, 3.12)]),
        (+1, +3.535, north_cutouts, [(0.32, 2.12, 3.70, 5.08), (4.86, 6.66, 3.70, 5.08)], [(0.76, 1.66, 1.92, 3.12), (5.30, 6.18, 1.92, 3.12)]),
    ]:
        # Staggered ashlar masonry courses from X=-0.52 to X=7.48, Z=1.30 to Z=5.62
        course_h = 0.24
        n_courses = 18
        for r in range(n_courses):
            z0 = 1.30 + r * course_h
            z1 = z0 + course_h
            zc = (z0 + z1) * 0.5
            x = -0.52 - (0.28 if (r % 2 == 1) else 0.0)
            while x < 7.48:
                bw = rng.uniform(0.52, 0.78)
                bx0 = max(-0.52, x)
                bx1 = min(7.48, x + bw)
                x += bw
                if bx1 - bx0 < 0.10:
                    continue
                # Split segment around any overlapping cutouts cleanly!
                segs = [(bx0, bx1)]
                for cx0, cx1, cz0, cz1 in cutouts:
                    if z1 <= cz0 + 0.005 or z0 >= cz1 - 0.005:
                        continue
                    new_segs = []
                    for s0, s1 in segs:
                        if s1 <= cx0 or s0 >= cx1:
                            new_segs.append((s0, s1))
                        else:
                            if s0 < cx0 - 0.04:
                                new_segs.append((s0, cx0))
                            if s1 > cx1 + 0.04:
                                new_segs.append((cx1, s1))
                    segs = new_segs
                for s0, s1 in segs:
                    if s1 - s0 < 0.06:
                        continue
                    # Flush hand-chiseled medieval ashlar masonry (±2.5mm stone variance, 4mm tight mortar joints, 2.8mm crisp chisel edge!)
                    d_var = rng.uniform(-0.0025, 0.0030)
                    yc = y_wall - side * (0.045 + d_var)
                    builder.add_bevel_box((s0 + s1) * 0.5, yc, zc, (s1 - s0) - 0.0045, 0.092, course_h - 0.0045, 0.0028)

        # Crisp dressed stone reveal frames around both perforated stone jalis (leaving interior 100% open!)
        for jx0, jx1, jz0, jz1 in jali_boxes:
            ft = 0.085
            fd = 0.16
            yc = y_wall - side * 0.055
            builder.add_bevel_box((jx0 + jx1) * 0.5, yc, jz0 - ft * 0.45, (jx1 - jx0) + ft * 2.0, fd, ft, 0.008)
            builder.add_bevel_box((jx0 + jx1) * 0.5, yc, jz1 + ft * 0.45, (jx1 - jx0) + ft * 2.0, fd, ft, 0.008)
            builder.add_bevel_box(jx0 - ft * 0.45, yc, (jz0 + jz1) * 0.5, ft, fd, (jz1 - jz0), 0.008)
            builder.add_bevel_box(jx1 + ft * 0.45, yc, (jz0 + jz1) * 0.5, ft, fd, (jz1 - jz0), 0.008)

        # Deep recessed rectangular ashlar wall niches (Image #2 left & right walls!)
        for nx0, nx1, nz0, nz1 in niche_boxes:
            ft = 0.095
            yc = y_wall - side * 0.058
            # Recessed dark shadow back-slab slightly behind wall plane + surround frame
            builder.add_bevel_box((nx0 + nx1) * 0.5, y_wall + side * 0.02, (nz0 + nz1) * 0.5, (nx1 - nx0) + 0.04, 0.05, (nz1 - nz0) + 0.04, 0.004)
            builder.add_bevel_box((nx0 + nx1) * 0.5, yc, nz0 - ft * 0.4, (nx1 - nx0) + ft * 2.2, 0.18, ft * 1.15, 0.009)
            builder.add_bevel_box((nx0 + nx1) * 0.5, yc, nz1 + ft * 0.4, (nx1 - nx0) + ft * 2.2, 0.18, ft * 1.25, 0.009)
            builder.add_bevel_box(nx0 - ft * 0.4, yc, (nz0 + nz1) * 0.5, ft, 0.16, (nz1 - nz0), 0.008)
            builder.add_bevel_box(nx1 + ft * 0.4, yc, (nz0 + nz1) * 0.5, ft, 0.16, (nz1 - nz0), 0.008)

        # Engaged stone wall pilasters aligned opposite the 4 hall pillar rows (Image #2 right wall!)
        for px in (6.773, 5.220, 1.830, 0.560):
            py_base = y_wall - side * 0.17
            # Stepped khura-kumbha base
            builder.add_bevel_box(px, py_base, 1.44, 0.64, 0.36, 0.30, 0.012)
            builder.add_bevel_box(px, py_base, 1.72, 0.54, 0.30, 0.26, 0.010)
            # Main square pilaster shaft with horizontal carved moulding bands
            builder.add_bevel_box(px, py_base + side * 0.02, 3.40, 0.46, 0.26, 3.12, 0.010)
            for zb in (2.35, 3.25, 4.15, 4.78):
                builder.add_bevel_box(px, py_base, zb, 0.52, 0.31, 0.10, 0.009)
            # Ribbed cushion + stepped bracket capital supporting transverse beam
            builder.add_bevel_box(px, py_base - side * 0.02, 5.04, 0.58, 0.36, 0.18, 0.014)
            builder.add_bevel_box(px, py_base - side * 0.05, 5.24, 0.68, 0.44, 0.18, 0.014)
            builder.add_bevel_box(px, py_base - side * 0.08, 5.40, 0.78, 0.50, 0.14, 0.012)

    # Interior West wall framing the Sanctum doorway — flush hand-dressed sandstone courses (Image #2!)
    for y_lo, y_hi in [(-2.12, -1.04), (1.04, 2.12)]:
        for r in range(18):
            z0 = 1.30 + r * 0.24
            zc = z0 + 0.12
            if zc > 5.42:
                continue
            mid = (y_lo + y_hi) * 0.5
            span = (y_hi - y_lo)
            d_v = rng.uniform(-0.0025, 0.0028)
            if r % 2 == 0:
                builder.add_bevel_box(-0.74 + d_v, y_lo + span * 0.25, zc, 0.09, span * 0.492, 0.235, 0.0028)
                builder.add_bevel_box(-0.74 - d_v, y_lo + span * 0.75, zc, 0.09, span * 0.492, 0.235, 0.0028)
            else:
                builder.add_bevel_box(-0.74 + d_v, mid, zc, 0.09, span * 0.990, 0.235, 0.0028)

    # Crisply carved Sanctum Pancasakha vertical jamb bands (Ratna-sakha lozenges & Patra-sakha floral scrolls!)
    for side in (-1.0, 1.0):
        # Inner floral scroll band (y = ±0.64) + outer diamond lozenge band (y = ±0.92), z = 2.48..4.52
        for k in range(18):
            zk = 2.54 + k * 0.112
            # Sculpted diamond ratna lozenge + bead on outer jamb
            builder.add_bevel_box(-0.71, side * 0.92, zk, 0.055, 0.078, 0.078, 0.012)
            builder.add_ellipsoid(-0.68, side * 0.92, zk, 0.022, 0.024, 0.024, 8, 6)
            # Sculpted lotus rosette whorl on inner patra-sakha jamb
            builder.add_bevel_box(-0.71, side * 0.66, zk, 0.050, 0.088, 0.096, 0.006)
            builder.add_ellipsoid(-0.682, side * 0.66, zk, 0.020, 0.032, 0.032, 10, 6)
            # Fine vertical beaded astragal cord separating sakhas
            builder.add_ellipsoid(-0.695, side * 0.79, zk, 0.016, 0.016, 0.026, 8, 5)


# ==============================================================================
# 4. CARVED SANCTUM UDUMBARA THRESHOLD STEP (LIONS / VYALAS + FLORAL SCROLLS)
# ==============================================================================
def add_carved_sanctum_threshold(builder: FastMeshBuilder):
    """Deeply carved Udumbara threshold step at Sanctum doorway (cleanly clear of SC-03/SC-06 jamb feet!)."""
    # Main moulded threshold riser block (width 1.06m fits cleanly between inner jambs y=±0.54!)
    builder.add_bevel_box(-0.67, 0.0, 1.38, 0.20, 1.06, 0.20, 0.012)
    builder.add_bevel_box(-0.63, 0.0, 1.48, 0.24, 1.10, 0.045, 0.008)
    # Central projecting Mandaraka floral lotus boss
    builder.add_lathe_z(
        -0.54, 0.0, 1.29,
        [(0.17, 0.0), (0.20, 0.05), (0.18, 0.12), (0.13, 0.17), (0.04, 0.19)],
        seg=24, flutes=12, flute_amp=0.10,
    )
    # Flanking sculpted guardian lion/vyala reliefs on the threshold step (Image #2 lower left/right!)
    for s in (-1, 1):
        ly = s * 0.36
        builder.add_ellipsoid(-0.57, ly, 1.37, 0.062, 0.12, 0.055, 10, 7)
        builder.add_ellipsoid(-0.56, ly - s * 0.08, 1.42, 0.055, 0.052, 0.055, 10, 7)
        builder.add_ellipsoid(-0.56, ly + s * 0.09, 1.36, 0.052, 0.056, 0.046, 10, 6)
        for k in range(3):
            wy = s * (0.18 + k * 0.068)
            builder.add_ellipsoid(-0.56, wy, 1.33, 0.024, 0.030, 0.030, 8, 6)


# ==============================================================================
# ASSEMBLE ALL INTERIOR ARCHITECTURAL MASTER COMPONENTS
# ==============================================================================
print("=== Building Master Interior Architecture (Beams, Nabhi-Chhanda Dome, Uttaranga, Ashlar Walls) ===", flush=True)
arch = FastMeshBuilder()

# 1. Dual-Tier Miniature Rathika Friezes on ALL Longitudinal & Transverse Hall Architrave Beams!
# Positioned Z=5.26..5.84 so the dual-tier rathika friezes & lotus ceiling dome frame the upper third just like Image #2!
add_dual_tier_rathika_beam_face(arch, 0.56, -1.285, 6.77, -1.285, 5.26, 5.82, facing_rot_z=0.0, n_units=26, depth=0.072)
add_dual_tier_rathika_beam_face(arch, 6.77, 1.352, 0.56, 1.352, 5.26, 5.82, facing_rot_z=pi, n_units=26, depth=0.072)

# Transverse beams East-facing faces (+X -> rot_z=-pi/2) across entire nave + side aisles!
add_dual_tier_rathika_beam_face(arch, 2.18, -3.42, 2.18, 3.42, 5.26, 5.84, facing_rot_z=-pi / 2, n_units=28, depth=0.080)
add_dual_tier_rathika_beam_face(arch, 1.48, 3.42, 1.48, -3.42, 5.26, 5.84, facing_rot_z=pi / 2, n_units=28, depth=0.070)
add_dual_tier_rathika_beam_face(arch, 5.56, -3.42, 5.56, 3.42, 5.26, 5.84, facing_rot_z=-pi / 2, n_units=28, depth=0.080)
add_dual_tier_rathika_beam_face(arch, 4.87, 3.42, 4.87, -3.42, 5.26, 5.84, facing_rot_z=pi / 2, n_units=28, depth=0.070)
add_dual_tier_rathika_beam_face(arch, 0.91, -3.42, 0.91, 3.42, 5.26, 5.84, facing_rot_z=-pi / 2, n_units=28, depth=0.074)

# Heavy carved stone soffit bands beneath the beams (catching crisp diagonal light, Image #2!)
for bx in (5.22, 1.83, 0.56):
    arch.add_bevel_box(bx, 0.0, 5.265, 0.72, 6.95, 0.06, 0.010)
for by in (-1.625, 1.692):
    arch.add_bevel_box(3.66, by, 5.265, 6.65, 0.70, 0.06, 0.010)

# 2. Hero Central Nabhi-Chhanda Coffered Lotus Ceiling Dome (X=2.20..4.86, Y=-1.28..+1.34, Z=5.72 down to 5.34!)
add_nabhi_chhanda_lotus_dome(arch, cx=3.53, cy=0.03, z_frame=5.72, rx=1.33, ry=1.31)
# Front Nave Bay Coffered Quatrefoil Lotus Ceiling (X=5.58..6.44, Y=-1.28..+1.34)
add_coffered_rosette_bay(arch, 5.58, 6.44, -1.28, 1.34, z_ceil=5.68, nx=2, ny=4)
# Rear Antarala Coffered Ceiling (X=0.92..1.47, Y=-1.28..+1.34)
add_coffered_rosette_bay(arch, 0.92, 1.47, -1.28, 1.34, z_ceil=5.68, nx=1, ny=4)
# South & North Side-Aisle Coffered Stone Ceilings
add_coffered_rosette_bay(arch, 0.92, 4.86, -3.46, -1.98, z_ceil=5.58, nx=5, ny=2)
add_coffered_rosette_bay(arch, 0.92, 4.86, 2.04, 3.46, z_ceil=5.58, nx=5, ny=2)

# 3. Enhanced Dual-Tier 11-Spire Sanctum Doorway Uttaranga Lintel Frieze (Image #2 center!)
add_dual_tier_rathika_beam_face(arch, -0.73, -1.03, -0.73, 1.03, 4.54, 5.20, facing_rot_z=-pi / 2, n_units=11, depth=0.082)
# Inner Sanctum lintel frieze visible inside dark Garbhagriha above Seated Jina (Image #2!)
add_dual_tier_rathika_beam_face(arch, -1.65, -0.92, -1.65, 0.92, 4.18, 4.58, facing_rot_z=-pi / 2, n_units=9, depth=0.065)

# 4. Carved Udumbara Sanctum Threshold Step with Guardian Lions & Floral Scrolls
add_carved_sanctum_threshold(arch)

# 5. Staggered Hand-Dressed Ashlar Interior Hall Walls, Engaged Pilasters & Recessed Rectangular Wall Niches
add_ashlar_interior_walls(arch)

pos_bl, tris = arch.build_arrays()
print(f"Built Master Interior Architecture: {len(pos_bl):,} verts | {len(tris):,} tris in {time.time()-START:.2f}s", flush=True)


def compute_normals_and_export(pos_bl: np.ndarray, tris: np.ndarray, glb_path: Path, mxr_path: Path):
    # Convert Blender (+X East, +Y North, +Z Up) -> Three.js/glTF (+X East, +Y Up, +Z South)
    pos_gl = np.empty_like(pos_bl)
    pos_gl[:, 0] = pos_bl[:, 0]
    pos_gl[:, 1] = pos_bl[:, 2]
    pos_gl[:, 2] = -pos_bl[:, 1]

    # Compute crisp geometric face normals, accumulate into per-vertex normals (auto-sharp at bevels!)
    p0 = pos_gl[tris[:, 0]]
    p1 = pos_gl[tris[:, 1]]
    p2 = pos_gl[tris[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fn_len = np.linalg.norm(fn, axis=1, keepdims=True)
    valid = fn_len[:, 0] > 1e-12
    tris = tris[valid]
    fn = fn[valid] / fn_len[valid]

    v_nor = np.zeros_like(pos_gl)
    np.add.at(v_nor, tris[:, 0], fn)
    np.add.at(v_nor, tris[:, 1], fn)
    np.add.at(v_nor, tris[:, 2], fn)
    vl = np.linalg.norm(v_nor, axis=1, keepdims=True)
    bad = vl[:, 0] < 1e-6
    v_nor[bad] = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    vl[bad] = 1.0
    v_nor /= vl

    pos_out = np.ascontiguousarray(pos_gl, dtype="<f4")
    nor_out = np.ascontiguousarray(v_nor, dtype="<f4")
    idx_out = np.ascontiguousarray(tris.ravel(), dtype="<u4")

    # 1. Write standalone Master GLB (Deliverable #1 / #4)
    p_bytes = pos_out.tobytes()
    n_bytes = nor_out.tobytes()
    i_bytes = idx_out.tobytes()
    bin_blob = p_bytes + n_bytes + i_bytes
    pad = (4 - (len(bin_blob) % 4)) % 4
    bin_blob += b"\x00" * pad

    p_min = pos_out.min(axis=0).tolist()
    p_max = pos_out.max(axis=0).tolist()
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "Maladevi Master Interior Architecture Builder (v8master)",
            "extras": {
                "provenance": "target_informed_provisional_3d_completion",
                "reference_target": "Target Image #2 (Gudhamandapa Hall Interior)",
            },
        },
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "Master_Interior_Architecture_Beams_Ceilings_Walls"}],
        "materials": [{
            "name": "Malwa_HandDressed_Sandstone",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.85, 0.72, 0.56, 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.84,
            },
        }],
        "meshes": [{
            "name": "Master_Interior_Architecture_Beams_Ceilings_Walls",
            "primitives": [{
                "attributes": {"POSITION": 0, "NORMAL": 1},
                "indices": 2,
                "material": 0,
            }],
        }],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(p_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": len(p_bytes), "byteLength": len(n_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": len(p_bytes) + len(n_bytes), "byteLength": len(i_bytes), "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(pos_out), "type": "VEC3", "min": p_min, "max": p_max},
            {"bufferView": 1, "componentType": 5126, "count": len(nor_out), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(idx_out), "type": "SCALAR"},
        ],
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf8")
    jpad = (4 - (len(json_bytes) % 4)) % 4
    json_bytes += b" " * jpad
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    glb = (
        b"glTF" + struct.pack("<II", 2, total_len)
        + struct.pack("<I", len(json_bytes)) + b"JSON" + json_bytes
        + struct.pack("<I", len(bin_blob)) + b"BIN\x00" + bin_blob
    )
    glb_path.write_bytes(glb)

    # 2. Write lossless MXRW gzipped pack for WebGL2 viewer
    raw = b"MXRW" + struct.pack("<II", len(pos_out), len(idx_out)) + p_bytes + n_bytes + i_bytes
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    mxr_path.write_bytes(packed)

    bounds = [round(float(x), 4) for x in p_min + p_max]
    center = [round((bounds[i] + bounds[i + 3]) * 0.5, 4) for i in range(3)]
    return {
        "vertices": int(len(pos_out)),
        "triangles": int(len(idx_out) // 3),
        "bytes": int(len(packed)),
        "glb_bytes": int(len(glb)),
        "bounds": bounds,
        "center": center,
    }


glb_out = ARCH_OUT_DIR / "Master_Interior_Architecture_Beams_Ceilings_Walls.glb"
mxr_out = OUT_ASSETS / "lod0/heroes/hyper-master-interior-architecture.mxr.gz"
meta = compute_normals_and_export(pos_bl, tris, glb_out, mxr_out)

# Register pack in hyperdetail-packs.json cleanly (preserving all existing packs!)
hp_path = OUT_ASSETS / "hyperdetail-packs.json"
hp_data = json.loads(hp_path.read_text(encoding="utf8"))
packs = [p for p in hp_data.get("packs", []) if p.get("id") != "hyper-master-interior-architecture"]
packs.append({
    "id": "hyper-master-interior-architecture",
    "file": "lod0/heroes/hyper-master-interior-architecture.mxr.gz",
    "vertices": meta["vertices"],
    "triangles": meta["triangles"],
    "bytes": meta["bytes"],
    "bounds": meta["bounds"],
    "center": meta["center"],
    "material": "sandstone_lod0",
    "always_on": False,
    "interior_auto": True,
    "proximity_auto": False,
    "exterior_only": False,
    "title": "Master Interior Coffered Nabhi-Chhanda Lotus Dome, Dual-Tier Rathika Architraves, 11-Spire Uttaranga & Ashlar Walls",
    "source_objects": [
        "Master_Interior_NabhiChhanda_Lotus_Ceiling_Dome",
        "Master_Interior_DualTier_Rathika_Architrave_Beams",
        "Master_Interior_Sanctum_11Spire_Uttaranga_Lintel",
        "Master_Interior_Udumbara_Lion_Threshold",
        "Master_Interior_Ashlar_Hall_Walls_Pilasters_Niches",
    ],
})
hp_path.write_text(json.dumps({"packs": packs}, indent=2), encoding="utf8")

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"
print(
    f"MASTER_INTERIOR_ARCH_OK: {meta['triangles']:,} tris | GLB {meta['glb_bytes']/1e6:.2f} MB | "
    f"MXRW {meta['bytes']/1e6:.2f} MB gz in {time.time()-START:.1f}s | v57 SHA256 unchanged.",
    flush=True,
)
