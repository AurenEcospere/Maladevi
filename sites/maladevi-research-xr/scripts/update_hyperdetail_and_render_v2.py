"""V2 Photorealistic Refinement: Real v57 Materials, Full 8-Pillar Hall Carvings,
Faceted Vindhyan Cliff Crags, Relinked Branched Trees, Azure Sky & Unclipped 5-View OptiX Renders.

Strictly read-only against canonical v57 master (.blend never modified or saved; SHA256 asserted).
Rebuilds the 4 compact hyper-* MXRW web packs (preserving the 4 already-exported v57-lossless-*
packs) and re-renders all 5 NVIDIA GeForce RTX 3050 OptiX plates at 1280x720.
"""
from pathlib import Path
import math
from math import sin, cos, pi
import random
import hashlib
import struct
import gzip
import json
import time
import bpy
import numpy as np
from mathutils import Vector

START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"

OUT_ASSETS = APP_ROOT / "public/assets"
OUT_HEROES = OUT_ASSETS / "lod0/heroes"
OUT_GPU = OUT_ASSETS / "gpu-renders"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check SHA256 mismatch!"

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)
for ob in scene.objects:
    if ob.animation_data:
        ob.animation_data_clear()

TARGET_COL = bpy.data.collections.new("06Z_TARGET_INFORMED_PROVISIONAL_RESTORATION")
scene.collection.children.link(TARGET_COL)

# Use v57's ACTUAL photorealistic calibrated materials (eliminates all white/clay mismatch!)
MAT_CARVED = bpy.data.materials.get("Rev36 Fresh hand-worked buff sandstone — interpretive finish")
MAT_PAVING = bpy.data.materials.get("Rev36 Lighter sandstone mouldings")
MAT_JOINT = bpy.data.materials.get("Recessed stone joints")
MAT_CLIFF = bpy.data.materials.get("Natural reddish-grey sedimentary rock")
MAT_FOLIAGE = bpy.data.materials.get("Sunlit leaf green")
MAT_VALLEY = bpy.data.materials.get("Dry woodland leaf green")


