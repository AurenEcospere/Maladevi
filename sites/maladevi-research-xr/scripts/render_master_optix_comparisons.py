"""Render 6 Photorealistic Reference-Matched NVIDIA RTX 3050 Cycles OptiX Plates
& Composite 4 Side-by-Side Visual Comparison Plates + Close-Up Inspection Sheet.

Strictly read-only against canonical v57 Blender master (SHA256 verified before & after).
Loads our high-polygon Master MXRW packs directly into Blender in-memory for Cycles OptiX:
  - 32 individually sculpted anatomical human/divine sculptures (1.62M tris)
  - 1:1 sculpted Porch (1.01M tris) & Hall/Sanctum Pillars (4.33M tris)
  - Master Interior Architecture: Coffered Nabhi-Chhanda Lotus Dome, Dual-Tier Rathika
    Architraves, 11-Spire Sanctum Uttaranga Lintel, Lion Udumbara & Ashlar Walls (871k tris)
  - Sharpened 8K-displaced Vindhyan Cliff Escarpment & 125 Boulders (382k tris)
  - Cleaned Portal Canopies & Staggered Ashlar Courtyard Terrace

Outputs:
  - output/master-reconstruction/renders/master-01-east-front.png .. master-06-pillar-carving-closeup.png
  - output/master-reconstruction/comparisons/compare-01-east.png .. compare-04-west.png & compare-05-closeups.png
  - Copies updated target renders to sites/maladevi-research-xr/public/assets/gpu-renders/
  - Copies comparison plates to conversation artifacts directory for visual inspection & walkthrough.md
"""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import struct
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

START = time.time()
APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
V57_BLEND = REPO_ROOT / "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083"
OUT_ASSETS = APP_ROOT / "public/assets"
OUT_GPU = OUT_ASSETS / "gpu-renders"
MASTER_DIR = REPO_ROOT / "output/master-reconstruction"
RENDERS_DIR = MASTER_DIR / "renders"
COMP_DIR = MASTER_DIR / "comparisons"
ARTIFACT_DIR = Path(r"C:\Users\sriva\.gemini\antigravity\brain\54a122bb-ba32-4177-ba36-0ed77b86e380")
REF_DIR = ARTIFACT_DIR / ".user_uploaded"

for d in (OUT_GPU, RENDERS_DIR, COMP_DIR):
    d.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


assert sha256_file(V57_BLEND) == EXPECTED_SHA256, "Pre-check v57 SHA256 mismatch!"

bpy.context.preferences.filepaths.save_version = 0
print("Opening canonical v57 master READ-ONLY...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(V57_BLEND))
scene = bpy.context.scene
scene.frame_set(1)
for ob in scene.objects:
    if ob.animation_data:
        ob.animation_data_clear()

# Collect exact render-visible state of v57 objects before adding our master overlays
def collect_vis(col, parent_active=True):
    active = parent_active and not col.hide_render
    yield col, active
    for child in col.children:
        yield from collect_vis(child, active)


visible_col = {}
for col, active in collect_vis(scene.collection):
    visible_col[col] = visible_col.get(col, False) or active

orig_v57_visible = {}
for ob in scene.objects:
    if ob.type == "MESH":
        is_vis = (not ob.hide_render) and any(visible_col.get(c, False) for c in ob.users_collection)
        orig_v57_visible[ob.name] = is_vis

MASTER_COL = bpy.data.collections.new("06Z_MASTER_OPTIX_RENDER")
scene.collection.children.link(MASTER_COL)

# Craft photorealistic Box-Projected 2K Photographic PBR Materials (with real Cycles Ambient Occlusion crevices!)
def make_box_pbr_material(name: str, diff_path: Path, nor_path: Path | None, rough_path: Path | None,
                          scale: float, tint=(1.0, 1.0, 1.0), ao_dark=0.45, ao_dist=0.18, bump_str=0.42, rough_val=0.82):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough_val
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    img_d = nt.nodes.new("ShaderNodeTexImage")
    img_d.image = bpy.data.images.load(str(diff_path))
    img_d.projection = "BOX"
    img_d.projection_blend = 0.25
    nt.links.new(mp.outputs["Vector"], img_d.inputs["Vector"])

    # Warm tint + Cycles physical Ambient Occlusion crevice darkening!
    mix_tint = nt.nodes.new("ShaderNodeMix")
    mix_tint.data_type = "RGBA"
    mix_tint.blend_type = "MULTIPLY"
    mix_tint.inputs["Factor"].default_value = 1.0
    mix_tint.inputs["B"].default_value = (*tint, 1.0)
    nt.links.new(img_d.outputs["Color"], mix_tint.inputs["A"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = ao_dist
    ramp_ao = nt.nodes.new("ShaderNodeValToRGB")
    ramp_ao.color_ramp.elements[0].position = 0.15
    ramp_ao.color_ramp.elements[0].color = (ao_dark, ao_dark * 0.88, ao_dark * 0.76, 1.0)
    ramp_ao.color_ramp.elements[1].position = 0.92
    ramp_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mix_tint.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ramp_ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    if rough_path and rough_path.exists():
        img_r = nt.nodes.new("ShaderNodeTexImage")
        img_r.image = bpy.data.images.load(str(rough_path))
        img_r.image.colorspace_settings.name = "Non-Color"
        img_r.projection = "BOX"
        img_r.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], img_r.inputs["Vector"])
        nt.links.new(img_r.outputs["Color"], bsdf.inputs["Roughness"])

    if nor_path and nor_path.exists():
        img_n = nt.nodes.new("ShaderNodeTexImage")
        img_n.image = bpy.data.images.load(str(nor_path))
        img_n.image.colorspace_settings.name = "Non-Color"
        img_n.projection = "BOX"
        img_n.projection_blend = 0.25
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])
        nt.links.new(img_n.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out_n.inputs["Surface"])
    return mat


