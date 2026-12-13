"""Build Photorealistic Organic 3D Gyaraspur Woodland Trees & Cliff-Crevice Botanical Shrubs.

Replaces synthetic smooth sphere foliage with authentic multi-level branching trunks, crooked limbs,
and thousands of individual angled diamond/lanceolate botanical leaf sprigs arranged in natural sunlit
Vindhyan woodland crowns matching Reference Images #1, #3 & #4:
  - Lush green Neem/Banyan crown rising behind left parapet in East Front (Image #1 left!)
  - Prominent left & right woodland trees flanking the rocky hillside in South Elevation (Image #3!)
  - Low rocky crevice scrub bushes nestled into Vindhyan sandstone fissures (Images #1, #3, #4!)

Outputs:
  - output/master-reconstruction/architecture/Master_Vindhyan_Woodland_Trees.glb
  - sites/maladevi-research-xr/public/assets/lod0/heroes/hyper-master-woodland-trees.mxr.gz
  - Registers `hyper-master-woodland-trees` in hyperdetail-packs.json (always_on=True).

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
ARCH_DIR = REPO_ROOT / "output/master-reconstruction/architecture"
ARCH_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check v57 SHA256 mismatch!"


class BotanicalBuilder:
    def __init__(self):
        self.v_list: list[np.ndarray] = []
        self.t_list: list[np.ndarray] = []
        self.v_off = 0

    def add(self, v: np.ndarray, t: np.ndarray):
        self.v_list.append(np.asarray(v, np.float32))
        self.t_list.append(np.asarray(t, np.uint32) + self.v_off)
        self.v_off += len(v)

    def add_tapered_branch(self, p0, p1, r0: float, r1: float, seg: int = 7):
        p0 = np.asarray(p0, np.float32)
        p1 = np.asarray(p1, np.float32)
        d = p1 - p0
        L = float(np.linalg.norm(d))
        if L < 1e-4:
            return
        ez = d / L
        ref = np.array([1.0, 0.0, 0.0], np.float32) if abs(ez[0]) < 0.85 else np.array([0.0, 1.0, 0.0], np.float32)
        ex = np.cross(ez, ref)
        ex /= np.linalg.norm(ex)
        ey = np.cross(ez, ex)
        ang = np.linspace(0, 2 * pi, seg, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        v = np.zeros((seg * 2, 3), np.float32)
        for k in range(seg):
            v[k] = p0 + r0 * (ca[k] * ex + sa[k] * ey)
            v[seg + k] = p1 + r1 * (ca[k] * ex + sa[k] * ey)
        tris = []
        for k in range(seg):
            kn = (k + 1) % seg
            tris.append((k, kn, seg + kn))
            tris.append((k, seg + kn, seg + k))
        self.add(v, np.array(tris, np.uint32))

    def add_leaf_sprig(self, center, direction, length: float, width: float, rng: random.Random):
        """Adds an organic folded 3D botanical leaf sprig (3 angled diamond leaves per twig — zero smooth balls!)."""
        c = np.asarray(center, np.float32)
        d = np.asarray(direction, np.float32)
        dl = float(np.linalg.norm(d))
        if dl < 1e-5:
            d = np.array([0.0, 0.0, 1.0], np.float32)
        else:
            d /= dl
        ref = np.array([0.0, 0.0, 1.0], np.float32) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0], np.float32)
        u = np.cross(d, ref)
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        # 3 diverging lanceolate leaf blades per sprig with subtle upward V-fold for realistic sunlight scatter
        verts = []
        tris = []
        base_i = 0
        for yaw_off, pitch_off, sc in [(0.0, 0.0, 1.0), (-0.72, 0.22, 0.86), (0.72, -0.18, 0.86)]:
            cy, sy = cos(yaw_off), sin(yaw_off)
            dir_l = d * cy + u * sy + w * pitch_off
            dir_l /= np.linalg.norm(dir_l)
            lat_l = np.cross(dir_l, w)
            ll_n = float(np.linalg.norm(lat_l))
            if ll_n < 1e-5:
                continue
            lat_l /= ll_n
            up_l = np.cross(lat_l, dir_l)
            L = length * sc
            W = width * sc
            p_base = c
            p_mid = c + dir_l * (L * 0.45) - up_l * (W * 0.14)
            p_tip = c + dir_l * L - up_l * (W * 0.22)
            p_left = c + dir_l * (L * 0.42) + lat_l * W + up_l * (W * 0.18)
            p_right = c + dir_l * (L * 0.42) - lat_l * W + up_l * (W * 0.18)
            verts.extend([p_base, p_mid, p_tip, p_left, p_right])
            tris.extend([
                (base_i + 0, base_i + 1, base_i + 3),
                (base_i + 1, base_i + 2, base_i + 3),
                (base_i + 0, base_i + 4, base_i + 1),
                (base_i + 1, base_i + 4, base_i + 2),
            ])
            base_i += 5
        if verts:
            self.add(np.array(verts, np.float32), np.array(tris, np.uint32))

    def add_woodland_tree(self, bx: float, by: float, bz: float, height: float, crown_r: float, seed: int):
        """Grows an organic gnarled Indian Neem/Vindhyan woodland tree with branching limbs & leaf clusters."""
        rng = random.Random(seed)
        # Main leaning trunk in 3 gnarled segments
        p0 = np.array([bx, by, bz - 0.35], np.float32)
        p1 = p0 + np.array([rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), height * 0.32], np.float32)
        p2 = p1 + np.array([rng.uniform(-0.26, 0.26), rng.uniform(-0.26, 0.26), height * 0.28], np.float32)
        r_tr = max(0.14, height * 0.042)
        self.add_tapered_branch(p0, p1, r_tr * 1.25, r_tr * 0.88, seg=7)
        self.add_tapered_branch(p1, p2, r_tr * 0.88, r_tr * 0.62, seg=7)

        # 5-7 primary structural limbs fanning outward into an irregular natural canopy
        n_limbs = rng.randint(5, 7)
        for li in range(n_limbs):
            ang = (2 * pi * li / n_limbs) + rng.uniform(-0.28, 0.28)
            elev = rng.uniform(0.32, 0.78)
            limb_len = crown_r * rng.uniform(0.62, 0.96)
            l_dir = np.array([cos(ang) * cos(elev), sin(ang) * cos(elev), sin(elev)], np.float32)
            l_mid = p2 + l_dir * (limb_len * 0.52)
            l_end = p2 + l_dir * limb_len + np.array([0, 0, rng.uniform(-0.25, 0.35)], np.float32)
            self.add_tapered_branch(p2, l_mid, r_tr * 0.52, r_tr * 0.30, seg=6)
            self.add_tapered_branch(l_mid, l_end, r_tr * 0.30, r_tr * 0.14, seg=5)

            # Secondary twigs + dense botanical leaf sprig clusters (24-34 sprigs per limb!)
            for sub_i in range(3):
                sang = ang + rng.uniform(-0.85, 0.85)
                selev = rng.uniform(0.15, 0.75)
                twig_len = crown_r * rng.uniform(0.32, 0.55)
                t_start = l_mid if sub_i == 0 else l_end
                t_end = t_start + np.array([cos(sang) * cos(selev), sin(sang) * cos(selev), sin(selev)], np.float32) * twig_len
                self.add_tapered_branch(t_start, t_end, r_tr * 0.18, r_tr * 0.06, seg=4)

                # Scatter crisp botanical leaf sprigs in a natural dome cluster around twig tip
                for _ in range(18):
                    off = np.array([
                        rng.gauss(0, crown_r * 0.22),
                        rng.gauss(0, crown_r * 0.22),
                        rng.gauss(0.08, crown_r * 0.16),
                    ], np.float32)
                    s_dir = off + np.array([rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0.1, 0.7)], np.float32)
                    self.add_leaf_sprig(t_end + off, s_dir, length=rng.uniform(0.34, 0.54), width=rng.uniform(0.14, 0.24), rng=rng)

    def add_cliff_shrub(self, bx: float, by: float, bz: float, radius: float, seed: int):
        rng = random.Random(seed)
        c = np.array([bx, by, bz], np.float32)
        for _ in range(22):
            ang = rng.uniform(0, 2 * pi)
            elev = rng.uniform(0.15, 1.15)
            d = np.array([cos(ang) * cos(elev), sin(ang) * cos(elev), sin(elev)], np.float32)
            off = d * rng.uniform(0.05, radius * 0.65)
            self.add_leaf_sprig(c + off, d, length=rng.uniform(0.24, 0.42), width=rng.uniform(0.10, 0.18), rng=rng)

    def build_arrays(self):
        return np.concatenate(self.v_list, axis=0), np.concatenate(self.t_list, axis=0)


print("=== Building Organic 3D Vindhyan Woodland Trees & Cliff Crevice Shrubs ===", flush=True)
T = BotanicalBuilder()

# 1. Left Parapet Tree Canopy (East Front Image #1 left edge & South Elevation Image #3 right edge!)
T.add_woodland_tree(-2.5, -13.2, -2.2, height=6.8, crown_r=3.4, seed=101)
T.add_woodland_tree( 6.8, -13.6, -2.5, height=5.8, crown_r=2.9, seed=102)

# 2. Iconic Large Left Woodland Tree in South Elevation (Image #3 left rocky outcrop!) & NW Flank Trees
T.add_woodland_tree(-14.6,  1.8,  1.2, height=8.8, crown_r=4.2, seed=201)
T.add_woodland_tree(-17.8,  5.6,  2.6, height=7.6, crown_r=3.8, seed=202)
T.add_woodland_tree(-13.8, -5.8,  0.2, height=6.4, crown_r=3.1, seed=203)

# 3. Right Rocky Hillside Trees (Image #3 far right behind East porch!)
T.add_woodland_tree( 13.8,  6.2,  1.8, height=7.4, crown_r=3.6, seed=301)
T.add_woodland_tree( 18.6,  4.8,  1.2, height=8.2, crown_r=4.0, seed=302)
T.add_woodland_tree( 22.8,  8.5,  2.8, height=7.2, crown_r=3.5, seed=303)

# 4. Sunlit Cliff-Crevice Botanical Shrubs nestled strictly in rock fissures (Images #1, #3, #4 — clear of temple & terrace!)
shrub_spots = [
    ( 7.6,  6.4, 2.2, 0.85), (10.4,  8.8, 3.6, 0.90), (14.2,  9.6, 4.4, 1.05),
    ( 4.2,  8.5, 4.8, 0.95), (-0.8, 10.2, 5.6, 1.10), (16.8, 12.2, 6.2, 1.15),
    (-12.2, 5.2, 2.4, 0.90), (-15.5, -1.8, 0.6, 0.85), (-16.2, -6.5, 0.4, 0.95),
    (-18.5, 2.2, 1.4, 1.00), (12.8,  6.8, 2.6, 0.85), (17.2,  7.4, 2.9, 0.95),
]
for k, (sx, sy, sz, sr) in enumerate(shrub_spots):
    T.add_cliff_shrub(sx, sy, sz, sr, seed=400 + k)

pos_bl, tris = T.build_arrays()
print(f"Built Master Woodland Trees: {len(pos_bl):,} verts | {len(tris):,} tris in {time.time()-START:.2f}s", flush=True)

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
vnor[vl[:, 0] < 1e-6] = np.array([0.0, 1.0, 0.0], np.float32)
vl[vl[:, 0] < 1e-6] = 1.0
vnor /= vl

pos_out = np.ascontiguousarray(pos_gl, dtype="<f4")
nor_out = np.ascontiguousarray(vnor, dtype="<f4")
idx_out = np.ascontiguousarray(tris.ravel(), dtype="<u4")

# Export Master GLB
p_b, n_b, i_b = pos_out.tobytes(), nor_out.tobytes(), idx_out.tobytes()
bin_blob = p_b + n_b + i_b
bin_blob += b"\x00" * ((4 - (len(bin_blob) % 4)) % 4)
gltf = {
    "asset": {"version": "2.0", "generator": "Maladevi Master Woodland Trees Builder (v9ultra)"},
    "scene": 0, "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": "Master_Vindhyan_Woodland_Trees"}],
    "materials": [{"name": "Vindhyan_Woodland_Foliage", "pbrMetallicRoughness": {"baseColorFactor": [0.24, 0.38, 0.14, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.86}}],
    "meshes": [{"name": "Master_Vindhyan_Woodland_Trees", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
    "buffers": [{"byteLength": len(bin_blob)}],
    "bufferViews": [
        {"buffer": 0, "byteOffset": 0, "byteLength": len(p_b), "target": 34962},
        {"buffer": 0, "byteOffset": len(p_b), "byteLength": len(n_b), "target": 34962},
        {"buffer": 0, "byteOffset": len(p_b) + len(n_b), "byteLength": len(i_b), "target": 34963},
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
(ARCH_DIR / "Master_Vindhyan_Woodland_Trees.glb").write_bytes(glb)

# Export WebGL2 MXRW
raw = b"MXRW" + struct.pack("<II", len(pos_out), len(idx_out)) + p_b + n_b + i_b
packed = gzip.compress(raw, compresslevel=6, mtime=0)
(OUT_ASSETS / "lod0/heroes/hyper-master-woodland-trees.mxr.gz").write_bytes(packed)

bounds = [round(float(x), 4) for x in pos_out.min(axis=0).tolist() + pos_out.max(axis=0).tolist()]
center = [round((bounds[i] + bounds[i + 3]) * 0.5, 4) for i in range(3)]

hp_path = OUT_ASSETS / "hyperdetail-packs.json"
hp_data = json.loads(hp_path.read_text(encoding="utf8"))
packs = [p for p in hp_data.get("packs", []) if p.get("id") != "hyper-master-woodland-trees"]
packs.append({
    "id": "hyper-master-woodland-trees",
    "file": "lod0/heroes/hyper-master-woodland-trees.mxr.gz",
    "vertices": int(len(pos_out)),
    "triangles": int(len(idx_out) // 3),
    "bytes": int(len(packed)),
    "bounds": bounds,
    "center": center,
    "material": "leaf",
    "always_on": True,
    "interior_auto": False,
    "proximity_auto": False,
    "exterior_only": True,
    "title": "Organic Branching Vindhyan Woodland Trees & Cliff-Crevice Botanical Shrubs",
    "source_objects": ["Master_Vindhyan_Woodland_Trees"],
})
hp_path.write_text(json.dumps({"packs": packs}, indent=2), encoding="utf8")

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"
print(f"MASTER_TREES_OK: {len(idx_out)//3:,} tris | {len(packed)/1e6:.2f} MB gz in {time.time()-START:.1f}s | v57 SHA256 unchanged.", flush=True)
