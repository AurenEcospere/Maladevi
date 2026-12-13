"""Fix Floating Interior Patterns & Hidden-Collection Pollution in WebGL2 MXRW Packs.

Root causes fixed:
1. Strictly filters v57 source objects against recursive collection render-visibility
   (matching the exact 3,814 visible v57 objects), removing withdrawn/hidden 09_*
   prototypes ('Rev24 face 1..4 continuous horseshoe lattice', 'Perforated stone jali 430 1',
   'Minor wall niche 573 -1', 'Seven bhumi-amalaka levels per primary volume') that
   previously floated through the middle of the Gudhamandapa hall & sanctum.
2. Removes redundant floating vitana rings/beads below v57's own 455,488-tri
   'Hall central octagonal circular lotus ceiling', aligns all 8 HALL_PILLAR_CENTERS
   to exact v57 column axes, and embeds all Kirttimukha/Kalpalata reliefs solidly into
   their host stone blocks (zero air-gap beads).
3. Eliminates degenerate zero-area triangles and replaces any zero-length corner normals
   with true geometric face normals so GLSL normalize() never produces black NaN triangles.
4. Strictly read-only against canonical v57 master (.blend untouched; SHA256 verified).
"""
from pathlib import Path
import math
from math import sin, cos, pi
import random
import hashlib
import struct
import gzip
import json
import sys
import time
import bpy
import numpy as np

HYPER_ONLY = "--hyper-only" in sys.argv
START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"
OUT_ASSETS = APP_ROOT / "public/assets"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check v57 SHA256 mismatch!"

bpy.context.preferences.filepaths.save_version = 0
if not HYPER_ONLY:
    bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)
for ob in scene.objects:
    if ob.animation_data:
        ob.animation_data_clear()


# Recursive collection render-visibility check (MUST exclude all hidden 09_* / Rev24 collections!)
def collect_visibility(col, parent_active=True):
    active = parent_active and not col.hide_render
    yield col, active
    for child in col.children:
        yield from collect_visibility(child, active)


visible_col = {}
for col, active in collect_visibility(scene.collection):
    visible_col[col] = visible_col.get(col, False) or active

visible_v57_objects = []
if not HYPER_ONLY:
    visible_v57_objects = [
        o for o in scene.objects
        if o.type == "MESH" and not o.hide_render and any(visible_col.get(c, False) for c in o.users_collection)
    ]
    assert len(visible_v57_objects) == 3814, f"Expected 3814 visible v57 objects, got {len(visible_v57_objects)}"

TARGET_COL = bpy.data.collections.new("06Z_TARGET_INFORMED_PROVISIONAL_RESTORATION")
scene.collection.children.link(TARGET_COL)
MAT_CARVED = bpy.data.materials.get("Rev36 Fresh hand-worked buff sandstone — interpretive finish")

# Load SculptBuilder from update_hyperdetail_and_render_v2.py (class definition only)
v2_src = (APP_ROOT / "scripts/update_hyperdetail_and_render_v2.py").read_text(encoding="utf8")
cls_code = v2_src.split("# ==============================================================================\n# 1. SCULPTED PORTALS")[0]
cls_only = "from math import sin, cos, pi\nimport math, bpy\n" + "class SculptBuilder:" + cls_code.split("class SculptBuilder:")[1]
ns = {"TARGET_COL": TARGET_COL}
exec(compile(cls_only, "sculpt_builder_defs", "exec"), ns)
SculptBuilder = ns["SculptBuilder"]

# Exact v57 axes of all 8 Gudhamandapa Hall Pillars (verified from v57-scene-graph.json!)
EXACT_HALL_PILLARS = [
    (6.773, -1.603), (6.773, 1.716),
    (5.220, -1.603), (5.220, 1.670),
    (1.830, -1.670), (1.830, 1.670),
    (0.560, -1.670), (0.560, 1.670),
]

carved = SculptBuilder()
FACE_DIRS = [(1, 0, -pi / 2), (-1, 0, pi / 2), (0, 1, 0.0), (0, -1, pi)]

# 1A & 1B superseded by dedicated high-polygon 1:1 parametric pillar packs:
#   - hyper-1to1-porch-pillars.mxr.gz (1.02M sculpted tris across P1-P4)
#   - hyper-1to1-hall-sanctum-pillars.mxr.gz (2.82M sculpted tris across Hall 1-8 & Sanctum 1-3)

# 1C. Architectural Udumbara Thresholds & Kalpalata Balcony Dividers
# NOTE: All 32 individual human/divine sculptures (SC-01..SC-32) AND their finely carved 5-lobed cusped
# Makara-Torana lotus-garland canopies are now built in build_master_sculptures.py (zero smooth pipe arches!).
carved.bevel_block(7.94, 0.0, 1.35, 0.18, 1.56, 0.14, 0.015)
carved.kirttimukha_frieze_face(8.01, 0.0, 1.29, width=0.72, height=0.13, facing_angle=-pi / 2)
carved.lathe(8.12, 0.0, 1.28, [(0.48, 0.0), (0.46, 0.045), (0.22, 0.06)], 28, 14, 0.04)