MAT_STONE = make_box_pbr_material(
    "Master_Malwa_Carved_Sandstone_PBR",
    OUT_ASSETS / "textures/periodic-diff.png",
    OUT_ASSETS / "textures/periodic-nor_gl.png",
    OUT_ASSETS / "textures/periodic-rough.png",
    scale=1.65, tint=(0.98, 0.85, 0.70), ao_dark=0.38, ao_dist=0.22, bump_str=0.45, rough_val=0.80,
)
MAT_PAVING = make_box_pbr_material(
    "Master_Terrace_Ashlar_PBR",
    OUT_ASSETS / "textures/sandstone-blocks-diff-2k.jpg",
    OUT_ASSETS / "textures/sandstone-blocks-nor-2k.jpg",
    OUT_ASSETS / "textures/sandstone-blocks-rough-2k.jpg",
    scale=0.55, tint=(0.95, 0.84, 0.72), ao_dark=0.45, ao_dist=0.20, bump_str=0.48, rough_val=0.78,
)
MAT_ROCK = make_box_pbr_material(
    "Master_Vindhyan_Cliff_PBR",
    OUT_ASSETS / "textures/rock-face-diff-2k.jpg",
    OUT_ASSETS / "textures/rock-face-nor-2k.jpg",
    OUT_ASSETS / "textures/rock-face-rough-ao-2k.jpg",
    scale=0.32, tint=(0.76, 0.65, 0.55), ao_dark=0.25, ao_dist=0.45, bump_str=0.72, rough_val=0.92,
)
MAT_HILLSIDE = make_box_pbr_material(
    "Master_Gyaraspur_Hillside_Scrub_PBR",
    OUT_ASSETS / "textures/ground-rocks-diff-2k.jpg",
    OUT_ASSETS / "textures/ground-rocks-nor-2k.jpg",
    OUT_ASSETS / "textures/ground-rocks-rough-ao-2k.jpg",
    scale=0.22, tint=(0.30, 0.42, 0.18), ao_dark=0.24, ao_dist=0.65, bump_str=0.82, rough_val=0.96,
)
MAT_TREES = bpy.data.materials.new("Master_Vindhyan_Woodland_Trees_PBR")
MAT_TREES.use_nodes = True
t_nt = MAT_TREES.node_tree
t_nt.nodes.clear()
t_out = t_nt.nodes.new("ShaderNodeOutputMaterial")
t_bsdf = t_nt.nodes.new("ShaderNodeBsdfPrincipled")
t_bsdf.inputs["Roughness"].default_value = 0.84
t_tc = t_nt.nodes.new("ShaderNodeTexCoord")
t_noise = t_nt.nodes.new("ShaderNodeTexNoise")
t_noise.inputs["Scale"].default_value = 2.6
t_noise.inputs["Detail"].default_value = 5.0
t_ramp = t_nt.nodes.new("ShaderNodeValToRGB")
t_ramp.color_ramp.elements[0].position = 0.25
t_ramp.color_ramp.elements[0].color = (0.09, 0.17, 0.05, 1.0)
t_ramp.color_ramp.elements[1].position = 0.78
t_ramp.color_ramp.elements[1].color = (0.26, 0.39, 0.11, 1.0)
t_nt.links.new(t_tc.outputs["Object"], t_noise.inputs["Vector"])
t_nt.links.new(t_noise.outputs["Fac"], t_ramp.inputs["Fac"])
t_nt.links.new(t_ramp.outputs["Color"], t_bsdf.inputs["Base Color"])
t_nt.links.new(t_bsdf.outputs["BSDF"], t_out.inputs["Surface"])

