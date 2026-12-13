"""Bake component-local cavity visibility. Requires NumPy and embreex 4.4."""
from pathlib import Path
import gzip, json, struct
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

root = Path(__file__).resolve().parents[1] / "public/assets/timeline-v2/architecture"

def bake(path):
    raw = gzip.decompress(path.read_bytes())
    magic, nv, ni = struct.unpack_from("<4sII", raw)
    assert magic == b"MXRW" and len(raw) == 12 + 24*nv + 4*ni
    pos, normal = np.frombuffer(raw, "<f4", nv*6, 12).reshape(2, nv, 3).copy()
    faces = np.frombuffer(raw, "<i4", ni, 12+24*nv).reshape(-1, 3).copy()
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, pos, faces)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    origin = pos + normal * .0015
    occlusion = np.zeros(nv, "f")
    weights = np.zeros(nv, "f")
    # Deterministic Fibonacci sphere, cosine weighted outwards. No shadows
    # from adjacent components that could disappear at a different date.
    for i in range(48):
        z = (i+.5)/24 - 1
        a = i * 2.399963229728653
        r = np.sqrt(1-z*z)
        direction = np.array([np.cos(a)*r, z, np.sin(a)*r], "f")
        w = (normal*direction).sum(axis=1)
        keep = w > 0
        starts = origin[keep]
        if not len(starts):
            continue
        distances = scene.run(starts, np.full_like(starts, direction), query="DISTANCE")
        occlusion[keep] += w[keep] * np.clip(1-distances/.165, 0, 1)**2
        weights[keep] += w[keep]
    result = occlusion / np.maximum(weights, 1e-6)
    assert np.isfinite(result).all()
    print(path.stem, nv, round(float(result.mean()), 3), flush=True)
    return np.rint(result*255).astype('u1').tobytes()

if __name__ == "__main__":
    index, data = {}, bytearray()
    for item in json.loads((root/"manifest.json").read_text(encoding="utf8"))["components"]:
        if not item["id"].startswith(("arch-", "detach-", "rest-1934", "rest-1935-ashlar", "rest-1936")):
            continue
        values = bake(root/item["file"])
        index[item["id"]] = [len(data), len(values)]
        data.extend(values)
    header = json.dumps(index).encode()
    (root/"cavity-v17.bin").write_bytes(struct.pack("<I", len(header)) + header + data)

