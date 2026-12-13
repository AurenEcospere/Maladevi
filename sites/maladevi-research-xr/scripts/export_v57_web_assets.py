"""Read-only v57 exporter for Maladevi Research WebXR + XAI Web App.

Strictly opens output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend
in read-only memory, never writes or modifies any .blend file, and verifies the canonical SHA256
(3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083) before and after execution.

Exports:
1. public/assets/v57-scene-graph.json — All 3,814 visible v57 objects, 74 collections, provenance/uncertainty
   classifications, world AABBs in WebGL Y-up coordinates, and Blender inspection cameras.
2. public/assets/lod0/instanced/*.mxri.gz — 100% UNDECIMATED (zero polygon reduction) GPU-instanced
   shared architectural carvings from v57 (e.g. Rev34 roof flower & lozenge families = 137.5M v57 triangles
   in just 2 GPU InstancedMesh draw calls!).
3. public/assets/lod0/heroes/*.mxr.gz — 100% UNDECIMATED (zero polygon reduction) bespoke hand-traced
   v57 carvings & structural assemblies (including 06_V57_PROVISIONAL_IMG010_MIDDLE_TIER, v56 niche/reveal,
   P4 collar/pot/capitals, IMG086 third separator, IMG109 fascia/corbel, south573 pediment, NW rock-cut
   partition, and optional disabled What-If mirrored north).
4. public/assets/pointclouds/*.mpc.gz — Compressed binary point clouds from workspace COLMAP fused.ply files.
"""
from pathlib import Path
import bpy
import numpy as np
import json
import gzip
import struct
import hashlib
import math
import time
from mathutils import Vector

START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"

OUT_ASSETS = APP_ROOT / "public/assets"
OUT_INSTANCED = OUT_ASSETS / "lod0/instanced"
OUT_HEROES = OUT_ASSETS / "lod0/heroes"
OUT_PC = OUT_ASSETS / "pointclouds"
for d in (OUT_ASSETS, OUT_INSTANCED, OUT_HEROES, OUT_PC):
    d.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


print("Checking canonical v57 SHA256 before open...", flush=True)
pre_hash = sha256_file(V57_BLEND)
assert pre_hash == EXPECTED_SHA256, f"Pre-check SHA256 mismatch: {pre_hash}"

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)

# Basis change Blender Z-up (x, y, z) -> WebGL Y-up (x, z, -y); det(C) = +1 (pure rotation)
C4 = np.array([
    [1.0, 0.0,  0.0, 0.0],
    [0.0, 0.0,  1.0, 0.0],
    [0.0, -1.0, 0.0, 0.0],
    [0.0, 0.0,  0.0, 1.0],
], dtype=np.float32)
C4_INV = C4.T


def collect_visibility(col, parent_active=True):
    active = parent_active and not col.hide_render
    yield col, active
    for child in col.children:
        yield from collect_visibility(child, active)


visible_col = {}
for col, active in collect_visibility(scene.collection):
    visible_col[col] = visible_col.get(col, False) or active

visible_objects = [
    o for o in scene.objects
    if o.type == "MESH" and not o.hide_render and any(visible_col.get(c, False) for c in o.users_collection)
]
visible_objects.sort(key=lambda o: o.name)
assert len(visible_objects) == 3814, f"Expected 3814 visible v57 meshes, got {len(visible_objects)}"


def classify_provenance(cols, name):
    joined = (" ".join(cols) + " " + name).upper()
    if "01_PLAN_TRACED" in joined:
        return "plan_traced", "Digitized from Encyclopaedia of Jaina Studies Vol. 1, Fig. 58 (3.048/135 m/px graphic scale; heights photo-estimated)."
    if "ROCK33" in joined or "04_ESTIMATED_ROCK" in joined or "NATURAL ROCK" in joined or "BEDROCK" in joined:
        return "rock_cut_site", "Estimated natural sandstone hillside & NW rock-cut interface; geology outside photographed faces remains provisional."
    if "05_ESTIMATED_VEGETATION" in joined or "WOODLAND" in joined or "TREE" in joined:
        return "vegetation_context", "Estimated hillside woodland context; tree positions/crowns are illustrative, not surveyed."
    if any(k in joined for k in ("V57", "V56", "REV39", "REV40", "REV41", "REV44", "MANUALLY_TRACED", "SOURCE_TRACED", "SOURCE_REGISTERED", "SOURCE_LOCATED", "SOURCE_RAILING", "SOURCE_CREST")):
        return "photo_traced_carving", "Manually contour-traced closed relief from attributed CC BY-SA 4.0 photographs; relief depth and concealed undercuts are estimated."
    if "UNOBSERVED" in joined or "INTERPRETIVE" in joined or "UNCERTAIN" in joined or "ESTIMATED" in joined or "PROVISIONAL" in joined:
        return "provisional_reconstruction", "Provisional architectural/sculptural completion with explicit dimensional and ornamental uncertainty."
    return "photo_informed_architecture", "Photo-informed structural assembly aligned to published plan layout."