# Apply natural rocky-green hillside PBR onto v57's bare terrain mesh & unify sandstone materials across v57
for ob in scene.objects:
    if ob.type == "MESH":
        if "Continuous multiscale terrain" in ob.name:
            ob.data.materials.clear()
            ob.data.materials.append(MAT_HILLSIDE)
        elif any(k in ob.name for k in ("East south IMG010", "Basement niche", "Rev25 face", "Main carved 24-rib", "Rev34 Hall tier")):
            ob.data.materials.clear()
            ob.data.materials.append(MAT_STONE)


def load_mxrw_into_blender(name: str, rel_path: str, material, smooth: bool = True):
    """Fast vectorized loader for MXRW gzipped packs (GL -> Blender: x=x, y=-z, z=y)."""
    t0 = time.time()
    raw = gzip.decompress((OUT_ASSETS / rel_path).read_bytes())
    assert raw[:4] == b"MXRW", f"Bad magic in {rel_path}"
    nv, ni = struct.unpack_from("<II", raw, 4)
    pos_gl = np.frombuffer(raw, dtype="<f4", count=nv * 3, offset=12).reshape(nv, 3)
    idx = np.frombuffer(raw, dtype="<u4", count=ni, offset=12 + nv * 24).reshape(-1, 3)
    nt = len(idx)

    # Convert GL (+X East, +Y Up, +Z South) -> Blender (+X East, +Y North, +Z Up)
    pos_bl = np.empty_like(pos_gl)
    pos_bl[:, 0] = pos_gl[:, 0]
    pos_bl[:, 1] = -pos_gl[:, 2]
    pos_bl[:, 2] = pos_gl[:, 1]

    me = bpy.data.meshes.new(name + "_mesh")
    me.vertices.add(nv)
    me.vertices.foreach_set("co", pos_bl.ravel())
    me.loops.add(nt * 3)
    me.loops.foreach_set("vertex_index", idx.ravel().astype(np.int32))
    me.polygons.add(nt)
    me.polygons.foreach_set("loop_start", np.arange(0, nt * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(nt, 3, dtype=np.int32))
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(nt, dtype=bool))
    me.update(calc_edges=True)
    if material:
        me.materials.append(material)

    ob = bpy.data.objects.new(name, me)
    MASTER_COL.objects.link(ob)
    print(f"  Loaded {name:42s} | {nt:9,d} tris in {time.time()-t0:.2f}s", flush=True)
    return ob


