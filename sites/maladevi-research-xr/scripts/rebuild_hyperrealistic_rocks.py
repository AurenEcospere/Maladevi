"""
Build genuinely high-resolution, individually sculpted & height-displaced Vindhyan sandstone
cliff escarpments, stratified rock ledges, fractured monoliths, and talus boulders for the
Maladevi Temple WebXR viewer.

Strict provenance & master safety:
- Opens canonical v57 Blender master READ-ONLY; NEVER saves or modifies v57.
- Subdivides & height-displaces v57's 40 exterior cliff-bed / NW natural ledge meshes using
  the 16-bit CC0 Poly Haven rock_face_disp_8k heightfield (surface finish only, not a site scan)
  plus horizontal Vindhyan sedimentary bedding & Voronoi fracture cleavage.
- Adds 130+ individually sculpted multi-scale high-resolution boulders & upper-escarpment cliff
  monoliths seated onto v57's terrain surface, strictly preserving temple exterior/interior
  clearance and courtyard terrace floor clearance.
- Exports hyper-vindhyan-cliff-boulders.mxr.gz (~650k-900k crisp triangles) and updates
  hyperdetail-packs.json without modifying any other pack.
"""
import gzip
import hashlib
import json
import math
import struct
import time
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

t_start = time.time()
REPO = Path(__file__).resolve().parents[3]
V57_BLEND = REPO / "output" / "blender-reconstruction" / "Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
DISP_PATH = REPO / "output" / "blender-reconstruction" / "assets" / "materials" / "rock_face_disp_8k.png"
OUT_ASSETS = REPO / "sites" / "maladevi-research-xr" / "public" / "assets"
EXPECTED_V57_SHA = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"

print("Loading 16-bit 8K rock_face_disp heightmap via Blender image loader...", flush=True)
# Load rock_face_disp_8k.png (downsample to 1024x1024 float32 for instant vectorized triplanar lookup)
img = bpy.data.images.load(str(DISP_PATH), check_existing=False)
img.scale(1024, 1024)
pix = np.empty(1024 * 1024 * 4, dtype=np.float32)
img.pixels.foreach_get(pix)
H_MAP = pix[0::4].reshape((1024, 1024))
H_MAP = H_MAP - float(H_MAP.mean())  # Zero-centered [-0.5, +0.5]
bpy.data.images.remove(img)
print(f"Heightmap ready: shape={H_MAP.shape}, range=[{H_MAP.min():.3f}, {H_MAP.max():.3f}]", flush=True)