def structural_layer(cols, name):
    joined = (" ".join(cols) + " " + name).lower()
    if any(k in joined for k in ("woodland", "tree", "leaf", "branch", "shrub")):
        return "vegetation"
    if any(k in joined for k in ("rock33", "natural rock", "bedrock", "cliff", "outcrop")):
        return "bedrock"
    if any(k in joined for k in ("courtyard", "paving", "img173", "soil", "terrain", "gravel", "retaining", "step", "stair")):
        return "terrace_site"
    if any(k in joined for k in ("pillar", "column", "collar", "pot", "capital", "shaft", "corbel", "beam", "lintel")):
        return "load_bearing"
    if any(k in joined for k in ("ceiling", "medallion", "roof", "shikhara", "tower", "amalaka", "bhadra", "karna")):
        return "superstructure"
    if any(k in joined for k in ("railing", "baluster", "spindle", "balcony", "kakshasana", "crest", "pediment", "niche", "frieze", "separator")):
        return "carved_ornament"
    return "masonry_core"


def material_kind(mat_name: str) -> str:
    n = (mat_name or "").lower()
    if "img173" in n:
        return "paving_stone"
    if any(k in n for k in ("rock", "bedrock", "sedimentary")):
        return "bedrock"
    if any(k in n for k in ("soil", "gravel", "ground")):
        return "soil"
    if "leaf" in n:
        return "leaf"
    if "bark" in n:
        return "bark"
    if "recess" in n or "joint" in n:
        return "joint"
    if "lighter" in n:
        return "sandstone_light"
    return "sandstone"


# 1. Build complete 3,814-object v57 scene graph with world AABBs in WebGL Y-up coordinates
object_entries = []
collection_stats = {}
for idx, ob in enumerate(visible_objects):
    mesh = ob.data
    nt = len(mesh.loops) - 2 * len(mesh.polygons)
    nv = len(mesh.vertices)
    cols = [c.name for c in ob.users_collection]
    prov_code, prov_note = classify_provenance(cols, ob.name)
    layer = structural_layer(cols, ob.name)
    mat_name = mesh.materials[0].name if mesh.materials and mesh.materials[0] else "Rev36 Fresh hand-worked buff sandstone — interpretive finish"

    # Compute world AABB from Blender's 8 bound_box corners transformed to WebGL Y-up
    mw = ob.matrix_world
    corners_gl = []
    for corner in ob.bound_box:
        w = mw @ Vector(corner)
        corners_gl.append((float(w.x), float(w.z), float(-w.y)))
    arr = np.array(corners_gl, dtype=np.float32)
    bmin = np.round(arr.min(axis=0), 4).tolist()
    bmax = np.round(arr.max(axis=0), 4).tolist()

    for cname in cols:
        st = collection_stats.setdefault(cname, {"name": cname, "objects": 0, "triangles": 0, "vertices": 0})
        st["objects"] += 1
        st["triangles"] += nt
        st["vertices"] += nv

    object_entries.append({
        "id": idx,
        "name": ob.name,
        "mesh": mesh.name,
        "collections": cols,
        "provenance": prov_code,
        "provenance_note": prov_note,
        "layer": layer,
        "material": material_kind(mat_name),
        "vertices": nv,
        "triangles": nt,
        "bounds": bmin + bmax,
    })