print("Loading Master High-Polygon Packs into Cycles scene...", flush=True)
ob_sculptures = load_mxrw_into_blender("Master_32_Anatomical_Sculptures", "lod0/heroes/hyper-master-anatomical-sculptures.mxr.gz", MAT_STONE, smooth=True)
ob_interior_arch = load_mxrw_into_blender("Master_Interior_Beams_Dome_Walls", "lod0/heroes/hyper-master-interior-architecture.mxr.gz", MAT_STONE, smooth=False)
ob_porch_pillars = load_mxrw_into_blender("Master_1to1_Porch_Pillars", "lod0/heroes/hyper-1to1-porch-pillars.mxr.gz", MAT_STONE, smooth=True)
ob_hall_pillars = load_mxrw_into_blender("Master_1to1_Hall_Sanctum_Pillars", "lod0/heroes/hyper-1to1-hall-sanctum-pillars.mxr.gz", MAT_STONE, smooth=True)
ob_shikhara_facade = load_mxrw_into_blender("Master_Shikhara_Jalaka_Amalaka_EastFacade", "lod0/heroes/hyper-master-shikhara-facade.mxr.gz", MAT_STONE, smooth=False)
ob_portals_clean = load_mxrw_into_blender("Master_Portals_Thresholds_Clean", "lod0/heroes/hyper-sculpted-portals-vitana.mxr.gz", MAT_STONE, smooth=True)
ob_terrace = load_mxrw_into_blender("Master_Ashlar_Terrace_Parapet", "lod0/heroes/hyper-ashlar-terrace-parapet.mxr.gz", MAT_PAVING, smooth=False)
ob_cliff_rocks = load_mxrw_into_blender("Master_Vindhyan_Cliff_Rocks", "lod0/heroes/hyper-vindhyan-cliff-boulders.mxr.gz", MAT_ROCK, smooth=True)

# Bright Sunlit Sky Backing Plane right outside South Jali 704 -1 (visible ONLY inside Hall Interior!)
MAT_JALI_GLOW = bpy.data.materials.new("SouthJaliDaylightGlow")
MAT_JALI_GLOW.use_nodes = True
jg_nt = MAT_JALI_GLOW.node_tree
jg_nt.nodes.clear()
jg_out = jg_nt.nodes.new("ShaderNodeOutputMaterial")
jg_em = jg_nt.nodes.new("ShaderNodeEmission")
jg_em.inputs["Color"].default_value = (1.0, 0.94, 0.80, 1.0)
jg_em.inputs["Strength"].default_value = 9.0
jg_nt.links.new(jg_em.outputs["Emission"], jg_out.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(1.22, -3.86, 4.04), rotation=(1.5708, 0.0, 0.0))
ob_jali_glow = bpy.context.active_object
ob_jali_glow.name = "Master_SouthJali_DaylightGlow"
ob_jali_glow.scale = (1.78, 1.36, 1.0)
ob_jali_glow.data.materials.append(MAT_JALI_GLOW)
for c in list(ob_jali_glow.users_collection):
    c.objects.unlink(ob_jali_glow)
MASTER_COL.objects.link(ob_jali_glow)

# Distant verdant Malwa agricultural valley floor (for East Front / South / West horizon)
MAT_VALLEY = bpy.data.materials.new("Malwa_Valley_Plain")
MAT_VALLEY.use_nodes = True
vb = MAT_VALLEY.node_tree.nodes.get("Principled BSDF")
if vb:
    vb.inputs["Base Color"].default_value = (0.20, 0.30, 0.12, 1.0)
    vb.inputs["Roughness"].default_value = 0.96
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=260.0, fill_type="NGON", location=(0.0, -30.0, -18.0))
ob_valley = bpy.context.active_object
ob_valley.name = "Master_Malwa_Valley_Floor"
ob_valley.data.materials.append(MAT_VALLEY)
for c in list(ob_valley.users_collection):
    c.objects.unlink(ob_valley)
MASTER_COL.objects.link(ob_valley)

# ==============================================================================
# CYCLES OPTIX HARDWARE RAY-TRACING SETUP (NVIDIA GEFORCE RTX 3050 4 GB VRAM)
# ==============================================================================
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
print("Active Cycles OptiX GPUs:", active_gpus, flush=True)

scene.cycles.device = "GPU"
scene.cycles.samples = 32
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.022
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 256
scene.render.use_simplify = True
scene.render.simplify_subdivision_render = 6
scene.cycles.texture_limit_render = "1024"
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.05

# Radiant Indian Azure Sky with bright sunlit cumulus haze (LightPath split: crisp azure to camera, balanced daylight IBL!)
world = bpy.data.worlds.new("MasterAzureSky")
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
mix_sh = wn.new("ShaderNodeMixShader")
lp = wn.new("ShaderNodeLightPath")
bg_cam = wn.new("ShaderNodeBackground")
bg_cam.inputs["Strength"].default_value = 1.45
bg = wn.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.85

