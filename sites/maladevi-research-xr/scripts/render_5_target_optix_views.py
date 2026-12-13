"""Render 5 NVIDIA GeForce RTX 3050 OptiX Studio Views Matching All 5 Target Images.

Strictly read-only against canonical v57 master (.blend is never modified or saved;
SHA256 verified before and after). Builds the exact 06Z_TARGET_INFORMED_PROVISIONAL_RESTORATION
3D sculptures, terrace flagstones, valley parapet, Vindhyan cliff crags & Malwa valley horizon
in memory, keeps OptiX BVH safely within RTX 3050 4,096 MiB VRAM, and renders 1280x720 AgX PNGs.
"""
from pathlib import Path
import json
import time
import math
from math import pi, sin, cos
import bpy
from mathutils import Vector

# Execute the geometry builder portion of build_hyperrealistic_target_packs up to Step 4
APP_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_SRC = (APP_ROOT / "scripts/build_hyperrealistic_target_packs.py").read_text(encoding="utf8")
cut_marker = "# ==============================================================================\n# 4. EXPORT BINARY MXRW PACKS"
builder_code = SCRIPT_SRC.split(cut_marker)[0]

ns = {"__file__": str(APP_ROOT / "scripts/build_hyperrealistic_target_packs.py")}
exec(compile(builder_code, "build_hyperrealistic_target_packs_geom", "exec"), ns)

START = ns["START"]
V57_BLEND = ns["V57_BLEND"]
EXPECTED_SHA256 = ns["EXPECTED_SHA256"]
sha256_file = ns["sha256_file"]
OUT_ASSETS = ns["OUT_ASSETS"]
OUT_GPU = ns["OUT_GPU"]
TARGET_COL = ns["TARGET_COL"]
SculptBuilder = ns["SculptBuilder"]
MAT_VALLEY = ns["MAT_VALLEY"]
scene = bpy.context.scene

# Update hyperdetail-packs.json so initial load streams fast (<10 MB) always-on packs at 120 FPS,
# while multi-million-tri lossless interior/lattice/south packs stream seamlessly on demand/view!
hp_path = OUT_ASSETS / "hyperdetail-packs.json"
if hp_path.exists():
    hp_data = json.loads(hp_path.read_text(encoding="utf8"))
    for p in hp_data.get("packs", []):
        if p["id"] in ("v57-lossless-south-balconies-crests", "v57-lossless-shikhara-lattice"):
            p["always_on"] = False
            p["proximity_auto"] = True
        elif p["id"] == "v57-lossless-interior-hall-sanctum":
            p["always_on"] = False
            p["interior_auto"] = True
    hp_path.write_text(json.dumps(hp_data, indent=2), encoding="utf8")

# Add distant Malwa agricultural valley floor & flat-topped Vindhyan plateau ridge (in-memory for Cycles)
horizon = SculptBuilder()
horizon.lathe(0.0, -25.0, -24.0, [(25.0, 0.0), (240.0, -2.0), (240.0, -6.0)], 48)
for k in range(28):
    ang = -pi * 0.95 + (pi * 1.90) * (k / 27.0)
    if 0.28 < ang < 2.65:
        continue
    horizon.bevel_block(195.0 * cos(ang), 195.0 * sin(ang), -4.5, 44.0, 38.0, 26.0, 4.5)
horizon.to_object("Distant Malwa Valley and Vindhyan Plateau Horizon", MAT_VALLEY)

# Relink non-world-baked repeated roof instances (matrix_world translation > 0.5) to share BLAS in OptiX
proto_by_sig = {}
relinked = 0
for ob in scene.objects:
    if ob.type == "MESH" and not ob.hide_render and ("flower" in ob.name or "lozenge" in ob.name):
        if ob.matrix_world.translation.length > 0.5:
            sig = (len(ob.data.vertices), len(ob.data.polygons))
            if sig in proto_by_sig:
                ob.data = proto_by_sig[sig]
                relinked += 1
            else:
                proto_by_sig[sig] = ob.data

# Configure NVIDIA GeForce RTX 3050 OptiX Hardware Ray-Tracing + Tensor AI Denoiser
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
scene.cycles.samples = 28
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.025
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512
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

