"""Build 1:1 High-Relief 4-Face Nagara Shikhara Jalaka, 32-Rib Maha-Amalaka,
East Mandapa Phamsana Roof Ornaments, Porch Pediment & Solid Balcony Roof Returns.

Closes every remaining exterior fidelity gap against User Reference Images #1, #3 & #4:
  1. Full 4-face (East/South/West/North) stepped Pancha-Ratha curvilinear Nagara Shikhara
     cladding tightly fitted onto v57's exact Shikhara envelope (cx=-4.945, cy=0.086, Z=6.35..14.46):
     - Deep 3D horseshoe gavaksha (chandrashala) jalaka lattice with recessed shadow cavities
     - 7 deeply ribbed corner Bhumi-Amalaka cushion disks on all 4 corners
     - 8 flanking Urushringa miniature shoulder spires
     - Hero 32-rib deeply fluted Maha-Amalaka, Chandrika cap & sculpted Kalasha finial (Z=14.32..16.52)
  2. East Front Mandapa Phamsana Roof Ornaments (Z=6.03..9.15) cladded directly onto v57's bare
     100-tri Rev34 Hall tiers 01-06 + ornate East Porch cornice, dual-tier shrine frieze & pediment
     + flanking 3-tier Udgama niche pediments framing SC-28 & SC-29 (Image #1!)
  3. Solid stepped carved stone pyramidal roof-backing returns behind all 5 Balcony Gavaksha crests
     so ZERO floating thin ladder slivers appear edge-on from East Front!

Outputs:
  - output/master-reconstruction/architecture/Master_Shikhara_Jalaka_Amalaka_EastFacade.glb
  - sites/maladevi-research-xr/public/assets/lod0/heroes/hyper-master-shikhara-facade.mxr.gz
  - Registers `hyper-master-shikhara-facade` in hyperdetail-packs.json (always_on=True).

Strictly read-only against canonical v57 master (SHA256 verified before & after).
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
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
ARCH_DIR = REPO_ROOT / "output/master-reconstruction/architecture"
ARCH_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check v57 SHA256 mismatch!"


class FastBuilder:
    def __init__(self):
        self.v_list: list[np.ndarray] = []
        self.t_list: list[np.ndarray] = []
        self.v_off = 0

    def add(self, v: np.ndarray, t: np.ndarray):
        v = np.asarray(v, dtype=np.float32)
        t = np.asarray(t, dtype=np.uint32)
        if len(v) == 0 or len(t) == 0:
            return
        self.v_list.append(v)
        self.t_list.append(t + self.v_off)
        self.v_off += len(v)

    def box(self, cx, cy, cz, sx, sy, sz, bev=0.012):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        b = min(bev, hx * 0.3, hy * 0.3, hz * 0.3)
        if b < 1e-4:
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
            self.add(v, t)
            return
        zs = [cz - hz, cz - hz + b, cz + hz - b, cz + hz]
        rxs = [hx - b, hx, hx, hx - b]
        rys = [hy - b, hy, hy, hy - b]
        verts = []
        for z, rx, ry in zip(zs, rxs, rys):
            bx, by = min(b, rx * 0.35), min(b, ry * 0.35)
            verts.extend([
                (cx - rx + bx, cy - ry, z), (cx + rx - bx, cy - ry, z),
                (cx + rx, cy - ry + by, z), (cx + rx, cy + ry - by, z),
                (cx + rx - bx, cy + ry, z), (cx - rx + bx, cy + ry, z),
                (cx - rx, cy + ry - by, z), (cx - rx, cy - ry + by, z),
            ])
        bc, tc = len(verts), len(verts) + 1
        verts.append((cx, cy, cz - hz))
        verts.append((cx, cy, cz + hz))
        tris = []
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
        self.add(np.array(verts, np.float32), np.array(tris, np.uint32))

    def lathe_z(self, cx, cy, cz, prof, seg=32, flutes=0, f_amp=0.0, sharp_flutes=False):
        nr = len(prof)
        ang = np.linspace(0, 2 * pi, seg, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        if flutes > 0:
            wave = np.abs(np.cos(0.5 * flutes * ang)) if sharp_flutes else (0.5 + 0.5 * np.cos(flutes * ang))
            mod = 1.0 - f_amp + f_amp * wave
        else:
            mod = np.ones(seg)
        verts = np.zeros((nr * seg + 2, 3), dtype=np.float32)
        for j, (r, dz) in enumerate(prof):
            rad = r * mod
            i0 = j * seg
            verts[i0:i0 + seg, 0] = cx + rad * ca
            verts[i0:i0 + seg, 1] = cy + rad * sa
            verts[i0:i0 + seg, 2] = cz + dz
        bc, tc = nr * seg, nr * seg + 1
        verts[bc] = (cx, cy, cz + prof[0][1])
        verts[tc] = (cx, cy, cz + prof[-1][1])
        tris = []
        for j in range(nr - 1):
            r0, r1 = j * seg, (j + 1) * seg
            for k in range(seg):
                kn = (k + 1) % seg
                tris.append((r0 + k, r0 + kn, r1 + kn))
                tris.append((r0 + k, r1 + kn, r1 + k))
        if prof[0][0] > 1e-4:
            for k in range(seg):
                tris.append((bc, (k + 1) % seg, k))
        if prof[-1][0] > 1e-4:
            rl = (nr - 1) * seg
            for k in range(seg):
                tris.append((tc, rl + k, rl + (k + 1) % seg))
        self.add(verts, np.array(tris, np.uint32))

    def add_horseshoe_gavaksha(self, w: float, h: float, depth: float) -> "FastBuilder":
        """Local horseshoe Chandrashala/Gavaksha carved arch facing +Y (width along X, height along Z)."""
        # Back plaque frame + recessed dark shadow eye + thick sculpted horseshoe rim + side ears + finial
        self.box(0.0, depth * 0.22, h * 0.50, w * 0.96, depth * 0.44, h * 0.96, 0.005)
        # Sculpted thick curved horseshoe outer rib (11 angular segments around upper 220 degrees!)
        n_seg = 12
        th = np.linspace(-0.18 * pi, 1.18 * pi, n_seg)
        r_out_x, r_out_z = w * 0.42, h * 0.42
        r_in_x, r_in_z = w * 0.22, h * 0.22
        cz = h * 0.42
        # Build extruded horseshoe C-arch rim sticking out to y = depth!
        verts = []
        for a in th:
            ca, sa = cos(a), sin(a)
            # 4 corners per cross-section: back-in, back-out, front-out, front-in
            verts.append((r_in_x * ca, depth * 0.36, cz + r_in_z * sa))
            verts.append((r_out_x * ca, depth * 0.36, cz + r_out_z * sa))
            verts.append((r_out_x * ca * 0.92, depth * 1.00, cz + r_out_z * sa * 0.92))
            verts.append((r_in_x * ca * 1.06, depth * 1.00, cz + r_in_z * sa * 1.06))
        tris = []
        for j in range(n_seg - 1):
            b0, b1 = j * 4, (j + 1) * 4
            for k in range(4):
                kn = (k + 1) % 4
                tris.append((b0 + k, b0 + kn, b1 + kn))
                tris.append((b0 + k, b1 + kn, b1 + k))
        # Cap ends
        tris.extend([(0, 2, 1), (0, 3, 2)])
        el = (n_seg - 1) * 4
        tris.extend([(el, el + 1, el + 2), (el, el + 2, el + 3)])
        self.add(np.array(verts, np.float32), np.array(tris, np.uint32))
        # Crowning trefoil finial boss & inner lotus drop boss
        self.box(0.0, depth * 0.72, h * 0.88, w * 0.24, depth * 0.62, h * 0.20, 0.008)
        self.box(0.0, depth * 0.56, h * 0.14, w * 0.86, depth * 0.52, h * 0.16, 0.006)
        return self

    def add_transformed(self, sub: "FastBuilder", ox, oy, oz, rot_z=0.0, tilt_x=0.0):
        if not sub.v_list:
            return
        v = np.concatenate(sub.v_list, axis=0)
        t = np.concatenate(sub.t_list, axis=0)
        if abs(tilt_x) > 1e-6:
            ct, st = cos(tilt_x), sin(tilt_x)
            vy = v[:, 1] * ct - v[:, 2] * st
            vz = v[:, 1] * st + v[:, 2] * ct
            v = np.column_stack((v[:, 0], vy, vz))
        c, s = cos(rot_z), sin(rot_z)
        wx = v[:, 0] * c - v[:, 1] * s + ox
        wy = v[:, 0] * s + v[:, 1] * c + oy
        wz = v[:, 2] + oz
        self.add(np.column_stack((wx, wy, wz)).astype(np.float32), t)

    def build_arrays(self):
        return np.concatenate(self.v_list, axis=0), np.concatenate(self.t_list, axis=0)


print("=== Building 1:1 High-Relief 4-Face Shikhara Jalaka, 32-Rib Amalaka & East Phamsana Roof ===", flush=True)
B = FastBuilder()

# ==============================================================================
# 1. FULL 4-FACE CURVILINEAR NAGARA SHIKHARA JALAKA & BHUMI-AMALAKAS (Images #1, #3, #4!)
# ==============================================================================
# Canonical v57 Shikhara center: cx=-4.945, cy=0.086, base Z=6.35 -> neck Z=14.48
SX, SY = -4.945, 0.086


def shikhara_half_width(z: float) -> float:
    """Exact curvilinear rekha-prasada parabolic taper matching v57 Shikhara envelope."""
    t = max(0.0, min(1.0, (z - 6.35) / (14.48 - 6.35)))
    # Smooth parabolic Nagara curve: 3.92m at base -> 1.24m at neck
    return 3.92 - 2.68 * (t ** 1.62)


# Pre-build crisp reusable horseshoe gavaksha arch units
UNIT_BHADRA = FastBuilder().add_horseshoe_gavaksha(w=0.46, h=0.46, depth=0.14)
UNIT_PRATI = FastBuilder().add_horseshoe_gavaksha(w=0.38, h=0.44, depth=0.12)
UNIT_KARNA = FastBuilder().add_horseshoe_gavaksha(w=0.34, h=0.42, depth=0.11)

# 14 carved bhumi tiers rising from Z=7.90 up to Z=14.35 across ALL 4 faces (East, South, West, North!)
n_tiers = 14
z_tiers = np.linspace(7.92, 14.08, n_tiers)
for ti, zt in enumerate(z_tiers):
    hw = shikhara_half_width(zt)
    hw_next = shikhara_half_width(zt + 0.45)
    # Outward tilt angle matching curvilinear tangent
    slope_tilt = math.atan2(hw - hw_next, 0.45)
    tier_h = 0.46

    # Stepped horizontal kapota cornice fillet band binding all 4 sides cleanly
    B.box(SX, SY, zt + 0.04, hw * 2.04, hw * 2.04, 0.08, 0.015)

    # All 4 cardinal faces: rot_z=0 (+Y North), pi (-Y South), -pi/2 (+X East), +pi/2 (-X West)
    for rot_z in (0.0, pi, -pi / 2, pi / 2):
        nx, ny = -sin(rot_z), cos(rot_z)
        tx, ty = cos(rot_z), sin(rot_z)

        # A. Central projecting Bhadra spine (2 bold deeply undercut stacked horseshoe gavakshas!)
        bhadra_proj = hw + 0.22
        bhadra_w = hw * 0.52
        # Solid stepped backing ratha rib (creates deep vertical salilantara shadow channels!)
        sub_b = FastBuilder()
        sub_b.box(0.0, 0.0, tier_h * 0.5, bhadra_w, 0.34, tier_h * 0.96, 0.012)
        n_b = 2 if bhadra_w > 0.90 else 1
        for k in range(n_b):
            lx = (k - (n_b - 1) * 0.5) * (bhadra_w * 0.46)
            sub_b.add_transformed(UNIT_BHADRA, lx, 0.14, 0.02, 0.0, 0.0)
        B.add_transformed(sub_b, SX + nx * bhadra_proj, SY + ny * bhadra_proj, zt, rot_z, tilt_x=slope_tilt)

        # B. Flanking Pratiratha stepped ribs (left & right of Bhadra, recessed 12cm behind Bhadra!)
        prati_proj = hw + 0.08
        for side in (-1.0, 1.0):
            lat_p = side * hw * 0.54
            sub_p = FastBuilder()
            sub_p.box(0.0, 0.0, tier_h * 0.5, hw * 0.34, 0.26, tier_h * 0.94, 0.010)
            sub_p.add_transformed(UNIT_PRATI, 0.0, 0.10, 0.03, 0.0, 0.0)
            B.add_transformed(
                sub_p,
                SX + nx * prati_proj + tx * lat_p,
                SY + ny * prati_proj + ty * lat_p,
                zt,
                rot_z,
                tilt_x=slope_tilt,
            )

        # C. Corner Karna vertical jalaka blocks (alternating with corner Bhumi-Amalakas every 2nd tier!)
        if ti % 2 == 0:
            karna_proj = hw - 0.02
            for side in (-1.0, 1.0):
                lat_k = side * hw * 0.85
                sub_k = FastBuilder()
                sub_k.box(0.0, 0.0, tier_h * 0.5, hw * 0.26, 0.22, tier_h * 0.92, 0.010)
                sub_k.add_transformed(UNIT_KARNA, 0.0, 0.08, 0.03, 0.0, 0.0)
                B.add_transformed(
                    sub_k,
                    SX + nx * karna_proj + tx * lat_k,
                    SY + ny * karna_proj + ty * lat_k,
                    zt,
                    rot_z,
                    tilt_x=slope_tilt,
                )

    # D. 7 Prominent Ribbed Corner Bhumi-Amalakas marking each storey (Images #1, #3, #4!)
    if ti % 2 == 1:
        r_ba = max(0.24, hw * 0.145)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                B.lathe_z(
                    SX + sx * (hw * 0.94),
                    SY + sy * (hw * 0.94),
                    zt + 0.06,
                    [
                        (r_ba * 0.65, 0.00), (r_ba * 1.04, 0.11),
                        (r_ba * 1.12, 0.22), (r_ba * 1.02, 0.32), (r_ba * 0.65, 0.40),
                    ],
                    seg=28, flutes=14, f_amp=0.16, sharp_flutes=True,
                )

# 1E. Flanking Lower Shikhara Urushringa Shoulder Turretlets (8 carved mini-spires at Z=6.4..9.4!)
for rot_z in (0.0, pi, -pi / 2, pi / 2):
    nx, ny = -sin(rot_z), cos(rot_z)
    tx, ty = cos(rot_z), sin(rot_z)
    for side in (-1.0, 1.0):
        ux = SX + nx * 3.72 + tx * (side * 2.15)
        uy = SY + ny * 3.72 + ty * (side * 2.15)
        for k in range(5):
            zk = 6.55 + k * 0.42
            wk = 1.06 - k * 0.14
            B.box(ux, uy, zk + 0.18, wk, wk, 0.38, 0.014)
        # Crowning mini-amalaka + finial on each Urushringa
        B.lathe_z(
            ux, uy, 8.65,
            [(0.18, 0.0), (0.34, 0.10), (0.36, 0.20), (0.20, 0.29), (0.14, 0.42), (0.02, 0.56)],
            seg=24, flutes=14, f_amp=0.16, sharp_flutes=True,
        )

# 1F. HERO BOLD 32-RIB MAHA-AMALAKA, CHANDRIKA CAP & SCULPTED KALASHA FINIAL (Z=14.30..16.65!)
# Matches iconic crowning silhouette of Images #1, #3 & #4 with deep undercut gourd fluting!
B.lathe_z(
    SX, SY, 14.30,
    [
        (1.24, 0.00), (1.36, 0.12), (1.06, 0.24),  # Stepped Griva neck
        (1.48, 0.38), (1.76, 0.58), (1.84, 0.80), (1.72, 1.02), (1.36, 1.18),  # Bold 32-rib Maha-Amalaka!
    ],
    seg=96, flutes=32, f_amp=0.145, sharp_flutes=True,
)
# Upper Chandrika lotus collar + secondary Amalasara + sculpted bulbous Kalasha urn & finial!
B.lathe_z(
    SX, SY, 15.46,
    [
        (1.12, 0.00), (1.18, 0.08), (0.82, 0.16),
        (0.94, 0.25), (0.88, 0.35), (0.42, 0.44),  # Upper ribbed Amalasara
        (0.28, 0.52), (0.44, 0.68), (0.48, 0.84), (0.38, 0.98), (0.16, 1.08),  # Bulbous Kalasha pot
        (0.22, 1.14), (0.12, 1.24), (0.02, 1.38),  # Bijapuraka finial tip
    ],
    seg=64, flutes=24, f_amp=0.075, sharp_flutes=False,
)


# ==============================================================================
# 2. EAST FRONT MANDAPA PHAMSANA ROOF ORNAMENTS & PORCH PEDIMENT (Image #1!)
# ==============================================================================
# Exact v57 Rev34 Hall tiers 01-06: Z=[6.03..9.08], X=[-0.81..7.84] stepping inward by ~0.45m per tier!
UNIT_KUTA = FastBuilder().add_horseshoe_gavaksha(w=0.40, h=0.38, depth=0.13)

hall_tiers = [
    (-0.80, 7.85, 4.42, 6.03, 6.54),
    (-0.36, 7.41, 3.86, 6.54, 7.05),
    ( 0.09, 6.96, 3.30, 7.05, 7.56),
    ( 0.53, 6.52, 2.74, 7.56, 8.07),
    ( 0.98, 6.07, 2.18, 8.07, 8.58),
    ( 1.42, 5.63, 1.62, 8.58, 9.09),
]
for ti, (x0, x1, hy, z0, z1) in enumerate(hall_tiers):
    h_t = z1 - z0
    # Overhanging chamfered kapota eave cornice moulding on every tier
    B.box((x0 + x1) * 0.5, 0.0, z1 - 0.055, (x1 - x0) + 0.24, hy * 2.0 + 0.24, 0.11, 0.016)
    # East-facing dense row of carved horseshoe chandrashala/kuta shrine ornaments (Image #1 hero roof!)
    n_east = max(4, int((hy * 2.0) / 0.50))
    for k in range(n_east):
        yy = -hy + 0.26 + k * ((hy * 2.0 - 0.52) / max(1, n_east - 1))
        B.add_transformed(UNIT_KUTA, x1 + 0.04, yy, z0 + 0.05, rot_z=-pi / 2)
    # South & North facing dense rows of carved chandrashala roof ornaments (Image #3!)
    n_sn = max(6, int((x1 - x0) / 0.54))
    for k in range(n_sn):
        xx = x0 + 0.30 + k * ((x1 - x0 - 0.60) / max(1, n_sn - 1))
        B.add_transformed(UNIT_KUTA, xx, -hy - 0.04, z0 + 0.05, rot_z=pi)
        B.add_transformed(UNIT_KUTA, xx, +hy + 0.04, z0 + 0.05, rot_z=0.0)
    # Carved corner Karnakuta mini-amalakas at all 4 corners of each phamsana tier
    for cx_s in (x0, x1):
        for cy_s in (-hy, hy):
            B.lathe_z(
                cx_s, cy_s, z0 + 0.16,
                [(0.12, 0.0), (0.20, 0.08), (0.21, 0.17), (0.13, 0.24), (0.04, 0.34)],
                seg=16, flutes=10, f_amp=0.14, sharp_flutes=True,
            )

# Upper 2 stepped pyramidal crown tiers capping the Mandapa roof smoothly into the Shikhara (Z=9.09..10.15)
for x0, x1, hy, z0, z1 in [
    (1.86, 5.18, 1.18, 9.09, 9.60),
    (2.30, 4.74, 0.76, 9.60, 10.12),
]:
    B.box((x0 + x1) * 0.5, 0.0, (z0 + z1) * 0.5, x1 - x0, hy * 2.0, z1 - z0, 0.018)
    B.box((x0 + x1) * 0.5, 0.0, z1 - 0.05, (x1 - x0) + 0.22, hy * 2.0 + 0.22, 0.10, 0.015)
    n_e = max(2, int((hy * 2.0) / 0.50))
    for k in range(n_e):
        yy = -hy + 0.24 + k * ((hy * 2.0 - 0.48) / max(1, n_e - 1)) if n_e > 1 else 0.0
        B.add_transformed(UNIT_KUTA, x1 + 0.03, yy, z0 + 0.04, rot_z=-pi / 2)
# Central Mandapa miniature lotus bell finial (ghanta) at (3.52, 0.0, 10.12)
B.lathe_z(3.52, 0.0, 10.12, [(0.42, 0.0), (0.58, 0.14), (0.54, 0.28), (0.26, 0.40), (0.30, 0.54), (0.04, 0.72)], seg=32, flutes=16, f_amp=0.12, sharp_flutes=True)

# 2B. ORNATE EAST PORCH ARCHITRAVE EAVE, DUAL-TIER SHRINE FRIEZE & PEDIMENT (Image #1 center above porch!)
# Replaces the flat blank horizontal box above P3 & P4 (X=8.15..11.08, Y=-2.15..+2.25, Z=3.88..5.68)!
# Projecting overhanging ribbed Chhadya eave cornice along East, South & North porch faces
B.box(9.62, 0.08, 3.96, 3.04, 4.46, 0.16, 0.022)
B.box(9.62, 0.08, 4.14, 2.86, 4.26, 0.18, 0.016)
# Stepped carved porch superstructure tiers rising cleanly toward the Mandapa roof
for ti, (px0, px1, py0, py1, pz0, pz1) in enumerate([
    (8.12, 10.88, -1.96, 2.12, 4.22, 4.68),
    (8.12, 10.48, -1.62, 1.78, 4.68, 5.14),
    (8.12, 10.06, -1.26, 1.42, 5.14, 5.58),
]):
    B.box((px0 + px1) * 0.5, (py0 + py1) * 0.5, (pz0 + pz1) * 0.5, px1 - px0, py1 - py0, pz1 - pz0, 0.016)
    B.box((px0 + px1) * 0.5, (py0 + py1) * 0.5, pz1 - 0.045, (px1 - px0) + 0.18, (py1 - py0) + 0.18, 0.09, 0.014)
    # Dense East-facing carved horseshoe gavaksha shrines across porch pediment
    ny_p = max(4, int((py1 - py0) / 0.46))
    for k in range(ny_p):
        yy = py0 + 0.24 + k * ((py1 - py0 - 0.48) / max(1, ny_p - 1))
        B.add_transformed(UNIT_KUTA, px1 + 0.03, yy, pz0 + 0.04, rot_z=-pi / 2)
    # South & North porch cornice faces
    nx_p = max(3, int((px1 - px0) / 0.52))
    for k in range(nx_p):
        xx = px0 + 0.28 + k * ((px1 - px0 - 0.56) / max(1, nx_p - 1))
        B.add_transformed(UNIT_KUTA, xx, py0 - 0.03, pz0 + 0.04, rot_z=pi)
        B.add_transformed(UNIT_KUTA, xx, py1 + 0.03, pz0 + 0.04, rot_z=0.0)

# 2C. EAST FRONT FLANKING PEDIMENTED SHRINE NICHES FRAMING SC-28 & SC-29 (Image #1 lower left & right!)
for side in (-1.0, 1.0):
    ny_n = side * 2.55
    # Moulded niche plinth, flanking carved colonnettes, lintel & 3-tier towering Udgama spire crest!
    B.box(8.34, ny_n, 1.32, 0.44, 1.08, 0.16, 0.014)
    for ds in (-0.42, 0.42):
        B.box(8.46, ny_n + ds, 1.92, 0.18, 0.16, 1.06, 0.010)
    B.box(8.44, ny_n, 2.50, 0.36, 1.16, 0.14, 0.014)
    # 3-tier sculpted pyramidal Udgama spire pediment rising Z=2.56..3.85 (Image #1!)
    for kt, (tw, tz, th) in enumerate([(1.06, 2.60, 0.40), (0.80, 3.00, 0.38), (0.52, 3.38, 0.36)]):
        B.box(8.38, ny_n, tz + th * 0.5, 0.34, tw, th, 0.012)
        n_g = 3 - kt
        for j in range(n_g):
            gy = ny_n + (j - (n_g - 1) * 0.5) * (tw / max(1, n_g)) * 0.85
            B.add_transformed(UNIT_KUTA, 8.54, gy, tz + 0.02, rot_z=-pi / 2)
    B.lathe_z(8.44, ny_n, 3.74, [(0.12, 0.0), (0.20, 0.08), (0.18, 0.16), (0.04, 0.28)], seg=16, flutes=10, f_amp=0.14)


# ==============================================================================
# 3. SOLID CARVED BALCONY ROOF-BACKING RETURNS (FIXES FLOATING CORNICE SLIVERS!)
# ==============================================================================
# Connects ALL 5 v57 Balcony three-tier gavaksha crests (Z=5.45..7.11) solidly into the mandapa walls!
balcony_crests = [
    (-6.34, -3.60, -5.76, -4.32, -1),  # South West tower bay v430
    (-0.14,  2.56, -5.64, -4.32, -1),  # South Central bay v704
    ( 4.38,  7.14, -5.54, -4.32, -1),  # South East bay v905
    (-0.14,  2.56,  4.32,  5.58, +1),  # North Central bay v704
    ( 4.38,  7.14,  4.32,  5.52, +1),  # North East bay v905
]
for bx0, bx1, by0, by1, side in balcony_crests:
    cx = (bx0 + bx1) * 0.5
    cy = (by0 + by1) * 0.5
    span_x = bx1 - bx0
    span_y = by1 - by0
    # 3 solid stepped pyramidal masonry roof courses backing the thin gavaksha crest cleanly!
    for kt, (fx, z0, z1) in enumerate([(1.00, 5.46, 6.02), (0.76, 6.02, 6.54), (0.48, 6.54, 7.04)]):
        w_x = span_x * fx
        B.box(cx, cy, (z0 + z1) * 0.5, w_x, span_y, z1 - z0, 0.018)
        # Projecting chamfered horizontal cornice rim wrapping East, West & outer side cleanly
        B.box(cx, cy, z1 - 0.045, w_x + 0.14, span_y + 0.10, 0.09, 0.014)
        # Carved East-facing & West-facing chandrashala gable bosses on the side returns (seen from East Front!)
        B.add_transformed(UNIT_KUTA, cx + w_x * 0.5 + 0.02, cy, z0 + 0.06, rot_z=-pi / 2)
        B.add_transformed(UNIT_KUTA, cx - w_x * 0.5 - 0.02, cy, z0 + 0.06, rot_z=+pi / 2)


pos_bl, tris = B.build_arrays()
print(f"Built Master Shikhara & East Facade: {len(pos_bl):,} verts | {len(tris):,} tris in {time.time()-START:.2f}s", flush=True)


def export_glb_and_mxrw(pos_bl: np.ndarray, tris: np.ndarray, glb_path: Path, mxr_path: Path):
    pos_gl = np.empty_like(pos_bl)
    pos_gl[:, 0] = pos_bl[:, 0]
    pos_gl[:, 1] = pos_bl[:, 2]
    pos_gl[:, 2] = -pos_bl[:, 1]

    p0, p1, p2 = pos_gl[tris[:, 0]], pos_gl[tris[:, 1]], pos_gl[tris[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fl = np.linalg.norm(fn, axis=1, keepdims=True)
    valid = fl[:, 0] > 1e-12
    tris = tris[valid]
    fn = fn[valid] / fl[valid]

    vnor = np.zeros_like(pos_gl)
    np.add.at(vnor, tris[:, 0], fn)
    np.add.at(vnor, tris[:, 1], fn)
    np.add.at(vnor, tris[:, 2], fn)
    vl = np.linalg.norm(vnor, axis=1, keepdims=True)
    bad = vl[:, 0] < 1e-6
    vnor[bad] = np.array([0.0, 1.0, 0.0], np.float32)
    vl[bad] = 1.0
    vnor /= vl

    pos_out = np.ascontiguousarray(pos_gl, dtype="<f4")
    nor_out = np.ascontiguousarray(vnor, dtype="<f4")
    idx_out = np.ascontiguousarray(tris.ravel(), dtype="<u4")

    p_b, n_b, i_b = pos_out.tobytes(), nor_out.tobytes(), idx_out.tobytes()
    bin_blob = p_b + n_b + i_b
    bin_blob += b"\x00" * ((4 - (len(bin_blob) % 4)) % 4)
    pmin, pmax = pos_out.min(axis=0).tolist(), pos_out.max(axis=0).tolist()
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "Maladevi Master Shikhara & East Facade Builder (v9ultra)",
            "extras": {"provenance": "target_informed_provisional_3d_completion"},
        },
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "Master_Shikhara_Jalaka_Amalaka_EastFacade"}],
        "materials": [{"name": "Malwa_Carved_Sandstone", "pbrMetallicRoughness": {"baseColorFactor": [0.86, 0.73, 0.57, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.82}}],
        "meshes": [{"name": "Master_Shikhara_Jalaka_Amalaka_EastFacade", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(p_b), "target": 34962},
            {"buffer": 0, "byteOffset": len(p_b), "byteLength": len(n_b), "target": 34962},
            {"buffer": 0, "byteOffset": len(p_b) + len(n_b), "byteLength": len(i_b), "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(pos_out), "type": "VEC3", "min": pmin, "max": pmax},
            {"bufferView": 1, "componentType": 5126, "count": len(nor_out), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(idx_out), "type": "SCALAR"},
        ],
    }
    jb = json.dumps(gltf, separators=(",", ":")).encode("utf8")
    jb += b" " * ((4 - (len(jb) % 4)) % 4)
    glb = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(jb) + 8 + len(bin_blob)) + struct.pack("<I", len(jb)) + b"JSON" + jb + struct.pack("<I", len(bin_blob)) + b"BIN\x00" + bin_blob
    glb_path.write_bytes(glb)

    raw = b"MXRW" + struct.pack("<II", len(pos_out), len(idx_out)) + p_b + n_b + i_b
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    mxr_path.write_bytes(packed)

    bounds = [round(float(x), 4) for x in pmin + pmax]
    center = [round((bounds[i] + bounds[i + 3]) * 0.5, 4) for i in range(3)]
    return {
        "vertices": int(len(pos_out)),
        "triangles": int(len(idx_out) // 3),
        "bytes": int(len(packed)),
        "glb_bytes": int(len(glb)),
        "bounds": bounds,
        "center": center,
    }


glb_out = ARCH_DIR / "Master_Shikhara_Jalaka_Amalaka_EastFacade.glb"
mxr_out = OUT_ASSETS / "lod0/heroes/hyper-master-shikhara-facade.mxr.gz"
meta = export_glb_and_mxrw(pos_bl, tris, glb_out, mxr_out)

hp_path = OUT_ASSETS / "hyperdetail-packs.json"
hp_data = json.loads(hp_path.read_text(encoding="utf8"))
packs = [p for p in hp_data.get("packs", []) if p.get("id") != "hyper-master-shikhara-facade"]
packs.append({
    "id": "hyper-master-shikhara-facade",
    "file": "lod0/heroes/hyper-master-shikhara-facade.mxr.gz",
    "vertices": meta["vertices"],
    "triangles": meta["triangles"],
    "bytes": meta["bytes"],
    "bounds": meta["bounds"],
    "center": meta["center"],
    "material": "sandstone_lod0",
    "always_on": True,
    "interior_auto": False,
    "proximity_auto": False,
    "exterior_only": True,
    "title": "4-Face Nagara Shikhara Jalaka, 32-Rib Maha-Amalaka, East Phamsana Roof & Solid Balcony Returns",
    "source_objects": [
        "Master_4Face_Shikhara_Jalaka_BhumiAmalakas_Urushringas",
        "Master_32Rib_MahaAmalaka_Kalasha",
        "Master_East_Phamsana_Roof_PorchPediment_FlankNiches",
        "Master_Solid_Balcony_Roof_Returns",
    ],
})
hp_path.write_text(json.dumps({"packs": packs}, indent=2), encoding="utf8")

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"
print(
    f"MASTER_SHIKHARA_FACADE_OK: {meta['triangles']:,} tris | GLB {meta['glb_bytes']/1e6:.2f} MB | "
    f"MXRW {meta['bytes']/1e6:.2f} MB gz in {time.time()-START:.1f}s | v57 SHA256 unchanged.",
    flush=True,
)