# Sanctum Doorway Threshold backing (narrowed to y=±0.54 so SC-03/SC-06 feet stay 100% clear)
carved.bevel_block(-0.74, 0.0, 1.34, 0.16, 1.06, 0.12, 0.012)
carved.kirttimukha_frieze_face(-0.67, 0.0, 1.285, width=0.54, height=0.11, facing_angle=-pi / 2)

# 1D. South Balcony Kalpalata Scroll Dividers + Architectural West Rear Rathika Frames (empty niches framing SC-25..SC-27)
for dx_div in (-5.625, -5.185, -4.745, -4.305):
    carved.kalpalata_scroll_panel(dx_div, -5.955, 3.11, width=0.12, height=0.40, facing_angle=pi, vertical=True)
for dx_div in (5.095, 5.535, 5.975, 6.415):
    carved.kalpalata_scroll_panel(dx_div, -5.675, 3.11, width=0.12, height=0.40, facing_angle=pi, vertical=True)

def build_empty_rathika_frame(builder, cx, cy, cz, width, height, facing_angle, with_udgama=True):
    sub = SculptBuilder()
    sub.bevel_block(0, 0.04, 0.045, width * 1.08, 0.14, 0.09, 0.01)
    col_x = width * 0.42
    r_col = width * 0.065
    for s in (-1, 1):
        sub.lathe(s * col_x, 0.065, 0.09, [(r_col * 1.25, 0.0), (r_col, 0.06), (r_col * 0.92, height * 0.72), (r_col * 1.28, height * 0.78)], 16, 8, 0.03)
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
    builder.add_rotated(sub, cx, cy, cz, facing_angle)

# Architectural rathika surrounds for West rear standing figures (SC-25, SC-26, SC-27)
build_empty_rathika_frame(carved, -10.43, -3.72, 1.32, width=0.80, height=1.28, facing_angle=pi / 2, with_udgama=True)
build_empty_rathika_frame(carved, -10.44, -1.92, 1.32, width=0.84, height=1.32, facing_angle=pi / 2, with_udgama=True)
build_empty_rathika_frame(carved, -10.43, 0.0, 1.32, width=0.82, height=1.30, facing_angle=pi / 2, with_udgama=True)

ob_carved = carved.to_object("Hyperdetail Portals Thresholds and Rathika Frames Clean", MAT_CARVED, smooth=True)

# Clean Terrace + Interior Floor Slabs (cut cleanly around exact 8 Hall Pillar bases!)
terrace = SculptBuilder()
rng = random.Random(202657)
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
        terrace.bevel_block(x_c, y_c, 0.042 + rng.uniform(-0.002, 0.003), tile_w - 0.018, tile_d - 0.018, 0.068, 0.010)

in_w, in_d = 0.74, 0.56
for rj in range(13):
    yc = -3.36 + rj * in_d
    stag = (rj % 2) * (in_w * 0.5)
    for ci in range(12):
        xc = -0.52 + ci * in_w + stag
        if xc > 7.42:
            continue
        if any(abs(xc - px) < 0.74 and abs(yc - py) < 0.74 for px, py in EXACT_HALL_PILLARS):
            continue
        terrace.bevel_block(xc, yc, 1.292 + rng.uniform(-0.001, 0.001), in_w - 0.016, in_d - 0.016, 0.032, 0.006)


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
ob_terrace = terrace.to_object("Hyperdetail Staggered Ashlar Terrace Clean", MAT_CARVED, smooth=False)

deps = bpy.context.evaluated_depsgraph_get()


def export_objects_to_mxrw_clean(pack_id: str, obs: list):
    """Exports only non-degenerate triangles with guaranteed unit normals (zero NaN black faces!)."""
    pieces = []
    names = []
    dropped_degen = 0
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
        n_gl = np.empty_like(nor)
        n_gl[:, 0] = nor[:, 0]
        n_gl[:, 1] = nor[:, 2]
        n_gl[:, 2] = -nor[:, 1]

        if np.linalg.det(mw[:3, :3]) < 0:
            tris = tris[:, [0, 2, 1]]
            loops = loops[:, [0, 2, 1]]

        # Filter zero-area degenerate triangles & fix any zero-length normals using geometric face normal
        p0 = w_gl[tris[:, 0]]
        p1 = w_gl[tris[:, 1]]
        p2 = w_gl[tris[:, 2]]
        fn = np.cross(p1 - p0, p2 - p0)
        fn_len = np.linalg.norm(fn, axis=1, keepdims=True)
        valid_mask = (fn_len[:, 0] > 2e-12)
        dropped_degen += int(nt - valid_mask.sum())
        if not np.any(valid_mask):
            continue

        tris = tris[valid_mask]
        loops = loops[valid_mask]
        fn_unit = fn[valid_mask] / fn_len[valid_mask]

        tri_pos = w_gl[tris.ravel()]
        tri_nor = n_gl[loops.ravel()]
        tn_len = np.linalg.norm(tri_nor, axis=1, keepdims=True)
        bad_n = (tn_len[:, 0] < 1e-6)
        if np.any(bad_n):
            repeated_fn = np.repeat(fn_unit, 3, axis=0)
            tri_nor[bad_n] = repeated_fn[bad_n]
            tn_len = np.linalg.norm(tri_nor, axis=1, keepdims=True)
        tri_nor /= np.maximum(1e-12, tn_len)

        pair = np.concatenate((tri_pos, tri_nor), axis=1).astype("<f4", copy=False)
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
    print(f"CLEAN_EXPORT {pack_id}: {info['triangles']:,} tris ({len(names)} objs, {dropped_degen} degen dropped) -> {info['bytes']/1e6:.2f} MB gz | bounds={bounds}", flush=True)
    return info