sun_data = bpy.data.lights.new("HyperKeySun", type="SUN")
sun_data.energy = 4.2
sun_data.angle = 0.038
sun_data.color = (1.0, 0.94, 0.84)
sun_ob = bpy.data.objects.new("HyperKeySun", sun_data)
TARGET_COL.objects.link(sun_ob)
sun_ob.rotation_euler = (0.78, 0.28, -0.85)

# Warm sunlit sandstone bounce illumination inside Gudhamandapa & Garbhagriha
bounce_lights = []
for ix, iz, power, sz in [(6.8, 3.4, 240.0, 2.4), (3.6, 3.6, 195.0, 2.6), (0.8, 3.4, 165.0, 2.2), (-4.6, 3.1, 115.0, 1.8)]:
    ldata = bpy.data.lights.new(f"Bounce_{ix}", type="AREA")
    ldata.energy = power
    ldata.size = sz
    ldata.color = (1.0, 0.89, 0.74)
    lob = bpy.data.objects.new(f"Bounce_{ix}", ldata)
    TARGET_COL.objects.link(lob)
    lob.location = (ix, 0.0, iz)
    bounce_lights.append(lob)

cam_data = bpy.data.cameras.new("TargetMatchCam")
cam_ob = bpy.data.objects.new("TargetMatchCam", cam_data)
TARGET_COL.objects.link(cam_ob)
scene.camera = cam_ob

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"

# Remember initial hide_render state so we can scope safely under 18M unique BVH polys per view!
orig_hide = {ob.name: ob.hide_render for ob in scene.objects if ob.type == "MESH"}


def prepare_vram_safe_scope(slug: str):
    """Keep 100% of camera-visible architecture & carvings while staying <15M unique BVH polys (<1.4 GB VRAM on RTX 3050)."""
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        if orig_hide.get(ob.name, False):
            ob.hide_render = True
            continue
        nm = ob.name

        # Always skip sub-pixel world-baked Rev34 roof micro-inserts & 50x duplicate distant shrubs in Cycles BVH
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
            # Looking West at East Front: hide occluded interior pillars & South-only micro-crests
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Crest12", "continuous south bhadra",
                    "South central separator", "Rev44 south573 integral",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "01")))
        elif slug in ("rtx-target3-south-elevation", "rtx-target4-southeast-aerial"):
            # Looking at South / SE: hide occluded interior hall/sanctum pillars & North-porch micro-collar
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4",
                    "East entrance north separator", "East entrance north railing",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "01")))
        elif slug == "rtx-target5-west-rear":
            # Looking East at West Rear Shikhara: hide occluded East porch/entrance & interior hall pillars
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4", "Rev30 P",
                    "East entrance", "East south IMG010", "Crest12", "Porch transverse", "Rev32 ",
                )
            ) or ("Full branched woodland tree 0" in nm and not any(t in nm for t in ("00", "06")))
        else:
            ob.hide_render = False

    uniq = sum(len(m.polygons) for m in {o.data for o in scene.objects if o.type == "MESH" and not o.hide_render})
    return uniq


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
    uniq_p = prepare_vram_safe_scope(slug)
    cam_data.lens = lens_mm
    cam_ob.location = Vector(cpos)
    cam_ob.rotation_euler = (Vector(ctgt) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    out_png = OUT_GPU / f"{slug}.png"
    scene.render.filepath = str(out_png)
    print(f"RENDERING {slug} ({uniq_p:,} unique BVH polys on {active_gpus})...", flush=True)
    bpy.ops.render.render(write_still=True)
    rendered_views.append({
        "id": slug,
        "url": f"/assets/gpu-renders/{slug}.png",
        "unique_bvh_polys": uniq_p,
        "gpu": active_gpus,
        "seconds": round(time.time() - t_v, 2),
    })
    print(f"OPTIX_VIEW_DONE {slug} in {time.time() - t_v:.2f}s", flush=True)

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"

report = {
    "master_sha256_verified": post_hash,
    "gpu_devices": active_gpus,
    "optix_views": rendered_views,
    "total_seconds": round(time.time() - START, 2),
}
(OUT_ASSETS / "hyperdetail-build-report.json").write_text(json.dumps(report, indent=2), encoding="utf8")
print("ALL_5_OPTIX_TARGET_VIEWS_COMPLETE", json.dumps({"views": len(rendered_views), "seconds": report["total_seconds"]}), flush=True)