def sample_hmap_bilinear(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    n = H_MAP.shape[0]
    uu = np.mod(u, 1.0) * n
    vv = np.mod(v, 1.0) * n
    x0 = np.floor(uu).astype(np.int32) % n
    y0 = np.floor(vv).astype(np.int32) % n
    x1 = (x0 + 1) % n
    y1 = (y0 + 1) % n
    fx = uu - np.floor(uu)
    fy = vv - np.floor(vv)
    h00 = H_MAP[y0, x0]
    h10 = H_MAP[y0, x1]
    h01 = H_MAP[y1, x0]
    h11 = H_MAP[y1, x1]
    return (h00 * (1.0 - fx) + h10 * fx) * (1.0 - fy) + (h01 * (1.0 - fx) + h11 * fx) * fy


def triplanar_rock_disp(pts: np.ndarray, nrm: np.ndarray, scale: float) -> np.ndarray:
    bw = np.power(np.abs(nrm), 3.0)
    bw /= np.maximum(1e-6, bw.sum(axis=1, keepdims=True))
    hx = sample_hmap_bilinear(pts[:, 1] * scale, pts[:, 2] * scale)
    hy = sample_hmap_bilinear(pts[:, 0] * scale, pts[:, 2] * scale)
    hz = sample_hmap_bilinear(pts[:, 0] * scale, pts[:, 1] * scale)
    return hx * bw[:, 0] + hy * bw[:, 1] + hz * bw[:, 2]


def compute_vertex_normals(verts: np.ndarray, tris: np.ndarray) -> np.ndarray:
    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    vn = np.zeros_like(verts, dtype=np.float32)
    np.add.at(vn, tris[:, 0], fn)
    np.add.at(vn, tris[:, 1], fn)
    np.add.at(vn, tris[:, 2], fn)
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    bad = ln[:, 0] < 1e-10
    vn[~bad] /= ln[~bad]
    vn[bad] = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    return vn


def temple_clearance_mask(pts: np.ndarray) -> np.ndarray:
    """Returns factor in [0, 1]: 0 inside temple footprint or terrace floor, 1 safely outside."""
    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
    # Temple structural bounding envelope (Blender space: +X East, +Y North, +Z Up)
    dx_t = np.maximum(0.0, np.maximum(-10.85 - x, x - 11.45))
    dy_t = np.maximum(0.0, np.maximum(-6.25 - y, y - 4.75))
    dz_t = np.maximum(0.0, np.maximum(-0.15 - z, z - 16.2))
    dist_t = np.sqrt(dx_t * dx_t + dy_t * dy_t + dz_t * dz_t)

    # Courtyard paving envelope (protect paved terrace x in [-13.7, 24.1], y in [-11.2, 4.75], z > -0.05)
    dx_c = np.maximum(0.0, np.maximum(-13.7 - x, x - 24.1))
    dy_c = np.maximum(0.0, np.maximum(-11.2 - y, y - 4.75))
    dz_c = np.maximum(0.0, -0.05 - z)
    dist_c = np.sqrt(dx_c * dx_c + dy_c * dy_c + dz_c * dz_c)

    d = np.minimum(dist_t, dist_c)
    return np.clip((d - 0.08) / 0.55, 0.0, 1.0)


def apply_geological_rock_relief(
    verts: np.ndarray,
    tris: np.ndarray,
    seed: int,
    macro_amp: float = 0.25,
    micro_amp: float = 0.095,
    strata_amp: float = 0.165,
    crack_depth: float = 0.135,
    respect_clearance: bool = True,
) -> np.ndarray:
    """Displaces any rock mesh with sedimentary strata, sharp Voronoi fracture cracks, and 8K rock heightmap."""
    rng = np.random.default_rng(seed)
    nrm = compute_vertex_normals(verts, tris)
    v = verts.copy()

    clearance = temple_clearance_mask(v) if respect_clearance else np.ones(len(v), dtype=np.float32)

    # 1. Horizontal Vindhyan sedimentary bedding strata (step-quantized shelves + dark horizontal undercuts)
    z_warp = 0.16 * np.sin(v[:, 0] * 0.42 + seed * 0.7) + 0.14 * np.cos(v[:, 1] * 0.37 - seed * 0.4)
    z_bed = (v[:, 2] + z_warp) * 2.15  # ~0.46m natural sandstone bed thickness
    bed_phase = z_bed - np.floor(z_bed)
    # Sharp bedding notch near phase=0, flat projecting ledge from 0.15..0.85
    bed_notch = np.exp(-np.power((bed_phase - 0.08) / 0.09, 2.0))
    bed_shelf = np.sin(bed_phase * math.pi) * 0.55 - bed_notch * 1.15
    # Stronger strata carving on vertical/steep cliff faces (less on flat horizontal tops)
    steepness = np.clip(1.0 - np.abs(nrm[:, 2]) * 0.78, 0.22, 1.0)
    disp = bed_shelf * strata_amp * steepness

    # 2. Physical 3D Voronoi fracture cracks & sub-block cleavage offsets
    vmin = v.min(axis=0)
    vmax = v.max(axis=0)
    span = np.maximum(0.8, vmax - vmin)
    n_cells = int(np.clip(np.prod(np.cbrt(span)) * 2.2, 10, 22))
    # Slightly anisotropic cell coords (wider horizontally, tighter vertically for sedimentary blocks)
    cells = rng.uniform(vmin - 0.15 * span, vmax + 0.15 * span, size=(n_cells, 3)).astype(np.float32)
    cell_shift = rng.uniform(-0.045, 0.045, size=n_cells).astype(np.float32)

    # Vectorized chunked nearest-2 Voronoi distances
    d1 = np.full(len(v), 1e9, dtype=np.float32)
    d2 = np.full(len(v), 1e9, dtype=np.float32)
    idx1 = np.zeros(len(v), dtype=np.int32)
    w_scale = np.array([0.82, 0.82, 1.35], dtype=np.float32)
    for ci in range(n_cells):
        diff = (v - cells[ci]) * w_scale
        dist = np.sqrt((diff * diff).sum(axis=1))
        m1 = dist < d1
        m2 = (~m1) & (dist < d2)
        d2[m1] = d1[m1]
        d1[m1] = dist[m1]
        idx1[m1] = ci
        d2[m2] = dist[m2]

    edge_dist = d2 - d1
    # Sharp V-groove fracture along cell joints!
    crack_w = max(0.06, min(0.18, float(span.mean()) * 0.045))
    crack_mask = np.clip(1.0 - edge_dist / crack_w, 0.0, 1.0)
    crack_groove = -(crack_mask * crack_mask) * crack_depth
    block_step = cell_shift[idx1] * (1.0 - crack_mask * 0.6)
    disp += crack_groove + block_step

    # 3. Real 16-bit photogrammetry rock_face_disp triplanar heightfield at TWO non-repeating scales
    h_macro = triplanar_rock_disp(v + np.array([seed * 0.37, seed * 0.19, 0.0], dtype=np.float32), nrm, 0.28)
    h_micro = triplanar_rock_disp(v + np.array([-seed * 0.23, seed * 0.41, seed * 0.11], dtype=np.float32), nrm, 0.92)
    disp += h_macro * macro_amp + h_micro * micro_amp

    v += nrm * (disp * clearance)[:, None]
    return v


# Cache base unit icosphere meshes at subdiv 3 and 4 for fast vectorized boulder sculpting
_ICO_CACHE = {}


def get_unit_icosphere(subdiv: int):
    if subdiv in _ICO_CACHE:
        return _ICO_CACHE[subdiv]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    verts = np.array([v.co[:] for v in bm.verts], dtype=np.float32)
    tris = np.array([[v.index for v in f.verts] for f in bm.faces], dtype=np.int32)
    bm.free()
    _ICO_CACHE[subdiv] = (verts, tris)
    return verts, tris


def sculpt_vindhyan_boulder(
    cx: float,
    cy: float,
    cz: float,
    rx: float,
    ry: float,
    rz: float,
    yaw: float,
    pitch: float,
    roll: float,
    seed: int,
    subdiv: int = 4,
    tabular: float = 0.72,
):
    """Sculpts one unique high-res fractured Vindhyan sandstone boulder/monolith."""
    base_v, base_t = get_unit_icosphere(subdiv)
    rng = np.random.default_rng(seed)
    p = base_v.copy()

    # Stage A: Sedimentary cleavage-plane sculpting (soft-min planar facets -> angular stratified boulder!)
    planes = [
        # Top & bottom natural horizontal bedding planes
        (np.array([rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), 1.0], dtype=np.float32), rng.uniform(0.58, 0.76) * tabular + (1.0 - tabular) * 0.92),
        (np.array([rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.10), -1.0], dtype=np.float32), rng.uniform(0.68, 0.85)),
    ]
    # 5-7 vertical & angled joint cleavage planes around circumference
    n_side = int(rng.integers(5, 8))
    ang_base = rng.uniform(0, 2 * math.pi)
    for k in range(n_side):
        a = ang_base + (2 * math.pi * k / n_side) + rng.uniform(-0.28, 0.28)
        tilt = rng.uniform(-0.34, 0.42)
        nvec = np.array([math.cos(a), math.sin(a), tilt], dtype=np.float32)
        nvec /= np.linalg.norm(nvec)
        dcut = rng.uniform(0.66, 0.90)
        planes.append((nvec, dcut))

    # Diagonal chipped spall bevels along upper rim
    for k in range(3):
        a = rng.uniform(0, 2 * math.pi)
        nvec = np.array([math.cos(a) * 0.65, math.sin(a) * 0.65, 0.76], dtype=np.float32)
        nvec /= np.linalg.norm(nvec)
        planes.append((nvec, rng.uniform(0.72, 0.88)))

    for nvec, dcut in planes:
        proj = p @ nvec
        excess = proj - dcut
        # Sharp crisp sedimentary cleavage planes (matching Image #1 jagged Vindhyan ledges!)
        k_soft = 0.032
        push = 0.5 * (excess + np.sqrt(excess * excess + k_soft * k_soft))
        p -= push[:, None] * nvec[None, :] * 0.96

    # Asymmetric natural boulder skew & subtle terraced shoulder
    p[:, 0] *= rx
    p[:, 1] *= ry
    p[:, 2] *= rz
    p[:, 0] += p[:, 2] * rng.uniform(-0.14, 0.14)
    p[:, 1] += p[:, 2] * rng.uniform(-0.14, 0.14)

    # Rotate into world orientation
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp_, sp_ = math.cos(pitch), math.sin(pitch)
    cr_, sr_ = math.cos(roll), math.sin(roll)
    Rz = np.array([[cy_, -sy_, 0], [sy_, cy_, 0], [0, 0, 1]], dtype=np.float32)
    Ry = np.array([[cp_, 0, sp_], [0, 1, 0], [-sp_, 0, cp_]], dtype=np.float32)
    Rx = np.array([[1, 0, 0], [0, cr_, -sr_], [0, sr_, cr_]], dtype=np.float32)
    R = Rz @ Ry @ Rx
    v_world = p @ R.T + np.array([cx, cy, cz], dtype=np.float32)

    # Stage B + C + D: Sedimentary strata, Voronoi fracture cracks, and real 8K rock displacement
    scale_avg = (rx + ry + rz) / 3.0
    v_final = apply_geological_rock_relief(
        v_world,
        base_t,
        seed=seed + 1000,
        macro_amp=min(0.28, scale_avg * 0.14),
        micro_amp=min(0.10, scale_avg * 0.055),
        strata_amp=min(0.16, scale_avg * 0.085),
        crack_depth=min(0.13, scale_avg * 0.07),
        respect_clearance=True,
    )
    n_final = compute_vertex_normals(v_final, base_t)
    return v_final, n_final, base_t