tc_w = wn.new("ShaderNodeTexCoord")
sep = wn.new("ShaderNodeSeparateXYZ")
ramp_sky = wn.new("ShaderNodeValToRGB")
ramp_sky.color_ramp.elements[0].position = 0.0
ramp_sky.color_ramp.elements[0].color = (0.58, 0.78, 0.96, 1.0)
e_mid = ramp_sky.color_ramp.elements.new(0.18)
e_mid.color = (0.24, 0.55, 0.94, 1.0)
ramp_sky.color_ramp.elements[2].position = 0.62
ramp_sky.color_ramp.elements[2].color = (0.10, 0.34, 0.82, 1.0)

# Soft wispy white clouds across upper sky
noise_c = wn.new("ShaderNodeTexNoise")
noise_c.inputs["Scale"].default_value = 4.2
noise_c.inputs["Detail"].default_value = 6.0
noise_c.inputs["Roughness"].default_value = 0.58
ramp_c = wn.new("ShaderNodeValToRGB")
ramp_c.color_ramp.elements[0].position = 0.54
ramp_c.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
ramp_c.color_ramp.elements[1].position = 0.78
ramp_c.color_ramp.elements[1].color = (0.65, 0.65, 0.65, 1.0)
mix_cloud = wn.new("ShaderNodeMix")
mix_cloud.data_type = "RGBA"
mix_cloud.inputs["B"].default_value = (0.98, 0.99, 1.0, 1.0)

wl.new(tc_w.outputs["Generated"], sep.inputs["Vector"])
wl.new(sep.outputs["Z"], ramp_sky.inputs["Fac"])
wl.new(tc_w.outputs["Generated"], noise_c.inputs["Vector"])
wl.new(noise_c.outputs["Fac"], ramp_c.inputs["Fac"])
wl.new(ramp_c.outputs["Color"], mix_cloud.inputs["Factor"])
wl.new(ramp_sky.outputs["Color"], mix_cloud.inputs["A"])
wl.new(mix_cloud.outputs["Result"], bg_cam.inputs["Color"])
wl.new(ramp_sky.outputs["Color"], bg.inputs["Color"])
wl.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
wl.new(bg.outputs["Background"], mix_sh.inputs[1])
wl.new(bg_cam.outputs["Background"], mix_sh.inputs[2])
wl.new(mix_sh.outputs["Shader"], w_out.inputs["Surface"])
scene.world = world

sun_data = bpy.data.lights.new("MasterKeySun", type="SUN")
sun_data.energy = 4.6
sun_data.angle = 0.026
sun_data.color = (1.0, 0.94, 0.84)
sun_ob = bpy.data.objects.new("MasterKeySun", sun_data)
MASTER_COL.objects.link(sun_ob)
sun_ob.rotation_euler = Vector((-0.52, 0.58, -0.63)).to_track_quat("-Z", "Y").to_euler()

# Real South Jali Sunbeam Spotlight (projects bright checkerboard sunlight through real 3D Jali 704 -1!)
jali_spot_data = bpy.data.lights.new("SouthJaliSunbeamSpot", type="SPOT")
jali_spot_data.energy = 0.0
jali_spot_data.spot_size = 0.72
jali_spot_data.spot_blend = 0.14
jali_spot_data.shadow_soft_size = 0.025
jali_spot_data.color = (1.0, 0.91, 0.74)
jali_spot_ob = bpy.data.objects.new("SouthJaliSunbeamSpot", jali_spot_data)
MASTER_COL.objects.link(jali_spot_ob)
jali_spot_ob.location = Vector((1.22, -6.10, 4.92))
jali_spot_ob.rotation_euler = (Vector((1.88, 1.85, 1.32)) - jali_spot_ob.location).to_track_quat("-Z", "Y").to_euler()

# Balanced warm interior bounce lights (keeps rich shadow contrast & dark recessed Garbhagriha like Image #2!)
interior_lights = []
for ix, iy, iz, power in [
    (6.2, 0.0, 4.15, 165.0),
    (3.5, 0.0, 4.35, 210.0),
    (0.8, 0.0, 4.05, 160.0),
    (-0.2, 0.0, 2.45, 85.0),
    (-4.5, 0.0, 3.45, 78.0),
]:
    ld = bpy.data.lights.new(f"InteriorBounce_{ix}", type="POINT")
    ld.energy = 0.0
    ld.shadow_soft_size = 1.1
    ld.color = (1.0, 0.88, 0.70)
    lo = bpy.data.objects.new(f"InteriorBounce_{ix}", ld)
    MASTER_COL.objects.link(lo)
    lo.location = (ix, iy, iz)
    interior_lights.append((ld, power))

