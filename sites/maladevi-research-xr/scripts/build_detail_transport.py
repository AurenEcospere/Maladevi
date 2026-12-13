"""Package the existing compressed mesh bytes for ranged HTTP delivery."""
import hashlib
import json
from pathlib import Path

app = Path(__file__).resolve().parent.parent
assets = app / "public/assets"
output = assets / "detail-transport"
output.mkdir(parents=True, exist_ok=True)
scene = json.loads((assets / "v57-scene-graph.json").read_text(encoding="utf-8"))
manifest = json.loads((assets / "hyperdetail-packs.json").read_text(encoding="utf-8"))
specs = scene["lod0_heroes"] + scene["lod0_instanced"] + manifest["packs"]
paths = sorted({spec["file"] for spec in specs})
sources = {name: (assets / name).stat().st_size for name in paths}

groups = []
for name, size in sorted(sources.items(), key=lambda pair: (-pair[1], pair[0])):
    if size < 1_000_000:
        continue
    group = next((group for group in groups if group["total"] + size <= 110_000_000), None)
    if group is None:
        group = {"total": 0, "paths": []}
        groups.append(group)
    group["total"] += size
    group["paths"].append(name)
small = {"total": sum(size for size in sources.values() if size < 1_000_000),
         "paths": [name for name in paths if sources[name] < 1_000_000]}

index = {}
for number, group in enumerate([small, *groups]):
    if not group["paths"]:
        continue
    name = f"detail-v11e-{number:02}.bin"
    with (output / name).open("wb") as stream:
        for source in group["paths"]:
            data = (assets / source).read_bytes()
            if data[:2] != b"\x1f\x8b":
                raise ValueError(f"Source is not a gzip member: {source}")
            index[source] = {
                "bundle": name, "offset": stream.tell(), "length": len(data),
                "whole": number == 0, "sha256": hashlib.sha256(data).hexdigest(),
            }
            stream.write(data)
    for source in group["paths"]:
        member = index[source]
        with (output / name).open("rb") as stream:
            stream.seek(member["offset"])
            if hashlib.sha256(stream.read(member["length"])).hexdigest() != member["sha256"]:
                raise ValueError(f"Packed member changed: {source}")
    print(name, group["total"], len(group["paths"]), flush=True)

(output / "index-v11e.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
print(f"Verified {len(index)} detail members")