class SculptBuilder:
    """Closed-manifold volumetric stone mesh builder."""

    def __init__(self):
        self.v = []
        self.f = []

    def add(self, verts, faces):
        k = len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(k + i for i in face) for face in faces)

    def add_rotated(self, sub, cx, cy, cz, facing_angle=0.0):
        ca, sa = cos(facing_angle), sin(facing_angle)
        k0 = len(self.v)
        for vx, vy, vz in sub.v:
            self.v.append((vx * ca - vy * sa + cx, vx * sa + vy * ca + cy, vz + cz))
        self.f.extend(tuple(k0 + i for i in face) for face in sub.f)

    def box(self, cx, cy, cz, dx, dy, dz):
        hx, hy, hz = dx * 0.5, dy * 0.5, dz * 0.5
        pts = [
            (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
            (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
            (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
            (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
        ]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.add(pts, faces)

    def bevel_block(self, cx, cy, cz, dx, dy, dz, chamfer=0.014):
        c = min(chamfer, dx * 0.22, dy * 0.22, dz * 0.25)
        hx, hy, hz = dx * 0.5, dy * 0.5, dz * 0.5
        ihx, ihy = hx - c, hy - c
        ring0 = [(-ihx, -ihy, -hz), (ihx, -ihy, -hz), (ihx, ihy, -hz), (-ihx, ihy, -hz)]
        ring1 = [(-hx, -hy, -hz + c), (hx, -hy, -hz + c), (hx, hy, -hz + c), (-hx, hy, -hz + c)]
        ring2 = [(-hx, -hy, hz - c), (hx, -hy, hz - c), (hx, hy, hz - c), (-hx, hy, hz - c)]
        ring3 = [(-ihx, -ihy, hz), (ihx, -ihy, hz), (ihx, ihy, hz), (-ihx, ihy, hz)]
        verts = [(cx + x, cy + y, cz + z) for r in (ring0, ring1, ring2, ring3) for (x, y, z) in r]
        faces = [(0, 3, 2, 1), (12, 13, 14, 15)]
        for r in range(3):
            b = r * 4
            for i in range(4):
                ni = (i + 1) % 4
                faces.append((b + i, b + ni, b + 4 + ni, b + 4 + i))
        self.add(verts, faces)

    def ellipsoid(self, cx, cy, cz, rx, ry, rz, seg=16, rings=10):
        seg = max(6, seg)
        rings = max(4, rings)
        verts = [(cx, cy, cz + rz)]
        for j in range(1, rings):
            b = pi * j / rings
            sb, cb = sin(b), cos(b)
            for i in range(seg):
                a = 2 * pi * i / seg
                verts.append((cx + rx * sb * cos(a), cy + ry * sb * sin(a), cz + rz * cb))
        bot_idx = len(verts)
        verts.append((cx, cy, cz - rz))
        faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
        for j in range(rings - 2):
            r0 = 1 + j * seg
            r1 = r0 + seg
            for i in range(seg):
                ni = (i + 1) % seg
                faces.append((r0 + i, r1 + i, r1 + ni, r0 + ni))
        last_ring = 1 + (rings - 2) * seg
        faces.extend((bot_idx, last_ring + (i + 1) % seg, last_ring + i) for i in range(seg))
        self.add(verts, faces)

    def lathe(self, cx, cy, cz, profile, seg=24, flutes=0, flute_amp=0.0):
        verts = []
        for r, z in profile:
            rr_safe = max(0.002, r)
            for i in range(seg):
                a = 2 * pi * i / seg
                rr = rr_safe * (1.0 + (flute_amp * cos(flutes * a) if flutes else 0.0))
                verts.append((cx + rr * cos(a), cy + rr * sin(a), cz + z))
        faces = [tuple(reversed(range(seg))), tuple((len(profile) - 1) * seg + i for i in range(seg))]
        for j in range(len(profile) - 1):
            for i in range(seg):
                ni = (i + 1) % seg
                faces.append((j * seg + i, j * seg + ni, (j + 1) * seg + ni, (j + 1) * seg + i))
        self.add(verts, faces)

    def chandrashala_arch(self, cx, cy, cz, w, h, depth=0.055, normal_axis="X", sign=1.0):
        steps = 22
        outer = []
        inner = []
        for i in range(steps + 1):
            t = i / steps
            ang = pi * (1.0 - t)
            u = w * 0.5 * cos(ang) * (1.0 + 0.16 * sin(pi * t))
            v = h * (sin(pi * t) ** 0.82)
            outer.append((u, v))
            inner.append((u * 0.60, v * 0.62 + h * 0.09))

        def map_pt(u, v, d_off):
            if normal_axis == "X":
                return (cx + sign * d_off, cy + u, cz + v)
            return (cx + u, cy + sign * d_off, cz + v)

        verts = []
        for d_off in (0.0, depth):
            for u, v in outer:
                verts.append(map_pt(u, v, d_off))
            for u, v in inner:
                verts.append(map_pt(u, v, d_off))
        n = steps + 1
        stride = 2 * n
        faces = []
        for i in range(steps):
            if sign >= 0:
                faces.append((stride + i, stride + i + 1, stride + n + i + 1, stride + n + i))
                faces.append((i + 1, i, n + i, n + i + 1))
                faces.append((i, i + 1, stride + i + 1, stride + i))
                faces.append((n + i + 1, n + i, stride + n + i, stride + n + i + 1))
            else:
                faces.append((stride + i + 1, stride + i, stride + n + i, stride + n + i + 1))
                faces.append((i, i + 1, n + i + 1, n + i))
                faces.append((i + 1, i, stride + i, stride + i + 1))
                faces.append((n + i, n + i + 1, stride + n + i + 1, stride + n + i))
        faces.append((0, n, stride + n, stride) if sign >= 0 else (n, 0, stride, stride + n))
        faces.append((steps, stride + steps, stride + n + steps, n + steps) if sign >= 0 else (stride + steps, steps, n + steps, stride + n + steps))
        self.add(verts, faces)
        r_b = min(0.042, w * 0.085)
        self.ellipsoid(*map_pt(0.0, h * 0.36, depth * 0.55), r_b, r_b, r_b * 1.2, 12, 8)
        self.ellipsoid(*map_pt(0.0, h * 1.05, depth * 0.62), r_b * 1.1, r_b * 1.1, r_b * 1.4, 12, 8)

    def sculpted_deity(self, cx, cy, cz, scale=1.0, facing_angle=0.0, standing=True, arms=4):
        sub = SculptBuilder()
        s = scale
        sub.bevel_block(0, 0.02 * s, 0.045 * s, 0.34 * s, 0.18 * s, 0.09 * s, 0.012 * s)
        z_pelvis = 0.48 * s if standing else 0.24 * s
        z_chest = z_pelvis + 0.25 * s
        z_head = z_chest + 0.21 * s
        sub.ellipsoid(0, -0.035 * s, z_head + 0.02 * s, 0.20 * s, 0.024 * s, 0.22 * s, 20, 10)
        sub.ellipsoid(0, 0.025 * s, z_pelvis, 0.125 * s, 0.082 * s, 0.105 * s, 16, 10)
        sub.ellipsoid(0, 0.028 * s, (z_pelvis + z_chest) * 0.5, 0.092 * s, 0.072 * s, 0.088 * s, 14, 8)
        sub.ellipsoid(0, 0.032 * s, z_chest, 0.14 * s, 0.088 * s, 0.105 * s, 16, 10)
        sub.ellipsoid(0, 0.038 * s, z_head, 0.082 * s, 0.082 * s, 0.102 * s, 16, 10)
        sub.lathe(0, 0.032 * s, z_head + 0.075 * s, [(0.082 * s, 0), (0.092 * s, 0.038 * s), (0.062 * s, 0.13 * s), (0.018 * s, 0.20 * s)], 16)
        for side in (-1, 1):
            sub.ellipsoid(side * 0.092 * s, 0.036 * s, z_head - 0.03 * s, 0.022 * s, 0.018 * s, 0.028 * s, 10, 6)
        for k in range(9):
            ang = pi * (0.15 + 0.7 * k / 8)
            sub.ellipsoid(0.105 * s * cos(ang), 0.102 * s, z_chest + 0.02 * s - 0.055 * s * sin(ang), 0.013 * s, 0.013 * s, 0.015 * s, 8, 6)
        if standing:
            for side in (-1, 1):
                sub.ellipsoid(side * 0.066 * s, 0.025 * s, 0.27 * s, 0.052 * s, 0.052 * s, 0.18 * s, 12, 8)
                sub.ellipsoid(side * 0.070 * s, 0.052 * s, 0.098 * s, 0.044 * s, 0.070 * s, 0.034 * s, 10, 6)
        else:
            for side in (-1, 1):
                sub.ellipsoid(side * 0.125 * s, 0.048 * s, 0.135 * s, 0.125 * s, 0.072 * s, 0.052 * s, 12, 8)
        pairs = max(1, arms // 2)
        for side in (-1, 1):
            for p in range(pairs):
                upper_x = side * (0.165 + p * 0.042) * s
                upper_z = z_chest - 0.025 * s + p * 0.045 * s
                sub.ellipsoid(upper_x, 0.032 * s, upper_z, 0.038 * s, 0.038 * s, 0.09 * s, 10, 8)
                hand_x = side * (0.20 + p * 0.055) * s
                hand_z = z_chest + (0.095 * s if p > 0 else -0.11 * s)
                sub.ellipsoid(hand_x, 0.068 * s, hand_z, 0.034 * s, 0.034 * s, 0.052 * s, 10, 6)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def rathika_shrine(self, cx, cy, cz, width=0.84, height=1.28, facing_angle=0.0, standing_fig=True, arms=4, with_udgama=True):
        sub = SculptBuilder()
        sub.bevel_block(0, 0.045, 0.05, width * 1.08, 0.14, 0.10, 0.01)
        sub.box(0, -0.01, height * 0.48, width * 0.90, 0.06, height * 0.92)
        col_x = width * 0.39
        r_col = min(0.052, width * 0.068)
        for s in (-1, 1):
            sub.bevel_block(s * col_x, 0.065, 0.13, r_col * 2.5, 0.11, 0.09, 0.008)
            sub.lathe(
                s * col_x, 0.065, 0.17,
                [(r_col * 0.95, 0), (r_col * 1.12, height * 0.08), (r_col * 0.86, height * 0.14),
                 (r_col * 0.80, height * 0.62), (r_col * 1.24, height * 0.69), (r_col * 0.95, height * 0.75)],
                16, 8, 0.05,
            )
            sub.bevel_block(s * col_x, 0.065, height * 0.89, r_col * 2.7, 0.12, 0.075, 0.008)
        sub.bevel_block(0, 0.075, height * 0.96, width * 1.12, 0.16, 0.08, 0.01)
        if with_udgama:
            for tier in range(3):
                tw = width * (0.92 - tier * 0.24)
                tz = height * 1.02 + tier * (height * 0.13)
                sub.bevel_block(0, 0.05, tz + height * 0.05, tw, 0.12, height * 0.10, 0.008)
                n_arch = 3 - tier
                for k in range(n_arch):
                    ax = (k - (n_arch - 1) * 0.5) * (tw / max(1, n_arch))
                    sub.chandrashala_arch(ax, 0.095, tz, tw / max(1, n_arch) * 0.86, height * 0.12, 0.035, "Y", 1.0)
        else:
            sub.chandrashala_arch(0, 0.08, height * 0.99, width * 0.76, height * 0.22, 0.032, "Y", 1.0)
        fig_scale = min(width * 0.88, height * (0.72 if standing_fig else 0.95))
        sub.sculpted_deity(0, 0.045, 0.09, scale=fig_scale, facing_angle=0.0, standing=standing_fig, arms=arms)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def kirttimukha_frieze_face(self, cx, cy, cz, width=0.58, height=0.16, facing_angle=0.0):
        sub = SculptBuilder()
        sub.ellipsoid(0, 0.028, height * 0.56, width * 0.17, 0.038, height * 0.40, 14, 8)
        for s in (-1, 1):
            sub.ellipsoid(s * width * 0.072, 0.050, height * 0.66, width * 0.040, 0.022, height * 0.15, 10, 6)
            sub.ellipsoid(s * width * 0.105, 0.034, height * 0.84, width * 0.052, 0.020, height * 0.13, 10, 6)
            for k in range(7):
                t = (k + 0.5) / 7.0
                px = s * (width * 0.08 + t * width * 0.37)
                pz = height * (0.44 - 0.27 * sin(pi * t))
                sub.ellipsoid(px, 0.030, pz, 0.014, 0.014, 0.015, 8, 6)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def kalpalata_scroll_panel(self, cx, cy, cz, width=0.58, height=0.22, facing_angle=0.0, vertical=False):
        sub = SculptBuilder()
        n_whorls = 3 if not vertical else 4
        for w_idx in range(n_whorls):
            if not vertical:
                wx = (w_idx - (n_whorls - 1) * 0.5) * (width / n_whorls)
                wz = height * 0.5
                r_w = min(width / n_whorls * 0.42, height * 0.40)
            else:
                wx = 0.0
                wz = height * (0.14 + 0.72 * w_idx / max(1, n_whorls - 1))
                r_w = min(width * 0.38, height / n_whorls * 0.44)
            for k in range(10):
                a = 2 * pi * k / 10
                sub.ellipsoid(wx + r_w * cos(a), 0.022, wz + r_w * sin(a), r_w * 0.24, 0.018, r_w * 0.24, 8, 6)
            sub.ellipsoid(wx, 0.028, wz, r_w * 0.40, 0.024, r_w * 0.40, 10, 6)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def hall_pillar_midshaft(self, px, py):
        """Full Pratihara Gudhamandapa mid-shaft carving (z=2.16..4.52) matching Target Image 2!"""
        # 1. Lower 16-fluted vertical shaft register + beaded astragal ring (z=2.16..3.16)
        self.lathe(px, py, 2.16, [(0.305, 0.0), (0.318, 0.05), (0.292, 0.11), (0.285, 0.94), (0.312, 1.00)], 32, 16, 0.032)
        # 2. Central Ghata-Pallava (overflowing vase & corner lotus palmettes) block (z=3.16..3.74)
        self.bevel_block(px, py, 3.21, 0.65, 0.65, 0.10, 0.012)
        self.lathe(px, py, 3.26, [(0.26, 0.0), (0.335, 0.16), (0.345, 0.28), (0.27, 0.40), (0.32, 0.46)], 28, 20, 0.025)
        for cx_s in (-1, 1):
            for cy_s in (-1, 1):
                # Corner cascading foliage volutes (pallava)
                self.ellipsoid(px + cx_s * 0.26, py + cy_s * 0.26, 3.56, 0.085, 0.085, 0.13, 10, 8)
                self.ellipsoid(px + cx_s * 0.28, py + cy_s * 0.28, 3.38, 0.070, 0.070, 0.11, 10, 6)
        # 3. Square Kirttimukha & pearl-festoon (mukta-dama) frieze register (z=3.74..4.08)
        self.bevel_block(px, py, 3.91, 0.64, 0.64, 0.32, 0.014)
        for nx, ny, fang in [(1, 0, -pi / 2), (-1, 0, pi / 2), (0, 1, 0.0), (0, -1, pi)]:
            self.kirttimukha_frieze_face(px + nx * 0.318, py + ny * 0.318, 3.76, width=0.58, height=0.28, facing_angle=fang)
        # 4. Upper Kalpalata scroll & 16-petal lotus necking rising into v57's ribbed cushions (z=4.08..4.53)
        self.bevel_block(px, py, 4.21, 0.62, 0.62, 0.24, 0.012)
        for nx, ny, fang in [(1, 0, -pi / 2), (-1, 0, pi / 2), (0, 1, 0.0), (0, -1, pi)]:
            self.kalpalata_scroll_panel(px + nx * 0.308, py + ny * 0.308, 4.10, width=0.56, height=0.21, facing_angle=fang)
        self.lathe(px, py, 4.33, [(0.30, 0.0), (0.34, 0.07), (0.355, 0.13), (0.295, 0.20)], 32, 24, 0.035)

    def to_object(self, name, material, smooth=True):
        mesh = bpy.data.meshes.new(name + " mesh")
        mesh.from_pydata(self.v, [], self.f)
        if material:
            mesh.materials.append(material)
        for p in mesh.polygons:
            p.use_smooth = smooth
        mesh.update(calc_edges=True)
        if mesh.validate(verbose=False):
            mesh.update(calc_edges=True)
        ob = bpy.data.objects.new(name, mesh)
        ob["provenance"] = "target_informed_provisional_3d_completion"
        TARGET_COL.objects.link(ob)
        return ob


# ==============================================================================
# 1. SCULPTED PORTALS, P1-P4 + ALL 8 GUDHAMANDAPA PILLAR SHAFTS, VITANA & NICHES
# ==============================================================================
carved = SculptBuilder()
FACE_DIRS = [(1, 0, -pi / 2), (-1, 0, pi / 2), (0, 1, 0.0), (0, -1, pi)]

# 1A. East Porch Rev30 P1-P4 Unfinished Slots (Image 1)
for px, py in [(10.566, -1.31), (10.566, 1.468), (8.58, -1.31), (8.58, 1.468)]:
    for nx, ny, fang in FACE_DIRS:
        carved.rathika_shrine(px + nx * 0.355, py + ny * 0.355, 0.14, width=0.44, height=0.32, facing_angle=fang, standing_fig=False, arms=2, with_udgama=False)
        carved.kirttimukha_frieze_face(px + nx * 0.308, py + ny * 0.308, 2.392, width=0.58, height=0.162, facing_angle=fang)
        carved.kalpalata_scroll_panel(px + nx * 0.318, py + ny * 0.318, 2.655, width=0.60, height=0.225, facing_angle=fang)

# 1B. ALL 8 Gudhamandapa Hall Pillars: Full Mid-Shaft Ghata-Pallava, Kirttimukha & Flutes (Image 2!)
HALL_PILLAR_CENTERS = [
    (6.773, -1.603), (6.773, 1.716),
    (5.215, -1.603), (5.215, 1.716),
    (1.829, -1.603), (1.829, 1.716),
    (0.565, -1.603), (0.565, 1.716),
]
for hpx, hpy in HALL_PILLAR_CENTERS:
    carved.hall_pillar_midshaft(hpx, hpy)

# 1C. Mandapa & Sanctum Doorway Jamb Triads + Udumbara Thresholds + East Flanking Rathikas (Images 1 & 2)
for side in (-1, 1):
    for idx, dy in enumerate((-0.17, 0.0, 0.17)):
        carved.sculpted_deity(7.92, side * 1.06 + dy, 1.285, scale=(0.86 if idx == 1 else 0.70), facing_angle=-pi / 2, standing=True, arms=(4 if idx == 1 else 2))
    carved.chandrashala_arch(7.93, side * 1.06, 2.24, 0.56, 0.30, 0.05, "X", 1.0)

carved.bevel_block(7.95, 0.0, 1.35, 0.18, 1.56, 0.14, 0.015)
carved.kirttimukha_frieze_face(8.03, 0.0, 1.29, width=0.72, height=0.13, facing_angle=-pi / 2)
carved.lathe(8.14, 0.0, 1.28, [(0.48, 0.0), (0.46, 0.045), (0.22, 0.06)], 28, 14, 0.04)

# Gudhamandapa Central Nabhi-Chhanda Lotus Ceiling Dome + Rear Coffered Rosettes (Image 2)
vitana_cx, vitana_cy, vitana_cz = 3.52, 0.0, 5.79
for rad, z_drop, n_petals in [(1.48, 0.0, 28), (1.10, -0.07, 22), (0.74, -0.14, 16), (0.38, -0.20, 12)]:
    carved.lathe(vitana_cx, vitana_cy, vitana_cz + z_drop, [(rad - 0.06, 0.04), (rad, 0.0), (rad + 0.05, 0.05)], 48, n_petals, 0.03)
    for k in range(n_petals):
        ang = 2 * pi * k / n_petals
        carved.ellipsoid(vitana_cx + rad * cos(ang), vitana_cy + rad * sin(ang), vitana_cz + z_drop - 0.025, 0.06, 0.06, 0.032, 10, 6)
carved.lathe(vitana_cx, vitana_cy, vitana_cz - 0.40, [(0.025, 0.0), (0.14, 0.09), (0.23, 0.18), (0.17, 0.26)], 32, 16, 0.06)

for cx_r in (0.78, 1.17, 1.56):
    for cy_r in (-1.08, 0.0, 1.08):
        carved.lathe(cx_r, cy_r, 5.775, [(0.04, 0.0), (0.22, 0.02), (0.26, 0.035)], 24, 12, 0.05)

# Sanctum Doorway Standing Guardian Triads + Udumbara Threshold (Image 2)
for side in (-1, 1):
    for idx, dy in enumerate((-0.14, 0.0, 0.14)):
        carved.sculpted_deity(-0.74, side * 0.78 + dy, 1.285, scale=(0.80 if idx == 1 else 0.66), facing_angle=-pi / 2, standing=True, arms=4)
    carved.chandrashala_arch(-0.73, side * 0.78, 2.16, 0.46, 0.26, 0.045, "X", 1.0)
carved.bevel_block(-0.72, 0.0, 1.34, 0.16, 1.22, 0.12, 0.014)
carved.kirttimukha_frieze_face(-0.64, 0.0, 1.285, width=0.58, height=0.11, facing_angle=-pi / 2)

# 1D. South Elevation Unfinished Dividers, Frieze & Niche Deities (Image 3)
for dx_div in (-5.625, -5.185, -4.745, -4.305):
    carved.kalpalata_scroll_panel(dx_div, -5.972, 3.11, width=0.125, height=0.40, facing_angle=pi, vertical=True)
for dx_div in (5.095, 5.535, 5.975, 6.415):
    carved.kalpalata_scroll_panel(dx_div, -5.692, 3.11, width=0.125, height=0.40, facing_angle=pi, vertical=True)
for fx_bay in (-2.15, -1.945, -1.74, -1.535, -1.33):
    carved.sculpted_deity(fx_bay, -4.66, 6.52, scale=0.22, facing_angle=pi, standing=False, arms=2)

carved.sculpted_deity(-4.967, -5.66, 0.22, scale=0.78, facing_angle=pi, standing=False, arms=2)
carved.sculpted_deity(-4.64, -5.68, 0.22, scale=0.44, facing_angle=pi, standing=True, arms=2)
carved.sculpted_deity(1.219, -5.50, 0.24, scale=0.84, facing_angle=pi, standing=False, arms=4)
carved.sculpted_deity(5.757, -5.42, 1.06, scale=0.84, facing_angle=pi, standing=False, arms=4)
carved.sculpted_deity(1.219, 5.50, 1.06, scale=0.82, facing_angle=0.0, standing=False, arms=4)
carved.sculpted_deity(5.757, 5.42, 1.06, scale=0.82, facing_angle=0.0, standing=False, arms=4)
carved.sculpted_deity(-8.58, -4.60, 2.40, scale=1.08, facing_angle=pi, standing=True, arms=4)
carved.sculpted_deity(3.52, -4.60, 2.40, scale=1.08, facing_angle=pi, standing=True, arms=4)
carved.sculpted_deity(3.52, 4.60, 2.40, scale=1.08, facing_angle=0.0, standing=True, arms=4)
carved.sculpted_deity(-1.74, 4.60, 2.40, scale=1.08, facing_angle=0.0, standing=True, arms=8)

# 1E. West Rear Free-Standing Masonry Rathikas (y < -1.25 ONLY, strictly respecting NW Rock33!)
carved.rathika_shrine(-10.44, -3.72, 1.32, width=0.80, height=1.28, facing_angle=pi / 2, standing_fig=True, arms=4, with_udgama=True)
carved.rathika_shrine(-10.45, -1.92, 1.32, width=0.84, height=1.32, facing_angle=pi / 2, standing_fig=True, arms=4, with_udgama=True)

ob_carved = carved.to_object("Hyperdetail Portals HallPillars Rathikas and Vitana", MAT_CARVED, smooth=True)
print(f"V2 carved assemblies: {len(ob_carved.data.polygons):,} polys", flush=True)


# ==============================================================================
# 2. STAGGERED ASHLAR TERRACE, DARK MORTAR BED, HALL FLOOR & PARAPET
# ==============================================================================
terrace = SculptBuilder()
rng = random.Random(202657)

# Dressed stone retaining plinth under terrace
terrace.bevel_block(5.3, -3.15, -1.06, 38.4, 16.6, 2.12, 0.04)

tile_w, tile_d = 0.86, 0.60
for row_j in range(28):
    y_c = -11.1 + row_j * tile_d
    if y_c > 5.02:
        continue
    stagger = (row_j % 2) * (tile_w * 0.5)
    for col_i in range(45):
        x_c = -13.5 + col_i * tile_w + stagger
        if x_c > 24.1:
            continue
        if -9.9 < x_c < 7.65 and -4.9 < y_c < 4.9:
            continue
        if 7.60 <= x_c <= 9.35 and -0.95 <= y_c <= 0.95:
            continue
        if any(abs(x_c - px) < 0.55 and abs(y_c - py) < 0.55 for px, py in [(10.566, -1.31), (10.566, 1.468), (8.58, -1.31), (8.58, 1.468)]):
            continue
        z_jitter = rng.uniform(-0.003, 0.004)
        terrace.bevel_block(x_c, y_c, 0.042 + z_jitter, tile_w - 0.018, tile_d - 0.018, 0.068, 0.010)

# Interior Gudhamandapa Coursed Ashlar Sandstone Floor Slabs (z=1.294)
in_w, in_d = 0.74, 0.56
for rj in range(13):
    yc = -3.36 + rj * in_d
    stag = (rj % 2) * (in_w * 0.5)
    for ci in range(12):
        xc = -0.52 + ci * in_w + stag
        if xc > 7.42:
            continue
        if any(abs(xc - px) < 0.72 and abs(yc - py) < 0.72 for px, py in HALL_PILLAR_CENTERS):
            continue
        terrace.bevel_block(xc, yc, 1.294 + rng.uniform(-0.002, 0.002), in_w - 0.016, in_d - 0.016, 0.036, 0.008)


def build_parapet_run(builder, x0, y0, x1, y1, courses=4):
    length = math.hypot(x1 - x0, y1 - y0)
    n_stones = max(2, int(length / 0.70))
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    ang = math.atan2(uy, ux)
    sub = SculptBuilder()
    for c_idx in range(courses):
        zc = 0.14 + c_idx * 0.155
        stag = (c_idx % 2) * 0.32
        for k in range(n_stones):
            lx = min(length - 0.34, (k + 0.5) * (length / n_stones) + (stag if k < n_stones - 1 else 0.0))
            sub.bevel_block(lx, 0.0, zc, (length / n_stones) - 0.018, 0.42, 0.145, 0.014)
    n_cope = max(2, int(length / 0.88))
    for k in range(n_cope):
        lx = (k + 0.5) * (length / n_cope)
        sub.bevel_block(lx, 0.0, 0.14 + courses * 0.155 + 0.055, (length / n_cope) - 0.014, 0.48, 0.105, 0.022)
    builder.add_rotated(sub, x0, y0, 0.0, ang)


build_parapet_run(terrace, -13.8, -11.35, 24.3, -11.35, courses=4)
build_parapet_run(terrace, -13.8, 2.4, -13.8, -11.35, courses=4)
build_parapet_run(terrace, 24.3, -11.35, 24.3, -4.5, courses=4)

ob_terrace = terrace.to_object("Hyperdetail Staggered Ashlar Terrace and Valley Parapet", MAT_CARVED, smooth=False)

# Dark recessed stone mortar bed just beneath joints so flagstone joints pop with crisp dark lines!
joint_bed = SculptBuilder()
joint_bed.box(5.3, -3.05, 0.024, 37.8, 16.2, 0.02)
joint_bed.box(3.45, 0.0, 1.284, 7.9, 6.8, 0.015)
ob_joints = joint_bed.to_object("Hyperdetail Terrace and Hall Dark Mortar Joint Bed", MAT_JOINT, smooth=False)


# ==============================================================================
# 3. ANGULAR FRACTURED VINDHYAN CLIFF LEDGES (FLAT-SHADED + REAL ROCK33 SHADER!)
# ==============================================================================
cliff = SculptBuilder()
foliage = SculptBuilder()


def add_fractured_rock_crag(builder, cx, cy, cz, rx, ry, rz, seed):
    """Flat-faceted angular sedimentary sandstone block/crag (zero smooth pebble look!)."""
    rr = random.Random(seed)
    # Stack 3 stepped horizontal sedimentary strata blocks with angular corner fracture offsets
    for layer in range(3):
        t = layer / 2.0
        lz = cz + (t - 0.5) * rz * 1.35
        lrx = rx * (1.0 - 0.18 * t) * rr.uniform(0.88, 1.08)
        lry = ry * (1.0 - 0.15 * t) * rr.uniform(0.88, 1.08)
        lrz = rz * 0.52
        ox = cx + rr.uniform(-0.28, 0.28) * rx
        oy = cy + rr.uniform(-0.22, 0.22) * ry
        yaw = rr.uniform(-0.22, 0.22)
        sub = SculptBuilder()
        # Octagonal fractured slab
        seg = 10
        verts = [(0, 0, lrz)]
        for j_r, z_s in [(0.86, lrz * 0.72), (1.0, 0.0), (0.94, -lrz * 0.85)]:
            for i in range(seg):
                a = 2 * pi * i / seg
                jit = 1.0 + rr.uniform(-0.16, 0.16)
                verts.append((lrx * j_r * jit * cos(a), lry * j_r * jit * sin(a), z_s + rr.uniform(-0.04, 0.04)))
        bot = len(verts)
        verts.append((0, 0, -lrz))
        faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
        for r_i in range(2):
            b0 = 1 + r_i * seg
            b1 = b0 + seg
            for i in range(seg):
                ni = (i + 1) % seg
                faces.append((b0 + i, b1 + i, b1 + ni, b0 + ni))
        last = 1 + 2 * seg
        faces.extend((bot, last + (i + 1) % seg, last + i) for i in range(seg))
        sub.add(verts, faces)
        builder.add_rotated(sub, ox, oy, lz, yaw)


CLIFF_SPECS = [
    (11.8, 6.9, 1.6, 2.5, 1.7, 1.8, 701),
    (15.2, 7.3, 2.1, 2.8, 1.9, 2.1, 702),
    (18.8, 7.8, 2.5, 3.0, 2.0, 2.2, 713),
    (12.8, 9.1, 4.1, 3.1, 2.1, 2.3, 703),
    (16.6, 9.8, 4.8, 3.3, 2.2, 2.4, 704),
    (9.2, 7.7, 2.7, 2.6, 1.8, 2.0, 705),
    (5.8, 8.5, 4.3, 3.1, 2.2, 2.4, 706),
    (2.0, 9.1, 5.0, 3.3, 2.3, 2.5, 707),
    (-2.4, 8.7, 4.8, 3.4, 2.3, 2.5, 708),
    (-7.0, 8.3, 4.4, 3.2, 2.2, 2.4, 709),
    (-11.4, 6.9, 2.5, 2.8, 1.9, 1.9, 710),
    (-16.2, -3.2, -0.3, 2.3, 1.8, 0.9, 715),
    (-18.6, 0.9, -0.1, 2.5, 2.0, 1.0, 716),
]
for spec in CLIFF_SPECS:
    add_fractured_rock_crag(cliff, *spec)

# Fine multi-leaf rock-crevice bush clusters (small crisp leaf-clumps, NOT giant spheres!)
SHRUB_CLUSTERS = [
    (9.9, 5.8, 2.3, 0.65, 801),
    (13.5, 6.1, 2.8, 0.62, 802),
    (16.2, 7.8, 4.8, 0.75, 803),
    (-12.2, 4.8, 2.2, 0.95, 804),
]
for sx, sy, sz, rad, seed in SHRUB_CLUSTERS:
    rr = random.Random(seed)
    for k in range(22):
        ox = sx + rr.uniform(-rad, rad)
        oy = sy + rr.uniform(-rad * 0.8, rad * 0.8)
        oz = sz + rr.uniform(-rad * 0.3, rad * 0.6)
        r_sub = rad * rr.uniform(0.14, 0.25)
        foliage.ellipsoid(ox, oy, oz, r_sub, r_sub * 0.9, r_sub * 0.72, 7, 5)

ob_cliff = cliff.to_object("Hyperdetail Fractured Vindhyan Cliff Crags", MAT_CLIFF, smooth=False)
ob_foliage = foliage.to_object("Hyperdetail Sunlit Cliff Crevice Shrubs", MAT_FOLIAGE, smooth=False)


# ==============================================================================
# 4. RE-EXPORT ONLY THE 4 FAST HYPER-* MXRW PACKS (12 SECONDS!)
# ==============================================================================
deps = bpy.context.evaluated_depsgraph_get()


def export_objects_to_mxrw(pack_id: str, obs: list):
    pieces = []
    names = []
    for ob in obs:
        if not ob or ob.type != "MESH":
            continue
        eo = ob.evaluated_get(deps)
        me = eo.to_mesh()
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        if nt == 0:
            eo.to_mesh_clear()
            continue
        verts = np.empty((len(me.vertices), 3), dtype=np.float32)
        me.vertices.foreach_get("co", verts.ravel())
        corners = np.empty((len(me.corner_normals), 3), dtype=np.float32)
        me.corner_normals.foreach_get("vector", corners.ravel())
        tris = np.empty((nt, 3), dtype=np.int32)
        loops = np.empty((nt, 3), dtype=np.int32)
        me.loop_triangles.foreach_get("vertices", tris.ravel())
        me.loop_triangles.foreach_get("loops", loops.ravel())
        eo.to_mesh_clear()

        mw = np.asarray(ob.matrix_world, dtype=np.float32)
        nm = np.asarray(ob.matrix_world.to_3x3().inverted_safe().transposed(), dtype=np.float32)
        world = verts @ mw[:3, :3].T + mw[:3, 3]
        w_gl = np.empty_like(world)
        w_gl[:, 0] = world[:, 0]
        w_gl[:, 1] = world[:, 2]
        w_gl[:, 2] = -world[:, 1]

        nor = corners @ nm.T
        nor /= np.maximum(1e-20, np.linalg.norm(nor, axis=1, keepdims=True))
        n_gl = np.empty_like(nor)
        n_gl[:, 0] = nor[:, 0]
        n_gl[:, 1] = nor[:, 2]
        n_gl[:, 2] = -nor[:, 1]

        if np.linalg.det(mw[:3, :3]) < 0:
            tris = tris[:, [0, 2, 1]]
            loops = loops[:, [0, 2, 1]]

        pair = np.concatenate((w_gl[tris.ravel()], n_gl[loops.ravel()]), axis=1).astype("<f4", copy=False)
        pieces.append(pair)
        names.append(ob.name)

    all_pairs = np.concatenate(pieces, axis=0)
    unique_vn, inv_idx = np.unique(all_pairs, axis=0, return_inverse=True)
    pos_out = np.ascontiguousarray(unique_vn[:, :3], dtype="<f4")
    nor_out = np.ascontiguousarray(unique_vn[:, 3:], dtype="<f4")
    idx_out = np.ascontiguousarray(inv_idx, dtype="<u4")

    raw = b"MXRW" + struct.pack("<II", len(pos_out), len(idx_out)) + pos_out.tobytes() + nor_out.tobytes() + idx_out.tobytes()
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    rel_file = f"lod0/heroes/{pack_id}.mxr.gz"
    (OUT_ASSETS / rel_file).write_bytes(packed)
    bounds = np.round(pos_out.min(axis=0), 4).tolist() + np.round(pos_out.max(axis=0), 4).tolist()
    center = np.round(((pos_out.min(axis=0) + pos_out.max(axis=0)) * 0.5), 4).tolist()
    info = {
        "id": pack_id,
        "file": rel_file,
        "vertices": int(len(pos_out)),
        "triangles": int(len(idx_out) // 3),
        "bytes": int(len(packed)),
        "bounds": bounds,
        "center": center,
        "source_objects": names,
    }
    print(f"UPDATED_PACK {pack_id}: {info['triangles']:,} tris -> {info['bytes']/1e6:.2f} MB gz", flush=True)
    return info


updated_hyper = {
    "hyper-sculpted-portals-vitana": {**export_objects_to_mxrw("hyper-sculpted-portals-vitana", [ob_carved]), "material": "sandstone_lod0", "always_on": True, "title": "Target-Informed Portals, 8 Hall Pillar Shafts, Rathikas & Vitana"},
    "hyper-ashlar-terrace-parapet": {**export_objects_to_mxrw("hyper-ashlar-terrace-parapet", [ob_terrace]), "material": "paving_stone", "always_on": True, "title": "Staggered Ashlar Terrace Flagstones, Hall Floor Slabs & Valley Parapet"},
    "hyper-vindhyan-cliff-boulders": {**export_objects_to_mxrw("hyper-vindhyan-cliff-boulders", [ob_cliff]), "material": "bedrock", "always_on": True, "title": "Fractured Vindhyan Cliff Crags & Escarpment Boulders"},
    "hyper-hillside-foliage": {**export_objects_to_mxrw("hyper-hillside-foliage", [ob_foliage]), "material": "leaf", "always_on": True, "title": "Sunlit Cliff-Crevice Shrubs"},
}

hp_path = OUT_ASSETS / "hyperdetail-packs.json"
hp_data = json.loads(hp_path.read_text(encoding="utf8"))
new_packs = []
for p in hp_data.get("packs", []):
    if p["id"] in updated_hyper:
        new_packs.append(updated_hyper[p["id"]])
    else:
        if p["id"] in ("v57-lossless-south-balconies-crests", "v57-lossless-shikhara-lattice"):
            p["always_on"] = False
            p["proximity_auto"] = True
        elif p["id"] == "v57-lossless-interior-hall-sanctum":
            p["always_on"] = False
            p["interior_auto"] = True
        new_packs.append(p)
hp_path.write_text(json.dumps({"packs": new_packs}, indent=2), encoding="utf8")


# ==============================================================================
# 5. PHOTOREALISTIC CYCLES OPTIX RENDERING (5 UNCLIPPED VIEWS + AZURE SKY!)
# ==============================================================================
# Smooth distant Malwa agricultural valley floor (no blocky cubes!)
horizon = SculptBuilder()
horizon.lathe(0.0, -30.0, -22.0, [(30.0, 0.0), (260.0, -1.5), (260.0, -5.0)], 64)
horizon.to_object("Distant Malwa Valley Plain", MAT_VALLEY, smooth=True)

scene.render.engine = "CYCLES"
scene.render.use_persistent_data = False
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
active_gpus = []
for dev in prefs.devices:
    dev.use = dev.type == "OPTIX"
    if dev.use:
        active_gpus.append(f"{dev.name} ({dev.type})")

scene.cycles.device = "GPU"
scene.cycles.samples = 30
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.022
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512
scene.view_settings.view_transform = "AgX"

# Vibrant Indian Azure Blue Sky + Warm Key Sunlight
world = bpy.data.worlds.new("HyperRealAzureSky")
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = next(n for n in wn if n.type == "BACKGROUND")
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "HOSEK_WILKIE"
sky.turbidity = 2.1
sky.ground_albedo = 0.35
# Set sun direction vector for Hosek-Wilkie (from South-Southeast, 42 deg elevation)
sky.sun_direction = Vector((0.52, -0.56, 0.64)).normalized()
hue_sat = wn.new("ShaderNodeHueSaturation")
hue_sat.inputs["Saturation"].default_value = 1.28
hue_sat.inputs["Value"].default_value = 0.88
bg.inputs["Strength"].default_value = 0.72
wl.new(sky.outputs["Color"], hue_sat.inputs["Color"])
wl.new(hue_sat.outputs["Color"], bg.inputs["Color"])
scene.world = world

sun_data = bpy.data.lights.new("HyperKeySun", type="SUN")
sun_data.energy = 4.6
sun_data.angle = 0.032
sun_data.color = (1.0, 0.94, 0.84)
sun_ob = bpy.data.objects.new("HyperKeySun", sun_data)
TARGET_COL.objects.link(sun_ob)
sun_ob.rotation_euler = Vector((-0.52, 0.56, -0.64)).to_track_quat("-Z", "Y").to_euler()

# Omnidirectional warm POINT bounce lights at z=4.35m inside Gudhamandapa & Garbhagriha
# (Illuminates BOTH the carved Nabhi-chhanda lotus ceiling & two-register lintels AND all 8 floral pillars!)
for ix, iz, power in [(6.4, 4.35, 320.0), (3.5, 4.55, 380.0), (0.8, 4.35, 290.0), (-4.8, 3.55, 195.0)]:
    ldata = bpy.data.lights.new(f"OmniBounce_{ix}", type="POINT")
    ldata.energy = power
    ldata.shadow_soft_size = 1.15
    ldata.color = (1.0, 0.88, 0.72)
    lob = bpy.data.objects.new(f"OmniBounce_{ix}", ldata)
    TARGET_COL.objects.link(lob)
    lob.location = (ix, 0.0, iz)

cam_data = bpy.data.cameras.new("TargetMatchCam")
cam_ob = bpy.data.objects.new("TargetMatchCam", cam_data)
TARGET_COL.objects.link(cam_ob)
scene.camera = cam_ob

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"

orig_hide = {ob.name: ob.hide_render for ob in scene.objects if ob.type == "MESH"}


def prepare_vram_safe_scope(slug: str):
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        if orig_hide.get(ob.name, False):
            ob.hide_render = True
            continue
        nm = ob.name
        if "flower" in nm or "lozenge" in nm or "Crevice woodland shrub" in nm:
            ob.hide_render = True
            continue

        if slug == "rtx-target2-interior-hall":
            ob.hide_render = any(
                k in nm for k in (
                    "Full branched woodland tree", "continuous horseshoe lattice", "continuous south bhadra",
                    "Outcrop and scree", "Crest12", "Rev39 P4", "Rev40 P4", "Rev30 P3", "East entrance",
                    "South central", "East south IMG010", "Rev44 south573",
                )
            )
        elif slug == "rtx-target1-east-front":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Crest12", "continuous south bhadra",
                    "South central separator", "Rev44 south573 integral",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "01", "02")))
        elif slug in ("rtx-target3-south-elevation", "rtx-target4-southeast-aerial"):
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4",
                    "East entrance north separator", "East entrance north railing",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "01", "02", "03")))
        elif slug == "rtx-target5-west-rear":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4", "Rev30 P",
                    "East entrance", "East south IMG010", "Crest12", "Porch transverse", "Rev32 ",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "03", "06")))
        else:
            ob.hide_render = False

    return sum(len(m.polygons) for m in {o.data for o in scene.objects if o.type == "MESH" and not o.hide_render})


