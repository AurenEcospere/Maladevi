"""Build Hyper-Detailed 3D Architectural & Sculptural Web Packs + 5 RTX 3050 OptiX Views.

Strictly read-only against canonical v57 master:
  output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend
Never modifies or saves any .blend file; asserts SHA256 unchanged before and after.

1. Exports existing 100% unreduced v57 carved assemblies (8 interior hall floral pillars,
   pancasakha doorways, Chakreshvari lalata-bimba, perforated stone jalis, ceilings,
   Sanctum & Hall Jinas, 24-rib Maha-Amalaka, 7 Bhumi-Amalakas, Rev25 Shikhara horseshoe
   lattices, bhadra rathika rows, karna reliefs, and South balcony/crest carvings) as
   lossless MXRW packs.
2. Constructs genuine volumetric 3D closed-manifold stone details in bpy (explicitly tagged
   in 06Z_TARGET_INFORMED_PROVISIONAL_RESTORATION) calibrated to millimetre v57 bounds
   while strictly preserving Encyclopaedia Fig. 58's rock-cut NW cliff (Rock33):
   - Rev30 P1-P4 4-face pedestal rathika shrines, Kirttimukha masks & Kalpalata foliage blocks
   - Mandapa & Sanctum doorway lower-jamb Ganga/Yamuna & Dvarapala triads + Udumbara thresholds
   - East Phamsana central chandrashala dormer + flanking East basement rathika sculptures
   - Concentric Nabhi-chhanda floral lotus dome + 9 coffered rear ceiling rosettes + ashlar hall floor slabs
   - Rev42 south430/905 carved scroll dividers, Rev44 south573 frieze figures & niche deities
     (including Mahavira with vina-playing Siddhayika in v430 -1, Gauri in v704 -1, Purusadatta in v905 -1)
   - West rear free-standing karna/pratiratha rathikas (y < -1.25, respecting NW Rock33) & Shikhara lata spines
   - Staggered ashlar sandstone terrace flagstones, retaining plinth & coursed valley parapet wall
   - Stratified fractured Vindhyan sandstone cliff crags, boulders, shrubs & distant Malwa valley horizon
3. Renders 5 NVIDIA GeForce RTX 3050 OptiX ray-traced views matching all 5 uploaded target angles.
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
OUT_HEROES.mkdir(parents=True, exist_ok=True)
OUT_GPU.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


pre_hash = sha256_file(V57_BLEND)
assert pre_hash == EXPECTED_SHA256, f"Pre-check SHA256 mismatch: {pre_hash}"

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)
for ob in scene.objects:
    if ob.animation_data:
        ob.animation_data_clear()

# Dedicated provenance-tagged in-memory collection for target-informed 3D completions
TARGET_COL = bpy.data.collections.new("06Z_TARGET_INFORMED_PROVISIONAL_RESTORATION")
scene.collection.children.link(TARGET_COL)


def make_cycles_sandstone(name, rgb=(0.68, 0.48, 0.29), rough=0.80, scale1=4.2, bump_str=0.20):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise1 = nt.nodes.new("ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = scale1
    noise1.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.80, rgb[1] * 0.78, rgb[2] * 0.75, 1.0)
    ramp.color_ramp.elements[1].position = 0.84
    ramp.color_ramp.elements[1].color = (
        min(1.0, rgb[0] * 1.15),
        min(1.0, rgb[1] * 1.13),
        min(1.0, rgb[2] * 1.10),
        1.0,
    )
    noise2 = nt.nodes.new("ShaderNodeTexNoise")
    noise2.inputs["Scale"].default_value = 125.0
    noise2.inputs["Detail"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(coord.outputs["Object"], noise1.inputs["Vector"])
    nt.links.new(noise1.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(coord.outputs["Object"], noise2.inputs["Vector"])
    nt.links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


MAT_CARVED = make_cycles_sandstone("Target Hyperdetail Warm Buff Sandstone", (0.70, 0.50, 0.31), 0.79, 4.5, 0.18)
MAT_PAVING = make_cycles_sandstone("Target Multi-Tone Ashlar Flagstone", (0.65, 0.52, 0.38), 0.85, 2.6, 0.14)
MAT_CLIFF = make_cycles_sandstone("Target Vindhyan Stratified Cliff Rock", (0.33, 0.24, 0.18), 0.92, 1.8, 0.28)
MAT_FOLIAGE = make_cycles_sandstone("Target Sunlit Hillside Canopy Green", (0.20, 0.34, 0.10), 0.84, 6.0, 0.16)
MAT_VALLEY = make_cycles_sandstone("Target Distant Malwa Valley Fields", (0.26, 0.39, 0.16), 0.94, 0.18, 0.05)


class SculptBuilder:
    """Closed-manifold volumetric stone mesh builder (zero degenerate pole triangles)."""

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
        """Two-tier bevelled ashlar stone block with crisp hand-dressed arris."""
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
        """Closed manifold ellipsoid with true single-vertex poles (zero degenerate edges)."""
        seg = max(6, seg)
        rings = max(4, rings)
        verts = [(cx, cy, cz + rz)]  # index 0: top pole
        for j in range(1, rings):
            b = pi * j / rings
            sb, cb = sin(b), cos(b)
            for i in range(seg):
                a = 2 * pi * i / seg
                verts.append((cx + rx * sb * cos(a), cy + ry * sb * sin(a), cz + rz * cb))
        bot_idx = len(verts)
        verts.append((cx, cy, cz - rz))  # bottom pole

        faces = []
        # Top cap fan (outward +Z)
        for i in range(seg):
            ni = (i + 1) % seg
            faces.append((0, 1 + i, 1 + ni))
        # Middle latitude quads
        for j in range(rings - 2):
            r0 = 1 + j * seg
            r1 = r0 + seg
            for i in range(seg):
                ni = (i + 1) % seg
                faces.append((r0 + i, r1 + i, r1 + ni, r0 + ni))
        # Bottom cap fan (outward -Z)
        last_ring = 1 + (rings - 2) * seg
        for i in range(seg):
            ni = (i + 1) % seg
            faces.append((bot_idx, last_ring + ni, last_ring + i))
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

    def chandrashala_arch(self, cx, cy, cz, w, h, depth=0.06, normal_axis="X", sign=1.0):
        """Deeply undercut Pratihara keyhole chaitya-dormer (chandrashala) medallion."""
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
        # Close bottom left & right arch feet
        faces.append((0, n, stride + n, stride) if sign >= 0 else (n, 0, stride, stride + n))
        faces.append((steps, stride + steps, stride + n + steps, n + steps) if sign >= 0 else (stride + steps, steps, n + steps, stride + n + steps))
        self.add(verts, faces)

        p_boss = map_pt(0.0, h * 0.36, depth * 0.58)
        p_top = map_pt(0.0, h * 1.05, depth * 0.65)
        r_b = min(0.05, w * 0.09)
        self.ellipsoid(*p_boss, r_b, r_b, r_b * 1.2, 12, 8)
        self.ellipsoid(*p_top, r_b * 1.15, r_b * 1.15, r_b * 1.45, 12, 8)

    def sculpted_deity(self, cx, cy, cz, scale=1.0, facing_angle=0.0, standing=True, arms=4):
        """High-relief sculpted temple figure (tribhanga/padmasana torso, vertical prabhavali nimbus, crown, hara & limbs)."""
        sub = SculptBuilder()
        s = scale
        # Moulded lotus padmapitha seat/plinth
        sub.bevel_block(0, 0.02 * s, 0.045 * s, 0.34 * s, 0.18 * s, 0.09 * s, 0.012 * s)

        z_pelvis = 0.48 * s if standing else 0.24 * s
        z_chest = z_pelvis + 0.25 * s
        z_head = z_chest + 0.21 * s

        # Vertical Prabhavali lotus halo behind head (normal along +Y!)
        sub.ellipsoid(0, -0.035 * s, z_head + 0.02 * s, 0.20 * s, 0.024 * s, 0.22 * s, 20, 10)
        # Hips, attenuated waist, broad chest, serene face & tall kirita-mukuta crown
        sub.ellipsoid(0, 0.025 * s, z_pelvis, 0.125 * s, 0.082 * s, 0.105 * s, 16, 10)
        sub.ellipsoid(0, 0.028 * s, (z_pelvis + z_chest) * 0.5, 0.092 * s, 0.072 * s, 0.088 * s, 14, 8)
        sub.ellipsoid(0, 0.032 * s, z_chest, 0.14 * s, 0.088 * s, 0.105 * s, 16, 10)
        sub.ellipsoid(0, 0.038 * s, z_head, 0.082 * s, 0.082 * s, 0.102 * s, 16, 10)
        sub.lathe(
            0, 0.032 * s, z_head + 0.075 * s,
            [(0.082 * s, 0), (0.092 * s, 0.038 * s), (0.062 * s, 0.13 * s), (0.018 * s, 0.20 * s)],
            16,
        )

        # Beaded hara necklace & kundala ear-ornaments
        for side in (-1, 1):
            sub.ellipsoid(side * 0.092 * s, 0.036 * s, z_head - 0.03 * s, 0.022 * s, 0.018 * s, 0.028 * s, 10, 6)
        for k in range(9):
            ang = pi * (0.15 + 0.7 * k / 8)
            sub.ellipsoid(
                0.105 * s * cos(ang), 0.102 * s, z_chest + 0.02 * s - 0.055 * s * sin(ang),
                0.013 * s, 0.013 * s, 0.015 * s, 8, 6,
            )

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
        """Framed architectural rathika niche: moulded sill, twin colonnettes, recess, figure & optional 3-tier udgama."""
        sub = SculptBuilder()
        sub.bevel_block(0, 0.045, 0.05, width * 1.08, 0.14, 0.10, 0.01)
        sub.box(0, -0.01, height * 0.48, width * 0.90, 0.06, height * 0.92)
        col_x = width * 0.39
        r_col = min(0.052, width * 0.068)
        for s in (-1, 1):
            sub.bevel_block(s * col_x, 0.065, 0.13, r_col * 2.5, 0.11, 0.09, 0.008)
            sub.lathe(
                s * col_x, 0.065, 0.17,
                [
                    (r_col * 0.95, 0), (r_col * 1.12, height * 0.08), (r_col * 0.86, height * 0.14),
                    (r_col * 0.80, height * 0.62), (r_col * 1.24, height * 0.69), (r_col * 0.95, height * 0.75),
                ],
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
                    sub.chandrashala_arch(ax, 0.095, tz, tw / max(1, n_arch) * 0.86, height * 0.12, 0.038, "Y", 1.0)
        else:
            sub.chandrashala_arch(0, 0.08, height * 0.99, width * 0.76, height * 0.24, 0.035, "Y", 1.0)

        fig_scale = min(width * 0.88, height * (0.72 if standing_fig else 0.95))
        sub.sculpted_deity(0, 0.045, 0.09, scale=fig_scale, facing_angle=0.0, standing=standing_fig, arms=arms)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def kirttimukha_frieze_face(self, cx, cy, cz, width=0.58, height=0.16, facing_angle=0.0):
        """High-relief Kirttimukha lion-of-glory mask disgorging beaded mukta-dama pearl swags."""
        sub = SculptBuilder()
        # Central horned lion mask, bulging eyes & snout
        sub.ellipsoid(0, 0.032, height * 0.56, width * 0.18, 0.042, height * 0.42, 16, 10)
        for s in (-1, 1):
            sub.ellipsoid(s * width * 0.075, 0.056, height * 0.66, width * 0.042, 0.024, height * 0.16, 10, 8)
            sub.ellipsoid(s * width * 0.11, 0.038, height * 0.84, width * 0.055, 0.022, height * 0.14, 10, 6)
            # Disgorged pearl festoon arc (mukta-dama)
            for k in range(8):
                t = (k + 0.5) / 8.0
                px = s * (width * 0.08 + t * width * 0.38)
                pz = height * (0.44 - 0.28 * sin(pi * t))
                sub.ellipsoid(px, 0.034, pz, 0.015, 0.015, 0.016, 8, 6)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def kalpalata_scroll_panel(self, cx, cy, cz, width=0.58, height=0.22, facing_angle=0.0, vertical=False):
        """Deeply carved Kalpalata undulating lotus-vine scroll panel."""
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
            # Outer scroll tendril ring + inner lotus bud
            for k in range(12):
                a = 2 * pi * k / 12
                sub.ellipsoid(wx + r_w * cos(a), 0.025, wz + r_w * sin(a), r_w * 0.24, 0.020, r_w * 0.24, 8, 6)
            sub.ellipsoid(wx, 0.032, wz, r_w * 0.42, 0.026, r_w * 0.42, 10, 8)
        self.add_rotated(sub, cx, cy, cz, facing_angle)

    def to_object(self, name, material):
        mesh = bpy.data.meshes.new(name + " mesh")
        mesh.from_pydata(self.v, [], self.f)
        mesh.materials.append(material)
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.update(calc_edges=True)
        had_invalid = mesh.validate(verbose=False)
        if had_invalid:
            mesh.update(calc_edges=True)
        ob = bpy.data.objects.new(name, mesh)
        ob["provenance"] = "target_informed_provisional_3d_completion"
        ob["uncertainty"] = "appearance_target_guided_not_survey_measured"
        TARGET_COL.objects.link(ob)
        return ob


# ==============================================================================
# 1. BUILD MILLIMETRE-REGISTERED SCULPTED PORTALS, PILLAR CARVINGS, VITANA DOME,
#    NICHE DEITIES & SHIKHARA LATA SPINES (Matching Target Images 1, 2, 3, 4, 5)
# ==============================================================================
carved = SculptBuilder()

# 1A. East Porch Rev30 P1-P4 Exact Unfinished Slots (Image 1)
# Facing angles for local +Y normal: East(+X)=-pi/2, West(-X)=+pi/2, North(+Y)=0.0, South(-Y)=pi
FACE_DIRS = [(1, 0, -pi / 2), (-1, 0, pi / 2), (0, 1, 0.0), (0, -1, pi)]
for px, py in [(10.566, -1.31), (10.566, 1.468), (8.58, -1.31), (8.58, 1.468)]:
    for nx, ny, fang in FACE_DIRS:
        # Slot A: Rev30 P* Base block awaiting four figure niches (px ± 0.36, z=0.145..0.52)
        carved.rathika_shrine(
            px + nx * 0.355, py + ny * 0.355, 0.14,
            width=0.44, height=0.32, facing_angle=fang, standing_fig=False, arms=2, with_udgama=False,
        )
        # Slot B: Rev30 P* Kirtimukha and scroll block awaiting carving (px ± 0.31, z=2.391..2.557)
        carved.kirttimukha_frieze_face(px + nx * 0.308, py + ny * 0.308, 2.392, width=0.58, height=0.162, facing_angle=fang)
        # Slot C: Rev30 P* Upper square foliage block awaiting carving (px ± 0.32, z=2.654..2.885)
        carved.kalpalata_scroll_panel(px + nx * 0.318, py + ny * 0.318, 2.655, width=0.60, height=0.225, facing_angle=fang)

# 1B. Mandapa East Entrance Portal: Ganga/Yamuna & Dvarapala Jamb Triads + Udumbara + Flanking Rathikas (Image 1)
for side in (-1, 1):
    for idx, dy in enumerate((-0.17, 0.0, 0.17)):
        fig_scale = 0.86 if idx == 1 else 0.70
        carved.sculpted_deity(7.92, side * 1.06 + dy, 1.285, scale=fig_scale, facing_angle=-pi / 2, standing=True, arms=(4 if idx == 1 else 2))
    carved.chandrashala_arch(7.93, side * 1.06, 2.24, 0.56, 0.30, 0.055, "X", 1.0)
    # Flanking East Wall Basement Rathikas (Niche recessed back wall at x=8.06, y=±2.56, z=0.59..1.52)
    carved.rathika_shrine(8.05, side * 2.56, 0.59, width=0.62, height=0.86, facing_angle=-pi / 2, standing_fig=False, arms=4, with_udgama=True)

# Mandapa Udumbara Threshold & Semicircular Mandaraka Moonstone (x=7.96, y=0.0, z=1.28)
carved.bevel_block(7.95, 0.0, 1.35, 0.18, 1.56, 0.14, 0.015)
carved.kirttimukha_frieze_face(8.03, 0.0, 1.29, width=0.72, height=0.13, facing_angle=-pi / 2)
carved.lathe(8.14, 0.0, 1.28, [(0.48, 0.0), (0.46, 0.045), (0.22, 0.06)], 28, 14, 0.04)

# Flush East Phamsana Front Dormer Chandrashala Medallion (Rev28 Porch tier 02 front at x=11.01, z=4.51)
carved.chandrashala_arch(11.00, 0.08, 4.48, 1.08, 0.72, 0.08, "X", 1.0)
carved.sculpted_deity(11.03, 0.08, 4.54, scale=0.46, facing_angle=-pi / 2, standing=False, arms=4)

# 1C. Gudhamandapa Interior: Nabhi-Chhanda Lotus Dome, Coffered Rosettes & Sanctum Portal Triads (Image 2)
vitana_cx, vitana_cy, vitana_cz = 3.52, 0.0, 5.79
for rad, z_drop, n_petals in [(1.48, 0.0, 28), (1.10, -0.07, 22), (0.74, -0.14, 16), (0.38, -0.20, 12)]:
    carved.lathe(vitana_cx, vitana_cy, vitana_cz + z_drop, [(rad - 0.06, 0.04), (rad, 0.0), (rad + 0.05, 0.05)], 48, n_petals, 0.03)
    for k in range(n_petals):
        ang = 2 * pi * k / n_petals
        carved.ellipsoid(vitana_cx + rad * cos(ang), vitana_cy + rad * sin(ang), vitana_cz + z_drop - 0.025, 0.06, 0.06, 0.032, 10, 6)
carved.lathe(vitana_cx, vitana_cy, vitana_cz - 0.40, [(0.025, 0.0), (0.14, 0.09), (0.23, 0.18), (0.17, 0.26)], 32, 16, 0.06)

# Resolve 'Rear flat coffered ceiling — figures unresolved' (x=0.48..1.86, y=-1.80..1.80, z=5.80)
for cx_r in (0.78, 1.17, 1.56):
    for cy_r in (-1.08, 0.0, 1.08):
        carved.lathe(cx_r, cy_r, 5.775, [(0.04, 0.0), (0.22, 0.02), (0.26, 0.035)], 24, 12, 0.05)

# Sanctum Pancasakha Doorway Standing Guardian Triads + Udumbara Threshold (Image 2: x=-0.75, y=±0.78, z=1.28)
for side in (-1, 1):
    for idx, dy in enumerate((-0.14, 0.0, 0.14)):
        carved.sculpted_deity(-0.74, side * 0.78 + dy, 1.285, scale=(0.80 if idx == 1 else 0.66), facing_angle=-pi / 2, standing=True, arms=4)
    carved.chandrashala_arch(-0.73, side * 0.78, 2.16, 0.46, 0.26, 0.05, "X", 1.0)
carved.bevel_block(-0.72, 0.0, 1.34, 0.16, 1.22, 0.12, 0.014)
carved.kirttimukha_frieze_face(-0.64, 0.0, 1.285, width=0.58, height=0.11, facing_angle=-pi / 2)

# 1D. South Cliffside Elevation: Carved Dividers, Frieze Figures & Exact Niche Deities (Image 3)
# Rev42 south430 & south905 dividers awaiting individual carving
for dx_div in (-5.625, -5.185, -4.745, -4.305):
    carved.kalpalata_scroll_panel(dx_div, -5.972, 3.11, width=0.125, height=0.40, facing_angle=pi, vertical=True)
for dx_div in (5.095, 5.535, 5.975, 6.415):
    carved.kalpalata_scroll_panel(dx_div, -5.692, 3.11, width=0.125, height=0.40, facing_angle=pi, vertical=True)

# Rev44 south573 figure-register UNFINISHED (5 inter-pier bays at z=6.52..6.76, y=-4.65)
for fx_bay in (-2.15, -1.945, -1.74, -1.535, -1.33):
    carved.sculpted_deity(fx_bay, -4.66, 6.52, scale=0.22, facing_angle=pi, standing=False, arms=2)

# Sculpted Deities seated cleanly inside v57's existing Basement & Minor Wall Niche Recesses:
# - South Sanctum Basement Niche v430 -1: Mahavira + 2-armed vina-playing Siddhayika attendant (Encyclopaedia viewer 338!)
carved.sculpted_deity(-4.967, -5.66, 0.22, scale=0.78, facing_angle=pi, standing=False, arms=2)
carved.sculpted_deity(-4.64, -5.68, 0.22, scale=0.44, facing_angle=pi, standing=True, arms=2)
# - South Central Basement Niche v704 -1: 4-armed seated Yakshi Gauri
carved.sculpted_deity(1.219, -5.50, 0.24, scale=0.84, facing_angle=pi, standing=False, arms=4)
# - South East Basement Niche v905 -1: 4-armed seated Vidyadevi Purusadatta
carved.sculpted_deity(5.757, -5.42, 1.06, scale=0.84, facing_angle=pi, standing=False, arms=4)
# - North Basement Niches v704 1 & v905 1 (free-standing East/Central North bays east of Rock33)
carved.sculpted_deity(1.219, 5.50, 1.06, scale=0.82, facing_angle=0.0, standing=False, arms=4)
carved.sculpted_deity(5.757, 5.42, 1.06, scale=0.82, facing_angle=0.0, standing=False, arms=4)
# - Minor Wall Niches 270 -1, 806 -1, 806 1, 573 1
carved.sculpted_deity(-8.58, -4.60, 2.40, scale=1.08, facing_angle=pi, standing=True, arms=4)
carved.sculpted_deity(3.52, -4.60, 2.40, scale=1.08, facing_angle=pi, standing=True, arms=4)
carved.sculpted_deity(3.52, 4.60, 2.40, scale=1.08, facing_angle=0.0, standing=True, arms=4)
carved.sculpted_deity(-1.74, 4.60, 2.40, scale=1.08, facing_angle=0.0, standing=True, arms=8)

# 1E. West Rear Free-Standing Masonry Rathikas (y < -1.25 ONLY, strictly respecting NW Rock33!) & Shikhara Spines (Image 5)
carved.rathika_shrine(-10.44, -3.72, 1.32, width=0.82, height=1.34, facing_angle=pi / 2, standing_fig=True, arms=4, with_udgama=True)
carved.rathika_shrine(-10.45, -1.92, 1.32, width=0.88, height=1.40, facing_angle=pi / 2, standing_fig=True, arms=4, with_udgama=True)

# Shikhara Stacked Keyhole Chandrashala Lata Spines on West (-X), East upper (+X) & North upper (+Y)
# (Note: South face already has v57's 5.18M-tri Rev27 IMG077 individually traced continuous south bhadra!)
tx, ty = -4.94, -0.09
for level in range(9):
    t = level / 8.0
    # Calibrated to Rev25 main shaft (half-width 4.00m at z=8.18 tapering toward amalaka neck at z=14.45)
    z_t = 6.25 + t * 7.70
    if z_t <= 8.18:
        r_face = 4.02
        scale_w = 1.0
    else:
        u = (z_t - 8.18) / (14.45 - 8.18)
        scale_w = 1.0 - 0.56 * (u ** 1.18)
        r_face = 4.00 * scale_w
    arch_w = 1.32 * scale_w
    arch_h = 0.72 * (0.65 + 0.35 * scale_w)
    carved.chandrashala_arch(tx - r_face, ty, z_t, arch_w, arch_h, 0.075, "X", -1.0)
    if level >= 3:
        carved.chandrashala_arch(tx + r_face, ty, z_t, arch_w, arch_h, 0.075, "X", 1.0)
        carved.chandrashala_arch(tx, ty + r_face, z_t, arch_w, arch_h, 0.075, "Y", 1.0)

ob_carved = carved.to_object("Hyperdetail Portals Rathikas Vitana and Shikhara Spines", MAT_CARVED)
print(f"Built sculpted portals/rathikas/vitana/shikhara: {len(ob_carved.data.polygons):,} polys", flush=True)


# ==============================================================================
# 2. BUILD STAGGERED ASHLAR TERRACE FLAGSTONES, RETAINING WALL, VALLEY PARAPET
#    & COURSED GUDHAMANDAPA INTERIOR FLOOR SLABS (Images 1, 2, 3, 4)
# ==============================================================================
terrace = SculptBuilder()
rng = random.Random(202657)

# Dressed stone retaining plinth under the paved pradakshina terrace (-13.8..24.4, -11.4..5.05)
terrace.bevel_block(5.3, -3.15, -1.05, 38.4, 16.6, 2.14, 0.04)

# Exterior staggered rectangular sandstone flagstones (at z=+0.035..0.07m, eliminating coplanar z-fighting!)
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
        # Leave core temple interior plinth & east doorway steps clear
        if -9.9 < x_c < 7.65 and -4.9 < y_c < 4.9:
            continue
        if 7.60 <= x_c <= 9.35 and -0.95 <= y_c <= 0.95:
            continue
        # Leave P1-P4 foot mouldings clean
        if any(abs(x_c - px) < 0.55 and abs(y_c - py) < 0.55 for px, py in [(10.566, -1.31), (10.566, 1.468), (8.58, -1.31), (8.58, 1.468)]):
            continue
        z_jitter = rng.uniform(-0.002, 0.003)
        terrace.bevel_block(x_c, y_c, 0.035 + z_jitter, tile_w - 0.012, tile_d - 0.012, 0.07, 0.008)

# Interior Gudhamandapa Coursed Ashlar Sandstone Floor Slabs (Image 2: z=1.28..1.312)
HALL_PILLAR_CENTERS = [
    (6.773, -1.603), (6.773, 1.716),
    (5.215, -1.603), (5.215, 1.716),
    (1.829, -1.603), (1.829, 1.716),
    (0.565, -1.603), (0.565, 1.716),
]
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
        terrace.bevel_block(xc, yc, 1.292 + rng.uniform(-0.001, 0.002), in_w - 0.010, in_d - 0.010, 0.036, 0.006)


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
            sub.bevel_block(lx, 0.0, zc, (length / n_stones) - 0.014, 0.42, 0.148, 0.012)
    n_cope = max(2, int(length / 0.88))
    for k in range(n_cope):
        lx = (k + 0.5) * (length / n_cope)
        sub.bevel_block(lx, 0.0, 0.14 + courses * 0.155 + 0.055, (length / n_cope) - 0.01, 0.48, 0.105, 0.020)
    builder.add_rotated(sub, x0, y0, 0.0, ang)


build_parapet_run(terrace, -13.8, -11.35, 24.3, -11.35, courses=4)  # South valley parapet (Images 1, 3, 4)
build_parapet_run(terrace, -13.8, 2.4, -13.8, -11.35, courses=4)    # West valley parapet (Images 4, 5)
build_parapet_run(terrace, 24.3, -11.35, 24.3, -4.5, courses=4)     # Southeast terrace corner return

ob_terrace = terrace.to_object("Hyperdetail Staggered Ashlar Terrace and Valley Parapet", MAT_PAVING)
print(f"Built staggered ashlar terrace, hall floor & parapet: {len(ob_terrace.data.polygons):,} polys", flush=True)


# ==============================================================================
# 3. BUILD STRATIFIED VINDHYAN CLIFF CRAGS & HILLSIDE FOLIAGE (Images 1, 3, 4, 5)
# ==============================================================================
cliff = SculptBuilder()
foliage = SculptBuilder()


def add_stratified_boulder(builder, cx, cy, cz, rx, ry, rz, seed):
    rr = random.Random(seed)
    seg, rings = 18, 10
    verts = [(cx, cy, cz + rz)]
    for j in range(1, rings):
        v = j / rings
        b = pi * v
        sb, cb = sin(b), cos(b)
        strata = 1.0 + 0.095 * sin(v * 5.0 * pi)
        for i in range(seg):
            a = 2 * pi * i / seg
            facet = 1.0 + 0.14 * cos(3 * a + seed) + rr.uniform(-0.045, 0.045)
            verts.append((
                cx + rx * sb * cos(a) * strata * facet,
                cy + ry * sb * sin(a) * strata * facet,
                cz + rz * cb + 0.05 * cos(2 * a),
            ))
    bot_idx = len(verts)
    verts.append((cx, cy, cz - rz))
    faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(rings - 2):
        r0 = 1 + j * seg
        r1 = r0 + seg
        for i in range(seg):
            ni = (i + 1) % seg
            faces.append((r0 + i, r1 + i, r1 + ni, r0 + ni))
    last_r = 1 + (rings - 2) * seg
    faces.extend((bot_idx, last_r + (i + 1) % seg, last_r + i) for i in range(seg))
    builder.add(verts, faces)


CLIFF_SPECS = [
    # Steep fractured cliff wall immediately north/right of East Entrance (Image 1!)
    (11.8, 6.8, 1.5, 2.9, 1.9, 1.7, 701),
    (15.0, 7.2, 2.0, 3.3, 2.2, 2.1, 702),
    (18.6, 7.6, 2.4, 3.5, 2.3, 2.2, 713),
    (12.6, 8.9, 4.0, 3.5, 2.4, 2.2, 703),
    (16.4, 9.6, 4.7, 3.8, 2.5, 2.4, 704),
    (20.2, 10.2, 5.2, 4.0, 2.6, 2.5, 714),
    (9.2, 7.6, 2.7, 2.9, 2.0, 2.0, 705),
    (6.0, 8.4, 4.3, 3.5, 2.5, 2.4, 706),
    (2.2, 9.0, 5.0, 3.8, 2.6, 2.5, 707),
    (-2.2, 8.6, 4.8, 3.9, 2.6, 2.6, 708),
    (-6.8, 8.2, 4.4, 3.7, 2.5, 2.4, 709),
    (-11.4, 6.8, 2.5, 3.2, 2.2, 1.9, 710),
    (14.0, 11.4, 6.9, 4.4, 2.9, 2.6, 711),
    (8.5, 11.8, 7.4, 4.5, 3.0, 2.7, 712),
    # West rocky outcrop foreground boulders for View 5 (Image 5!)
    (-16.2, -3.2, -0.4, 2.6, 2.1, 1.1, 715),
    (-18.5, 0.8, -0.2, 2.9, 2.3, 1.2, 716),
    (-15.8, 3.8, 0.6, 2.8, 2.2, 1.4, 717),
]
for spec in CLIFF_SPECS:
    add_stratified_boulder(cliff, *spec)

SHRUB_CLUSTERS = [
    (9.8, 5.8, 2.4, 0.95, 801),
    (13.4, 6.1, 2.9, 0.90, 802),
    (16.2, 7.9, 5.0, 1.15, 803),
    (-12.2, 4.8, 2.4, 1.85, 804),
    (-13.8, 7.6, 4.0, 2.25, 805),
    (18.5, 5.6, 2.1, 1.75, 806),
    (4.5, 7.8, 5.8, 1.45, 807),
    (-11.5, -13.2, 1.2, 2.10, 808),
]
for sx, sy, sz, rad, seed in SHRUB_CLUSTERS:
    rr = random.Random(seed)
    for k in range(9):
        ox = sx + rr.uniform(-rad * 0.68, rad * 0.68)
        oy = sy + rr.uniform(-rad * 0.60, rad * 0.60)
        oz = sz + rr.uniform(-rad * 0.24, rad * 0.52)
        r_sub = rad * rr.uniform(0.32, 0.52)
        foliage.ellipsoid(ox, oy, oz, r_sub, r_sub * 0.92, r_sub * 0.78, 12, 8)

ob_cliff = cliff.to_object("Hyperdetail Stratified Vindhyan Cliff Crags", MAT_CLIFF)
ob_foliage = foliage.to_object("Hyperdetail Sunlit Cliff Shrubs and Canopies", MAT_FOLIAGE)


# ==============================================================================
# 4. EXPORT BINARY MXRW PACKS FOR ZERO-LAG 120 FPS WEBGL2 STREAMING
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
    print(f"EXPORTED_PACK {pack_id}: {info['triangles']:,} tris -> {info['bytes']/1e6:.2f} MB gz", flush=True)
    return info


v57_interior_obs = [
    o for o in scene.objects
    if o.type == "MESH" and not o.hide_render and any(
        k in o.name for k in (
            "Hall and antarala pillar",
            "Mandapa pancasakha",
            "Chakreshvari mandapa lalata-bimba",
            "Sanctum pancasakha",
            "Ambulatory doorway",
            "Perforated stone jali",
            "Interior two registers",
            "Hall central octagonal circular lotus ceiling",
            "Restored front hall quatrefoil ceiling",
            "Rear flat coffered ceiling",
            "Sanctum seated Jina",
            "Standing Jina against south hall wall",
            "Jina lotus halo",
        )
    )
]

v57_crown_obs = [
    o for o in scene.objects
    if o.type == "MESH" and not o.hide_render and any(
        k in o.name for k in (
            "Main carved 24-rib amalaka",
            "Seven bhumi-amalaka",
            "Rev25 bhadra rathika row",
            "lower karna relief",
            "upper karna relief",
            "karna restored crown",
        )
    )
]

v57_south_obs = [
    o for o in scene.objects
    if o.type == "MESH" and not o.hide_render and any(
        k in o.name for k in (
            "South-east goddess with elephant mount",
            "Balcony masks lotus petals",
            "Balcony double shrine register",
            "Basement niche",
            "Minor wall niche",
            "IMG063",
        )
    )
]

v57_lattice_obs = [
    o for o in scene.objects
    if o.type == "MESH" and not o.hide_render and "continuous horseshoe lattice" in o.name
]

manifest_packs = [
    {**export_objects_to_mxrw("hyper-sculpted-portals-vitana", [ob_carved]), "material": "sandstone_lod0", "always_on": True, "title": "Target-Informed Sculpted Portals, Pillar Carvings, Vitana & Shikhara Spines"},
    {**export_objects_to_mxrw("hyper-ashlar-terrace-parapet", [ob_terrace]), "material": "paving_stone", "always_on": True, "title": "Staggered Ashlar Terrace Flagstones, Hall Floor Slabs & Valley Parapet"},
    {**export_objects_to_mxrw("hyper-vindhyan-cliff-boulders", [ob_cliff]), "material": "bedrock", "always_on": True, "title": "Stratified Vindhyan Cliff Crags & Escarpment Boulders"},
    {**export_objects_to_mxrw("hyper-hillside-foliage", [ob_foliage]), "material": "leaf", "always_on": True, "title": "Sunlit Cliff-Crevice Shrubs & Canopy Clusters"},
    {**export_objects_to_mxrw("v57-lossless-amalaka-crown", v57_crown_obs), "material": "sandstone_lod0", "always_on": True, "title": "100% Unreduced v57 24-Rib Maha-Amalaka, Kalasha, Bhumi-Amalakas & Karna Reliefs"},
    {**export_objects_to_mxrw("v57-lossless-south-balconies-crests", v57_south_obs), "material": "sandstone_lod0", "always_on": True, "title": "100% Unreduced v57 South Balconies, Niche Pediments & Elephant-Mount Goddess"},
    {**export_objects_to_mxrw("v57-lossless-shikhara-lattice", v57_lattice_obs), "material": "sandstone_lod0", "always_on": True, "title": "100% Unreduced v57 4-Face Shikhara Horseshoe Chandrashala Jala Lattice"},
    {**export_objects_to_mxrw("v57-lossless-interior-hall-sanctum", v57_interior_obs), "material": "sandstone_lod0", "always_on": False, "interior_auto": True, "title": "100% Unreduced v57 Interior 8 Floral Pillars, Pancasakha Doorways, Ceilings & Jinas"},
]

(OUT_ASSETS / "hyperdetail-packs.json").write_text(json.dumps({"packs": manifest_packs}, indent=2), encoding="utf8")


# ==============================================================================
# 5. RENDER 5 NVIDIA RTX 3050 OPTIX DAYLIGHT PLATES MATCHING THE 5 TARGET VIEWS
# ==============================================================================
# Add distant Malwa agricultural valley floor & flat-topped Vindhyan plateau ridge (in-memory only for Cycles!)
horizon = SculptBuilder()
horizon.lathe(0.0, -25.0, -24.0, [(25.0, 0.0), (240.0, -2.0), (240.0, -6.0)], 48)
# Distant flat-topped Vindhyan plateau escarpment across East/South/West horizon (Images 1, 4, 5!)
for k in range(28):
    ang = -pi * 0.95 + (pi * 1.90) * (k / 27.0)  # spans West (-pi), South (-pi/2), East (0)
    if 0.28 < ang < 2.65:
        continue  # skip North hillside
    rx_h = 195.0 * cos(ang)
    ry_h = 195.0 * sin(ang)
    horizon.bevel_block(rx_h, ry_h, -4.5, 44.0, 38.0, 26.0, 4.5)
ob_horizon = horizon.to_object("Distant Malwa Valley and Vindhyan Plateau Horizon", MAT_VALLEY)

# Ensure OptiX BVH fits comfortably inside RTX 3050 Laptop GPU's 4,096 MiB VRAM:
# Convert identical-vertex-count Rev34 repeated roof flowers/lozenges to share mesh datablocks in memory!
proto_by_sig = {}
instanced_relinked = 0
for ob in scene.objects:
    if ob.type == "MESH" and not ob.hide_render and ("flower" in ob.name or "lozenge" in ob.name):
        sig = (len(ob.data.vertices), len(ob.data.polygons))
        if sig in proto_by_sig:
            ob.data = proto_by_sig[sig]
            instanced_relinked += 1
        else:
            proto_by_sig[sig] = ob.data

unique_polys = sum(len(m.polygons) for m in {o.data for o in scene.objects if o.type == "MESH" and not o.hide_render})
print(f"OptiX BVH prep: relinked {instanced_relinked} roof instances -> {unique_polys:,} unique mesh polys in VRAM", flush=True)

# If unique polys still exceed 22M (e.g., dense woodland trees), keep 3 hero trees & hide distant duplicate 1.3M-tri trees
if unique_polys > 22_000_000:
    for ob in scene.objects:
        if ob.type == "MESH" and not ob.hide_render and "Full branched woodland tree 0" in ob.name:
            if not any(tag in ob.name for tag in ("00", "01", "02")):
                ob.hide_render = True
    unique_polys = sum(len(m.polygons) for m in {o.data for o in scene.objects if o.type == "MESH" and not o.hide_render})
    print(f"Trimmed distant heavy trees -> {unique_polys:,} unique mesh polys in VRAM", flush=True)

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
active_gpus = []
for dev in prefs.devices:
    dev.use = dev.type == "OPTIX"
    if dev.use:
        active_gpus.append(f"{dev.name} ({dev.type})")

scene.cycles.device = "GPU"
scene.cycles.samples = 32
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.022
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512
scene.render.use_persistent_data = False
scene.view_settings.view_transform = "AgX"

# Crisp Sunlit Indian Azure Sky (Blender 5.2 MULTIPLE_SCATTERING) + Key Directional Sun
world = bpy.data.worlds.new("HyperRealMalwaSky")
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = next(n for n in wn if n.type == "BACKGROUND")
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in [e.identifier for e in sky.bl_rna.properties["sky_type"].enum_items] else "HOSEK_WILKIE"
if hasattr(sky, "sun_disc"):
    sky.sun_disc = False
if hasattr(sky, "sun_elevation"):
    sky.sun_elevation = 0.68
if hasattr(sky, "sun_rotation"):
    sky.sun_rotation = -0.85
bg.inputs["Strength"].default_value = 0.45
wl.new(sky.outputs["Color"], bg.inputs["Color"])
scene.world = world

# Warm sunlit sandstone bounce illumination inside Gudhamandapa & Garbhagriha (for View 2!)
for ix, iz, power, sz in [(6.8, 3.4, 240.0, 2.4), (3.6, 3.6, 195.0, 2.6), (0.8, 3.4, 165.0, 2.2), (-4.6, 3.1, 115.0, 1.8)]:
    ldata = bpy.data.lights.new(f"Bounce_{ix}", type="AREA")
    ldata.energy = power
    ldata.size = sz
    ldata.color = (1.0, 0.89, 0.74)
    lob = bpy.data.objects.new(f"Bounce_{ix}", ldata)
    TARGET_COL.objects.link(lob)
    lob.location = (ix, 0.0, iz)

cam_data = bpy.data.cameras.new("TargetMatchCam")
cam_ob = bpy.data.objects.new("TargetMatchCam", cam_data)
TARGET_COL.objects.link(cam_ob)
scene.camera = cam_ob

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"

TARGET_VIEWS = [
    ("rtx-target1-east-front", (23.2, -0.35, 3.35), (2.0, 0.25, 5.45), 32.0),
    ("rtx-target2-interior-hall", (6.12, 0.05, 2.62), (-4.5, 0.05, 2.72), 19.5),
    ("rtx-target3-south-elevation", (0.4, -23.2, 4.55), (0.4, 0.0, 5.75), 35.0),
    ("rtx-target4-southeast-aerial", (22.0, -22.5, 20.8), (-0.2, -0.8, 4.2), 35.0),
    ("rtx-target5-west-rear", (-24.2, -1.35, 5.25), (-4.8, -0.5, 6.65), 38.0),
]

rendered_views = []
for slug, cpos, ctgt, lens_mm in TARGET_VIEWS:
    t_v = time.time()
    cam_data.lens = lens_mm
    cam_ob.location = Vector(cpos)
    cam_ob.rotation_euler = (Vector(ctgt) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    out_png = OUT_GPU / f"{slug}.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    rendered_views.append({
        "id": slug,
        "url": f"/assets/gpu-renders/{slug}.png",
        "gpu": active_gpus,
        "seconds": round(time.time() - t_v, 2),
    })
    print(f"OPTIX_VIEW_DONE {slug} in {time.time() - t_v:.2f}s", flush=True)

# Verify canonical v57 master SHA256 is 100% untouched!
post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"

summary = {
    "master_sha256_verified": post_hash,
    "gpu_devices": active_gpus,
    "unique_bvh_polygons": unique_polys,
    "relinked_roof_instances": instanced_relinked,
    "packs": manifest_packs,
    "optix_views": rendered_views,
    "total_seconds": round(time.time() - START, 2),
}
(OUT_ASSETS / "hyperdetail-build-report.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
print("HYPERDETAIL_BUILD_COMPLETE", json.dumps({"views": len(rendered_views), "seconds": summary["total_seconds"]}), flush=True)
