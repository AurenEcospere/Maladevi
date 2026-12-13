"""Canonical Blender Master Upgrade & 16-View 1920x1080 All-Sides Eevee GPU Renderer.

Workspace: c:\\Users\\sriva\\Documents\\ChatGPT\\Maladevi
Governance:
- Preserves the single canonical working .blend rule (AGENTS.md):
  sets per-process `bpy.context.preferences.filepaths.save_version = 0` before saving
  so ZERO .blend1 backups are created, and NEVER mutates global user preferences.
- Runs fresh-reopen integrity verification in a separate Blender process
  (`--factory-startup --python-exit-code 1`) before rendering all 16 1080p views.
- Polls NVIDIA GPU VRAM/temp/util and Blender RAM continuously via telemetry thread.

Usage:
    python scripts/upgrade/run_upgrade_and_render_1080p.py upgrade
    python scripts/upgrade/run_upgrade_and_render_1080p.py render
    python scripts/upgrade/run_upgrade_and_render_1080p.py all
    python scripts/upgrade/run_upgrade_and_render_1080p.py render --periods current_2026 --views 04_north_nw,06_nadir_roof
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

WORKSPACE = Path(r"c:\Users\sriva\Documents\ChatGPT\Maladevi")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
CANONICAL_BLEND = WORKSPACE / "output" / "blender-reconstruction" / "Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
UPGRADE_DIR = Path(__file__).resolve().parent
LOGS_DIR = WORKSPACE / "logs"
RENDERS_DIR = WORKSPACE / "renders" / "stage_1_3_all_sides_1080p"

EXPECTED_ERA_COLLECTIONS = (
    "10_ERA_COMPLETE_ONLY",
    "11_ERA_JUNGLE_DESTROYED",
    "11_12_DAMAGE_CORE_EXPOSED",
    "12_ERA_PRESENT_2026",
    "13_ENV_SHARED_SITE",
)

# Consistent unobstructed 4-side + SE overview + nadir roof camera suite
# Verified clear of North cliff (Z_max=18.47m) & West Rock33 (Z_max=13.92m, Y in [-10.8, 10.3])
CAMERA_VIEWS: list[dict[str, Any]] = [
    {
        "key": "01_east_front",
        "label": "East / Front Elevation",
        "pos": [35.0, -7.5, 9.8],
        "target": [2.0, 0.5, 5.2],
        "lens": 30.0,
        "exposure": 0.30,
        "periods": ["complete", "jungle_destroyed", "current_2026"],
    },
    {
        "key": "02_south",
        "label": "South Elevation & Two-Tier Bastion",
        "pos": [0.0, -39.0, 9.5],
        "target": [-0.5, 0.0, 4.6],
        "lens": 28.0,
        "exposure": 0.30,
        "periods": ["complete", "jungle_destroyed", "current_2026"],
    },
    {
        "key": "03_west_rear",
        "label": "West / Rear Shikhara & Bedrock Contact",
        "pos": [-25.0, -14.0, 16.4],
        "target": [-5.0, -0.2, 6.9],
        "lens": 25.0,
        "exposure": 0.32,
        "periods": ["complete", "jungle_destroyed", "current_2026"],
    },
    {
        "key": "04_north_nw",
        "label": "North / NW Elevated Cliff Chasm",
        "pos": [-16.5, 24.5, 27.0],
        "target": [-0.5, 1.2, 5.8],
        "lens": 32.0,
        "exposure": 0.32,
        "periods": ["complete", "jungle_destroyed", "current_2026"],
    },
    {
        "key": "05_se_overview",
        "label": "Southeast 3/4 Aerial Overview",
        "pos": [38.0, -40.0, 25.0],
        "target": [3.5, 1.0, 3.8],
        "lens": 31.0,
        "exposure": 0.28,
        "periods": ["complete", "jungle_destroyed", "current_2026"],
    },
    {
        "key": "06_nadir_roof",
        "label": "Nadir Top-Down Roof & Collapse Holes",
        "pos": [1.5, -1.5, 32.0],
        "target": [1.5, 0.0, 5.5],
        "lens": 36.0,
        "exposure": 0.30,
        "periods": ["current_2026"],
    },
]

PERIOD_PREFIX = {
    "complete": "complete",
    "jungle_destroyed": "jungle",
    "current_2026": "current",
}

PERIOD_LIGHTING = {
    "complete": {
        "sun_dir": [0.58, -0.50, 0.64],
        "sun_energy": 3.4,
        "sun_color": [1.0, 0.94, 0.84],
        "sky_color": [0.40, 0.58, 0.80, 1.0],
        "sky_strength": 0.62,
        "sky_fill_energy": 4200.0,
        "west_fill_energy": 1900.0,
    },
    "jungle_destroyed": {
        "sun_dir": [0.46, -0.56, 0.69],
        "sun_energy": 2.9,
        "sun_color": [0.96, 0.94, 0.86],
        "sky_color": [0.36, 0.50, 0.64, 1.0],
        "sky_strength": 0.72,
        "sky_fill_energy": 4600.0,
        "west_fill_energy": 2100.0,
    },
    "current_2026": {
        "sun_dir": [0.52, -0.52, 0.68],
        "sun_energy": 3.3,
        "sun_color": [1.0, 0.96, 0.90],
        "sky_color": [0.42, 0.60, 0.82, 1.0],
        "sky_strength": 0.66,
        "sky_fill_energy": 4400.0,
        "west_fill_energy": 2000.0,
    },
}


# ---------------------------------------------------------------------------
# Host Helpers (SHA-256 + Live GPU/RAM Telemetry)
# ---------------------------------------------------------------------------

def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def query_windows_memory() -> dict[str, Any]:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return {
        "ram_total_mb": round(m.ullTotalPhys / (1024 ** 2), 2),
        "ram_avail_mb": round(m.ullAvailPhys / (1024 ** 2), 2),
        "ram_load_pct": int(m.dwMemoryLoad),
        "pagefile_used_mb": round((m.ullTotalPageFile - m.ullAvailPageFile) / (1024 ** 2), 2),
    }


def query_process_ram_mb(pid: int) -> tuple[float | None, float | None, float | None]:
    try:
        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t),
            ]

        h = ctypes.windll.kernel32.OpenProcess(0x1010, False, int(pid))
        if not h:
            return None, None, None
        try:
            p = PMC()
            p.cb = ctypes.sizeof(p)
            if not ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(p), ctypes.sizeof(p)):
                return None, None, None
            return (
                round(p.WorkingSetSize / (1024 ** 2), 2),
                round(p.PeakWorkingSetSize / (1024 ** 2), 2),
                round(p.PrivateUsage / (1024 ** 2), 2),
            )
        finally:
            ctypes.windll.kernel32.CloseHandle(h)
    except Exception:
        return None, None, None


class TelemetryPoller:
    def __init__(self, target_pid: int, interval_sec: float = 0.5):
        self.target_pid = target_pid
        self.interval_sec = interval_sec
        self._stop = threading.Event()
        self.samples: list[dict[str, Any]] = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> dict[str, Any]:
        self._stop.set()
        self._thread.join(timeout=5.0)
        return self.summarize()

    def _run(self) -> None:
        while not self._stop.is_set():
            s: dict[str, Any] = {"t": round(time.time(), 3)}
            try:
                p = subprocess.run(
                    [
                        "nvidia-smi",
                        "--query-gpu=memory.used,memory.free,temperature.gpu,utilization.gpu,power.draw",
                        "--format=csv,noheader,nounits",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if p.returncode == 0 and p.stdout.strip():
                    parts = [x.strip() for x in p.stdout.strip().splitlines()[0].split(",")]
                    if len(parts) >= 5:
                        s["vram_used_mb"] = float(parts[0])
                        s["vram_free_mb"] = float(parts[1])
                        s["gpu_temp_c"] = float(parts[2])
                        s["gpu_util_pct"] = float(parts[3])
                        try:
                            s["power_draw_w"] = float(parts[4])
                        except ValueError:
                            pass
            except Exception:
                pass
            mem = query_windows_memory()
            s["sys_ram_load_pct"] = mem["ram_load_pct"]
            s["pagefile_used_mb"] = mem["pagefile_used_mb"]
            ws, pws, priv = query_process_ram_mb(self.target_pid)
            s["blender_ws_mb"] = ws
            s["blender_peak_ws_mb"] = pws
            s["blender_private_mb"] = priv
            self.samples.append(s)
            self._stop.wait(self.interval_sec)

    def summarize(self) -> dict[str, Any]:
        if not self.samples:
            return {"sample_count": 0}

        def st(k: str) -> dict[str, float | None]:
            vals = [x[k] for x in self.samples if x.get(k) is not None]
            if not vals:
                return {"min": None, "mean": None, "max": None}
            return {"min": round(min(vals), 2), "mean": round(statistics.mean(vals), 2), "max": round(max(vals), 2)}

        return {
            "sample_count": len(self.samples),
            "vram_used_mb": st("vram_used_mb"),
            "vram_free_mb": st("vram_free_mb"),
            "gpu_temp_c": st("gpu_temp_c"),
            "gpu_util_pct": st("gpu_util_pct"),
            "power_draw_w": st("power_draw_w"),
            "sys_ram_load_pct": st("sys_ram_load_pct"),
            "pagefile_used_mb": st("pagefile_used_mb"),
            "blender_peak_ws_mb": st("blender_peak_ws_mb"),
            "blender_private_mb": st("blender_private_mb"),
        }


def find_blend1_files(folder: Path) -> list[str]:
    found = []
    for p in folder.rglob("*.blend*"):
        if p.name.lower().endswith(".blend"):
            continue
        found.append(str(p))
    return sorted(found)


# ---------------------------------------------------------------------------
# Host Orchestrators
# ---------------------------------------------------------------------------

def run_upgrade_host() -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    if not CANONICAL_BLEND.is_file():
        raise FileNotFoundError(f"Canonical blend missing: {CANONICAL_BLEND}")

    mod1 = UPGRADE_DIR / "mod_01_vram_and_structure.py"
    mod2 = UPGRADE_DIR / "mod_02_periods_materials_foliage.py"
    for m in (mod1, mod2):
        if not m.is_file():
            raise FileNotFoundError(f"Required upgrade module missing: {m}")

    sha_before = sha256_file(CANONICAL_BLEND)
    size_before = CANONICAL_BLEND.stat().st_size
    tmp_out = LOGS_DIR / "_tmp_upgrade_build.json"

    env = os.environ.copy()
    env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()

    cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal", "upgrade",
        "--blend", str(CANONICAL_BLEND),
        "--out", str(tmp_out),
    ]
    print(f"[UPGRADE] Launching Blender 5.2 canonical master upgrade on {CANONICAL_BLEND.name}...", flush=True)
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    poller = TelemetryPoller(proc.pid, interval_sec=0.5)
    poller.start()
    logs: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        ls = line.rstrip()
        logs.append(ls)
        if any(tag in ls for tag in ("[UPGRADE]", "[MOD01]", "[MOD02]", "Error:", "Traceback")):
            print(ls, flush=True)
    rc = proc.wait()
    telem = poller.stop()
    wall = round(time.perf_counter() - t0, 3)

    if rc != 0:
        raise RuntimeError(f"Upgrade failed (rc={rc}):\n" + "\n".join(logs[-80:]))

    blend1s = find_blend1_files(CANONICAL_BLEND.parent)
    if blend1s:
        raise RuntimeError(f"Governance violation: .blend1 backup files created: {blend1s}")

    sha_after = sha256_file(CANONICAL_BLEND)
    size_after = CANONICAL_BLEND.stat().st_size
    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    tmp_out.unlink(missing_ok=True)

    report = {
        "timestamp_utc": utc_now_iso(),
        "canonical_blend": str(CANONICAL_BLEND),
        "before": {"sha256": sha_before, "size_bytes": size_before, "size_mb": round(size_before / (1024 ** 2), 2)},
        "after": {"sha256": sha_after, "size_bytes": size_after, "size_mb": round(size_after / (1024 ** 2), 2)},
        "blend1_files_found": blend1s,
        "wall_time_sec": wall,
        "telemetry": telem,
        "build_stats": data,
    }
    out_report = LOGS_DIR / "upgrade_build_report.json"
    out_report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[UPGRADE] Saved canonical blend ({report['before']['size_mb']} MB -> {report['after']['size_mb']} MB) | SHA-256: {sha_after}", flush=True)
    return report


def run_render_host(periods_filter: list[str] | None, views_filter: list[str] | None, samples: int, res_x: int, res_y: int) -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    sha_before = sha256_file(CANONICAL_BLEND)
    tmp_out = LOGS_DIR / "_tmp_render_1080p.json"
    env = os.environ.copy()
    env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()

    cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal", "verify-and-render",
        "--blend", str(CANONICAL_BLEND),
        "--out", str(tmp_out),
        "--renders-dir", str(RENDERS_DIR),
        "--samples", str(samples),
        "--res-x", str(res_x),
        "--res-y", str(res_y),
    ]
    if periods_filter:
        cmd.extend(["--periods", ",".join(periods_filter)])
    if views_filter:
        cmd.extend(["--views", ",".join(views_filter)])

    print(f"[RENDER] Launching fresh-reopen Blender 5.2 verification & {res_x}x{res_y} Eevee GPU render...", flush=True)
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    poller = TelemetryPoller(proc.pid, interval_sec=0.5)
    poller.start()
    logs: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        ls = line.rstrip()
        logs.append(ls)
        if any(tag in ls for tag in ("[VERIFY]", "[RENDER]", "Saved:", "Error:", "Traceback")):
            print(ls, flush=True)
    rc = proc.wait()
    telem = poller.stop()
    wall = round(time.perf_counter() - t0, 3)

    sha_after = sha256_file(CANONICAL_BLEND)
    if sha_before != sha_after:
        raise RuntimeError("CRITICAL: Canonical blend changed during read-only verify-and-render!")
    if rc != 0:
        raise RuntimeError(f"Fresh-reopen render failed (rc={rc}):\n" + "\n".join(logs[-80:]))

    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    tmp_out.unlink(missing_ok=True)

    frames = data["frames"]
    warm_times = [f["render_sec"] for f in frames[1:]] if len(frames) > 1 else [f["render_sec"] for f in frames]
    report = {
        "timestamp_utc": utc_now_iso(),
        "canonical_blend": str(CANONICAL_BLEND),
        "blend_sha256_verified": sha_after,
        "read_only_during_render": sha_before == sha_after,
        "resolution": [res_x, res_y],
        "eevee_samples": samples,
        "wall_time_sec": wall,
        "velocity_buffer_warnings": sum(1 for ln in logs if "velocity geometry buffer" in ln.lower()),
        "telemetry": telem,
        "peak_vram_under_3500mb": (telem.get("vram_used_mb", {}).get("max") or 9999) < 3500.0,
        "timing_summary": {
            "blend_load_sec": data["blend_load_sec"],
            "frame_count": len(frames),
            "first_frame_cold_sec": frames[0]["render_sec"] if frames else None,
            "warm_mean_sec": round(statistics.mean(warm_times), 3) if warm_times else None,
            "warm_min_sec": round(min(warm_times), 3) if warm_times else None,
            "warm_max_sec": round(max(warm_times), 3) if warm_times else None,
            "all_pngs_verified": all(f["png_exists"] and f["png_bytes"] > 10000 for f in frames),
        },
        "verification": data["verification"],
        "gpu_context": data["gpu_context"],
        "frames": frames,
    }
    out_report = LOGS_DIR / "upgrade_render_1080p_report.json"
    if (periods_filter or views_filter) and out_report.exists():
        # Merge updated subset frames cleanly into existing 16-frame report
        prev = json.loads(out_report.read_text(encoding="utf-8"))
        by_fn = {f["filename"]: f for f in prev.get("frames", [])}
        for f in frames:
            by_fn[f["filename"]] = f
        merged_frames = list(by_fn.values())
        prev["timestamp_utc"] = report["timestamp_utc"]
        prev["frames"] = merged_frames
        prev["last_partial_rerender"] = {
            "views": views_filter,
            "periods": periods_filter,
            "wall_time_sec": wall,
            "peak_vram_mb": telem.get("vram_used_mb", {}).get("max"),
        }
        prev["timing_summary"]["frame_count"] = len(merged_frames)
        prev["timing_summary"]["all_pngs_verified"] = all(f["png_exists"] and f["png_bytes"] > 10000 for f in merged_frames)
        out_report.write_text(json.dumps(prev, indent=2), encoding="utf-8")
        print(f"[RENDER] Merged {len(frames)} refreshed frames into {len(merged_frames)}-frame report: {out_report}", flush=True)
        return prev
    out_report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[RENDER] Finished {len(frames)} frames in {wall}s | Peak VRAM: {telem.get('vram_used_mb', {}).get('max')} MB | Report: {out_report}", flush=True)
    return report


# ---------------------------------------------------------------------------
# Blender Internal Runners
# ---------------------------------------------------------------------------

def _configure_eevee_1080p(bpy: Any, scene: Any, res_x: int, res_y: int, samples: int) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    scene.render.use_motion_blur = False

    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = True
    scene.eevee.shadow_pool_size = "128"
    scene.eevee.shadow_ray_count = 1
    scene.eevee.shadow_step_count = 6
    scene.eevee.shadow_resolution_scale = 0.80
    scene.eevee.use_raytracing = False

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.30
    scene.view_settings.gamma = 1.0


def _ensure_render_lighting_rig(bpy: Any, scene: Any) -> dict[str, Any]:
    from mathutils import Vector

    for o in scene.objects:
        if o.type == "LIGHT" and not o.name.startswith("UPGRADE_"):
            o.hide_render = True
            o.hide_viewport = True

    world = bpy.data.worlds.get("UPGRADE_DAYLIGHT_WORLD") or bpy.data.worlds.new("UPGRADE_DAYLIGHT_WORLD")
    if not world.use_nodes:
        world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")

    def get_or_make_light(name: str, ltype: str) -> Any:
        o = bpy.data.objects.get(name)
        if o is None or o.type != "LIGHT":
            d = bpy.data.lights.new(name, ltype)
            o = bpy.data.objects.new(name, d)
            scene.collection.objects.link(o)
        o.hide_render = False
        o.hide_viewport = False
        return o

    sun = get_or_make_light("UPGRADE_SUN", "SUN")
    sun.data.angle = math.radians(0.65)
    sun.data.use_shadow = True

    sky_fill = get_or_make_light("UPGRADE_SKY_FILL", "AREA")
    sky_fill.data.shape = "DISK"
    sky_fill.data.size = 48.0
    sky_fill.data.use_shadow = False
    sky_fill.data.color = (0.74, 0.86, 1.0)
    sky_fill.location = (0.0, -12.0, 36.0)
    sky_fill.rotation_euler = (Vector((0, 0, 2)) - sky_fill.location).to_track_quat("-Z", "Y").to_euler()

    west_fill = get_or_make_light("UPGRADE_WEST_FILL", "AREA")
    west_fill.data.shape = "DISK"
    west_fill.data.size = 24.0
    west_fill.data.use_shadow = False
    west_fill.data.color = (0.86, 0.91, 0.98)
    west_fill.location = (-30.0, -12.0, 18.0)
    west_fill.rotation_euler = (Vector((-4, 0, 4)) - west_fill.location).to_track_quat("-Z", "Y").to_euler()

    north_fill = get_or_make_light("UPGRADE_NORTH_CHASM_FILL", "AREA")
    north_fill.data.shape = "DISK"
    north_fill.data.size = 20.0
    north_fill.data.use_shadow = False
    north_fill.data.color = (0.82, 0.88, 0.96)
    north_fill.data.energy = 1400.0
    north_fill.location = (-6.0, 18.0, 22.0)
    north_fill.rotation_euler = (Vector((-1, 2, 4)) - north_fill.location).to_track_quat("-Z", "Y").to_euler()

    return {"world": world, "bg": bg, "sun": sun, "sky_fill": sky_fill, "west_fill": west_fill, "north_fill": north_fill}


def _apply_period_lighting(rig: dict[str, Any], period_name: str) -> None:
    from mathutils import Vector

    cfg = PERIOD_LIGHTING[period_name]
    sdir = Vector(cfg["sun_dir"]).normalized()
    rig["sun"].rotation_euler = (-sdir).to_track_quat("-Z", "Y").to_euler()
    rig["sun"].data.energy = float(cfg["sun_energy"])
    rig["sun"].data.color = tuple(cfg["sun_color"])
    rig["bg"].inputs["Color"].default_value = tuple(cfg["sky_color"])
    rig["bg"].inputs["Strength"].default_value = float(cfg["sky_strength"])
    rig["sky_fill"].data.energy = float(cfg["sky_fill_energy"])
    rig["west_fill"].data.energy = float(cfg["west_fill_energy"])


def _count_visible_tris(bpy: Any, scene: Any) -> dict[str, int]:
    import numpy as np

    col_r: dict[Any, bool] = {}

    def walk(col: Any, pr: bool = True) -> None:
        rv = pr and not col.hide_render
        col_r[col] = col_r.get(col, False) or rv
        for ch in col.children:
            walk(ch, rv)

    walk(scene.collection, True)
    mcache: dict[str, int] = {}
    vis_objs = 0
    vis_tris = 0
    unique_meshes: set[str] = set()
    for o in scene.objects:
        if o.type == "MESH" and o.data and not o.hide_render and any(col_r.get(c, False) for c in o.users_collection):
            vis_objs += 1
            mn = o.data.name
            unique_meshes.add(mn)
            if mn not in mcache:
                n = len(o.data.polygons)
                if n > 0:
                    lt = np.empty(n, dtype=np.int32)
                    o.data.polygons.foreach_get("loop_total", lt)
                    mcache[mn] = int(np.sum(np.maximum(lt - 2, 0)))
                else:
                    mcache[mn] = 0
            vis_tris += mcache[mn]
    unique_tris = sum(mcache[mn] for mn in unique_meshes)
    return {
        "visible_mesh_objects": vis_objs,
        "visible_instanced_tris": vis_tris,
        "unique_visible_datablocks": len(unique_meshes),
        "unique_visible_tris": unique_tris,
    }


def _blender_run_upgrade(blend_path: Path, out_path: Path) -> None:
    import bpy

    sys.path.insert(0, str(UPGRADE_DIR))
    import mod_01_vram_and_structure as mod01
    import mod_02_periods_materials_foliage as mod02

    t0 = time.perf_counter()
    print(f"[UPGRADE] Opening canonical blend: {blend_path}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)
    print(f"[UPGRADE] Opened in {load_sec}s", flush=True)

    stats_out: dict[str, Any] = {"load_sec": load_sec, "mod_01": {}, "mod_02": {}}

    t1 = time.perf_counter()
    print("[UPGRADE] Running mod_01_vram_and_structure.apply_vram_and_structural_fixes()...", flush=True)
    mod01.apply_vram_and_structural_fixes(stats_out["mod_01"])
    stats_out["mod_01_elapsed_sec"] = round(time.perf_counter() - t1, 3)
    print(f"[UPGRADE] mod_01 finished in {stats_out['mod_01_elapsed_sec']}s", flush=True)

    t2 = time.perf_counter()
    print("[UPGRADE] Running mod_02_periods_materials_foliage.build_historical_periods_and_materials()...", flush=True)
    mod02.build_historical_periods_and_materials(stats_out["mod_02"])
    stats_out["mod_02_elapsed_sec"] = round(time.perf_counter() - t2, 3)
    print(f"[UPGRADE] mod_02 finished in {stats_out['mod_02_elapsed_sec']}s", flush=True)

    # Configure Eevee 1080p render defaults & lighting rig in saved scene
    scene = bpy.context.scene
    _configure_eevee_1080p(bpy, scene, 1920, 1080, 16)
    rig = _ensure_render_lighting_rig(bpy, scene)

    # Verify all 3 periods toggle cleanly and record per-period active triangle counts
    period_counts: dict[str, Any] = {}
    for pname in ("complete", "jungle_destroyed", "current_2026"):
        mod02.set_historical_period(pname)
        _apply_period_lighting(rig, pname)
        bpy.context.view_layer.update()
        period_counts[pname] = _count_visible_tris(bpy, scene)
        print(f"[UPGRADE] Period '{pname}': {period_counts[pname]}", flush=True)

    # Default saved state: "complete" (or "current_2026" — keep "complete" as clean canonical rest state)
    mod02.set_historical_period("complete")
    _apply_period_lighting(rig, "complete")

    # Purge any remaining orphans before saving
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)

    # CRITICAL GOVERNANCE RULE: Per-process save_version = 0 (ZERO .blend1 backups, do NOT save userprefs!)
    bpy.context.preferences.filepaths.save_version = 0
    t_save = time.perf_counter()
    print(f"[UPGRADE] Saving upgraded canonical master (save_version=0, compress=True) -> {blend_path}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    save_sec = round(time.perf_counter() - t_save, 3)

    stats_out["save_sec"] = save_sec
    stats_out["period_triangle_counts"] = period_counts
    stats_out["total_datablocks_after"] = {
        "objects": len(bpy.data.objects),
        "meshes": len(bpy.data.meshes),
        "materials": len(bpy.data.materials),
        "images": len(bpy.data.images),
        "collections": len(bpy.data.collections),
    }
    out_path.write_text(json.dumps(stats_out, indent=2), encoding="utf-8")
    print(f"[UPGRADE] Save complete in {save_sec}s -> {out_path}", flush=True)


def _blender_verify_and_render(
    blend_path: Path,
    out_path: Path,
    renders_dir: Path,
    periods_filter: list[str] | None,
    views_filter: list[str] | None,
    res_x: int,
    res_y: int,
    samples: int,
) -> None:
    import bpy
    from mathutils import Vector

    sys.path.insert(0, str(UPGRADE_DIR))
    import mod_02_periods_materials_foliage as mod02

    renders_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    print(f"[VERIFY] Fresh-reopening upgraded canonical blend: {blend_path}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)
    scene = bpy.context.scene
    bpy.context.view_layer.update()

    # Integrity checks
    missing_cols = [c for c in EXPECTED_ERA_COLLECTIONS if bpy.data.collections.get(c) is None]
    missing_imgs = [
        im.name for im in bpy.data.images
        if im.packed_file is None and im.source == "FILE" and not os.path.exists(bpy.path.abspath(im.filepath))
    ]
    mod_mismatches = [
        f"{o.name}:{m.name}"
        for o in scene.objects
        for m in o.modifiers
        if m.show_viewport != m.show_render
    ]
    total_img_mb = round(
        sum((int(im.size[0]) * int(im.size[1]) * 4) / (1024 ** 2) for im in bpy.data.images if im.size[0] > 0),
        2,
    )

    period_counts: dict[str, Any] = {}
    for pname in ("complete", "jungle_destroyed", "current_2026"):
        mod02.set_historical_period(pname)
        bpy.context.view_layer.update()
        period_counts[pname] = _count_visible_tris(bpy, scene)

    verification = {
        "fresh_reopen_ok": True,
        "load_sec": load_sec,
        "missing_expected_collections": missing_cols,
        "missing_external_images": missing_imgs,
        "modifier_vp_render_mismatches": mod_mismatches,
        "total_images_count": len(bpy.data.images),
        "total_images_rgba8_mb": total_img_mb,
        "period_counts": period_counts,
    }
    print(f"[VERIFY] Fresh-reopen OK in {load_sec}s | missing_cols={missing_cols} | missing_imgs={len(missing_imgs)} | img_mb={total_img_mb}", flush=True)
    for pname, pc in period_counts.items():
        print(f"[VERIFY]   {pname}: {pc['visible_mesh_objects']} objs, {pc['visible_instanced_tris']:,} tris ({pc['unique_visible_tris']:,} unique)", flush=True)

    # Configure Eevee & camera
    _configure_eevee_1080p(bpy, scene, res_x, res_y, samples)
    rig = _ensure_render_lighting_rig(bpy, scene)

    cam_data = bpy.data.cameras.new("UPGRADE_RENDER_CAM")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 4500.0
    cam_obj = bpy.data.objects.new("UPGRADE_RENDER_CAM", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Build ordered shot list (grouped by period so materials/collections switch only 3 times!)
    periods_order = periods_filter or ["complete", "jungle_destroyed", "current_2026"]
    shot_queue: list[dict[str, Any]] = []
    for pname in periods_order:
        for vw in CAMERA_VIEWS:
            if pname not in vw["periods"]:
                continue
            if views_filter and vw["key"] not in views_filter:
                continue
            prefix = PERIOD_PREFIX[pname]
            fname = f"{prefix}_{vw['key']}_1080p.png"
            shot_queue.append({
                "period": pname,
                "view_key": vw["key"],
                "label": vw["label"],
                "pos": vw["pos"],
                "target": vw["target"],
                "lens": vw["lens"],
                "exposure": vw["exposure"],
                "filename": fname,
            })

    if not shot_queue:
        raise ValueError("No shots matched the requested period/view filters!")

    # Render in a single animation=True session so Eevee keeps GPU geometry buffers hot across ALL 16 frames!
    state: dict[str, Any] = {"frame_t0": 0.0, "active_shot": None, "last_period": None}
    frame_results: list[dict[str, Any]] = []

    def on_frame_change(sc: Any) -> None:
        idx = sc.frame_current - 1
        if 0 <= idx < len(shot_queue):
            sh = shot_queue[idx]
            state["active_shot"] = sh
            if state["last_period"] != sh["period"]:
                mod02.set_historical_period(sh["period"])
                _apply_period_lighting(rig, sh["period"])
                state["last_period"] = sh["period"]
            cam_obj.location = Vector(sh["pos"])
            cam_obj.rotation_euler = (Vector(sh["target"]) - Vector(sh["pos"])).to_track_quat("-Z", "Y").to_euler()
            cam_data.lens = float(sh["lens"])
            sc.view_settings.exposure = float(sh["exposure"])
            state["frame_t0"] = time.perf_counter()

    def on_render_write(sc: Any) -> None:
        dt = round(time.perf_counter() - state["frame_t0"], 3)
        sh = state["active_shot"]
        if sh is None:
            return
        src_png = renders_dir / f"_anim_{sc.frame_current:04d}.png"
        dst_png = renders_dir / sh["filename"]
        if src_png.exists():
            if dst_png.exists():
                dst_png.unlink()
            src_png.rename(dst_png)
        exists = dst_png.exists()
        nbytes = dst_png.stat().st_size if exists else 0
        rec = {
            "filename": sh["filename"],
            "period": sh["period"],
            "view_key": sh["view_key"],
            "label": sh["label"],
            "camera_pos": sh["pos"],
            "camera_target": sh["target"],
            "lens_mm": sh["lens"],
            "render_sec": dt,
            "output_png": str(dst_png),
            "png_exists": exists,
            "png_bytes": nbytes,
        }
        frame_results.append(rec)
        print(f"[RENDER] {sh['filename']} ({res_x}x{res_y} @ {samples}spp) -> {dt:.3f}s ({nbytes:,} B)", flush=True)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.render_write.clear()
    bpy.app.handlers.frame_change_pre.append(on_frame_change)
    bpy.app.handlers.render_write.append(on_render_write)

    scene.frame_start = 1
    scene.frame_end = len(shot_queue)
    scene.render.filepath = str(renders_dir / "_anim_")
    scene.frame_set(0)

    print(f"[RENDER] Rendering {len(shot_queue)} frames @ {res_x}x{res_y} ({samples} spp, shadow_pool=128)...", flush=True)
    bpy.ops.render.render(animation=True)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.render_write.clear()

    import gpu
    gpu_ctx = {
        "vendor": gpu.platform.vendor_get(),
        "renderer": gpu.platform.renderer_get(),
        "version": gpu.platform.version_get(),
        "device_type": gpu.platform.device_type_get(),
        "backend_type": gpu.platform.backend_type_get(),
    }

    out_path.write_text(
        json.dumps(
            {
                "blend_load_sec": load_sec,
                "verification": verification,
                "gpu_context": gpu_ctx,
                "frames": frame_results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"[RENDER] All {len(frame_results)} frames written cleanly.", flush=True)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    if "--blender-internal" in sys.argv:
        idx = sys.argv.index("--blender-internal")
        bargs = sys.argv[idx + 1:]
        p = argparse.ArgumentParser()
        p.add_argument("subcmd", choices=["upgrade", "verify-and-render"])
        p.add_argument("--blend", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--renders-dir", default=str(RENDERS_DIR))
        p.add_argument("--periods", default=None)
        p.add_argument("--views", default=None)
        p.add_argument("--samples", type=int, default=16)
        p.add_argument("--res-x", type=int, default=1920)
        p.add_argument("--res-y", type=int, default=1080)
        ns = p.parse_args(bargs)
        if ns.subcmd == "upgrade":
            _blender_run_upgrade(Path(ns.blend), Path(ns.out))
        else:
            pf = [x.strip() for x in ns.periods.split(",") if x.strip()] if ns.periods else None
            vf = [x.strip() for x in ns.views.split(",") if x.strip()] if ns.views else None
            _blender_verify_and_render(
                Path(ns.blend),
                Path(ns.out),
                Path(ns.renders_dir),
                pf,
                vf,
                ns.res_x,
                ns.res_y,
                ns.samples,
            )
        return

    p = argparse.ArgumentParser(description="Upgrade Maladevi canonical .blend & render 16 1080p all-sides views")
    p.add_argument("command", choices=["upgrade", "render", "all"])
    p.add_argument("--periods", default=None, help="Comma-separated periods: complete,jungle_destroyed,current_2026")
    p.add_argument("--views", default=None, help="Comma-separated views: 01_east_front,02_south,...")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-x", type=int, default=1920)
    p.add_argument("--res-y", type=int, default=1080)
    ns = p.parse_args()

    pf = [x.strip() for x in ns.periods.split(",") if x.strip()] if ns.periods else None
    vf = [x.strip() for x in ns.views.split(",") if x.strip()] if ns.views else None

    if ns.command in ("upgrade", "all"):
        run_upgrade_host()
    if ns.command in ("render", "all"):
        run_render_host(pf, vf, ns.samples, ns.res_x, ns.res_y)


if __name__ == "__main__":
    main()