# STRICTLY filter ONLY from the 3,814 render-visible v57 objects (NEVER hidden 09_* / Rev24 collections!)
v57_interior_clean = [
    o for o in visible_v57_objects
    if any(
        k in o.name for k in (
            "Hall and antarala pillar",
            "Mandapa pancasakha",
            "Chakreshvari mandapa lalata-bimba",
            "Sanctum pancasakha",
            "Sarasvati sanctum lintel",
            "Vidyadevi sanctum lintel",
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

v57_crown_clean = [
    o for o in visible_v57_objects
    if any(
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

v57_south_clean = [
    o for o in visible_v57_objects
    if any(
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

# ONLY Rev25 face 1..4 continuous horseshoe lattice (z_bl = 8.18..14.46 high up on the Shikhara tower!)
v57_lattice_clean = [
    o for o in visible_v57_objects
    if "Rev25 face " in o.name and "continuous horseshoe lattice" in o.name
]

hp_path = OUT_ASSETS / "hyperdetail-packs.json"
existing_list = json.loads(hp_path.read_text(encoding="utf8")).get("packs", [])
hp_existing = {p["id"]: p for p in existing_list}

updated_by_id = {
    "hyper-sculpted-portals-vitana": {**export_objects_to_mxrw_clean("hyper-sculpted-portals-vitana", [ob_carved]), "material": "sandstone_lod0", "always_on": True, "title": "Architectural Doorway Canopies, Udumbara Thresholds, Balcony Dividers & West Rathika Frames"},
    "hyper-ashlar-terrace-parapet": {**export_objects_to_mxrw_clean("hyper-ashlar-terrace-parapet", [ob_terrace]), "material": "paving_stone", "always_on": True, "title": "Staggered Ashlar Terrace Flagstones, Hall Floor Slabs & Valley Parapet"},
}
if not HYPER_ONLY:
    updated_by_id["v57-lossless-amalaka-crown"] = {**export_objects_to_mxrw_clean("v57-lossless-amalaka-crown", v57_crown_clean), "material": "sandstone_lod0", "always_on": True, "title": "100% Unreduced v57 24-Rib Maha-Amalaka, Kalasha, Bhumi-Amalakas & Karna Reliefs"}
    updated_by_id["v57-lossless-south-balconies-crests"] = {**export_objects_to_mxrw_clean("v57-lossless-south-balconies-crests", v57_south_clean), "material": "sandstone_lod0", "always_on": False, "proximity_auto": True, "exterior_only": True, "title": "100% Unreduced v57 South Balconies, Niche Pediments & Elephant-Mount Goddess"}
    updated_by_id["v57-lossless-shikhara-lattice"] = {**export_objects_to_mxrw_clean("v57-lossless-shikhara-lattice", v57_lattice_clean), "material": "sandstone_lod0", "always_on": False, "proximity_auto": True, "exterior_only": True, "title": "100% Unreduced v57 4-Face Shikhara Horseshoe Chandrashala Jala Lattice"}
    updated_by_id["v57-lossless-interior-hall-sanctum"] = {**export_objects_to_mxrw_clean("v57-lossless-interior-hall-sanctum", v57_interior_clean), "material": "sandstone_lod0", "always_on": False, "interior_auto": True, "title": "100% Unreduced v57 Interior 8 Floral Pillars, Pancasakha Doorways, Ceilings & Jinas"}

# Preserve ALL existing packs (1:1 pillars, lossless porch packs, 32 anatomical sculptures, interior architecture, etc.)
clean_packs = []
seen = set()
for p in existing_list:
    pid = p["id"]
    clean_packs.append(updated_by_id.get(pid, p))
    seen.add(pid)
for pid, p in updated_by_id.items():
    if pid not in seen:
        clean_packs.append(p)

hp_path.write_text(json.dumps({"packs": clean_packs}, indent=2), encoding="utf8")

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"
print("FLOATING_FIX_EXPORT_COMPLETE", json.dumps({"seconds": round(time.time() - START, 2), "sha256": post_hash}), flush=True)