# ==============================================================================
# 1. OPEN CANONICAL v57 MASTER READ-ONLY & EXTRACT TERRAIN BVH + 40 CLIFF BEDS
# ==============================================================================
print("Opening canonical v57 master READ-ONLY...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
deps = bpy.context.evaluated_depsgraph_get()

# Build BVH of v57 Continuous multiscale terrain surface so every placed boulder embeds naturally!
terrain_ob = bpy.data.objects.get("Continuous multiscale terrain surface")
terrain_bvh = None
if terrain_ob:
    eo = terrain_ob.evaluated_get(deps)
    me = eo.to_mesh()
    me.transform(terrain_ob.matrix_world)
    bm_t = bmesh.new()
    bm_t.from_mesh(me)
    terrain_bvh = BVHTree.FromBMesh(bm_t)
    bm_t.free()
    eo.to_mesh_clear()
    print("Built v57 terrain BVH for exact ground-hugging boulder placement.", flush=True)


def terrain_z(x: float, y: float, fallback: float = 0.0) -> float:
    if terrain_bvh is None:
        return fallback
    hit, _, _, _ = terrain_bvh.ray_cast(Vector((x, y, 45.0)), Vector((0.0, 0.0, -1.0)), 90.0)
    return float(hit.z) if hit is not None else fallback


all_pairs = []


def append_mesh_gl(verts_bl: np.ndarray, nrm_bl: np.ndarray, tris: np.ndarray):
    # Convert Blender (+X East, +Y North, +Z Up) -> Three.js WebGL (+X East, +Y Up, +Z South)
    w_gl = np.empty_like(verts_bl, dtype=np.float32)
    w_gl[:, 0] = verts_bl[:, 0]
    w_gl[:, 1] = verts_bl[:, 2]
    w_gl[:, 2] = -verts_bl[:, 1]

    n_gl = np.empty_like(nrm_bl, dtype=np.float32)
    n_gl[:, 0] = nrm_bl[:, 0]
    n_gl[:, 1] = nrm_bl[:, 2]
    n_gl[:, 2] = -nrm_bl[:, 1]

    # Validate finite non-degenerate normals & positive area triangles
    v0 = w_gl[tris[:, 0]]
    v1 = w_gl[tris[:, 1]]
    v2 = w_gl[tris[:, 2]]
    area2 = np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1)
    keep = area2 > 1e-8
    tris = tris[keep]
    if len(tris) == 0:
        return

    # Align triangle winding to vertex normal
    v0 = w_gl[tris[:, 0]]
    v1 = w_gl[tris[:, 1]]
    v2 = w_gl[tris[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    dot = (fn * n_gl[tris[:, 0]]).sum(axis=1)
    flip = dot < 0
    if np.any(flip):
        tris = tris.copy()
        tris[flip, 1], tris[flip, 2] = tris[flip, 2], tris[flip, 1]

    flat_idx = tris.ravel()
    pair = np.concatenate((w_gl[flat_idx], n_gl[flat_idx]), axis=1).astype("<f4", copy=False)
    all_pairs.append(pair)


# Subdivide & height-displace all 40 existing v57 exterior cliff beds & NW natural ledges!
cliff_obs = [
    ob
    for ob in bpy.data.objects
    if ob.type == "MESH"
    and (
        ob.name.startswith("Site cliff bed ")
        or ob.name.startswith("Northwest integrated natural ledge ")
    )
]
print(f"Enhancing {len(cliff_obs)} canonical v57 exterior cliff beds & NW ledges with 8K displacement & strata...", flush=True)

v57_cliff_tris = 0
for idx, ob in enumerate(cliff_obs):
    eo = ob.evaluated_get(deps)
    me = eo.to_mesh()
    me.transform(ob.matrix_world)
    bm = bmesh.new()
    bm.from_mesh(me)
    eo.to_mesh_clear()

    # Subdivide coarse edges (>0.45m) so displacement captures crisp stratified ledges & cracks!
    long_edges = [e for e in bm.edges if e.calc_length() > 0.42]
    if long_edges:
        bmesh.ops.subdivide_edges(bm, edges=long_edges, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    verts = np.array([v.co[:] for v in bm.verts], dtype=np.float32)
    tris = np.array([[v.index for v in f.verts] for f in bm.faces], dtype=np.int32)
    bm.free()

    verts_disp = apply_geological_rock_relief(
        verts,
        tris,
        seed=4000 + idx * 17,
        macro_amp=0.18,
        micro_amp=0.075,
        strata_amp=0.11,
        crack_depth=0.085,
        respect_clearance=True,
    )
    nrm_disp = compute_vertex_normals(verts_disp, tris)
    append_mesh_gl(verts_disp, nrm_disp, tris)
    v57_cliff_tris += len(tris)

print(f"Enhanced v57 cliff beds total: {v57_cliff_tris:,} triangles.", flush=True)


# ==============================================================================
# 2. SCULPT 145+ MULTI-SCALE VINDHYAN CLIFF MONOLITHS, LEDGES & TALUS BOULDERS
# ==============================================================================
# (Matches Target 1 right-side stratified cliff climbing the hill, Target 3/4 rocky plateau, Target 5 west foreground)
boulder_specs = []
rng_layout = np.random.default_rng(20261122)

# A. RIGHT-SIDE FOREGROUND & MID-HEIGHT CLIFF ESCARPMENT (East Front Target 1 — replaces the old 60-tri cakes!)
# Climbing from terrace north edge (y=5.4..11.0, z=0.4..5.5) along x=8..25
for tier_idx, (y_base, z_off, x_vals, r_base) in enumerate([
    (5.8, 0.9, [8.6, 10.9, 13.4, 15.8, 18.4, 21.1, 23.8], (1.75, 1.35, 1.05)),
    (7.6, 2.2, [7.2, 9.8, 12.4, 15.1, 17.8, 20.6, 23.4, 26.0], (2.05, 1.55, 1.25)),
    (9.7, 3.6, [5.4, 8.4, 11.4, 14.3, 17.2, 20.2, 23.2, 26.2], (2.25, 1.70, 1.38)),
]):
    for k, x in enumerate(x_vals):
        y = y_base + float(rng_layout.uniform(-0.45, 0.45))
        tz = terrain_z(x, y, z_off)
        z = max(z_off, tz - 0.15) + float(rng_layout.uniform(-0.25, 0.35))
        rx = r_base[0] * float(rng_layout.uniform(0.84, 1.18))
        ry = r_base[1] * float(rng_layout.uniform(0.84, 1.18))
        rz = r_base[2] * float(rng_layout.uniform(0.82, 1.16))
        boulder_specs.append((x, y, z, rx, ry, rz, float(rng_layout.uniform(-0.35, 0.35)), float(rng_layout.uniform(-0.10, 0.10)), float(rng_layout.uniform(-0.10, 0.10)), 100 + tier_idx * 40 + k, 4, 0.80))

# B. UPPER NORTH-EAST & NORTH MOUNTAIN CLIFF MASSIF (Fills the smooth tan hillside slope on right of East Front!)
# Climbing steeply from y=11.8..21.5, z=5.0..11.2, spanning x=-16..+28
for tier_idx, (y_base, x_min, x_max, step, r_base) in enumerate([
    (12.2, -15.0, 27.0, 3.4, (2.35, 1.85, 1.45)),
    (15.2, -16.0, 28.0, 3.6, (2.60, 2.05, 1.65)),
    (18.6, -15.0, 27.0, 4.0, (2.85, 2.25, 1.80)),
]):
    xs = np.arange(x_min, x_max + 0.1, step)
    for k, x in enumerate(xs):
        xx = float(x + rng_layout.uniform(-0.7, 0.7))
        yy = float(y_base + rng_layout.uniform(-0.85, 0.85))
        tz = terrain_z(xx, yy, 5.2 + tier_idx * 1.9)
        rx = r_base[0] * float(rng_layout.uniform(0.82, 1.22))
        ry = r_base[1] * float(rng_layout.uniform(0.82, 1.22))
        rz = r_base[2] * float(rng_layout.uniform(0.78, 1.18))
        zz = tz - rz * 0.35 + float(rng_layout.uniform(-0.18, 0.08))
        boulder_specs.append((xx, yy, zz, rx, ry, rz, float(rng_layout.uniform(-0.5, 0.5)), float(rng_layout.uniform(-0.12, 0.12)), float(rng_layout.uniform(-0.12, 0.12)), 300 + tier_idx * 50 + k, 4 if xx > -4.0 else 3, 0.78))

# C. WEST REAR & SOUTH-WEST PLATEAU BOULDERS (Target 3 left edge, Target 4 aerial left, Target 5 west foreground!)
west_coords = [
    (-15.5, 6.2, 2.1), (-18.4, 7.6, 2.4), (-21.8, 5.2, 2.3),
    (-15.8, 2.6, 1.8), (-18.6, 1.2, 2.1), (-21.5, -0.8, 2.2),
    (-16.2, -2.8, 1.9), (-19.2, -4.6, 2.2), (-22.4, -5.8, 2.4),
    (-16.4, -7.2, 2.0), (-19.6, -9.2, 2.3), (-15.8, -10.8, 1.8),
    (-11.5, -13.4, 1.9), (-6.8, -14.2, 2.1), (-1.8, -14.6, 2.0),
    (3.8, -14.5, 2.0), (9.4, -14.2, 2.1), (15.2, -13.8, 2.0),
    (20.6, -13.4, 1.9), (26.2, -8.5, 2.0), (27.0, -3.2, 2.1),
    (26.6, 1.8, 2.0), (26.0, 5.8, 2.2),
]
for k, (x, y, r0) in enumerate(west_coords):
    tz = terrain_z(x, y, -0.4)
    rx = r0 * float(rng_layout.uniform(0.85, 1.25))
    ry = r0 * float(rng_layout.uniform(0.75, 1.15))
    rz = r0 * float(rng_layout.uniform(0.45, 0.78))
    zz = tz + rz * 0.25
    boulder_specs.append((x, y, zz, rx, ry, rz, float(rng_layout.uniform(0, 2 * math.pi)), float(rng_layout.uniform(-0.12, 0.12)), float(rng_layout.uniform(-0.12, 0.12)), 600 + k, 3, 0.72))

# D. SMALLER FRACTURED TALUS / SCREE ROCKS NESTLED ALONG CLIFF BASE & CREVICES (breaks up straight base edges!)
for k in range(42):
    x = float(rng_layout.uniform(-14.5, 24.5))
    y = float(rng_layout.uniform(5.25, 14.5))
    tz = terrain_z(x, y, 0.3)
    # Keep clear of temple walls & paved terrace
    if y < 5.45 and -13.5 < x < 23.5:
        y = 5.45 + float(rng_layout.uniform(0.0, 1.2))
        tz = terrain_z(x, y, 0.4)
    rx = float(rng_layout.uniform(0.45, 1.15))
    ry = float(rng_layout.uniform(0.40, 0.95))
    rz = float(rng_layout.uniform(0.32, 0.75))
    zz = max(0.05, tz - rz * 0.32)
    boulder_specs.append((x, y, zz, rx, ry, rz, float(rng_layout.uniform(0, 2 * math.pi)), float(rng_layout.uniform(-0.22, 0.22)), float(rng_layout.uniform(-0.22, 0.22)), 900 + k, 3, 0.65))

print(f"Sculpting {len(boulder_specs)} individually fractured high-res Vindhyan boulders & cliff monoliths...", flush=True)
sculpted_tris = 0
for spec in boulder_specs:
    v_b, n_b, t_b = sculpt_vindhyan_boulder(*spec)
    append_mesh_gl(v_b, n_b, t_b)
    sculpted_tris += len(t_b)

print(f"Sculpted boulders total: {sculpted_tris:,} triangles.", flush=True)

# ==============================================================================
# 3. DEDUPLICATE & EXPORT hyper-vindhyan-cliff-boulders.mxr.gz
# ==============================================================================
all_cat = np.concatenate(all_pairs, axis=0)
total_tris = len(all_cat) // 3
print(f"Deduplicating {total_tris:,} rock triangles...", flush=True)
# Quantize slightly at 0.5mm for tight vertex sharing without losing any visible rock sharpness
q_keys = np.round(all_cat[:, :3] * 2000.0).astype(np.int32)
q_nor = np.round(all_cat[:, 3:] * 200.0).astype(np.int16)
key_view = np.ascontiguousarray(np.concatenate([q_keys.view(np.uint8), q_nor.view(np.uint8)], axis=1))
void_view = key_view.view(np.dtype((np.void, key_view.shape[1]))).ravel()
_, first_idx, inv_idx = np.unique(void_view, return_index=True, return_inverse=True)

pos_out = np.ascontiguousarray(all_cat[first_idx, :3], dtype="<f4")
nor_out = np.ascontiguousarray(all_cat[first_idx, 3:], dtype="<f4")
idx_out = np.ascontiguousarray(inv_idx, dtype="<u4")

raw = b"MXRW" + struct.pack("<II", len(pos_out), len(idx_out)) + pos_out.tobytes() + nor_out.tobytes() + idx_out.tobytes()
packed = gzip.compress(raw, compresslevel=6, mtime=0)
rel_file = "lod0/heroes/hyper-vindhyan-cliff-boulders.mxr.gz"
(OUT_ASSETS / rel_file).write_bytes(packed)

# Also write standalone Master GLB for Deliverable #1 & Cycles OptiX rendering
arch_dir = REPO / "output/master-reconstruction/architecture"
arch_dir.mkdir(parents=True, exist_ok=True)
p_bytes, n_bytes, i_bytes = pos_out.tobytes(), nor_out.tobytes(), idx_out.tobytes()
bin_blob = p_bytes + n_bytes + i_bytes
bin_blob += b"\x00" * ((4 - (len(bin_blob) % 4)) % 4)
gltf = {
    "asset": {"version": "2.0", "generator": "Maladevi Master Vindhyan Cliff Builder"},
    "scene": 0, "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": "Master_Vindhyan_Cliff_Escarpment_Rocks"}],
    "materials": [{"name": "Vindhyan_Cliff_Bedrock", "pbrMetallicRoughness": {"baseColorFactor": [0.54, 0.44, 0.35, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.93}}],
    "meshes": [{"name": "Master_Vindhyan_Cliff_Escarpment_Rocks", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
    "buffers": [{"byteLength": len(bin_blob)}],
    "bufferViews": [
        {"buffer": 0, "byteOffset": 0, "byteLength": len(p_bytes), "target": 34962},
        {"buffer": 0, "byteOffset": len(p_bytes), "byteLength": len(n_bytes), "target": 34962},
        {"buffer": 0, "byteOffset": len(p_bytes) + len(n_bytes), "byteLength": len(i_bytes), "target": 34963},
    ],
    "accessors": [
        {"bufferView": 0, "componentType": 5126, "count": len(pos_out), "type": "VEC3", "min": pos_out.min(axis=0).tolist(), "max": pos_out.max(axis=0).tolist()},
        {"bufferView": 1, "componentType": 5126, "count": len(nor_out), "type": "VEC3"},
        {"bufferView": 2, "componentType": 5125, "count": len(idx_out), "type": "SCALAR"},
    ],
}
jb = json.dumps(gltf, separators=(",", ":")).encode("utf8")
jb += b" " * ((4 - (len(jb) % 4)) % 4)
glb = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(jb) + 8 + len(bin_blob)) + struct.pack("<I", len(jb)) + b"JSON" + jb + struct.pack("<I", len(bin_blob)) + b"BIN\x00" + bin_blob
(arch_dir / "Master_Vindhyan_Cliff_Escarpment_Rocks.glb").write_bytes(glb)

bounds = np.round(pos_out.min(axis=0), 4).tolist() + np.round(pos_out.max(axis=0), 4).tolist()
center = np.round(((pos_out.min(axis=0) + pos_out.max(axis=0)) * 0.5), 4).tolist()

hp_path = OUT_ASSETS / "hyperdetail-packs.json"
hp_data = json.loads(hp_path.read_text(encoding="utf8"))
for p in hp_data.get("packs", []):
    if p["id"] == "hyper-vindhyan-cliff-boulders":
        p["vertices"] = int(len(pos_out))
        p["triangles"] = int(len(idx_out) // 3)
        p["bytes"] = int(len(packed))
        p["bounds"] = bounds
        p["center"] = center
        p["always_on"] = True
        p["replaces_lod2_exterior_rocks"] = True
        p["source_objects"] = [
            f"40 Displaced v57 Cliff Beds & NW Ledges + {len(boulder_specs)} Sculpted Vindhyan Monoliths & Talus"
        ]
        p["title"] = "High-Res Stratified Vindhyan Cliff Escarpment, Fractured Monoliths & Talus Boulders"
hp_path.write_text(json.dumps(hp_data, indent=2), encoding="utf8")

# Verify v57 master untouched
sha = hashlib.sha256(V57_BLEND.read_bytes()).hexdigest()
assert sha == EXPECTED_V57_SHA, f"v57 hash changed: {sha}"

print(
    f"ROCKS_REBUILD_OK: {len(idx_out)//3:,} tris, {len(pos_out):,} verts, "
    f"{len(packed)/1e6:.2f} MB gz in {time.time() - t_start:.1f}s | v57 SHA256 verified unchanged.",
    flush=True,
)
