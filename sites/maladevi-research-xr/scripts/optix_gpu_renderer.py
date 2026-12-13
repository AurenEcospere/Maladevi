"""On-Demand NVIDIA GeForce RTX 3050 OptiX Hardware Ray-Traced Studio Renderer.

Strictly read-only against canonical v57 master (.blend is never saved).
Scopes visible collections to fit safely inside the RTX 3050 4,096 MiB VRAM ceiling
(avoiding the 211M un-instanced Workbench overflow documented in AGENTS.md),
enables NVIDIA OptiX RT Cores + OptiX Tensor-Core AI Denoiser, and writes a crisp
editorial studio plate to public/assets/gpu-renders/<preset>.png.
"""
from pathlib import Path
import sys
import json
import time
import bpy
from mathutils import Vector

START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
OUT_DIR = APP_ROOT / "public/assets/gpu-renders"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Parse preset argument after '--'
argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
preset = argv[0] if argv else "east-entrance-south-v57"
samples = int(argv[1]) if len(argv) > 1 else 24

PRESETS = {
    "east-entrance-south-v57": {
        "cam_pos": (18.6, -2.55, 3.65),
        "cam_target": (10.4, -2.35, 3.35),
        "fov_mm": 45.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06_V57_PROVISIONAL_IMG010_MIDDLE_TIER",
            "06_V56_PROVISIONAL_IMG010_NICHE_AND_ESTIMATED_REVEAL",
            "06K_EAST_ENTRANCE_SOUTH_SOURCE_RAILING",
            "06W_PORCH_3_ESTIMATED_STAGES",
        },
    },
    "porch-pillar-p4": {
        "cam_pos": (11.55, 2.35, 2.95),
        "cam_target": (9.55, 1.55, 2.75),
        "fov_mm": 50.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06_REV39_SOURCE_SPECIFIC_NORTH_FRONT_COLLAR",
            "06_REV40_IMG048_P4_UPPER_POT_UNCERTAIN",
            "06_REV41_P4_CAPITAL_FAMILY_UNCERTAIN",
            "06W_PORCH_4_ESTIMATED_STAGES",
        },
    },
    "east-entrance-north-img086": {
        "cam_pos": (17.2, 2.45, 3.45),
        "cam_target": (10.4, 2.45, 3.25),
        "fov_mm": 48.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06J_EAST_ENTRANCE_NORTH_ASSEMBLY",
            "06E_MANUALLY_TRACED_CARVING_STUDIES",
            "07_INTERPRETIVE_IMG086_SPINDLE",
        },
    },
    "mukhamandapa-porch": {
        "cam_pos": (19.5, -0.4, 4.1),
        "cam_target": (9.5, 0.0, 3.8),
        "fov_mm": 38.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06Y_SOURCE_LOCATED_PORCH_BLOCKS_REV32",
            "06X_ESTIMATED_SOURCE_REGISTRATION_REV31",
            "06V_SOURCE_LOCATED_EAST_PORCH_FASCIA_REV29",
            "06N_ESTIMATED_PORCH_FRONT_PENDANT_COMPLETION",
            "06W_PORCH_3_ESTIMATED_STAGES",
            "06W_PORCH_4_ESTIMATED_STAGES",
        },
    },
    "south-balcony-crest": {
        "cam_pos": (1.2, -13.5, 4.8),
        "cam_target": (0.6, -3.2, 4.6),
        "fov_mm": 42.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06_REV44_SOUTH573_TALL_PEDIMENT_UNCERTAIN",
            "06_REV45_SOUTH573_FRAME_STOCK_UNCERTAIN",
            "06_REV42_SOUTH_BALCONY_LAYOUT_UNCERTAIN",
            "06F_SOUTH_CENTRAL_ELEVATION_RESTORATION",
        },
    },
    "nw-rock-cut-junction": {
        "cam_pos": (5.5, 11.8, 6.2),
        "cam_target": (-4.5, 4.2, 3.4),
        "fov_mm": 35.0,
        "keep_collections": {
            "01_PLAN_TRACED_STRUCTURE",
            "02_PHOTO_BASED_ARCHITECTURE",
            "06_ROCK33_PROVISIONAL_PLAN_PARTITION",
            "04_ESTIMATED_ROCK_AND_SITE",
        },
    },
}

cfg = PRESETS.get(preset, PRESETS["east-entrance-south-v57"])

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)

# Clear animation data in memory only so frame evaluation doesn't re-enable heavy trees/roofs
for ob in scene.objects:
    if ob.animation_data:
        ob.animation_data_clear()

keep = cfg["keep_collections"]
kept_count = 0
for ob in scene.objects:
    if ob.type == "MESH":
        in_scope = any(c.name in keep for c in ob.users_collection) and not ob.hide_render
        ob.hide_render = not in_scope
        ob.hide_viewport = not in_scope
        if in_scope:
            kept_count += 1

# Configure NVIDIA GeForce RTX 3050 OptiX Hardware Ray-Tracing + Tensor AI Denoiser
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
active_gpu_names = []
for dev in prefs.devices:
    dev.use = dev.type == "OPTIX"
    if dev.use:
        active_gpu_names.append(f"{dev.name} ({dev.type})")

if not active_gpu_names:
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "CUDA"
        if dev.use:
            active_gpu_names.append(f"{dev.name} ({dev.type})")

scene.cycles.device = "GPU"
scene.cycles.samples = samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512

# Warm Auren Heritage Lab parchment studio illumination
world = bpy.data.worlds.new("AurenOptiXStudio")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.91, 0.89, 0.85, 1.0)
    bg.inputs[1].default_value = 0.75
scene.world = world

sun_data = bpy.data.lights.new("AurenKeySun", type="SUN")
sun_data.energy = 3.6
sun_data.angle = 0.045
sun_data.color = (1.0, 0.93, 0.83)
sun_ob = bpy.data.objects.new("AurenKeySun", sun_data)
scene.collection.objects.link(sun_ob)
sun_ob.rotation_euler = (0.82, 0.25, -0.95)

cam_data = bpy.data.cameras.new("AurenOptiXCam")
cam_data.lens = cfg["fov_mm"]
cam_ob = bpy.data.objects.new("AurenOptiXCam", cam_data)
scene.collection.objects.link(cam_ob)
cam_ob.location = Vector(cfg["cam_pos"])
direction = Vector(cfg["cam_target"]) - cam_ob.location
cam_ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_ob

scene.render.resolution_x = 960
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

out_file = OUT_DIR / f"{preset}.png"
scene.render.filepath = str(out_file)
bpy.ops.render.render(write_still=True)

meta = {
    "preset": preset,
    "output": f"/assets/gpu-renders/{preset}.png",
    "gpu_devices": active_gpu_names,
    "denoiser": "OPTIX_TENSOR_AI",
    "samples": samples,
    "scoped_v57_objects": kept_count,
    "render_seconds": round(time.time() - START, 2),
    "master_saved": False,
}
(OUT_DIR / f"{preset}.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
print("OPTIX_RENDER_SUCCESS", json.dumps(meta), flush=True)