# Extract v57 inspection & reference cameras converted to WebGL Y-up
cameras_gl = []
for cam_ob in sorted([o for o in scene.objects if o.type == "CAMERA"], key=lambda x: x.name):
    mw = cam_ob.matrix_world
    pos_bl = mw.translation
    # Blender camera looks along local -Z, up is +Y
    fwd_bl = (mw.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
    tgt_bl = pos_bl + fwd_bl * 8.0
    pos_gl = [round(float(pos_bl.x), 4), round(float(pos_bl.z), 4), round(float(-pos_bl.y), 4)]
    tgt_gl = [round(float(tgt_bl.x), 4), round(float(tgt_bl.z), 4), round(float(-tgt_bl.y), 4)]
    cam_data = cam_ob.data
    cameras_gl.append({
        "name": cam_ob.name,
        "type": cam_data.type,
        "position": pos_gl,
        "target": tgt_gl,
        "fov_deg": round(math.degrees(cam_data.angle), 2) if cam_data.type == "PERSP" else 45.0,
        "ortho_scale": round(float(cam_data.ortho_scale), 3) if cam_data.type == "ORTHO" else None,
    })

print(f"Indexed {len(object_entries)} v57 objects and {len(cameras_gl)} cameras.", flush=True)

deps = bpy.context.evaluated_depsgraph_get()


def pack_indexed_mesh_local_gl(mesh_eval, flip_winding=False):
    """Extract 100% undecimated float32 positions + corner normals in local WebGL Y-up coordinates."""
    mesh_eval.calc_loop_triangles()
    nt = len(mesh_eval.loop_triangles)
    verts = np.empty((len(mesh_eval.vertices), 3), dtype=np.float32)
    mesh_eval.vertices.foreach_get("co", verts.ravel())
    corners = np.empty((len(mesh_eval.corner_normals), 3), dtype=np.float32)
    mesh_eval.corner_normals.foreach_get("vector", corners.ravel())
    tris = np.empty((nt, 3), dtype=np.int32)
    loops = np.empty((nt, 3), dtype=np.int32)
    mesh_eval.loop_triangles.foreach_get("vertices", tris.ravel())
    mesh_eval.loop_triangles.foreach_get("loops", loops.ravel())

    # Convert local Blender Z-up -> local WebGL Y-up (x, z, -y)
    verts_gl = np.empty_like(verts)
    verts_gl[:, 0] = verts[:, 0]
    verts_gl[:, 1] = verts[:, 2]
    verts_gl[:, 2] = -verts[:, 1]

    norms_gl = np.empty_like(corners)
    norms_gl[:, 0] = corners[:, 0]
    norms_gl[:, 1] = corners[:, 2]
    norms_gl[:, 2] = -corners[:, 1]
    norms_gl /= np.maximum(1e-20, np.linalg.norm(norms_gl, axis=1, keepdims=True))

    tri_v = tris.ravel()
    tri_l = loops.ravel()
    raw_pairs = np.concatenate((verts_gl[tri_v], norms_gl[tri_l]), axis=1).astype("<f4", copy=False)
    unique_vn, inv_idx = np.unique(raw_pairs, axis=0, return_inverse=True)
    idx = inv_idx.astype("<u4").reshape(-1, 3)
    if flip_winding:
        idx = idx[:, [0, 2, 1]]
    idx_flat = np.ascontiguousarray(idx.reshape(-1), dtype="<u4")
    pos_out = np.ascontiguousarray(unique_vn[:, :3], dtype="<f4")
    nor_out = np.ascontiguousarray(unique_vn[:, 3:], dtype="<f4")
    return pos_out, nor_out, idx_flat


# 2. Export 100% UNDECIMATED LOD0-Instanced shared architectural motifs from v57
# Group visible modifier-free objects sharing high-detail datablocks
by_mesh = {}
for ob in visible_objects:
    if not ob.modifiers:
        by_mesh.setdefault(ob.data.name, []).append(ob)

instanced_manifest = []
INSTANCED_TARGETS = [
    ("rev34-roof-flower", "Rev34 MASTER source-contour flower mesh", "Rev34 Roof Flower Relief Family (546x Instanced Lossless)"),
    ("rev34-roof-lozenge", "Rev34 MASTER thin incised lozenge mesh", "Rev34 Roof Incised Lozenge Family (1,966x Instanced Lossless)"),
    ("south-short-columns", "South central short columns and paired cushions mesh", "South Kakshasana Short Columns & Double Cushions (Lossless)"),
]

for slug, mesh_name, label in INSTANCED_TARGETS:
    obs = by_mesh.get(mesh_name, [])
    if not obs:
        print(f"WARN: instanced mesh not found: {mesh_name}", flush=True)
        continue
    sample_ob = obs[0]
    eo = sample_ob.evaluated_get(deps)
    me = eo.to_mesh()
    pos_out, nor_out, idx_out = pack_indexed_mesh_local_gl(me, flip_winding=False)
    mat_name = me.materials[0].name if me.materials and me.materials[0] else "sandstone"
    eo.to_mesh_clear()

    pos_mats = []
    neg_mats = []
    obj_names = []
    all_mins = []
    all_maxs = []
    for ob in obs:
        m_bl = np.asarray(ob.matrix_world, dtype=np.float32)
        m_gl = C4 @ m_bl @ C4_INV
        # Three.js Matrix4.fromArray expects column-major 16 floats!
        col_major = np.ascontiguousarray(m_gl.T, dtype="<f4")
        if np.linalg.det(m_bl[:3, :3]) < 0:
            neg_mats.append(col_major)
        else:
            pos_mats.append(col_major)
        obj_names.append(ob.name)
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            all_mins.append((float(w.x), float(w.z), float(-w.y)))
            all_maxs.append((float(w.x), float(w.z), float(-w.y)))

    # Binary MXRI: magic b'MXRI' + uint32 nv, ni, n_pos_inst, n_neg_inst + pos + nor + idx + pos_mats + neg_mats
    n_pos = len(pos_mats)
    n_neg = len(neg_mats)
    mat_bytes_pos = np.concatenate(pos_mats, axis=0).tobytes() if n_pos else b""
    mat_bytes_neg = np.concatenate(neg_mats, axis=0).tobytes() if n_neg else b""
    raw = (
        b"MXRI"
        + struct.pack("<IIII", len(pos_out), len(idx_out), n_pos, n_neg)
        + pos_out.tobytes()
        + nor_out.tobytes()
        + idx_out.tobytes()
        + mat_bytes_pos
        + mat_bytes_neg
    )
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    rel_file = f"lod0/instanced/{slug}.mxri.gz"
    (OUT_ASSETS / rel_file).write_bytes(packed)
    b_arr = np.array(all_mins, dtype=np.float32)
    bounds = np.round(b_arr.min(axis=0), 4).tolist() + np.round(b_arr.max(axis=0), 4).tolist()
    tris_per_inst = len(idx_out) // 3
    total_inst_tris = tris_per_inst * (n_pos + n_neg)
    instanced_manifest.append({
        "id": slug,
        "label": label,
        "file": rel_file,
        "mesh_name": mesh_name,
        "material": material_kind(mat_name),
        "instances": n_pos + n_neg,
        "vertices_per_instance": len(pos_out),
        "triangles_per_instance": tris_per_inst,
        "total_represented_v57_triangles": total_inst_tris,
        "bytes": len(packed),
        "raw_bytes": len(raw),
        "decimated": False,
        "bounds": bounds,
        "source_object_count": len(obj_names),
    })
    print(f"LOD0_INSTANCED {slug}: {n_pos+n_neg}x {tris_per_inst:,} = {total_inst_tris:,} v57 tris -> {len(packed)/1e6:.2f} MB gz", flush=True)


# 3. Export 100% UNDECIMATED LOD0-Hero bespoke carvings & v57 zones
HERO_SPECS = [
    {
        "id": "v57-middle-tier-img010",
        "title": "v57 South-Front IMG010 Middle Tier & v56 Niche Assembly",
        "poi_id": "east-entrance-south-v57",
        "collections": [
            "06_V57_PROVISIONAL_IMG010_MIDDLE_TIER",
            "06_V56_PROVISIONAL_IMG010_NICHE_AND_ESTIMATED_REVEAL",
        ],
        "include_hidden_col": False,
        "description": "Exact unreduced v57 middle-tier carving and v56 niche/reveal geometry sourced to IMG-010 (Chhup be, CC BY-SA 4.0).",
    },
    {
        "id": "img086-third-separator-relief",
        "title": "East Entrance North IMG086 Third Separator & Turned Balusters",
        "poi_id": "east-entrance-north-img086",
        "collections": [
            "06E_MANUALLY_TRACED_CARVING_STUDIES",
            "07_INTERPRETIVE_IMG086_SPINDLE",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced closed volumetric foliage separator and individually profiled baluster traced from IMG-086 (Suyash Dwivedi, CC BY-SA 4.0).",
    },
    {
        "id": "p4-upper-pot-and-capitals",
        "title": "North-Front Porch Pillar P4 Upper Pot (IMG048) & Ribbed Capitals (IMG068)",
        "poi_id": "porch-pillar-p4",
        "collections": [
            "06_REV40_IMG048_P4_UPPER_POT_UNCERTAIN",
            "06_REV41_P4_CAPITAL_FAMILY_UNCERTAIN",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced P4 fluted upper pot with side foliage (IMG-048) and rounded-square perimeter-ribbed double capitals (IMG-068).",
    },
    {
        "id": "p4-collar-img014",
        "title": "North-Front Porch Pillar P4 Kirtimukha & Pendant Collar (IMG014)",
        "poi_id": "porch-pillar-p4",
        "collections": [
            "06_REV39_SOURCE_SPECIFIC_NORTH_FRONT_COLLAR",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced 3.48M-triangle continuous carved shaft and kirtimukha-pendant collar from IMG-014.",
    },
    {
        "id": "porch-fascia-corbel-img109",
        "title": "East Porch Scalloped Cornice, Checker Course & North Ribbed Corbel (IMG109)",
        "poi_id": "mukhamandapa-porch",
        "collections": [
            "06Y_SOURCE_LOCATED_PORCH_BLOCKS_REV32",
            "06X_ESTIMATED_SOURCE_REGISTRATION_REV31",
            "06N_ESTIMATED_PORCH_FRONT_PENDANT_COMPLETION",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced east porch upper cornice, 9mm physical checker recesses, scalloped pendants, and concentric-sampled north ribbed corbel (IMG-109, Sharvarism, CC BY-SA 4.0).",
    },
    {
        "id": "south573-tall-pediment",
        "title": "South Wall Minor Projection v573 12-Course Carved Pediment",
        "poi_id": "south-balcony-crest",
        "collections": [
            "06_REV44_SOUTH573_TALL_PEDIMENT_UNCERTAIN",
            "06_REV45_SOUTH573_FRAME_STOCK_UNCERTAIN",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced 12-course solid carved wall pediment and bounded niche reveal on south projection v573.",
    },
    {
        "id": "plan-structure-and-nw-rock",
        "title": "Fig. 58 Plan-Traced Masonry Core & NW Natural Rock-Cut Partition",
        "poi_id": "nw-rock-cut-junction",
        "collections": [
            "01_PLAN_TRACED_STRUCTURE",
            "06_ROCK33_PROVISIONAL_PLAN_PARTITION",
            "06O_ESTIMATED_RESTORED_DOORWAY_STEPS",
        ],
        "include_hidden_col": False,
        "description": "100% unreduced Fig. 58 structural core and exact Rev33 rock-versus-built-masonry partition volumes for X-Ray structural analysis.",
    },
    {
        "id": "whatif-mirrored-north-disabled",
        "title": "Counterfactual Hypothesis: Rejected Mirrored North Side (Disabled by Default)",
        "poi_id": "nw-rock-cut-junction",
        "collections": [
            "09_OPTIONAL_MIRRORED_NORTH",
        ],
        "include_hidden_col": True,
        "description": "Unverified counterfactual symmetry study retained ONLY to contrast against the documented Fig. 58 rock-cut northwest cliff junction. Never presented as historical fact.",
    },
]

hero_manifest = []
for spec in HERO_SPECS:
    target_cols = set(spec["collections"])
    allow_hidden = spec["include_hidden_col"]
    chosen_obs = []
    for col_name in spec["collections"]:
        col = bpy.data.collections.get(col_name)
        if not col:
            continue
        for ob in col.objects:
            if ob.type == "MESH" and (allow_hidden or not ob.hide_render):
                chosen_obs.append(ob)
    # Deduplicate object list preserving order
    seen_names = set()
    unique_obs = []
    for ob in chosen_obs:
        if ob.name not in seen_names:
            seen_names.add(ob.name)
            unique_obs.append(ob)

    if not unique_obs:
        print(f"WARN: no objects found for hero {spec['id']}", flush=True)
        continue

    pieces = []
    src_names = []
    for ob in unique_obs:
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
        # Blender Z-up -> WebGL Y-up (x, z, -y)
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
        src_names.append(ob.name)

    all_pairs = np.concatenate(pieces, axis=0)
    unique_vn, inv_idx = np.unique(all_pairs, axis=0, return_inverse=True)
    pos_out = np.ascontiguousarray(unique_vn[:, :3], dtype="<f4")
    nor_out = np.ascontiguousarray(unique_vn[:, 3:], dtype="<f4")
    idx_out = np.ascontiguousarray(inv_idx, dtype="<u4")

    # Standard WebGL CCW MXR1 binary: b'MXRW' (WebGL CCW winding) + uint32 nv, ni + pos + nor + idx
    raw = (
        b"MXRW"
        + struct.pack("<II", len(pos_out), len(idx_out))
        + pos_out.tobytes()
        + nor_out.tobytes()
        + idx_out.tobytes()
    )
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    rel_file = f"lod0/heroes/{spec['id']}.mxr.gz"
    (OUT_ASSETS / rel_file).write_bytes(packed)
    bounds = np.round(pos_out.min(axis=0), 4).tolist() + np.round(pos_out.max(axis=0), 4).tolist()
    center = np.round(((pos_out.min(axis=0) + pos_out.max(axis=0)) * 0.5), 4).tolist()
    hero_manifest.append({
        "id": spec["id"],
        "title": spec["title"],
        "poi_id": spec["poi_id"],
        "description": spec["description"],
        "file": rel_file,
        "collections": spec["collections"],
        "what_if_only": bool(spec["include_hidden_col"]),
        "decimated": False,
        "vertices": int(len(pos_out)),
        "triangles": int(len(idx_out) // 3),
        "bytes": int(len(packed)),
        "raw_bytes": int(len(raw)),
        "bounds": bounds,
        "center": center,
        "source_objects": src_names,
    })
    print(f"LOD0_HERO {spec['id']}: {len(idx_out)//3:,} tris, {len(pos_out):,} verts -> {len(packed)/1e6:.2f} MB gz", flush=True)


# 4. Convert real workspace COLMAP PLY point clouds into fast compressed web buffers (MPC1.gz)
PLY_SOURCES = [
    ("colmap-exterior-c2", "COLMAP Dense Exterior Facade Candidate (Component 2)", REPO_ROOT / "output/blender-reconstruction/photogrammetry/originals-combined/dense-component-2/fused.ply", "499,990 native-res exterior points from attributed DSLR/phone photos. Uncalibrated photogrammetric scale; gaps remain on fine crests."),
    ("colmap-interior-c6", "COLMAP Dense Mandapa Interior Candidate (Component 6)", REPO_ROOT / "output/blender-reconstruction/photogrammetry/originals-combined/dense-component-6/fused.ply", "73,890 interior fused points from Hall photographs. Diagnostic evidence layer, not watertight mesh."),
    ("colmap-cliff-c4", "COLMAP Hillside & Cliff Context Candidate (Component 4)", REPO_ROOT / "output/blender-reconstruction/photogrammetry/originals-combined/dense-component-4/fused.ply", "128,340 site/hillside fused points for rock-slope registration comparison."),
]

pointcloud_manifest = []
for pc_id, pc_title, ply_path, pc_note in PLY_SOURCES:
    if not ply_path.exists():
        continue
    with ply_path.open("rb") as f:
        header_lines = []
        while True:
            line = f.readline().decode("ascii", errors="replace").strip()
            header_lines.append(line)
            if line == "end_header":
                break
        body = f.read()

    vertex_count = 0
    props = []
    in_vertex = False
    for line in header_lines:
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "element":
            in_vertex = (parts[1] == "vertex")
            if in_vertex:
                vertex_count = int(parts[2])
        elif parts[0] == "property" and in_vertex:
            props.append((parts[1], parts[2]))

    # Map PLY binary_little_endian vertex layout
    dtype_map = {"float": "<f4", "float32": "<f4", "double": "<f8", "uchar": "u1", "uint8": "u1"}
    np_fields = [(name, dtype_map[ptype]) for ptype, name in props if ptype in dtype_map]
    rec_dtype = np.dtype(np_fields)
    if len(body) >= vertex_count * rec_dtype.itemsize and vertex_count > 0:
        arr = np.frombuffer(body, dtype=rec_dtype, count=vertex_count)
        pts = np.column_stack((arr["x"], arr["y"], arr["z"])).astype(np.float32)
        # Center & normalize unscaled COLMAP cloud into comparable inspection coordinates while preserving exact aspect
        centroid = np.median(pts, axis=0)
        pts_c = pts - centroid
        span = float(np.percentile(np.linalg.norm(pts_c, axis=1), 95))
        scale_est = 14.0 / max(span, 1e-5)
        pts_vis = np.empty_like(pts_c)
        pts_vis[:, 0] = pts_c[:, 0] * scale_est
        pts_vis[:, 1] = -pts_c[:, 1] * scale_est + 4.2
        pts_vis[:, 2] = -pts_c[:, 2] * scale_est
        if all(c in arr.dtype.names for c in ("red", "green", "blue")):
            rgb = np.column_stack((arr["red"], arr["green"], arr["blue"])).astype(np.uint8)
        else:
            rgb = np.full((vertex_count, 3), (196, 152, 108), dtype=np.uint8)

        pos_f32 = np.ascontiguousarray(pts_vis, dtype="<f4")
        rgb_u8 = np.ascontiguousarray(rgb, dtype=np.uint8)
        raw_pc = b"MPC1" + struct.pack("<I", vertex_count) + pos_f32.tobytes() + rgb_u8.tobytes()
        packed_pc = gzip.compress(raw_pc, compresslevel=6, mtime=0)
        rel_pc = f"pointclouds/{pc_id}.mpc.gz"
        (OUT_ASSETS / rel_pc).write_bytes(packed_pc)
        pointcloud_manifest.append({
            "id": pc_id,
            "title": pc_title,
            "file": rel_pc,
            "points": int(vertex_count),
            "bytes": int(len(packed_pc)),
            "uncalibrated_photogrammetry": True,
            "note": pc_note,
        })
        print(f"POINTCLOUD {pc_id}: {vertex_count:,} pts -> {len(packed_pc)/1e6:.2f} MB gz", flush=True)

# Verify canonical v57 master was NEVER touched!
post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"

scene_graph = {
    "master_blend": "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend",
    "master_sha256": post_hash,
    "master_preserved_untouched": True,
    "visible_objects_count": len(object_entries),
    "visible_source_triangles": int(sum(o["triangles"] for o in object_entries)),
    "visible_source_vertices": int(sum(o["vertices"] for o in object_entries)),
    "scale_disclosure": "Encyclopaedia of Jaina Studies Vol. 1, p. 95 Fig. 58 graphic-scale digitization (3.048 / 135 m/px); heights photo-estimated, not a <±5mm terrestrial LiDAR survey.",
    "lod0_instanced": instanced_manifest,
    "lod0_heroes": hero_manifest,
    "pointclouds": pointcloud_manifest,
    "cameras": cameras_gl,
    "collections": sorted(collection_stats.values(), key=lambda c: -c["triangles"]),
    "objects": object_entries,
    "export_seconds": round(time.time() - START, 2),
}
(OUT_ASSETS / "v57-scene-graph.json").write_text(json.dumps(scene_graph, separators=(",", ":"), ensure_ascii=False), encoding="utf8")
print("V57_WEB_EXPORT_COMPLETE", json.dumps({
    "master_sha256": post_hash,
    "visible_objects": len(object_entries),
    "instanced_packs": len(instanced_manifest),
    "hero_packs": len(hero_manifest),
    "pointclouds": len(pointcloud_manifest),
    "seconds": round(time.time() - START, 2),
}), flush=True)