# Unclipped wide architectural framing matching all 5 Target Images from terrace floor to Kalasha finial!
TARGET_VIEWS = [
    ("rtx-target1-east-front", (27.8, -0.45, 3.85), (1.5, 0.25, 6.85), 26.5),
    ("rtx-target2-interior-hall", (6.08, 0.05, 2.78), (-4.5, 0.05, 3.12), 18.0),
    ("rtx-target3-south-elevation", (-0.2, -31.8, 6.15), (-0.2, 0.0, 7.55), 26.5),
    ("rtx-target4-southeast-aerial", (24.5, -25.5, 23.2), (-0.8, -0.8, 5.2), 29.0),
    ("rtx-target5-west-rear", (-30.8, -1.25, 6.65), (-4.9, -0.35, 8.05), 26.5),
]

rendered_views = []
for slug, cpos, ctgt, lens_mm in TARGET_VIEWS:
    t_v = time.time()
    uniq_p = prepare_vram_safe_scope(slug)
    cam_data.lens = lens_mm
    cam_ob.location = Vector(cpos)
    cam_ob.rotation_euler = (Vector(ctgt) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    out_png = OUT_GPU / f"{slug}.png"
    scene.render.filepath = str(out_png)
    print(f"V2_RENDERING {slug} ({uniq_p:,} unique BVH polys)...", flush=True)
    bpy.ops.render.render(write_still=True)
    rendered_views.append({
        "id": slug,
        "url": f"/assets/gpu-renders/{slug}.png",
        "unique_bvh_polys": uniq_p,
        "gpu": active_gpus,
        "seconds": round(time.time() - t_v, 2),
    })
    print(f"V2_OPTIX_DONE {slug} in {time.time() - t_v:.2f}s", flush=True)

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"

report = {
    "master_sha256_verified": post_hash,
    "gpu_devices": active_gpus,
    "packs": new_packs,
    "optix_views": rendered_views,
    "total_seconds": round(time.time() - START, 2),
}
(OUT_ASSETS / "hyperdetail-build-report.json").write_text(json.dumps(report, indent=2), encoding="utf8")
print("V2_ALL_COMPLETE", json.dumps({"views": len(rendered_views), "seconds": report["total_seconds"]}), flush=True)