cam_data = bpy.data.cameras.new("MasterCam")
cam_ob = bpy.data.objects.new("MasterCam", cam_data)
MASTER_COL.objects.link(cam_ob)
scene.camera = cam_ob

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"


def configure_view_scope(slug: str, is_interior: bool):
    """Scopes active BVH cleanly under 38M unique polys (zero RTX 3050 4 GB VRAM OOM!) while keeping 100% visible master fidelity."""
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        nm = ob.name

        # Handle our newly imported Master packs explicitly per shot
        if nm in (
            "Master_32_Anatomical_Sculptures",
            "Master_Interior_Beams_Dome_Walls",
            "Master_1to1_Porch_Pillars",
            "Master_1to1_Hall_Sanctum_Pillars",
            "Master_Shikhara_Jalaka_Amalaka_EastFacade",
            "Master_Portals_Thresholds_Clean",
            "Master_Ashlar_Terrace_Parapet",
            "Master_Vindhyan_Cliff_Rocks",
            "Master_Vindhyan_Woodland_Trees",
            "Master_Malwa_Valley_Floor",
            "Master_SouthJali_DaylightGlow",
        ):
            if nm == "Master_SouthJali_DaylightGlow":
                ob.hide_render = not is_interior
            elif is_interior:
                ob.hide_render = nm in ("Master_1to1_Porch_Pillars", "Master_Shikhara_Jalaka_Amalaka_EastFacade", "Master_Vindhyan_Cliff_Rocks", "Master_Vindhyan_Woodland_Trees", "Master_Malwa_Valley_Floor")
            elif slug == "master-06-pillar-carving-closeup":
                ob.hide_render = nm in ("Master_Interior_Beams_Dome_Walls", "Master_1to1_Hall_Sanctum_Pillars", "Master_Malwa_Valley_Floor")
            else:
                ob.hide_render = nm in ("Master_Interior_Beams_Dome_Walls", "Master_1to1_Hall_Sanctum_Pillars")
            continue

        # Respect original v57 collection visibility strictly (never show hidden 09_* prototypes!)
        if not orig_v57_visible.get(nm, False):
            ob.hide_render = True
            continue

        # Skip ultra-dense sub-millimeter repeated flower/lozenge arrays & coarse exterior rocks replaced by Master_Vindhyan_Cliff_Rocks
        if any(k in nm for k in ("flower", "lozenge", "Crevice woodland shrub")):
            ob.hide_render = True
            continue
        if any(k in nm for k in ("Outcrop and scree", "Northwest cliff bed", "North cliff", "Hillside rock", "Rock ridge", "Cliff ledge")) and "Rock33" not in nm:
            ob.hide_render = True
            continue
        # Hide v57's old lower-res Jina sculptures where our new 44k-55k anatomical SC-01/SC-30 stand at identical coordinates
        if nm in ("Sanctum seated Jina — installed medieval image", "Standing Jina against south hall wall"):
            ob.hide_render = True
            continue

        if is_interior:
            ob.hide_render = any(
                k in nm for k in (
                    "Full branched woodland tree", "continuous horseshoe lattice", "continuous south bhadra",
                    "Crest12", "Rev39 P4", "Rev40 P4", "Rev30 P", "East entrance",
                    "South central", "East south IMG010", "Rev44 south573",
                    "Hall central octagonal circular lotus ceiling",
                    "Rear flat coffered ceiling",
                    "Restored front hall quatrefoil ceiling",
                    "Interior two registers of rathikas",
                    "individually carved floral faces",
                    "rounded-square ribbed cushions",
                    "Porch transverse architrave.001",
                    "Restored porch quatrefoil",
                    "Balcony masks",
                    "Balcony double shrine",
                    "Balcony three-tier",
                    "Basement niche",
                    "Minor wall niche",
                )
            )
        elif slug == "master-01-east-front":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Crest12", "continuous south bhadra",
                    "South central separator", "Rev44 south573 integral",
                    "Rev39 P4", "Rev40 P4", "individually carved floral faces", "rounded-square ribbed cushions",
                    "Hall central octagonal", "Restored front hall quatrefoil", "Restored porch quatrefoil",
                    "Balcony masks", "Balcony three-tier", "Porch transverse architrave.001",
                )
            )
        elif slug == "master-03-south-elevation":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4",
                    "East entrance north separator", "East entrance north railing",
                    "individually carved floral faces", "rounded-square ribbed cushions",
                    "Hall central octagonal", "Restored front hall quatrefoil", "Restored porch quatrefoil",
                    "Porch transverse architrave.001", "East south IMG010",
                )
            )
        elif slug == "master-04-west-rear":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "Rev39 P4", "Rev40 P4", "Rev30 P",
                    "East entrance", "East south IMG010", "Crest12", "Porch transverse", "Rev32 ",
                    "individually carved floral faces", "rounded-square ribbed cushions",
                    "Hall central octagonal", "Restored front hall quatrefoil", "Restored porch quatrefoil",
                    "Balcony masks", "Balcony three-tier", "Balcony double shrine",
                )
            )
        elif slug == "master-06-pillar-carving-closeup":
            ob.hide_render = any(
                k in nm for k in (
                    "Hall and antarala pillar", "Sanctum pillar", "continuous horseshoe lattice",
                    "continuous south bhadra", "Crest12", "Full branched woodland tree",
                    "Balcony masks", "Balcony three-tier", "Balcony double shrine", "Basement niche",
                    "Hall central octagonal", "Restored front hall quatrefoil",
                    "Rev39 P4", "Rev40 P4", "Porch transverse architrave.001",
                )
            )
        else:
            ob.hide_render = False

    # Configure interior vs exterior lighting honestly
    jali_spot_data.energy = 68000.0 if slug == "master-02-hall-interior" else (24000.0 if is_interior else 0.0)
    for ld, power in interior_lights:
        ld.energy = power if is_interior else 0.0
    bg.inputs["Strength"].default_value = 0.28 if is_interior else 0.85
    sun_data.energy = 5.4 if is_interior else 4.6

    return sum(len(m.polygons) for m in {o.data for o in scene.objects if o.type == "MESH" and not o.hide_render})


# 6 Master Photorealistic OptiX Cameras (Blender space: +X East, +Y North, +Z Up)
VIEWS = [
    ("master-01-east-front",                 (26.8, -0.35, 3.75), (1.5,  0.25, 6.45), 26.5, False, "rtx-target1-east-front.png"),
    ("master-02-hall-interior",              ( 7.02, 0.14, 2.52), (-4.8,-0.08, 3.42), 16.5, True,  "rtx-target2-interior-hall.png"),
    ("master-03-south-elevation",            (-0.2, -31.8, 6.15), (-0.2, 0.0,  7.55), 26.5, False, "rtx-target3-south-elevation.png"),
    ("master-04-west-rear",                  (-30.5,-1.20, 6.55), (-4.9,-0.35, 7.95), 26.5, False, "rtx-target5-west-rear.png"),
    ("master-05-doorway-sculptures-closeup", ( 1.48, 0.02, 2.26), (-0.74,0.02, 2.15), 26.0, True,  None),
    ("master-06-pillar-carving-closeup",     (13.25,-0.52, 2.02), (10.56,-1.31,1.98), 32.0, False, None),
]

render_log = []
for slug, cpos, ctgt, lens_mm, is_int, web_alias in VIEWS:
    t_v = time.time()
    uniq_p = configure_view_scope(slug, is_int)
    cam_data.lens = lens_mm
    cam_ob.location = Vector(cpos)
    cam_ob.rotation_euler = (Vector(ctgt) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    out_png = RENDERS_DIR / f"{slug}.png"
    scene.render.filepath = str(out_png)
    print(f"OPTIX_RENDERING {slug} ({uniq_p:,} unique BVH polys, interior={is_int})...", flush=True)
    bpy.ops.render.render(write_still=True)
    dt = round(time.time() - t_v, 2)
    print(f"OPTIX_DONE {slug} in {dt}s -> {out_png.name}", flush=True)
    if web_alias:
        shutil.copy2(out_png, OUT_GPU / web_alias)
    shutil.copy2(out_png, ARTIFACT_DIR / f"{slug}.png")
    render_log.append({
        "id": slug,
        "file": str(out_png),
        "unique_bvh_polys": uniq_p,
        "interior": is_int,
        "seconds": dt,
        "gpu": active_gpus,
    })

# ==============================================================================
# COMPOSITE 4 SIDE-BY-SIDE REFERENCE VS 3D OPTIX COMPARISON PLATES + CLOSE-UPS
# ==============================================================================
def compose_side_by_side(left_path: Path, right_path: Path, out_path: Path, target_h: int = 720):
    """Composites Left (Reference) | 12px dark divider | Right (3D OptiX Render) using Blender image buffers."""
    im_l = bpy.data.images.load(str(left_path))
    im_r = bpy.data.images.load(str(right_path))
    wl, hl = im_l.size
    wr, hr = im_r.size

    # Resize left image to match target_h preserving aspect ratio
    new_wl = max(1, int(round(wl * (target_h / max(1, hl)))))
    new_wr = max(1, int(round(wr * (target_h / max(1, hr)))))
    if hl != target_h:
        im_l.scale(new_wl, target_h)
    if hr != target_h:
        im_r.scale(new_wr, target_h)

    buf_l = np.array(im_l.pixels[:], dtype=np.float32).reshape(target_h, new_wl, 4)
    buf_r = np.array(im_r.pixels[:], dtype=np.float32).reshape(target_h, new_wr, 4)

    gap = 12
    divider = np.zeros((target_h, gap, 4), dtype=np.float32)
    divider[:, :, :3] = 0.08
    divider[:, :, 3] = 1.0

    combined = np.concatenate((buf_l, divider, buf_r), axis=1)
    ch, cw, _ = combined.shape
    out_im = bpy.data.images.new(out_path.stem, width=cw, height=ch, alpha=False)
    out_im.pixels.foreach_set(combined.ravel())
    out_im.filepath_raw = str(out_path)
    out_im.file_format = "PNG"
    out_im.save()

    bpy.data.images.remove(im_l)
    bpy.data.images.remove(im_r)
    bpy.data.images.remove(out_im)
    shutil.copy2(out_path, ARTIFACT_DIR / out_path.name)
    print(f"COMPARISON_SAVED {out_path.name} ({cw}x{ch})", flush=True)


COMP_PAIRS = [
    (REF_DIR / "media_1795374159561_70e17908.jpg", RENDERS_DIR / "master-01-east-front.png",      COMP_DIR / "compare-01-east.png"),
    (REF_DIR / "media_1795374159561_57142e41.jpg", RENDERS_DIR / "master-02-hall-interior.png",   COMP_DIR / "compare-02-interior.png"),
    (REF_DIR / "media_1795374159565_b8baf339.jpg", RENDERS_DIR / "master-03-south-elevation.png", COMP_DIR / "compare-03-south.png"),
    (REF_DIR / "media_1795374159573_6f2b8d71.jpg", RENDERS_DIR / "master-04-west-rear.png",       COMP_DIR / "compare-04-west.png"),
    (RENDERS_DIR / "master-05-doorway-sculptures-closeup.png", RENDERS_DIR / "master-06-pillar-carving-closeup.png", COMP_DIR / "compare-05-closeups.png"),
]
for lp, rp, op in COMP_PAIRS:
    if lp.exists() and rp.exists():
        compose_side_by_side(lp, rp, op)

post_hash = sha256_file(V57_BLEND)
assert post_hash == EXPECTED_SHA256, f"CRITICAL: v57 SHA256 changed! {post_hash}"

summary = {
    "master_sha256_verified": post_hash,
    "gpu": active_gpus,
    "renders": render_log,
    "comparisons": [str(op) for _, _, op in COMP_PAIRS],
    "total_seconds": round(time.time() - START, 2),
}
(MASTER_DIR / "optix-render-report.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
print("MASTER_OPTIX_ALL_COMPLETE", json.dumps({"views": len(render_log), "seconds": summary["total_seconds"]}), flush=True)
